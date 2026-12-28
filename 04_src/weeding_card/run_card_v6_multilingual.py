"""다국어 원문으로 v6 특허 카드를 만드는 파일럿.

원문 언어로 카드를 만든 뒤, 같은 필드의 영어 카드로 옮긴다.
원문 카드는 v6 스키마를 쓰고, 영어 카드는 글자 수 제한을 푼 영어 스키마를 쓴다.
기존 v5 영어 카드와 영어 fulltext는 수정하지 않는다.
기본 파이프라인 버전은 바꾸지 않는다.

실행:
  conda run -n scenario-space --no-capture-output python -u 04_src/weeding_card/run_card_v6_multilingual.py --fetch
  conda run -n scenario-space --no-capture-output python -u 04_src/weeding_card/run_card_v6_multilingual.py --cards
  conda run -n scenario-space --no-capture-output python -u 04_src/weeding_card/run_card_v6_multilingual.py --english-only --force
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import time
import unicodedata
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
from prompt_build import card_english_repair_v6, card_pass_v6_original, card_to_english_v6
from pilot_w2_evidence_original import parse_original_page

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
OUT = DATA / "card_v6_multilingual_pilot"
HTML_DIR = OUT / "html_orig"
FULLTEXT = OUT / "fulltext_orig"
CARDS_ORIG = OUT / "card_original" / "gemma4_31b-it-q4_K_M"
CARDS_EN = OUT / "card_english" / "gemma4_31b-it-q4_K_M"
PROGRESS = OUT / "progress.txt"
CN_ZH_HTML = DATA / "cn_zh_card_pilot" / "html_zh"
CN_ZH_FULLTEXT = DATA / "cn_zh_card_pilot" / "fulltext_zh"
OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
MODEL = "gemma4:31b-it-q4_K_M"
KST = timezone(timedelta(hours=9))
URL = "https://patents.google.com/patent/{gid}/{lang}"
LANG_BY_PREFIX = {
    "CN": "zh",
    "TW": "zh",
    "KR": "ko",
    "JP": "ja",
    "RU": "ru",
    "DE": "de",
    "CZ": "cs",
    "US": "en",
    "WO": "en",
    "EP": "en",
}
ACCEPT_LANGUAGE = {
    "zh": "zh-CN,zh;q=0.9",
    "ko": "ko-KR,ko;q=0.9",
    "ja": "ja-JP,ja;q=0.9",
    "ru": "ru-RU,ru;q=0.9",
    "en": "en-US,en;q=0.9",
}
DEPENDENT_RE = re.compile(
    r"according to (?:any (?:one )?of )?claims?|"
    r"根据\s*权利要求|如\s*权利要求|"
    r"제\s*\d+\s*항|청구항\s*\d+|"
    r"請求項\s*[0-9０-９]+|"
    r"по\s+п\.?\s*\d+|по\s+пункту|по\s+любому\s+из\s+п",
    re.I,
)
SCRIPT_RE = {
    "zh": re.compile(r"[\u4e00-\u9fff]"),
    "ko": re.compile(r"[\uac00-\ud7a3]"),
    "ja": re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]"),
    "ru": re.compile(r"[А-Яа-яЁё]"),
}
ORIG_SCRIPT = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7a3А-Яа-яЁё]")
SPAN_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7a3А-Яа-яЁё]+")
ALLOWED_NON_ASCII = set("×–—°αβγΔµμ′″")
DANGLING_END = re.compile(
    r"\b(?:the|a|an|of|in|to|for|and|or|with|by|on|at|from|as|into|onto|than|that|which)$",
    re.I,
)
MANUAL_EN = re.compile(r"\b(?:by hand|manually|manual work|hand[- ]operated)\b", re.I)
MANUAL_ORIG = re.compile(
    r"by hand|manually|manual|人手|手工|手动|用手|손으로|손작업|수작업|手作業|手動|手で|вручн|ручн",
    re.I,
)

# 이전 중국 원문 10건 + 한·일·러 장치/방법 각 2건.
SAMPLE = [
    {"google_id": "CN108124520A", "display_key": "CN 108124520 A", "lens_id": "100-912-733-439-537", "group": "cn_zh_pilot", "kind": "apparatus"},
    {"google_id": "CN110800500A", "display_key": "CN 110800500 A", "lens_id": "129-161-449-695-638", "group": "cn_zh_pilot", "kind": "apparatus"},
    {"google_id": "CN104472151A", "display_key": "CN 104472151 A", "lens_id": "009-338-613-010-750", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN104996207A", "display_key": "CN 104996207 A", "lens_id": "129-176-481-732-533", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN106576843A", "display_key": "CN 106576843 A", "lens_id": "198-329-156-874-156", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN106717420A", "display_key": "CN 106717420 A", "lens_id": "064-192-181-906-275", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN107173021A", "display_key": "CN 107173021 A", "lens_id": "105-567-252-479-519", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN109644706A", "display_key": "CN 109644706 A", "lens_id": "088-984-840-639-729", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN111802202A", "display_key": "CN 111802202 A", "lens_id": "122-662-301-051-829", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "CN110301315A", "display_key": "CN 110301315 A", "lens_id": "198-694-075-187-210", "group": "cn_zh_pilot", "kind": "method"},
    {"google_id": "KR20220035603A", "display_key": "KR 20220035603 A", "lens_id": "092-377-886-662-713", "group": "multilingual", "kind": "apparatus"},
    {"google_id": "KR20230067871A", "display_key": "KR 20230067871 A", "lens_id": "019-820-437-505-102", "group": "multilingual", "kind": "apparatus"},
    {"google_id": "JP2018174888A", "display_key": "JP 2018174888 A", "lens_id": "019-718-326-388-854", "group": "multilingual", "kind": "apparatus"},
    {"google_id": "JP2011092176A", "display_key": "JP 2011092176 A", "lens_id": "080-942-503-896-082", "group": "multilingual", "kind": "method"},
    {"google_id": "RU182865U1", "display_key": "RU 182865 U1", "lens_id": "037-271-795-006-892", "group": "multilingual", "kind": "apparatus"},
    {"google_id": "RU2715337C2", "display_key": "RU 2715337 C2", "lens_id": "131-303-393-920-885", "group": "multilingual", "kind": "method"},
]


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with PROGRESS.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def prefix_of(gid: str) -> str:
    return "".join(ch for ch in gid if ch.isalpha())[:2]


def original_lang(gid: str) -> str:
    return LANG_BY_PREFIX.get(prefix_of(gid), "en")


class Throttle:
    def __init__(self, interval: float) -> None:
        self.interval = interval
        self.last = 0.0

    def wait(self) -> None:
        gap = time.monotonic() - self.last
        if gap < self.interval:
            time.sleep(self.interval - gap)
        self.last = time.monotonic()


def pad_para_num(num: str | None) -> str | None:
    digits = re.sub(r"\D", "", str(num or ""))
    if not digits or set(digits) == {"0"}:
        return None
    return f"{int(digits):04d}"


def mark_dependent(doc: dict) -> dict:
    for claim in doc.get("claims") or []:
        text = claim.get("text") or ""
        if claim.get("dependent"):
            continue
        if DEPENDENT_RE.search(text):
            claim["dependent"] = True
    return doc


def normalize_doc(doc: dict) -> dict:
    for block in doc.get("description") or []:
        if block.get("type") == "para":
            block["num"] = pad_para_num(block.get("num"))
    return mark_dependent(doc)


def original_to_doc(parsed: dict, gid: str) -> dict:
    claims = []
    for item in parsed.get("claims") or []:
        text = item.get("text") or ""
        claims.append({
            "num": str(item.get("num") or ""),
            "text": text,
            "dependent": bool(DEPENDENT_RE.search(text)),
            "refs": [],
        })
    description = []
    for item in parsed.get("description") or []:
        description.append({
            "type": "para",
            "num": pad_para_num(item.get("num")),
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


def parse_orig_html(html: str, gid: str) -> tuple[dict, str]:
    doc = normalize_doc(parse_patent_html(html))
    n_claims = len(doc.get("claims") or [])
    n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
    numbered = sum(1 for b in doc.get("description") or [] if b.get("type") == "para" and b.get("num"))
    n_indep = sum(1 for c in doc.get("claims") or [] if not c.get("dependent"))
    if n_claims and n_paras and numbered and n_indep:
        return doc, "gp_parse"
    fallback = original_to_doc(parse_original_page(html), gid)
    fallback = normalize_doc(fallback)
    return fallback, "parse_original_page"


def script_ratio(text: str, lang: str) -> float:
    pat = SCRIPT_RE.get(lang)
    if not pat or not text:
        return 1.0 if lang == "en" else 0.0
    return len(pat.findall(text)) / max(len(text), 1)


def fetch_one(session: requests.Session, throttle: Throttle, gid: str, lang: str) -> tuple[str, int, str]:
    url = URL.format(gid=gid, lang=lang)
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
            stamp(f"{gid}/{lang} HTTP {code}, {wait:.0f}초 뒤 다시 시도 ({attempt + 1}/{MAX_RETRIES})")
            time.sleep(wait)
    return "failed", code, ""


def reuse_cn_html(gid: str) -> str | None:
    src = CN_ZH_HTML / f"{gid}.html"
    if src.exists() and src.stat().st_size > 1000:
        dest = HTML_DIR / f"{gid}.html"
        if not dest.exists():
            shutil.copy2(src, dest)
        return dest.read_text(encoding="utf-8", errors="replace")
    return None


def fetch_all() -> None:
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    FULLTEXT.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    throttle = Throttle(max(REQUEST_INTERVAL_SEC, 1.0))
    stamp(f"원문 수집 시작 {len(SAMPLE)}건")
    summary = []
    for i, row in enumerate(SAMPLE, 1):
        gid = row["google_id"]
        lang = original_lang(gid)
        html_path = HTML_DIR / f"{gid}.html"
        out_path = FULLTEXT / f"{gid}.json"
        html = None
        status, code = "missing", 0
        if html_path.exists() and html_path.stat().st_size > 1000:
            html = html_path.read_text(encoding="utf-8", errors="replace")
            status, code = "reused_html", 200
        elif lang == "zh":
            html = reuse_cn_html(gid)
            if html:
                status, code = "reused_cn_zh", 200
        if html is None:
            session.headers["Accept-Language"] = ACCEPT_LANGUAGE.get(lang, "en-US,en;q=0.9")
            status, code, html = fetch_one(session, throttle, gid, lang)
            if status == "ok":
                html_path.write_text(html, encoding="utf-8")
        if status not in ("ok", "reused_html", "reused_cn_zh"):
            rec = {
                "google_id": gid,
                "status": status,
                "http_code": code,
                "lang": lang,
                "url": URL.format(gid=gid, lang=lang),
                "fetched_at": now().isoformat(timespec="seconds"),
            }
            out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
            stamp(f"[{i}/{len(SAMPLE)}] {gid}/{lang} 실패 {status} HTTP {code}")
            summary.append(rec)
            continue
        doc, parser = parse_orig_html(html, gid)
        n_claims = len(doc.get("claims") or [])
        n_paras = sum(b.get("type") == "para" for b in doc.get("description") or [])
        n_numbered = sum(1 for b in doc.get("description") or [] if b.get("type") == "para" and b.get("num"))
        n_indep = sum(1 for c in doc.get("claims") or [] if not c.get("dependent"))
        sample_text = " ".join(
            [doc.get("title") or ""]
            + [c.get("text") or "" for c in (doc.get("claims") or [])[:1]]
            + [b.get("text") or "" for b in (doc.get("description") or [])[:5]]
        )
        ratio = round(script_ratio(sample_text, lang), 3)
        doc.update({
            "google_id": gid,
            "display_key": row["display_key"],
            "lens_id": row["lens_id"],
            "url": URL.format(gid=gid, lang=lang),
            "fetched_at": now().isoformat(timespec="seconds"),
            "source": f"google_patents_{lang}",
            "lang": lang,
            "parser": parser,
            "script_ratio": ratio,
            "n_independent_claims": n_indep,
        })
        out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        min_ratio = 0.15 if lang == "ja" else 0.25
        ok = n_claims > 0 and n_paras > 0 and n_numbered > 0 and n_indep > 0 and ratio >= min_ratio
        stamp(
            f"[{i}/{len(SAMPLE)}] {gid}/{lang} parser={parser} 청구항 {n_claims} 독립 {n_indep} "
            f"문단 {n_paras} 번호 {n_numbered} script {ratio} {'ok' if ok else 'CHECK'}"
        )
        summary.append({
            "google_id": gid,
            "lang": lang,
            "ok": ok,
            "parser": parser,
            "n_claims": n_claims,
            "n_independent": n_indep,
            "n_paras": n_paras,
            "n_numbered": n_numbered,
            "script_ratio": ratio,
            "title": doc.get("title"),
        })
    (OUT / "fetch_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    stamp("원문 수집 끝")


def usable_card(path: Path) -> bool:
    if not path.exists():
        return False
    rec = json.loads(path.read_text(encoding="utf-8"))
    return rec.get("status") == "ok" and rec.get("output") is not None and not rec.get("schema_errors")


def english_quotes(card: dict) -> list[str]:
    quotes = []
    for fn in card.get("functions") or []:
        quotes += [ev.get("quote") or "" for ev in fn.get("evidence") or []]
    for item in (card.get("problems") or []) + (card.get("effects") or []):
        quotes += [ev.get("quote") or "" for ev in item.get("evidence") or []]
    return quotes


def field_looks_cut(text: str) -> bool:
    value = (text or "").rstrip()
    if not value:
        return False
    if value.endswith(("-", "/", "...")):
        return True
    core = value.rstrip(".,;:!?\"')")
    if not core:
        return False
    if DANGLING_END.search(core):
        return True
    last = re.split(r"\s+", core)[-1]
    if re.search(r"\d", last):
        return False
    letters = re.sub(r"[^A-Za-z]", "", last)
    # Single uppercase letters are usually patent reference labels such as "ground U".
    if letters and len(letters) == 1 and letters.islower() and letters not in {"a", "i"}:
        return True
    return False


def english_text_fields(card: dict) -> list[tuple[str, str]]:
    fields = [
        ("subject.phrase", ((card.get("subject") or {}).get("phrase") or "")),
        ("host_machine", card.get("host_machine") or ""),
    ]
    for fn in card.get("functions") or []:
        fid = fn.get("id")
        fields.append((f"functions[{fid}].object", fn.get("object") or ""))
        fields.append((f"functions[{fid}].means", fn.get("means") or ""))
        for ev in fn.get("evidence") or []:
            fields.append((f"functions[{fid}].quote", ev.get("quote") or ""))
    for i, item in enumerate(card.get("components") or []):
        fields.append((f"components[{i}].name", item.get("name") or ""))
    for key in ("problems", "effects"):
        for i, item in enumerate(card.get(key) or []):
            fields.append((f"{key}[{i}].statement", item.get("statement") or ""))
            for ev in item.get("evidence") or []:
                fields.append((f"{key}[{i}].quote", ev.get("quote") or ""))
    for i, value in enumerate(card.get("target_objects") or []):
        fields.append((f"target_objects[{i}]", value or ""))
    return fields


def original_states_manual(orig: dict, patent_text: str = "") -> bool:
    blob = json.dumps(orig, ensure_ascii=False) + "\n" + (patent_text or "")
    return bool(MANUAL_ORIG.search(blob))


def english_quality_errors(orig: dict, english: dict, patent_text: str = "") -> list[str]:
    errors = []
    blob = json.dumps(english, ensure_ascii=False)
    leftover = ORIG_SCRIPT.findall(blob)
    if leftover:
        errors.append("original_script_left: " + ", ".join(leftover[:8]))
    ids_o = [fn.get("id") for fn in orig.get("functions") or []]
    ids_e = [fn.get("id") for fn in english.get("functions") or []]
    if ids_o != ids_e:
        errors.append(f"function_ids {ids_o} != {ids_e}")
    for key in ("components", "problems", "effects"):
        if len(orig.get(key) or []) != len(english.get(key) or []):
            errors.append(f"{key}_count {len(orig.get(key) or [])} != {len(english.get(key) or [])}")
    for quote in english_quotes(english):
        if "..." in quote or field_looks_cut(quote):
            errors.append("quote_truncated")
            break
    for ch in blob:
        if ord(ch) < 128 or ch in ALLOWED_NON_ASCII:
            continue
        if ch.isalpha() or unicodedata.category(ch).startswith("M"):
            errors.append("non_english_letter")
            break
    cut_fields = [path for path, text in english_text_fields(english) if field_looks_cut(text)]
    if cut_fields:
        errors.append("field_truncated: " + ", ".join(cut_fields[:6]))
    if not original_states_manual(orig, patent_text):
        manual_hits = [
            path for path, text in english_text_fields(english) if MANUAL_EN.search(text or "")
        ]
        if manual_hits:
            errors.append("by_hand_not_in_original: " + ", ".join(manual_hits[:6]))
    return errors


def leftover_fields(node, path: str = "") -> list[tuple[str, str]]:
    found = []
    if isinstance(node, dict):
        for key, value in node.items():
            found += leftover_fields(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            found += leftover_fields(value, f"{path}[{i}]")
    elif isinstance(node, str) and SPAN_RE.search(node):
        found.append((path, node))
    return found


def replace_spans(node, mapping: dict[str, str]):
    if isinstance(node, dict):
        return {k: replace_spans(v, mapping) for k, v in node.items()}
    if isinstance(node, list):
        return [replace_spans(v, mapping) for v in node]
    if isinstance(node, str):
        for src, dst in mapping.items():
            node = node.replace(src, dst)
        return node
    return node


def translate_leftover_fields(card: dict) -> dict | None:
    fields = leftover_fields(card)
    if not fields:
        return card
    user = (
        "Translate each field value into complete technical English. "
        "Replace every Chinese, Korean, Japanese, Russian or other original-language character. "
        "Do not cut a word in half. Keep reference numerals. "
        "Return only a JSON object whose keys are the field paths "
        "and whose values are the English replacements.\n\n"
        + json.dumps({path: text for path, text in fields}, ensure_ascii=False, indent=2)
    )
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You translate leftover patent-card field values into English. Return only JSON."},
            {"role": "user", "content": user},
        ],
        "format": "json",
        "stream": False,
        "think": False,
    }
    r = requests.post(OLLAMA_URL, json=body, timeout=1800)
    r.raise_for_status()
    content = r.json().get("message", {}).get("content", "")
    try:
        mapping_fields = json.loads(content)
    except json.JSONDecodeError:
        return None
    if not isinstance(mapping_fields, dict):
        return None
    out = json.loads(json.dumps(card, ensure_ascii=False))
    for path, text in fields:
        replacement = mapping_fields.get(path)
        if not isinstance(replacement, str) or not replacement.strip():
            continue
        # path like functions[0].means
        cur = out
        parts = re.findall(r"[^.\[\]]+|\[\d+\]", path)
        for part in parts[:-1]:
            cur = cur[int(part[1:-1])] if part.startswith("[") else cur[part]
        last = parts[-1]
        if last.startswith("["):
            cur[int(last[1:-1])] = replacement.strip()
        else:
            cur[last] = replacement.strip()
    return out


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


def save_card(path: Path, rec: dict) -> None:
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def run_one_stage(
    *,
    gid: str,
    row: dict,
    lang: str,
    stage: str,
    system: str,
    fmt: dict,
    validator: Draft202012Validator,
    user: str,
    out_path: Path,
    extra: dict,
) -> dict:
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
        "prompt_version": "v6",
        "stage": stage,
        "lang": lang,
        "model": MODEL,
        "options": "ollama_default",
        "think": False,
        "source": f"google_patents_{lang}",
    } | extra | rec
    save_card(out_path, rec)
    return rec


def run_cards(english_only: bool = False, force: bool = False, gid: str | None = None) -> None:
    CARDS_ORIG.mkdir(parents=True, exist_ok=True)
    CARDS_EN.mkdir(parents=True, exist_ok=True)
    (OUT / "llm_input").mkdir(parents=True, exist_ok=True)
    orig_system, orig_schema = card_pass_v6_original()
    en_system, en_schema = card_to_english_v6()
    repair_system, repair_schema = card_english_repair_v6()
    if repair_schema != en_schema:
        raise ValueError("영어 변환과 보정 스키마가 다르다")
    orig_fmt = llm_ollama.inline_refs(orig_schema)
    orig_validator = Draft202012Validator(orig_schema)
    en_fmt = llm_ollama.inline_refs(en_schema)
    en_validator = Draft202012Validator(en_schema)
    wanted = {item.strip() for item in (gid or "").split(",") if item.strip()}
    rows = [row for row in SAMPLE if not wanted or row["google_id"] in wanted]
    missing = wanted - {row["google_id"] for row in rows}
    if missing:
        raise ValueError(f"표본에 없는 특허: {', '.join(sorted(missing))}")
    stamp(f"v6 card 시작 {len(rows)}건 모델 {MODEL}")
    done_ok = done_bad = skipped = 0
    t_run = time.time()
    for i, row in enumerate(rows, 1):
        gid = row["google_id"]
        lang = original_lang(gid)
        orig_path = CARDS_ORIG / f"{gid}.json"
        en_path = CARDS_EN / f"{gid}.json"
        en_ready = (
            usable_card(en_path)
            and not json.loads(en_path.read_text(encoding="utf-8")).get("quality_errors")
        )
        if usable_card(orig_path) and en_ready and not force:
            skipped += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 이미 있음")
            continue
        if english_only and not usable_card(orig_path):
            done_bad += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 원문 카드 없음")
            continue
        ft_path = FULLTEXT / f"{gid}.json"
        if not ft_path.exists():
            rec = {
                "google_id": gid,
                "display_key": row["display_key"],
                "lens_id": row["lens_id"],
                "status": "not_found",
                "model": MODEL,
                "prompt_version": "v6",
                "stage": "card_original",
                "lang": lang,
            }
            save_card(orig_path, rec)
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
                "prompt_version": "v6",
                "stage": "card_original",
                "lang": lang,
            }
            save_card(orig_path, rec)
            done_bad += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} no_text")
            continue
        user, meta = render_patent(doc, max_chars=13000, with_claims=True)
        (OUT / "llm_input" / f"{gid}.txt").write_text(user, encoding="utf-8")
        if usable_card(orig_path):
            orig_rec = json.loads(orig_path.read_text(encoding="utf-8"))
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 원문 카드 재사용")
        elif english_only:
            done_bad += 1
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 원문 카드 없음")
            continue
        else:
            orig_rec = run_one_stage(
                gid=gid,
                row=row,
                lang=lang,
                stage="card_original",
                system=orig_system,
                fmt=orig_fmt,
                validator=orig_validator,
                user=user,
                out_path=orig_path,
                extra={"input_meta": meta | {"max_chars": 13000}},
            )
            stamp(
                f"card [{i}/{len(SAMPLE)}] {gid} 원문 {orig_rec.get('seconds')}초 "
                f"{orig_rec.get('done_reason')} 오류 {len(orig_rec.get('schema_errors') or [])}"
            )
        if orig_rec.get("status") != "ok":
            done_bad += 1
            continue
        if lang == "en":
            en_rec = dict(orig_rec)
            en_rec["stage"] = "card_english"
            en_rec["translated_from"] = "already_english"
            save_card(en_path, en_rec)
        elif (
            usable_card(en_path)
            and not json.loads(en_path.read_text(encoding="utf-8")).get("quality_errors")
            and not force
        ):
            stamp(f"card [{i}/{len(SAMPLE)}] {gid} 영어 카드 재사용")
        else:
            en_user = (
                "ORIGINAL PATENT TEXT:\n"
                + user
                + "\n\nORIGINAL-LANGUAGE CARD:\n"
                + json.dumps(orig_rec["output"], ensure_ascii=False, indent=2)
            )
            (OUT / "llm_input" / f"{gid}_to_en.txt").write_text(en_user, encoding="utf-8")
            en_rec = None
            quality = ["not_run"]
            for attempt in range(1, 4):
                retry_user = en_user
                system_now = en_system
                if attempt > 1 and en_rec and en_rec.get("output"):
                    system_now = repair_system
                    retry_user = (
                        "ORIGINAL-LANGUAGE CARD:\n"
                        + json.dumps(orig_rec["output"], ensure_ascii=False, indent=2)
                        + "\n\nCURRENT ENGLISH CARD:\n"
                        + json.dumps(en_rec["output"], ensure_ascii=False, indent=2)
                        + "\n\nFAILED CHECKS:\n- "
                        + "\n- ".join(quality)
                    )
                elif attempt > 1:
                    retry_user += (
                        "\n\nPREVIOUS ENGLISH CARD FAILED THESE CHECKS:\n- "
                        + "\n- ".join(quality)
                    )
                en_rec = run_one_stage(
                    gid=gid,
                    row=row,
                    lang=lang,
                    stage="card_english",
                    system=system_now,
                    fmt=en_fmt,
                    validator=en_validator,
                    user=retry_user,
                    out_path=en_path,
                    extra={
                        "input_meta": meta | {"max_chars": 13000},
                        "translated_from": "card_original",
                        "attempt": attempt,
                    },
                )
                quality = []
                if en_rec.get("status") == "ok":
                    quality = english_quality_errors(orig_rec["output"], en_rec["output"], user)
                else:
                    quality = list(en_rec.get("schema_errors") or ["schema_error"])
                en_rec["quality_errors"] = quality
                if quality:
                    en_rec["status"] = "quality_error"
                save_card(en_path, en_rec)
                stamp(
                    f"card [{i}/{len(SAMPLE)}] {gid} 영어 {en_rec.get('seconds')}초 "
                    f"{en_rec.get('done_reason')} 시도 {attempt} "
                    f"스키마 {len(en_rec.get('schema_errors') or [])} 품질 {len(quality)}"
                )
                if not quality:
                    break
            if quality and en_rec and en_rec.get("output") and leftover_fields(en_rec["output"]):
                repaired = translate_leftover_fields(en_rec["output"])
                if repaired is not None:
                    schema_errors = [
                        f"{'/'.join(map(str, e.path))}: {e.message}"
                        for e in en_validator.iter_errors(repaired)
                    ]
                    quality = schema_errors or english_quality_errors(orig_rec["output"], repaired, user)
                    en_rec["output"] = repaired
                    en_rec["schema_errors"] = schema_errors
                    en_rec["quality_errors"] = quality
                    en_rec["status"] = "ok" if not quality else "quality_error"
                    en_rec["leftover_repaired"] = True
                    save_card(en_path, en_rec)
                    stamp(
                        f"card [{i}/{len(SAMPLE)}] {gid} 남은 원문 보정 "
                        f"스키마 {len(schema_errors)} 품질 {len(quality)}"
                    )
        ok = usable_card(orig_path) and usable_card(en_path)
        done_ok += int(ok)
        done_bad += int(not ok)
        elapsed = time.time() - t_run
        remain = len(rows) - i
        avg = elapsed / max(done_ok + done_bad, 1)
        eta = now() + timedelta(seconds=avg * remain)
        stamp(
            f"card [{i}/{len(rows)}] {gid} | 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped} | "
            f"예상 종료 {eta.strftime('%m-%d %H:%M')}"
        )
    stamp(f"v6 card 끝 성공 {done_ok} 실패 {done_bad} 건너뜀 {skipped}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--cards", action="store_true")
    ap.add_argument("--english-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--gid", default=None)
    args = ap.parse_args()
    if not args.fetch and not args.cards and not args.english_only:
        args.fetch = True
        args.cards = True
    if args.fetch:
        fetch_all()
    if args.cards or args.english_only:
        run_cards(english_only=args.english_only, force=args.force, gid=args.gid)


if __name__ == "__main__":
    main()
