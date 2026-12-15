"""Method C를 Mac Studio의 Gemma로 전체 사실에 돌린다.

입력은 카드와 이미 추출된 사실이다. 모델은 O-A-R-C만 판단하고, 관계 이름은
derive_relation 이 붙인다. 프롬프트와 스키마는 로컬 Mistral Method C와 같다.
호출 설정은 다른 Mac Studio 실행과 같다. 온도 0, 생각 끔, 문맥 길이는 보내지 않는다.

결과는 fulfillment_c/mistral_7b 와 사실 추출 결과를 덮어쓰지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_method_c_gemma.py
비교표만:
  conda run -n scenario-space python -u 04_src/weeding_card/run_method_c_gemma.py --compare-only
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

from derive_relation import derive_relation
from llm_ollama import inline_refs

OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
MODEL = "gemma4:31b-it-q4_K_M"
ROOT = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily")
CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
METHOD_A = ROOT / "fulfillment_w" / "gemma4_31b-it-q4_K_M"
METHOD_B = ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
OUT = ROOT / "fulfillment_c" / "gemma4_31b-it-q4_K_M"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "fulfillment_c.md"
SCHEMA_PATH = Path(__file__).resolve().parent / "prompts" / "fulfillment_c.schema.json"
COHORT_PATH = OUT / "cohort_all.txt"
PROGRESS = OUT / "progress.txt"
KST = timezone(timedelta(hours=9))
TASKS = ("W1", "W2", "W3")
RELATIONS = ("direct", "substitute", "partial", "none", "uncertain")


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def usable(path: Path) -> dict | None:
    if not path.exists():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("status") == "ok" and doc.get("relations"):
        return doc
    return None


def load_cohort() -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    if COHORT_PATH.exists():
        return [line.strip() for line in COHORT_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = []
    for path in sorted(METHOD_B.glob("*.json")):
        doc = usable(path)
        if doc is None or not doc.get("facts"):
            continue
        if not (CARDS / path.name).exists():
            continue
        ids.append(path.stem)
    if not ids:
        raise SystemExit("사실이 있는 특허가 없다")
    COHORT_PATH.write_text("\n".join(ids) + "\n", encoding="utf-8")
    return ids


def done(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    return rec.get("status") == "ok" and rec.get("relations") and not rec.get("schema_errors")


def relations_from(output: dict) -> dict:
    out = {}
    for task in TASKS:
        src = output[task]
        claim_ok = src.get("claim_match") == "yes"
        judged = {
            "object_match": src["object_match"],
            "action_match": src["action_match"],
            "outcome_match": src["outcome_match"],
            "claim_match": src.get("claim_match"),
            "claim_supported": claim_ok,
            "reason": src.get("reason") or "",
            "evidence": src.get("evidence") or [],
        }
        judged["relation"] = derive_relation(judged, claim_ok)
        out[task] = judged
    return out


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
    response = requests.post(OLLAMA_URL, json=body, timeout=1800)
    response.raise_for_status()
    res = response.json()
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
        "output": parsed,
        "raw": content,
    }


def user_message(gid: str, card: dict, facts: dict) -> str:
    return (
        f"PATENT {gid}\n\n"
        f"PATENT CARD\n{json.dumps(card, ensure_ascii=False)}\n\n"
        f"EXTRACTED FACTS\n{json.dumps(facts, ensure_ascii=False)}"
    )


def cells(task: dict) -> tuple:
    claim = task.get("claim_match")
    if claim not in ("yes", "no"):
        claim = "yes" if task.get("claim_supported") else "no"
    return (task.get("object_match"), task.get("action_match"), task.get("outcome_match"), claim, task.get("relation"))


def write_comparison(ids: list[str]) -> None:
    rows = []
    counts = {method: {task: Counter() for task in TASKS} for method in ("A", "B", "C")}
    uncertain = {method: {task: Counter() for task in TASKS} for method in ("B", "C")}
    for gid in ids:
        card_path = CARDS / f"{gid}.json"
        if not card_path.exists():
            continue
        card = json.loads(card_path.read_text(encoding="utf-8"))["output"]
        a = usable(METHOD_A / f"{gid}.json")
        b = usable(METHOD_B / f"{gid}.json")
        c = usable(OUT / f"{gid}.json")
        if a is None or b is None or c is None:
            continue
        flat = {"google_id": gid, "phrase": (card.get("subject") or {}).get("phrase", "")}
        for method, doc in (("A", a), ("B", b), ("C", c)):
            for task in TASKS:
                cell = cells(doc["relations"][task])
                counts[method][task][cell[4]] += 1
                if cell[4] == "uncertain" and method in ("B", "C"):
                    uncertain[method][task][cell[:4]] += 1
                flat[f"{task}_{method}_relation"] = cell[4]
                flat[f"{task}_{method}_object"] = cell[0]
                flat[f"{task}_{method}_action"] = cell[1]
                flat[f"{task}_{method}_result"] = cell[2]
                flat[f"{task}_{method}_claim"] = cell[3]
                if method == "C":
                    flat[f"{task}_C_reason"] = doc["relations"][task].get("reason") or ""
        rows.append(flat)

    n = len(rows)
    fields = ["google_id", "phrase"]
    for task in TASKS:
        for method in ("A", "B", "C"):
            fields += [
                f"{task}_{method}_relation",
                f"{task}_{method}_object",
                f"{task}_{method}_action",
                f"{task}_{method}_result",
                f"{task}_{method}_claim",
            ]
        fields.append(f"{task}_C_reason")
    with (OUT / "table3_patents.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    lines = [f"n={n}"]
    with (OUT / "table1_relation.tsv").open("w", encoding="utf-8") as f:
        f.write("method\ttask\trelation\tcount\tpct\n")
        for method in ("A", "B", "C"):
            lines.append(f"## Method {method}")
            for task in TASKS:
                bits = []
                for relation in RELATIONS:
                    count = counts[method][task][relation]
                    pct = count / n if n else 0
                    f.write(f"{method}\t{task}\t{relation}\t{count}\t{pct:.1%}\n")
                    bits.append(f"{relation} {count} {pct:.1%}")
                lines.append(f"  {task} " + " | ".join(bits))
    with (OUT / "table2_uncertain.tsv").open("w", encoding="utf-8") as f:
        f.write("method\ttask\tobject\taction\tresult\tclaim\trelation\tcount\n")
        for method in ("B", "C"):
            lines.append(f"## Method {method} uncertain")
            for task in TASKS:
                for cell, count in uncertain[method][task].most_common():
                    f.write(f"{method}\t{task}\t{cell[0]}\t{cell[1]}\t{cell[2]}\t{cell[3]}\tuncertain\t{count}\n")
                    lines.append(f"  {task} {count} {cell[0]} {cell[1]} {cell[2]} {cell[3]}")
    (OUT / "compare_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)


def main() -> None:
    ids = load_cohort()
    system = PROMPT_PATH.read_text(encoding="utf-8")
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    schema_fmt = inline_refs(schema)
    validator = Draft202012Validator(schema)
    n = len(ids)
    stamp(f"시작 Method C {n}건 모델 {MODEL} Mac Studio 온도 0 생각 끔 그 외 옵션 모델 기본값")
    done_ok = done_bad = skipped = 0
    infer_seconds = 0.0
    infer_n = 0
    for i, gid in enumerate(ids, 1):
        out_path = OUT / f"{gid}.json"
        if done(out_path):
            skipped += 1
            continue
        b = usable(METHOD_B / f"{gid}.json")
        card = json.loads((CARDS / f"{gid}.json").read_text(encoding="utf-8"))["output"]
        try:
            rec = infer(system, schema_fmt, validator, user_message(gid, card, b["facts"]))
        except Exception as exc:
            rec = {
                "seconds": 0,
                "prompt_tokens": 0,
                "output_tokens": 0,
                "done_reason": "error",
                "schema_errors": [str(exc)],
                "output": None,
                "raw": None,
            }
        ok = rec.get("output") is not None and not rec.get("schema_errors")
        relations = relations_from(rec["output"]) if ok else None
        rec = {
            "google_id": gid,
            "status": "ok" if ok else "schema_error",
            "stage": "method_c",
            "model": MODEL,
            "temperature": 0,
            "think": False,
            "options": "temperature_0_think_false_rest_model_default",
        } | rec | {"relations": relations}
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        infer_n += 1
        infer_seconds += rec.get("seconds") or 0
        avg = infer_seconds / infer_n
        remaining = n - skipped - done_ok - done_bad
        eta = now() + timedelta(seconds=avg * max(remaining, 0))
        stamp(
            f"[{i}/{n}] {gid} {rec.get('seconds')}초 {rec.get('done_reason')} 토큰 {rec.get('prompt_tokens')}+{rec.get('output_tokens')} "
            f"오류 {len(rec.get('schema_errors') or [])} | 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} | "
            f"건당 {avg:.0f}초 | 예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )
    stamp(f"끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped}")
    write_comparison(ids)


if __name__ == "__main__":
    if "--compare-only" in sys.argv:
        write_comparison(load_cohort())
    else:
        main()
