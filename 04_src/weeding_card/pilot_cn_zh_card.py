"""중국어 원문으로 v5 특허 카드를 다시 만드는 파일럿.

Google Patents `/zh` 원문을 받아, 기존과 같은 카드 프롬프트·모델·입력 길이로
카드 10건을 만든다. 기존 영어 fulltext와 영어 카드는 수정하지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/pilot_cn_zh_card.py --fetch
  conda run -n scenario-space python -u 04_src/weeding_card/pilot_cn_zh_card.py --cards
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fv_harvest_mapping"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm_ollama
from config import (
    BACKOFF_BASE_SEC,
    MAX_RETRIES,
    REQUEST_INTERVAL_SEC,
    REQUEST_TIMEOUT_SEC,
    USER_AGENT,
)
from gp_parse import parse_patent_html
from patent_text import render_patent
from prompt_build import card_pass
from pilot_w2_evidence_original import parse_original_page

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
OUT = DATA / "cn_zh_card_pilot"
HTML_DIR = OUT / "html_zh"
FULLTEXT = OUT / "fulltext_zh"
CARDS = OUT / "card_v5" / "gemma4_31b-it-q4_K_M"
PROGRESS = OUT / "progress.txt"
OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
MODEL = "gemma4:31b-it-q4_K_M"
KST = timezone(timedelta(hours=9))
URL = "https://patents.google.com/patent/{gid}/zh"
CJK = re.compile(r"[\u4e00-\u9fff]")
DEPENDENT_ZH = re.compile(r"根据\s*权利要求|如\s*权利要求")

# 어제 감사 중국 5건 + W2에서 기존 카드 means가 by hand인 방법 5건.
SAMPLE = [
    {
        "google_id": "CN108124520A",
        "display_key": "CN 108124520 A",
        "lens_id": "100-912-733-439-537",
        "group": "yesterday_audit",
        "kind": "apparatus",
        "old_card": DATA / "expand/card_v5/gemma4_31b-it-q4_K_M/CN108124520A.json",
    },
    {
        "google_id": "CN110800500A",
        "display_key": "CN 110800500 A",
        "lens_id": "129-161-449-695-638",
        "group": "yesterday_audit",
        "kind": "apparatus",
        "old_card": DATA / "pilot_sample/card_v5/gemma4_31b-it-q4_K_M/CN110800500A.json",
    },
    {
        "google_id": "CN104472151A",
        "display_key": "CN 104472151 A",
        "lens_id": "009-338-613-010-750",
        "group": "yesterday_audit",
        "kind": "method",
        "old_card": DATA / "expand/card_v5/gemma4_31b-it-q4_K_M/CN104472151A.json",
    },
    {
        "google_id": "CN104996207A",
        "display_key": "CN 104996207 A",
        "lens_id": "129-176-481-732-533",
        "group": "yesterday_audit",
        "kind": "method",
        "old_card": DATA / "expand/card_v5/gemma4_31b-it-q4_K_M/CN104996207A.json",
    },
    {
        "google_id": "CN106576843A",
        "display_key": "CN 106576843 A",
        "lens_id": "198-329-156-874-156",
        "group": "yesterday_audit",
        "kind": "method",
        "old_card": DATA / "expand/card_v5/gemma4_31b-it-q4_K_M/CN106576843A.json",
    },
    {
        "google_id": "CN106717420A",
        "display_key": "CN 106717420 A",
        "lens_id": "064-192-181-906-275",
        "group": "w2_by_hand",
        "kind": "method",
        "old_card": DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M/CN106717420A.json",
    },
    {
        "google_id": "CN107173021A",
        "display_key": "CN 107173021 A",
        "lens_id": "105-567-252-479-519",
        "group": "w2_by_hand",
        "kind": "method",
        "old_card": DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M/CN107173021A.json",
    },
    {
        "google_id": "CN109644706A",
        "display_key": "CN 109644706 A",
        "lens_id": "088-984-840-639-729",
        "group": "w2_by_hand",
        "kind": "method",
        "old_card": DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M/CN109644706A.json",
    },
    {
        "google_id": "CN111802202A",
        "display_key": "CN 111802202 A",
        "lens_id": "122-662-301-051-829",
        "group": "w2_by_hand",
        "kind": "method",
        "old_card": DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M/CN111802202A.json",
    },
    {
        "google_id": "CN110301315A",
        "display_key": "CN 110301315 A",
        "lens_id": "198-694-075-187-210",
        "group": "w2_by_hand",
        "kind": "method",
        "old_card": DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M/CN110301315A.json",
    },
]


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


class Throttle:
    def __init__(self, interval: float) -> None:
        self.interval = interval
        self.last = 0.0

    def wait(self) -> None:
        gap = time.monotonic() - self.last
        if gap < self.interval:
            time.sleep(self.interval - gap)
        self.last = time.monotonic()


def cjk_ratio(text: str) -> float:
    if not text:
        return 0.0
    return len(CJK.findall(text)) / max(len(text), 1)


def mark_zh_dependent(doc: dict) -> dict:
    """중국어 종속항 표시. 기존 파서는 영어 'according to claim'만 본다."""
    for claim in doc.get("claims") or []:
        text = claim.get("text") or ""
        if claim.get("dependent"):
            continue
        if DEPENDENT_ZH.search(text):
            claim["dependent"] = True
    return doc


def original_to_doc(parsed: dict, gid: str) -> dict:
    claims = []
    for item in parsed.get("claims") or []:
        text = item.get("text") or ""
        claims.append({
            "num": str(item.get("num") or ""),
            "text": text,
            "dependent": bool(DEPENDENT_ZH.search(text)),
            "refs": [],
        })
    description = []
    for item in parsed.get("description") or []:
        num = str(item.get("num") or "")
        digits = re.sub(r"\D", "", num)
        description.append({
            "type": "para",
            "num": f"{int(digits):04d}" if digits else None,
            "text": item.get("text") or "",
        })
    return {
        "publication_number": gid,
        "title": parsed.get("title") or "",
        "priority_date": "",
        "filing_date": "",
        "publication_date": "",
        "assignee_original": "",
        "abstract": "",
        "claims": claims,
        "description": description,
    }


def parse_zh_html(html: str, gid: str) -> tuple[dict, str]:
    doc = mark_zh_dependent(parse_patent_html(html))
    n_claims = len(doc.get("claims") or [])
    n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
    numbered = sum(1 for b in doc.get("description") or [] if b.get("type") == "para" and b.get("num"))
    if n_claims and n_paras and numbered:
        return doc, "gp_parse"
    fallback = original_to_doc(parse_original_page(html), gid)
    fallback = mark_zh_dependent(fallback)
    return fallback, "parse_original_page"


def fetch_one(session: requests.Session, throttle: Throttle, gid: str) -> tuple[str, int, str]:
    url = URL.format(gid=gid)
    for attempt in range(MAX_RETRIES + 1):
        throttle.wait()
        try:
            r = session.get(url, timeout=REQUEST_TIMEOUT_SEC)
            code, html = r.status_code, r.content.decode("utf-8", errors="replace")
        except requests.RequestException as exc:
            code, html = -1, str(exc)
        if code == 200 and "itemprop" in html:
            return "ok", code, html
        if code == 404:
            return "not_found", code, ""
        if attempt < MAX_RETRIES:
            wait = BACKOFF_BASE_SEC * (2 ** attempt)
            stamp(f"{gid} HTTP {code}, {wait:.0f}초 뒤 다시 시도 ({attempt + 1}/{MAX_RETRIES})")
            time.sleep(wait)
    return "failed", code, ""


def fetch_all() -> None:
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    FULLTEXT.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "zh-CN,zh;q=0.9"})
    throttle = Throttle(max(REQUEST_INTERVAL_SEC, 1.0))
    stamp(f"zh 수집 시작 {len(SAMPLE)}건")
    summary = []
    for i, row in enumerate(SAMPLE, 1):
        gid = row["google_id"]
        html_path = HTML_DIR / f"{gid}.html"
        out_path = FULLTEXT / f"{gid}.json"
        if html_path.exists() and html_path.stat().st_size > 1000:
            html = html_path.read_text(encoding="utf-8", errors="replace")
            status, code = "reused_html", 200
        else:
            status, code, html = fetch_one(session, throttle, gid)
            if status == "ok":
                html_path.write_text(html, encoding="utf-8")
        if status not in ("ok", "reused_html"):
            rec = {
                "google_id": gid,
                "status": status,
                "http_code": code,
                "url": URL.format(gid=gid),
                "fetched_at": now().isoformat(timespec="seconds"),
            }
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            stamp(f"[{i}/{len(SAMPLE)}] {gid} 실패 {status} HTTP {code}")
            summary.append(rec)
            continue
        doc, parser = parse_zh_html(html, gid)
        n_claims = len(doc.get("claims") or [])
        n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
        n_numbered = sum(1 for b in doc.get("description") or [] if b.get("type") == "para" and b.get("num"))
        n_indep = sum(1 for c in doc.get("claims") or [] if not c.get("dependent"))
        sample_text = " ".join(
            [doc.get("title") or ""]
            + [c.get("text") or "" for c in (doc.get("claims") or [])[:1]]
            + [b.get("text") or "" for b in (doc.get("description") or [])[:5]]
        )
        ratio = round(cjk_ratio(sample_text), 3)
        doc.update({
            "google_id": gid,
            "display_key": row["display_key"],
            "lens_id": row["lens_id"],
            "url": URL.format(gid=gid),
            "fetched_at": now().isoformat(timespec="seconds"),
            "source": "google_patents_zh",
            "parser": parser,
            "cjk_ratio": ratio,
            "n_independent_claims": n_indep,
        })
        out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        ok = n_claims > 0 and n_paras > 0 and n_numbered > 0 and n_indep > 0 and ratio >= 0.3
        stamp(
            f"[{i}/{len(SAMPLE)}] {gid} parser={parser} 청구항 {n_claims} 독립 {n_indep} "
            f"문단 {n_paras} 번호 {n_numbered} cjk {ratio} {'ok' if ok else 'CHECK'}"
        )
        summary.append({
            "google_id": gid,
            "ok": ok,
            "parser": parser,
            "n_claims": n_claims,
            "n_independent": n_indep,
            "n_paras": n_paras,
            "n_numbered": n_numbered,
            "cjk_ratio": ratio,
            "title": doc.get("title"),
        })
    (OUT / "fetch_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    stamp("zh 수집 끝")


def usable_card(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    return rec.get("status") == "ok" and rec.get("output") is not None and not rec.get("schema_errors")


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


def run_cards() -> None:
    CARDS.mkdir(parents=True, exist_ok=True)
    system, schema = card_pass()
    fmt = llm_ollama.inline_refs(schema)
    validator = Draft202012Validator(schema)
    stamp(f"card 시작 {len(SAMPLE)}건 모델 {MODEL} 입력 google_patents_zh")
    done_ok = done_bad = skipped = 0
    t_run = time.time()
    for i, row in enumerate(SAMPLE, 1):
        gid = row["google_id"]
        out_path = CARDS / f"{gid}.json"
        if usable_card(out_path):
            skipped += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 이미 있음")
            continue
        ft_path = FULLTEXT / f"{gid}.json"
        if not ft_path.exists():
            rec = {
                "google_id": gid,
                "display_key": row["display_key"],
                "lens_id": row["lens_id"],
                "status": "not_found",
                "model": MODEL,
                "prompt_version": "v5",
                "stage": "card",
                "source": "google_patents_zh",
            }
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            done_bad += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 원문 없음")
            continue
        doc = json.loads(ft_path.read_text(encoding="utf-8"))
        n_claims = len(doc.get("claims") or [])
        n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
        if n_claims == 0 or n_paras == 0:
            rec = {
                "google_id": gid,
                "display_key": row["display_key"],
                "lens_id": row["lens_id"],
                "status": "no_text",
                "n_claims": n_claims,
                "n_paras": n_paras,
                "model": MODEL,
                "prompt_version": "v5",
                "stage": "card",
                "source": "google_patents_zh",
            }
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            done_bad += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} no_text")
            continue
        user, meta = render_patent(doc, max_chars=13000, with_claims=True)
        (OUT / "llm_input").mkdir(parents=True, exist_ok=True)
        (OUT / "llm_input" / f"{gid}.txt").write_text(user, encoding="utf-8")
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
            "display_key": row["display_key"],
            "lens_id": row["lens_id"],
            "status": "ok" if ok else "schema_error",
            "prompt_version": "v5",
            "stage": "card",
            "model": MODEL,
            "options": "ollama_default",
            "think": False,
            "source": "google_patents_zh",
            "input_meta": meta | {"max_chars": 13000},
        } | rec
        tmp = out_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        elapsed = time.time() - t_run
        remain = len(SAMPLE) - i
        avg = elapsed / max(done_ok + done_bad, 1)
        eta = now() + timedelta(seconds=avg * remain)
        stamp(
            f"card [{i}/{len(SAMPLE)}] {gid} {rec.get('seconds')}초 {rec.get('done_reason')} "
            f"오류 {len(rec.get('schema_errors') or [])} | 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} | "
            f"예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )
    stamp(f"card 끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--cards", action="store_true")
    args = ap.parse_args()
    if not args.fetch and not args.cards:
        args.fetch = True
        args.cards = True
    if args.fetch:
        fetch_all()
    if args.cards:
        run_cards()


if __name__ == "__main__":
    main()
