"""만들어진 제초 카드 전량을 W1–W3 수행 판정에 넣는다.

온도만 0으로 보낸다. 문맥 길이, 출력 상한, top_k, top_p, 시드는 보내지 않아
서버에 있는 모델 기본값을 쓴다. 생각 모드만 끈다. 관계 이름은 모델이 아니라
derive_relation 이 붙인다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_fulfillment.py
"""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fv_harvest_mapping"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from derive_relation import load_prompt, load_schema, with_relations
from llm_ollama import inline_refs

OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
MODEL = "gemma4:31b-it-q4_K_M"
ROOT = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily")
CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
OUT = ROOT / "fulfillment_w" / "gemma4_31b-it-q4_K_M"
PROGRESS = OUT / "progress.txt"
KST = timezone(timedelta(hours=9))


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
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
    return rec.get("output") is not None and not rec.get("schema_errors")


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
        "output": parsed,
        "raw": None if parsed is not None and not errors else content,
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cards = sorted(CARDS.glob("*.json"))
    system = load_prompt()
    schema = load_schema()
    fmt = inline_refs(schema)
    validator = Draft202012Validator(schema)
    n = len(cards)
    stamp(f"시작 카드 파일 {n}건 모델 {MODEL} 온도 0 생각 끔 그 외 옵션 모델 기본값")
    done_ok = done_bad = skipped = no_card = 0
    infer_seconds = 0.0
    infer_n = 0
    t_run = time.time()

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
            rec = {"seconds": round(time.time() - t_run, 1), "schema_errors": [str(exc)], "output": None, "done_reason": "error", "raw": None}
        ok = rec.get("output") is not None and not rec.get("schema_errors")
        relations = with_relations(card, rec["output"]) if ok else None
        rec = {
            "google_id": gid,
            "status": "ok" if ok else "schema_error",
            "stage": "fulfillment_w",
            "model": MODEL,
            "temperature": 0,
            "think": False,
            "options": "temperature_0_rest_model_default",
        } | rec | {"relations": relations}
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        infer_n += 1
        infer_seconds += rec.get("seconds") or 0
        remain = n - i
        avg = infer_seconds / infer_n
        eta = now() + timedelta(seconds=avg * (n - skipped - no_card - done_ok - done_bad))
        stamp(
            f"[{i}/{n}] {gid} {rec.get('seconds')}초 {rec.get('done_reason')} 토큰 {rec.get('prompt_tokens')}+{rec.get('output_tokens')} "
            f"오류 {len(rec.get('schema_errors') or [])} | 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 카드없음 {no_card} | "
            f"건당 {avg:.0f}초 | 예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )

    stamp(f"끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 카드없음 {no_card} 추론 {infer_n}건 {infer_seconds / max(infer_n, 1):.0f}초/건")


if __name__ == "__main__":
    main()
