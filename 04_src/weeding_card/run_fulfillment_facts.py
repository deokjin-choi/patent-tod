"""만들어진 제초 카드 전량을 사실 질문으로 돌리고, Python이 W1–W3 관계를 붙인다.

모델은 사실만 답한다. 관계 이름은 aggregate_facts 가 relation-map 기준으로 붙인다.
온도만 0으로 보낸다. 문맥 길이, 출력 상한, top_k, top_p, 시드는 보내지 않아
서버에 있는 모델 기본값을 쓴다. 생각 모드만 끈다.

결과는 fulfillment_w(모델이 칸까지 고른 이전 실행)와 섞지 않는다.
끝난 뒤 같은 폴더에 새 매핑표와 이전 결과와의 비교표를 쓴다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_fulfillment_facts.py
비교표만 다시 쓸 때:
  conda run -n scenario-space python -u 04_src/weeding_card/run_fulfillment_facts.py --compare-only
"""

from __future__ import annotations

import csv
import json
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fv_harvest_mapping"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from aggregate_facts import TASKS, aggregate, load_prompt, load_schema
from llm_ollama import inline_refs

OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
MODEL = "gemma4:31b-it-q4_K_M"
ROOT = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily")
CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
OLD = ROOT / "fulfillment_w" / "gemma4_31b-it-q4_K_M"
OUT = ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
PROGRESS = OUT / "progress.txt"
MAP_CSV = OUT / "w1_w3_map.csv"
COMPARE_CSV = OUT / "compare_w1_w3.csv"
KST = timezone(timedelta(hours=9))
RELATIONS = ("direct", "substitute", "partial", "none", "uncertain")


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def usable_card(path: Path) -> dict | None:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("status") == "ok" and doc.get("output") and not doc.get("schema_errors"):
        return doc
    return None


def done(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    return rec.get("status") == "ok" and rec.get("relations") and not rec.get("schema_errors")


def infer(system: str, schema_fmt: dict, validator: Draft202012Validator, user: str) -> dict:
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "format": schema_fmt,
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    }
    t0 = time.time()
    r = requests.post(OLLAMA_URL, json=body, timeout=1800)
    r.raise_for_status()
    res = r.json()
    content = res.get("message", {}).get("content", "")
    parsed, errors = None, []
    try:
        parsed = json.loads(content)
        errors = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in validator.iter_errors(parsed)]
    except json.JSONDecodeError as exc:
        errors = [f"JSON 해석 실패: {exc}"]
    return {
        "seconds": round(time.time() - t0, 1),
        "prompt_tokens": res.get("prompt_eval_count") or 0,
        "output_tokens": res.get("eval_count") or 0,
        "done_reason": res.get("done_reason"),
        "schema_errors": errors,
        "facts": parsed,
        "raw": None if parsed is not None and not errors else content,
    }


def jurisdiction(gid: str) -> str:
    i = 0
    while i < len(gid) and gid[i].isalpha():
        i += 1
    return gid[:i] or "?"


def as_text(value) -> str:
    if isinstance(value, list):
        return "|".join(str(v) for v in value)
    return "" if value is None else str(value)


def write_comparison() -> None:
    """새 결과표와, 이전 LLM 칸 판정과의 나란히 비교표를 쓴다."""
    old_by_id = {}
    for path in sorted(OLD.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("status") == "ok" and doc.get("relations"):
            old_by_id[doc["google_id"]] = doc["relations"]

    map_rows = []
    compare_rows = []
    new_rel = {w: Counter() for w in TASKS}
    old_rel = {w: Counter() for w in TASKS}
    cross = {w: Counter() for w in TASKS}
    paired = 0

    for path in sorted(OUT.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("status") != "ok" or not doc.get("relations"):
            continue
        gid = doc["google_id"]
        card = json.loads((CARDS / path.name).read_text(encoding="utf-8"))["output"]
        flat = {
            "google_id": gid,
            "phrase": (card.get("subject") or {}).get("phrase", ""),
            "jurisdiction": jurisdiction(gid),
            "form_factor": as_text(card.get("form_factor")),
            "power_source": as_text(card.get("power_source")),
        }
        side = {"google_id": gid, "jurisdiction": flat["jurisdiction"], "phrase": flat["phrase"]}
        old = old_by_id.get(gid)
        if old:
            paired += 1
        for w in TASKS:
            task = doc["relations"][w]
            relation = task["relation"]
            new_rel[w][relation] += 1
            flat[f"{w}_relation"] = relation
            flat[f"{w}_object"] = task["object_match"]
            flat[f"{w}_action"] = task["action_match"]
            flat[f"{w}_outcome"] = task["outcome_match"]
            flat[f"{w}_claim"] = "yes" if task.get("claim_supported") else "no"
            flat[f"{w}_functions"] = " ".join(str(i) for i in task.get("card_functions") or [])
            side[f"{w}_old"] = (old or {}).get(w, {}).get("relation", "")
            side[f"{w}_new"] = relation
            side[f"{w}_object"] = task["object_match"]
            side[f"{w}_action"] = task["action_match"]
            side[f"{w}_result"] = task["outcome_match"]
            side[f"{w}_claim"] = flat[f"{w}_claim"]
            if old:
                old_name = old[w]["relation"]
                old_rel[w][old_name] += 1
                cross[w][(old_name, relation)] += 1
        map_rows.append(flat)
        if old:
            compare_rows.append(side)

    map_fields = ["google_id", "jurisdiction", "phrase", "form_factor", "power_source"]
    compare_fields = ["google_id", "jurisdiction", "phrase"]
    for w in TASKS:
        map_fields += [f"{w}_relation", f"{w}_object", f"{w}_action", f"{w}_outcome", f"{w}_claim", f"{w}_functions"]
        compare_fields += [f"{w}_old", f"{w}_new", f"{w}_object", f"{w}_action", f"{w}_result", f"{w}_claim"]
    with MAP_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=map_fields)
        writer.writeheader()
        writer.writerows(map_rows)
    with COMPARE_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=compare_fields)
        writer.writeheader()
        writer.writerows(compare_rows)

    n = len(map_rows)
    lines = [f"new={n} paired_with_old={paired}", f"map={MAP_CSV}", f"compare={COMPARE_CSV}"]
    for w in TASKS:
        lines.append(f"## {w} new")
        for name in RELATIONS:
            count = new_rel[w][name]
            lines.append(f"  {name} {count} {count / n:.1%}" if n else f"  {name} 0")
        if paired:
            lines.append(f"## {w} old on the same patents")
            for name in RELATIONS:
                count = old_rel[w][name]
                lines.append(f"  {name} {count} {count / paired:.1%}")
            lines.append(f"## {w} old -> new")
            for (old_name, new_name), count in sorted(cross[w].items(), key=lambda item: (-item[1], item[0])):
                lines.append(f"  {old_name} -> {new_name} {count}")
    text = "\n".join(lines)
    (OUT / "compare_summary.txt").write_text(text + "\n", encoding="utf-8")
    print(text, flush=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cards = sorted(CARDS.glob("*.json"))
    system = load_prompt()
    schema = load_schema()
    fmt = inline_refs(schema)
    validator = Draft202012Validator(schema)
    n = len(cards)
    stamp(f"시작 카드 파일 {n}건 모델 {MODEL} 사실만 온도 0 생각 끔 그 외 옵션 모델 기본값")
    done_ok = done_bad = skipped = no_card = 0
    infer_seconds = 0.0
    infer_n = 0

    for i, path in enumerate(cards, 1):
        gid = path.stem
        out_path = OUT / f"{gid}.json"
        if done(out_path):
            skipped += 1
            continue
        card_doc = usable_card(path)
        if card_doc is None:
            no_card += 1
            continue
        card = card_doc["output"]
        user = f"PATENT {gid}\n\nPATENT CARD\n{json.dumps(card, ensure_ascii=False)}"
        try:
            rec = infer(system, fmt, validator, user)
        except Exception as exc:
            rec = {
                "seconds": 0,
                "prompt_tokens": 0,
                "output_tokens": 0,
                "schema_errors": [str(exc)],
                "facts": None,
                "done_reason": "error",
                "raw": None,
            }
        ok = rec.get("facts") is not None and not rec.get("schema_errors")
        relations = None
        fact_audit = None
        if ok:
            try:
                judged = aggregate(card, rec["facts"])
                fact_audit = judged.pop("fact_audit")
                relations = judged
            except Exception as exc:
                ok = False
                rec["schema_errors"] = list(rec.get("schema_errors") or []) + [str(exc)]
        rec = {
            "google_id": gid,
            "status": "ok" if ok else "schema_error",
            "stage": "fulfillment_facts",
            "model": MODEL,
            "temperature": 0,
            "think": False,
            "options": "temperature_0_rest_model_default",
        } | rec | {"relations": relations, "fact_audit": fact_audit}
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        infer_n += 1
        infer_seconds += rec.get("seconds") or 0
        avg = infer_seconds / infer_n
        remaining = n - skipped - no_card - done_ok - done_bad
        eta = now() + timedelta(seconds=avg * remaining)
        stamp(
            f"[{i}/{n}] {gid} {rec.get('seconds')}초 {rec.get('done_reason')} 토큰 {rec.get('prompt_tokens')}+{rec.get('output_tokens')} "
            f"오류 {len(rec.get('schema_errors') or [])} | 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 카드없음 {no_card} | "
            f"건당 {avg:.0f}초 | 예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )

    stamp(f"끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 카드없음 {no_card} 추론 {infer_n}건 {infer_seconds / max(infer_n, 1):.0f}초/건")
    write_comparison()


if __name__ == "__main__":
    if "--compare-only" in sys.argv:
        write_comparison()
    else:
        main()
