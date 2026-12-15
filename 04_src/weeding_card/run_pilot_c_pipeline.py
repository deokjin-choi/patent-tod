"""파일럿 3,099건에 카드 → 사실 → 방법 C까지 돌린다.

기존 상세 집합에 있는 결과는 복사해 재사용한다. 프롬프트·모델·관계 규칙은
상세 집합 때와 같다. C는 고치지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_pilot_c_pipeline.py
단계만:
  ... run_pilot_c_pipeline.py --stage card|facts|c|seed|summary
W2 보완 표본:
  ... run_pilot_c_pipeline.py \\
    --sample-csv 05_data/agri/w1-w3-cpc/w2_enrichment/w2_enrichment_for_pipeline.csv \\
    --root 05_data/agri/w1-w3-cpc/w2_enrichment
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fv_harvest_mapping"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm_ollama
from aggregate_facts import TASKS as FACT_TASKS
from aggregate_facts import aggregate, load_prompt as load_facts_prompt
from aggregate_facts import load_schema as load_facts_schema
from config import USER_AGENT
from derive_relation import derive_relation
from llm_ollama import inline_refs
from patent_text import render_patent
from prompt_build import card_pass

OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
MODEL = "gemma4:31b-it-q4_K_M"
FULLTEXT = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/fulltext")
DETAIL = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily")
DETAIL_CARDS = DETAIL / "card_v5" / "gemma4_31b-it-q4_K_M"
DETAIL_FACTS = DETAIL / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
DETAIL_C = DETAIL / "fulfillment_c" / "gemma4_31b-it-q4_K_M"
PILOT_ROOT = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/pilot_sample")
PILOT_CARDS = PILOT_ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
PILOT_FACTS = PILOT_ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
PILOT_C = PILOT_ROOT / "fulfillment_c" / "gemma4_31b-it-q4_K_M"

# main()에서 --sample-csv / --root 로 덮어쓴다.
SAMPLE_CSV = PILOT_ROOT / "pilot_sample_3099.csv"
ROOT = PILOT_ROOT
CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
FACTS = ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
METHOD_C = ROOT / "fulfillment_c" / "gemma4_31b-it-q4_K_M"
PROGRESS = ROOT / "pipeline_progress.txt"


def configure_paths(sample_csv: Path, root: Path) -> None:
    global SAMPLE_CSV, ROOT, CARDS, FACTS, METHOD_C, PROGRESS
    SAMPLE_CSV = sample_csv
    ROOT = root
    CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
    FACTS = ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
    METHOD_C = ROOT / "fulfillment_c" / "gemma4_31b-it-q4_K_M"
    PROGRESS = ROOT / "pipeline_progress.txt"
C_PROMPT = Path(__file__).resolve().parent / "prompts" / "fulfillment_c.md"
C_SCHEMA = Path(__file__).resolve().parent / "prompts" / "fulfillment_c.schema.json"
KST = timezone(timedelta(hours=9))
TASKS = ("W1", "W2", "W3")
RELATIONS = ("direct", "substitute", "partial", "none", "uncertain")


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_sample() -> pd.DataFrame:
    return pd.read_csv(SAMPLE_CSV, low_memory=False)


def link_or_copy(src: Path, dst: Path) -> str:
    if dst.exists():
        return "exists"
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        dst.hardlink_to(src)
        return "hardlink"
    except OSError:
        shutil.copy2(src, dst)
        return "copy"


def seed_reuse(df: pd.DataFrame) -> None:
    """플래그가 있거나, 상세·파일럿 폴더에 같은 google_id가 있으면 재사용한다."""
    CARDS.mkdir(parents=True, exist_ok=True)
    FACTS.mkdir(parents=True, exist_ok=True)
    METHOD_C.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    cols = set(df.columns)
    for row in df.itertuples(index=False):
        gid = row.google_id
        flag_card = bool(getattr(row, "reuse_card", False)) if "reuse_card" in cols else False
        flag_facts = bool(getattr(row, "reuse_facts", False)) if "reuse_facts" in cols else False
        flag_c = bool(getattr(row, "reuse_method_c", False)) if "reuse_method_c" in cols else False
        for want, sources, dst_dir, key in (
            (True, [DETAIL_CARDS, PILOT_CARDS], CARDS, "card"),
            (True, [DETAIL_FACTS, PILOT_FACTS], FACTS, "facts"),
            (True, [DETAIL_C, PILOT_C], METHOD_C, "c"),
        ):
            dst = dst_dir / f"{gid}.json"
            if dst.exists():
                counts[f"{key}_exists"] += 1
                continue
            forced = {"card": flag_card, "facts": flag_facts, "c": flag_c}[key]
            src = next((p / f"{gid}.json" for p in sources if (p / f"{gid}.json").exists()), None)
            if src is None:
                if forced:
                    counts[f"{key}_missing_src"] += 1
                continue
            counts[f"{key}_{link_or_copy(src, dst)}"] += 1
    stamp(f"seed {dict(counts)}")


def usable_card(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("status") in ("not_found", "no_text", "failed"):
        return True
    return rec.get("output") is not None and not rec.get("schema_errors")


def usable_card_output(path: Path) -> dict | None:
    if not path.exists():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("status") == "ok" and doc.get("output") and not doc.get("schema_errors"):
        return doc
    return None


def facts_done(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    return rec.get("status") == "ok" and bool(rec.get("facts")) and not rec.get("schema_errors")


def c_done(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    return rec.get("status") == "ok" and bool(rec.get("relations")) and not rec.get("schema_errors")


def infer_card(system: str, schema_fmt: dict, validator: Draft202012Validator, user: str) -> dict:
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "format": schema_fmt,
        "stream": False,
        "think": False,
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


def infer_json(
    system: str,
    schema_fmt: dict,
    validator: Draft202012Validator,
    user: str,
    *,
    temperature: float | None,
) -> dict:
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "format": schema_fmt,
        "stream": False,
        "think": False,
    }
    if temperature is not None:
        body["options"] = {"temperature": temperature}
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
        "parsed": parsed,
        "raw": content,
    }


def run_cards(df: pd.DataFrame) -> None:
    CARDS.mkdir(parents=True, exist_ok=True)
    system, schema = card_pass()
    fmt = llm_ollama.inline_refs(schema)
    validator = Draft202012Validator(schema)
    rows = df.to_dict("records")
    n = len(rows)
    stamp(f"card 시작 {n}건 모델 {MODEL}")
    done_ok = done_bad = skipped = 0
    infer_seconds = 0.0
    infer_n = 0
    t_run = time.time()
    for i, row in enumerate(rows, 1):
        gid = row["google_id"]
        out_path = CARDS / f"{gid}.json"
        if usable_card(out_path):
            skipped += 1
            if i % 200 == 0:
                stamp(f"card [{i}/{n}] 이미 있음 {skipped}")
            continue
        ft_path = FULLTEXT / f"{gid}.json"
        if not ft_path.exists():
            rec = {
                "google_id": gid,
                "display_key": row["Display Key"],
                "lens_id": row["Lens ID"],
                "status": "not_found",
                "model": MODEL,
                "prompt_version": "v5",
                "stage": "card",
            }
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            done_bad += 1
            stamp(f"card [{i}/{n}] {gid} 원문 없음")
            continue
        doc = json.loads(ft_path.read_text(encoding="utf-8"))
        n_claims = len(doc.get("claims") or [])
        n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
        if n_claims == 0 or n_paras == 0:
            rec = {
                "google_id": gid,
                "display_key": row["Display Key"],
                "lens_id": row["Lens ID"],
                "status": "no_text",
                "n_claims": n_claims,
                "n_paras": n_paras,
                "model": MODEL,
                "prompt_version": "v5",
                "stage": "card",
            }
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            done_bad += 1
            stamp(f"card [{i}/{n}] {gid} no_text claims={n_claims} paras={n_paras}")
            continue
        user, meta = render_patent(doc, max_chars=13000, with_claims=True)
        t_item = time.time()
        try:
            rec = infer_card(system, fmt, validator, user)
        except Exception as exc:
            rec = {
                "seconds": round(time.time() - t_item, 1),
                "schema_errors": [str(exc)],
                "output": None,
                "done_reason": "error",
            }
        ok = rec.get("output") is not None and not rec.get("schema_errors")
        rec = {
            "google_id": gid,
            "display_key": row["Display Key"],
            "lens_id": row["Lens ID"],
            "status": "ok" if ok else "schema_error",
            "prompt_version": "v5",
            "stage": "card",
            "model": MODEL,
            "options": "ollama_default",
            "think": False,
            "input_meta": meta | {"max_chars": 13000},
        } | rec
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        infer_n += 1
        infer_seconds += rec.get("seconds") or 0
        elapsed = time.time() - t_run
        remain = n - i
        avg = elapsed / max(done_ok + done_bad, 1)
        eta = now() + timedelta(seconds=avg * remain)
        stamp(
            f"card [{i}/{n}] {gid} {rec.get('seconds')}초 {rec.get('done_reason')} "
            f"성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} | 건당 {avg:.0f}초 | "
            f"예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )
    stamp(f"card 끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 추론 {infer_n}")


def run_facts(df: pd.DataFrame) -> None:
    FACTS.mkdir(parents=True, exist_ok=True)
    system = load_facts_prompt()
    schema = load_facts_schema()
    fmt = inline_refs(schema)
    validator = Draft202012Validator(schema)
    rows = df.to_dict("records")
    n = len(rows)
    stamp(f"facts 시작 {n}건 모델 {MODEL} 온도 0")
    done_ok = done_bad = skipped = no_card = 0
    infer_seconds = 0.0
    infer_n = 0
    t_run = time.time()
    for i, row in enumerate(rows, 1):
        gid = row["google_id"]
        out_path = FACTS / f"{gid}.json"
        if facts_done(out_path):
            skipped += 1
            continue
        card_doc = usable_card_output(CARDS / f"{gid}.json")
        if card_doc is None:
            no_card += 1
            continue
        card = card_doc["output"]
        user = f"PATENT {gid}\n\nPATENT CARD\n{json.dumps(card, ensure_ascii=False)}"
        try:
            rec = infer_json(system, fmt, validator, user, temperature=0)
        except Exception as exc:
            rec = {
                "seconds": 0,
                "schema_errors": [str(exc)],
                "parsed": None,
                "done_reason": "error",
                "raw": None,
                "prompt_tokens": 0,
                "output_tokens": 0,
            }
        ok = rec.get("parsed") is not None and not rec.get("schema_errors")
        relations = None
        fact_audit = None
        if ok:
            try:
                judged = aggregate(card, rec["parsed"])
                fact_audit = judged.pop("fact_audit")
                relations = judged
            except Exception as exc:
                ok = False
                rec["schema_errors"] = list(rec.get("schema_errors") or []) + [str(exc)]
        out = {
            "google_id": gid,
            "status": "ok" if ok else "schema_error",
            "stage": "fulfillment_facts",
            "model": MODEL,
            "temperature": 0,
            "think": False,
            "options": "temperature_0_rest_model_default",
            "seconds": rec.get("seconds"),
            "prompt_tokens": rec.get("prompt_tokens"),
            "output_tokens": rec.get("output_tokens"),
            "done_reason": rec.get("done_reason"),
            "schema_errors": rec.get("schema_errors"),
            "facts": rec.get("parsed"),
            "raw": None if ok else rec.get("raw"),
            "relations": relations,
            "fact_audit": fact_audit,
        }
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        infer_n += 1
        infer_seconds += out.get("seconds") or 0
        elapsed = time.time() - t_run
        remain = n - i
        avg = elapsed / max(done_ok + done_bad, 1)
        eta = now() + timedelta(seconds=avg * remain)
        stamp(
            f"facts [{i}/{n}] {gid} {out.get('seconds')}초 성공 {done_ok} 실패 {done_bad} "
            f"건너뜀 {skipped} 카드없음 {no_card} | 건당 {avg:.0f}초 | 예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )
    stamp(f"facts 끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 카드없음 {no_card}")


def relations_from_c(output: dict) -> dict:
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


def run_method_c(df: pd.DataFrame) -> None:
    METHOD_C.mkdir(parents=True, exist_ok=True)
    system = C_PROMPT.read_text(encoding="utf-8")
    schema = json.loads(C_SCHEMA.read_text(encoding="utf-8"))
    fmt = inline_refs(schema)
    validator = Draft202012Validator(schema)
    rows = df.to_dict("records")
    n = len(rows)
    stamp(f"method_c 시작 {n}건 모델 {MODEL} 온도 0")
    done_ok = done_bad = skipped = no_input = 0
    infer_seconds = 0.0
    infer_n = 0
    t_run = time.time()
    for i, row in enumerate(rows, 1):
        gid = row["google_id"]
        out_path = METHOD_C / f"{gid}.json"
        if c_done(out_path):
            skipped += 1
            continue
        card_doc = usable_card_output(CARDS / f"{gid}.json")
        facts_path = FACTS / f"{gid}.json"
        if card_doc is None or not facts_done(facts_path):
            no_input += 1
            continue
        facts = json.loads(facts_path.read_text(encoding="utf-8"))["facts"]
        card = card_doc["output"]
        user = (
            f"PATENT {gid}\n\n"
            f"PATENT CARD\n{json.dumps(card, ensure_ascii=False)}\n\n"
            f"EXTRACTED FACTS\n{json.dumps(facts, ensure_ascii=False)}"
        )
        try:
            rec = infer_json(system, fmt, validator, user, temperature=0)
        except Exception as exc:
            rec = {
                "seconds": 0,
                "schema_errors": [str(exc)],
                "parsed": None,
                "done_reason": "error",
                "raw": None,
                "prompt_tokens": 0,
                "output_tokens": 0,
            }
        ok = rec.get("parsed") is not None and not rec.get("schema_errors")
        relations = relations_from_c(rec["parsed"]) if ok else None
        out = {
            "google_id": gid,
            "status": "ok" if ok else "schema_error",
            "stage": "method_c",
            "model": MODEL,
            "temperature": 0,
            "think": False,
            "options": "temperature_0_think_false_rest_model_default",
            "seconds": rec.get("seconds"),
            "prompt_tokens": rec.get("prompt_tokens"),
            "output_tokens": rec.get("output_tokens"),
            "done_reason": rec.get("done_reason"),
            "schema_errors": rec.get("schema_errors"),
            "output": rec.get("parsed"),
            "raw": rec.get("raw"),
            "relations": relations,
        }
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        infer_n += 1
        infer_seconds += out.get("seconds") or 0
        elapsed = time.time() - t_run
        remain = n - i
        avg = elapsed / max(done_ok + done_bad, 1)
        eta = now() + timedelta(seconds=avg * remain)
        stamp(
            f"c [{i}/{n}] {gid} {out.get('seconds')}초 성공 {done_ok} 실패 {done_bad} "
            f"건너뜀 {skipped} 입력없음 {no_input} | 건당 {avg:.0f}초 | 예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )
    stamp(f"method_c 끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} 입력없음 {no_input}")


def write_summary(df: pd.DataFrame) -> None:
    counts = {task: Counter() for task in TASKS}
    stratum_counts: dict[str, dict[str, Counter]] = {}
    rows = []
    ok_n = 0
    for row in df.itertuples(index=False):
        gid = row.google_id
        path = METHOD_C / f"{gid}.json"
        if not c_done(path):
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        ok_n += 1
        flat = {
            "google_id": gid,
            "stratum": row.stratum,
            "jurisdiction": row.Jurisdiction,
            "reuse_pipeline": bool(row.reuse_pipeline),
        }
        stratum_counts.setdefault(row.stratum, {task: Counter() for task in TASKS})
        for task in TASKS:
            rel = doc["relations"][task]["relation"]
            counts[task][rel] += 1
            stratum_counts[row.stratum][task][rel] += 1
            flat[f"{task}_relation"] = rel
            flat[f"{task}_object"] = doc["relations"][task].get("object_match")
            flat[f"{task}_action"] = doc["relations"][task].get("action_match")
            flat[f"{task}_outcome"] = doc["relations"][task].get("outcome_match")
            flat[f"{task}_claim"] = doc["relations"][task].get("claim_match")
        rows.append(flat)

    map_path = ROOT / "pilot_c_map.csv"
    fields = ["google_id", "stratum", "jurisdiction", "reuse_pipeline"]
    for task in TASKS:
        fields += [f"{task}_relation", f"{task}_object", f"{task}_action", f"{task}_outcome", f"{task}_claim"]
    with map_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    lines = [f"method_c_ok={ok_n} sample={len(df)} map={map_path}"]
    for task in TASKS:
        bits = [f"{name} {counts[task][name]}" for name in RELATIONS]
        lines.append(f"{task}: " + " | ".join(bits))
    by_stratum_path = ROOT / "pilot_c_by_stratum.csv"
    with by_stratum_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["stratum", "task", "relation", "count"])
        for stratum in sorted(stratum_counts):
            for task in TASKS:
                for name in RELATIONS:
                    writer.writerow([stratum, task, name, stratum_counts[stratum][task][name]])
    summary_path = ROOT / "pilot_c_summary.txt"
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    stamp("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stage",
        choices=("all", "seed", "card", "facts", "c", "summary"),
        default="all",
    )
    parser.add_argument(
        "--sample-csv",
        type=Path,
        default=SAMPLE_CSV,
        help="돌릴 표본 CSV (google_id 열 필요)",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="카드·사실·C·로그를 둘 루트 폴더",
    )
    args = parser.parse_args()
    configure_paths(args.sample_csv.resolve(), args.root.resolve())
    df = load_sample()
    stamp(f"pipeline stage={args.stage} sample={len(df)} model={MODEL} root={ROOT}")
    if args.stage in ("all", "seed"):
        seed_reuse(df)
    if args.stage in ("all", "card"):
        run_cards(df)
    if args.stage in ("all", "facts"):
        run_facts(df)
    if args.stage in ("all", "c"):
        run_method_c(df)
    if args.stage in ("all", "summary"):
        write_summary(df)
    stamp("pipeline 끝")


if __name__ == "__main__":
    main()
