"""W2 Related 특허 Evidence를 Google Patents 원문 문단에 붙이는 파일럿.

카드·팩트·방법 C의 영어 인용을 원문 언어 문단과 1:1로 맞춘다.
원본 카드·팩트·방법 C와 기존 영어 fulltext는 수정하지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/pilot_w2_evidence_original.py
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup, Tag

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate_facts import inspect_fact

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
OUT = DATA / "w2_evidence_original_pilot"
HTML_DIR = OUT / "html"
ORIG_DIR = OUT / "original"
ALIGN_DIR = OUT / "aligned"
REPORT_PATH = ROOT / "01_paper/2026-winter/function-mapping/w2-evidence-original-pilot.md"
KST = timezone(timedelta(hours=9))
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)
INTERVAL_SEC = 1.2
TIMEOUT_SEC = 40

# 저장 영어 본문이 번호 없는 혼합문인 특허와, 번호가 있는 대조 특허를 같이 본다.
PILOTS = [
    "CN106688347A",  # 중국어, 저장 영어 본문 번호 없음, Direct
    "CN105659955A",  # 중국어, 저장 영어 본문 번호 있음, Substitute
    "KR20220035603A",  # 한국어
    "RU182865U1",  # 러시아어
]
LANG_BY_PREFIX = {
    "CN": "zh",
    "KR": "ko",
    "RU": "ru",
    "DE": "de",
    "CZ": "cs",
    "JP": "ja",
    "US": "en",
    "WO": "en",
    "EP": "en",
}
WS = re.compile(r"\s+")
TOKEN = re.compile(r"[A-Za-z0-9]+")
LOC_RE = re.compile(r"^\[([CP])0*(\d+)\]$", re.I)


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "progress.txt").open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def norm(text: str) -> str:
    return WS.sub(" ", text or "").strip()


def prefix_of(gid: str) -> str:
    return "".join(ch for ch in gid if ch.isalpha())[:2]


def original_lang(gid: str) -> str:
    return LANG_BY_PREFIX.get(prefix_of(gid), "en")


def loc_key(loc: str) -> tuple[str, str] | None:
    m = LOC_RE.match((loc or "").strip())
    if not m:
        return None
    return m.group(1).upper(), str(int(m.group(2)))


def unit_loc(kind: str, num: str) -> str:
    digits = re.sub(r"\D", "", num or "")
    if not digits:
        return ""
    n = int(digits)
    if kind == "C":
        return f"[C{n}]"
    return f"[P{n:04d}]"


def source_folder(gid: str) -> tuple[Path, str, str]:
    for base, name in ((DATA / "pilot_sample", "pilot_sample"), (DATA / "w2_enrichment", "w2_enrichment")):
        card = base / "card_v5/gemma4_31b-it-q4_K_M" / f"{gid}.json"
        if card.exists():
            rel = ""
            with (base / "pilot_c_map.csv").open(encoding="utf-8") as f:
                for rec in csv.DictReader(f):
                    if rec["google_id"] == gid:
                        rel = rec["W2_relation"]
                        break
            return base, name, rel
    raise FileNotFoundError(gid)


def fetch(session: requests.Session, gid: str, lang: str) -> str:
    url = f"https://patents.google.com/patent/{gid}/{lang}"
    path = HTML_DIR / f"{gid}_{lang}.html"
    if path.exists() and path.stat().st_size > 1000:
        stamp(f"reuse {path.name}")
        return path.read_text(encoding="utf-8", errors="replace")
    time.sleep(INTERVAL_SEC)
    r = session.get(url, timeout=TIMEOUT_SEC)
    html = r.content.decode("utf-8", errors="replace")
    if r.status_code != 200 or "itemprop" not in html:
        raise RuntimeError(f"{gid}/{lang} HTTP {r.status_code}")
    path.write_text(html, encoding="utf-8")
    stamp(f"fetched {gid}/{lang} {len(html)} bytes")
    return html


def _claim_nodes(section: Tag) -> list[Tag]:
    nodes = [n for n in section.find_all("div", class_="claim") if n.get("num")]
    if nodes:
        return nodes
    return [n for n in section.find_all("claim") if n.get("num")]


def _split_translated(node: Tag) -> tuple[str, str]:
    clone = BeautifulSoup(str(node), "html.parser")
    root = clone.find(node.name)
    src_bits = []
    if root is None:
        return "", norm(node.get_text(" ", strip=True))
    for src in root.select(".google-src-text"):
        src_bits.append(norm(src.get_text(" ", strip=True)))
        src.decompose()
    english = norm(root.get_text(" ", strip=True))
    original = " ".join(bit for bit in src_bits if bit).strip()
    return original, english


def parse_original_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title_node = soup.find("span", attrs={"itemprop": "title"})
    claims = []
    section = soup.find("section", attrs={"itemprop": "claims"})
    if section is not None:
        for node in _claim_nodes(section):
            claims.append(
                {
                    "kind": "C",
                    "num": str(int(re.sub(r"\D", "", node.get("num") or "0") or 0)),
                    "loc": unit_loc("C", node.get("num") or ""),
                    "text": norm(node.get_text(" ", strip=True)),
                }
            )
    paras = []
    desc = soup.find("section", attrs={"itemprop": "description"})
    if desc is not None:
        blocks = desc.find_all("div", class_=["description-paragraph", "description-line"])
        if not blocks:
            blocks = [p for p in desc.find_all("p") if p.get("num") and p.find_parent(class_="google-src-text") is None]
        for node in blocks:
            if node.find_parent("div", class_=["description-paragraph", "description-line"]) is not None:
                continue
            num = node.get("num")
            if not num:
                continue
            paras.append(
                {
                    "kind": "P",
                    "num": str(int(re.sub(r"\D", "", num) or 0)),
                    "loc": unit_loc("P", num),
                    "text": norm(node.get_text(" ", strip=True)),
                }
            )
    return {
        "title": norm(title_node.get_text(" ", strip=True)) if title_node else "",
        "claims": claims,
        "description": paras,
    }


def parse_english_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    title_node = soup.find("span", attrs={"itemprop": "title"})
    claims = []
    section = soup.find("section", attrs={"itemprop": "claims"})
    if section is not None:
        for node in _claim_nodes(section):
            original, english = _split_translated(node)
            if not original:
                original = english
            claims.append(
                {
                    "kind": "C",
                    "num": str(int(re.sub(r"\D", "", node.get("num") or "0") or 0)),
                    "loc": unit_loc("C", node.get("num") or ""),
                    "original": original,
                    "english": english,
                }
            )
    paras = []
    desc = soup.find("section", attrs={"itemprop": "description"})
    if desc is not None:
        numbered_p = [
            p
            for p in desc.find_all("p")
            if p.get("num") and p.find_parent(class_="google-src-text") is None
        ]
        if numbered_p:
            for node in numbered_p:
                original, english = _split_translated(node)
                paras.append(
                    {
                        "kind": "P",
                        "num": str(int(re.sub(r"\D", "", node.get("num") or "0") or 0)),
                        "loc": unit_loc("P", node.get("num") or ""),
                        "original": original,
                        "english": english or original,
                    }
                )
        else:
            for node in desc.find_all("div", class_=["description-paragraph", "description-line"]):
                if node.find_parent("div", class_=["description-paragraph", "description-line"]) is not None:
                    continue
                num = node.get("num")
                if not num:
                    continue
                text = norm(node.get_text(" ", strip=True))
                paras.append(
                    {
                        "kind": "P",
                        "num": str(int(re.sub(r"\D", "", num) or 0)),
                        "loc": unit_loc("P", num),
                        "original": "",
                        "english": text,
                    }
                )
    return {
        "title": norm(title_node.get_text(" ", strip=True)) if title_node else "",
        "claims": claims,
        "description": paras,
    }


def merge_units(en_doc: dict, orig_doc: dict, lang: str) -> list[dict]:
    orig_map = {(u["kind"], u["num"]): u["text"] for u in orig_doc["claims"] + orig_doc["description"]}
    units = []
    for item in en_doc["claims"] + en_doc["description"]:
        page_orig = orig_map.get((item["kind"], item["num"]), "")
        split_orig = item.get("original") or ""
        english = item.get("english") or ""
        if lang != "en" and page_orig:
            original = page_orig
        else:
            original = split_orig or page_orig or english
        units.append(
            {
                "kind": item["kind"],
                "num": item["num"],
                "loc": item["loc"],
                "english": english,
                "original": original,
            }
        )
    # original-only units if English page missed a number
    have = {(u["kind"], u["num"]) for u in units}
    for item in orig_doc["claims"] + orig_doc["description"]:
        key = (item["kind"], item["num"])
        if key not in have:
            units.append(
                {
                    "kind": item["kind"],
                    "num": item["num"],
                    "loc": item["loc"],
                    "english": "",
                    "original": item["text"],
                }
            )
    units.sort(key=lambda u: (u["kind"], int(u["num"] or 0)))
    return units


def tokens(text: str) -> set[str]:
    return {t.lower() for t in TOKEN.findall(text or "") if len(t) >= 3}


CJK = re.compile(r"[\u3400-\u9fff\uac00-\ud7af\u0400-\u04ff]+")
SENT_SPLIT = re.compile(r"(?<=[\.\;\:])\s+")


def stored_units(gid: str) -> list[dict]:
    ft = json.loads((DATA / "fulltext" / f"{gid}.json").read_text(encoding="utf-8"))
    units = []
    for c in ft.get("claims") or []:
        num = str(int(re.sub(r"\D", "", str(c.get("num") or "0")) or 0))
        units.append({"kind": "C", "num": num, "loc": unit_loc("C", num), "english": norm(c.get("text") or "")})
    numbered = [b for b in ft.get("description") or [] if b.get("num")]
    if numbered:
        for b in numbered:
            num = str(int(re.sub(r"\D", "", str(b.get("num") or "0")) or 0))
            units.append({"kind": "P", "num": num, "loc": unit_loc("P", num), "english": norm(b.get("text") or "")})
    return units


def english_sentences_from_stored(gid: str) -> list[str]:
    ft = json.loads((DATA / "fulltext" / f"{gid}.json").read_text(encoding="utf-8"))
    parts = []
    for c in ft.get("claims") or []:
        parts.append(c.get("text") or "")
    for b in ft.get("description") or []:
        parts.append(b.get("text") or "")
    blob = norm(" ".join(parts))
    # 혼합 본문에서는 원문 글자를 지우고 영어 문장만 남긴다.
    englishish = CJK.sub(" ", blob)
    englishish = norm(englishish)
    out = []
    for sent in SENT_SPLIT.split(englishish):
        sent = norm(sent)
        if len(tokens(sent)) >= 4:
            out.append(sent)
    return out


def word_list(text: str) -> list[str]:
    return [t.lower() for t in TOKEN.findall(text or "")]


def lcs_len(a: list[str], b: list[str]) -> int:
    if not a or not b:
        return 0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b, 1):
            cur.append(prev[j - 1] + 1 if x == y else max(prev[j], cur[-1]))
        prev = cur
    return prev[-1]


def best_sentence(quote: str, sentences: list[str]) -> tuple[str, float]:
    qtok = tokens(quote)
    qwords = word_list(quote)
    best_s, best = "", 0.0
    if not qtok or not qwords:
        return "", 0.0
    for sent in sentences:
        st = tokens(sent)
        swords = word_list(sent)
        if not st or not swords:
            continue
        rec = len(qtok & st) / len(qtok)
        seq = lcs_len(qwords, swords) / len(qwords)
        score = 0.45 * rec + 0.55 * seq
        if score > best:
            best, best_s = score, sent
    return best_s, best


def choose_hit(hits: list[dict], card_loc: str) -> dict:
    want = loc_key(card_loc)
    if want:
        for u in hits:
            if (u["kind"], u["num"]) == want:
                return u
    return hits[0]


def exact_hits(quote: str, units: list[dict], field: str) -> list[dict]:
    q_low = norm(quote).lower()
    if not q_low:
        return []
    return [u for u in units if q_low in (u.get(field) or "").lower()]


def token_hits(quote: str, units: list[dict], field: str, min_score: float = 0.55) -> tuple[list[dict], float]:
    qtok = tokens(quote)
    scored = []
    for u in units:
        utok = tokens(u.get(field) or "")
        if not qtok or not utok:
            continue
        rec = len(qtok & utok) / len(qtok)
        scored.append((rec, u))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored or scored[0][0] < min_score:
        return [], (scored[0][0] if scored else 0.0)
    best = scored[0][0]
    return [u for rec, u in scored if rec >= best - 1e-9], best


def attach_original(chosen: dict, live_units: list[dict]) -> dict:
    live = next((u for u in live_units if u["kind"] == chosen["kind"] and u["num"] == chosen["num"]), None)
    english = chosen.get("english") or (live.get("english") if live else "")
    original = (live.get("original") if live else "") or chosen.get("original") or ""
    return {
        "resolved_loc": chosen["loc"],
        "english_unit": english,
        "original_unit": original,
        "live_english_unit": (live.get("english") if live else "") or "",
    }


def unmatched(score: float = 0.0) -> dict:
    return {
        "match_method": "unmatched",
        "match_score": round(score, 3),
        "resolved_loc": "",
        "english_unit": "",
        "original_unit": "",
        "live_english_unit": "",
        "n_hits": 0,
        "recovered_sentence": "",
    }


def match_quote(quote: str, live_units: list[dict], stored: list[dict], sentences: list[str], card_loc: str) -> dict:
    # 카드가 실제로 읽은 저장 영어가 번호가 있으면 그쪽을 먼저 본다.
    search_sets = []
    if stored:
        search_sets.append(("stored", stored, "english"))
    search_sets.append(("live", live_units, "english"))

    for source, units, field in search_sets:
        hits = exact_hits(quote, units, field)
        if hits:
            chosen = choose_hit(hits, card_loc)
            method = "exact_multi" if len(hits) > 1 else "exact"
            if source == "stored":
                method = "stored_" + method
            attached = attach_original(chosen, live_units)
            return {
                "match_method": method,
                **attached,
                "match_score": 1.0,
                "n_hits": len(hits),
                "recovered_sentence": "",
            }

    recovered, rec_score = best_sentence(quote, sentences)
    if recovered and rec_score >= 0.42:
        for source, units, field in search_sets:
            hits = exact_hits(recovered, units, field)
            if not hits:
                # 문장 앞뒤 일부가 잘렸을 수 있어 핵심 토큰이 많은 문단을 다시 찾는다.
                hits, _ = token_hits(recovered, units, field, min_score=0.7)
            if hits:
                chosen = choose_hit(hits, card_loc)
                attached = attach_original(chosen, live_units)
                return {
                    "match_method": "recovered_sentence",
                    **attached,
                    "match_score": round(rec_score, 3),
                    "n_hits": len(hits),
                    "recovered_sentence": recovered,
                }

    for source, units, field in search_sets:
        hits, score = token_hits(quote, units, field, min_score=0.62)
        if hits:
            chosen = choose_hit(hits, card_loc)
            # 카드 loc 문단이 최고점과 크게 다르지 않으면 그 문단을 쓴다.
            want = loc_key(card_loc)
            if want:
                for u in units:
                    if (u["kind"], u["num"]) == want:
                        utok = tokens(u.get(field) or "")
                        qtok = tokens(quote)
                        loc_score = (len(qtok & utok) / len(qtok)) if qtok and utok else 0.0
                        if loc_score >= 0.5 and loc_score + 0.08 >= score:
                            chosen = u
                            score = loc_score
                        break
            attached = attach_original(chosen, live_units)
            return {
                "match_method": "token_overlap",
                **attached,
                "match_score": round(score, 3),
                "n_hits": len(hits),
                "recovered_sentence": recovered,
            }
        last_score = score

    # 한 인용에 두 동작이 붙은 경우, 더 긴 절만으로 다시 찾는다.
    clauses = [norm(p) for p in re.split(r"\band\b", quote) if len(tokens(p)) >= 4]
    clauses.sort(key=lambda s: len(tokens(s)), reverse=True)
    for clause in clauses:
        if clause.lower() == norm(quote).lower():
            continue
        nested = match_quote(clause, live_units, stored, sentences, card_loc)
        if nested["match_method"] != "unmatched":
            nested["match_method"] = "clause_" + nested["match_method"]
            nested["recovered_sentence"] = nested.get("recovered_sentence") or clause
            return nested
    return unmatched(last_score if "last_score" in locals() else 0.0)


def stored_blob(gid: str) -> str:
    ft = json.loads((DATA / "fulltext" / f"{gid}.json").read_text(encoding="utf-8"))
    parts = [ft.get("title") or "", ft.get("abstract") or ""]
    for c in ft.get("claims") or []:
        parts.append(c.get("text") or "")
    for b in ft.get("description") or []:
        parts.append(b.get("text") or "")
    return norm(" ".join(parts)).lower()


def collect_evidence(gid: str) -> list[dict]:
    base, source_name, rel = source_folder(gid)
    card_doc = json.loads((base / "card_v5/gemma4_31b-it-q4_K_M" / f"{gid}.json").read_text(encoding="utf-8"))
    card = card_doc.get("output") or {}
    facts_doc = json.loads((base / "fulfillment_facts/gemma4_31b-it-q4_K_M" / f"{gid}.json").read_text(encoding="utf-8"))
    facts = facts_doc.get("facts") or {}
    c_doc = json.loads((base / "fulfillment_c/gemma4_31b-it-q4_K_M" / f"{gid}.json").read_text(encoding="utf-8"))
    relations = c_doc.get("relations") or {}
    rows = []

    def add(source: str, source_key: str, function_id, evidence_index, loc: str, quote: str, extra: dict | None = None) -> None:
        quote = (quote or "").strip()
        if not quote:
            return
        rec = {
            "patent_id": gid,
            "selection_source": source_name,
            "W2_relation": rel,
            "source": source,
            "source_key": source_key,
            "function_id": "" if function_id in (None, "") else function_id,
            "evidence_index": evidence_index,
            "card_loc": loc or "",
            "english_quote": quote,
        }
        if extra:
            rec.update(extra)
        rows.append(rec)

    for fn in card.get("functions") or []:
        for i, ev in enumerate(fn.get("evidence") or []):
            add("card_function", f"functions[{fn.get('id')}]", fn.get("id"), i, ev.get("loc") or "", ev.get("quote") or "", {
                "verb": fn.get("verb") or "",
                "object": fn.get("object") or "",
                "role": fn.get("role") or "",
            })
    for i, problem in enumerate(card.get("problems") or []):
        for j, ev in enumerate(problem.get("evidence") or []):
            add("card_problem", f"problems[{i}]", "", j, ev.get("loc") or "", ev.get("quote") or "")
    for i, effect in enumerate(card.get("effects") or []):
        for j, ev in enumerate(effect.get("evidence") or []):
            add("card_effect", f"effects[{i}]", "", j, ev.get("loc") or "", ev.get("quote") or "")

    for key, item in facts.items():
        info = inspect_fact(card, facts, key)
        add(
            "facts",
            key,
            info.get("function_id") or item.get("function_id") or "",
            0,
            item.get("loc") or "",
            item.get("quote") or "",
            {
                "fact_answer": item.get("answer") or "",
                "fact_status": info.get("status") or "",
                "fact_reason": info.get("reason") or "",
            },
        )

    for task, block in relations.items():
        for i, ev in enumerate((block or {}).get("evidence") or []):
            add(
                "method_c",
                f"{task}",
                "",
                i,
                ev.get("loc") or "",
                ev.get("quote") or "",
                {"c_relation": (block or {}).get("relation") or ""},
            )
    return rows


def write_report(rows: list[dict], patents: list[dict]) -> None:
    lines = [
        "# W2 Related Evidence 원문 대조 파일럿",
        "",
        f"> {now().strftime('%Y-%m-%d')}. Google Patents 원문 언어 페이지와 영어 페이지를 받아, 카드·팩트·방법 C의 영어 Evidence를 원문 문단에 붙였다.",
        "> 원본 카드·팩트·방법 C와 기존 영어 fulltext는 수정하지 않았다.",
        f"> 산출은 `05_data/agri/w1-w3-cpc/w2_evidence_original_pilot/`에 있다.",
        "",
        "## 파일럿 대상",
        "",
        "| 특허 | 원문 언어 | W2 | 저장 영어 본문 번호 | 원문 문단 수 | Evidence 수 | 정확 일치 | 문장 복원·토큰 | 미일치 | 카드 loc와 실제 문단이 같음 |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    by_pat = {}
    for rec in patents:
        by_pat[rec["patent_id"]] = rec
    for rec in patents:
        gid = rec["patent_id"]
        g = [r for r in rows if r["patent_id"] == gid]
        n_exact = sum(1 for r in g if "exact" in r["match_method"])
        n_tok = sum(1 for r in g if r["match_method"] in {"token_overlap", "recovered_sentence"})
        n_miss = sum(1 for r in g if r["match_method"] == "unmatched")
        n_loc = sum(1 for r in g if r["card_loc_matches_resolved"])
        lines.append(
            f"| [{gid}](https://patents.google.com/patent/{gid}) | {rec['original_lang']} | {rec['W2_relation']} | "
            f"{'있음' if rec['stored_numbered'] else '없음'} | {rec['n_original_paras']} | {len(g)} | {n_exact} | {n_tok} | {n_miss} | {n_loc} |"
        )
    lines += [
        "",
        "## 확인된 점",
        "",
        "- Google Patents 원문 언어 페이지(`/zh`, `/ko`, `/ru`)에는 번호가 붙은 원문 문단이 있다.",
        "- 번역 특허의 영어 페이지에는 같은 번호의 영어 문단이 있고, 그 안에 원문 `google-src-text`가 같이 있다.",
        "- 기존 수집 파서는 `description-paragraph`만 읽어서, 일부 중국어·한국어·러시아어 특허의 저장 영어 본문이 번호 없는 혼합 문단 하나로 남아 있다.",
        "- 그 특허들의 카드 `loc`는 입력에 `[P0001]` 표시가 없었기 때문에, 실제 원문 문단 번호와 다를 수 있다. 인용 문장으로 다시 찾아야 한다.",
        "- 영어 인용이 저장 당시 번역문과 한 글자도 다르지 않으면 해당 영어 문단을 찾고, 같은 번호의 원문 문단을 붙일 수 있다.",
        "- 저장 영어 본문에 번호가 있으면 그 번호를 우선한다. 현재 Google Patents 영어 번역이 수집 당시와 달라져도, 카드가 읽은 문장으로 문단을 찾을 수 있다.",
        "- 카드·팩트·방법 C가 원문을 조금 바꿔 인용한 경우에는 저장 영어에서 가장 가까운 문장을 되찾은 뒤 그 문장이 있는 문단을 고른다.",
        "- 1:1 대응의 단위는 문장보다 문단이다. Google Patents의 원문 표시가 문단 단위이기 때문이다.",
        "",
        "## 파일럿 판단",
        "",
        "중국어·한국어·러시아어 특허에서 원문 문단을 받아 영어 Evidence에 붙이는 일은 된다. 이번 4건 70개 인용은 모두 원문 문단까지 연결됐다.",
        "다만 저장 영어 본문에 문단 번호가 없던 특허는 카드 `loc`를 그대로 믿으면 안 된다. CN106688347A의 `[P0033]`은 실제로는 `[P0016]`이고, KR20220035603A의 `[P0014]`는 실제로는 `[P0017]`이다.",
        "영어 번역이 원문 일부를 빠뜨린 인용도 있다. CN106688347A 기능 2의 영어 인용은 저장 영어에 없고, 원문 `[P0016]`의 `封土罩能够防止土垡飞起压苗`에 해당한다. 이런 행은 문장 복원으로 문단은 찾았지만, 영어 인용과 영어 번역이 축자로 같지는 않다.",
        "73건 전체로 넓히기 전에, 번호 없는 저장 본문 22건은 인용 문장으로 문단을 다시 찾고, 축자가 아닌 인용은 따로 표시하는 방식이 필요하다.",
        "",
        "## 대조 예시",
        "",
    ]
    show_ids = [
        ("CN106688347A", "card_function", "functions[1]"),
        ("CN106688347A", "card_function", "functions[2]"),
        ("CN106688347A", "method_c", "W2"),
        ("KR20220035603A", "card_function", "functions[2]"),
        ("RU182865U1", "card_function", "functions[3]"),
        ("CN105659955A", "card_function", "functions[1]"),
    ]
    for gid, source, key in show_ids:
        hits = [r for r in rows if r["patent_id"] == gid and r["source"] == source and r["source_key"] == key]
        if not hits:
            continue
        r = hits[0]
        lines += [
            f"### {gid} · {source} · {key}",
            "",
            f"- 카드 loc: `{r['card_loc']}`",
            f"- 실제 문단: `{r['resolved_loc']}` · 맞춤 `{r['match_method']}` · 카드 loc 일치 `{r['card_loc_matches_resolved']}`",
            f"- 영어 Evidence: {r['english_quote']}",
            f"- 영어 문단: {r['english_unit']}",
            f"- 원문 문단: {r['original_unit']}",
            "",
        ]
    misses = [r for r in rows if "exact" not in r["match_method"]]
    lines += ["## 정확 일치가 아닌 인용", ""]
    if not misses:
        lines.append("없다.")
    else:
        lines.append("| 특허 | 출처 | 키 | 카드 loc | 실제 문단 | 방법 | 영어 Evidence |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in misses:
            quote = r["english_quote"].replace("|", "\\|")
            lines.append(
                f"| {r['patent_id']} | {r['source']} | {r['source_key']} | {r['card_loc']} | {r['resolved_loc']} | {r['match_method']} | {quote} |"
            )
    lines += [
        "",
        "## 산출 파일",
        "",
        "- 실행 코드: `04_src/weeding_card/pilot_w2_evidence_original.py`",
        "- 원문 파싱: `original/{patent_id}.json`",
        "- 영어·원문 문단 정렬: `aligned/{patent_id}.json`",
        "- Evidence 대조표: `evidence_matches.csv`, `evidence_matches.json`",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    stamp(f"report {REPORT_PATH}")


def main() -> None:
    for d in (OUT, HTML_DIR, ORIG_DIR, ALIGN_DIR):
        d.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    all_rows = []
    patents = []
    for gid in PILOTS:
        lang = original_lang(gid)
        base, source_name, rel = source_folder(gid)
        stored = json.loads((DATA / "fulltext" / f"{gid}.json").read_text(encoding="utf-8"))
        stored_numbered = any(b.get("num") for b in stored.get("description") or [])
        en_html = fetch(session, gid, "en")
        orig_html = en_html if lang == "en" else fetch(session, gid, lang)
        orig_doc = parse_original_page(orig_html)
        en_doc = parse_english_page(en_html)
        units = merge_units(en_doc, orig_doc, lang)
        stored = stored_units(gid)
        sentences = english_sentences_from_stored(gid)
        (ORIG_DIR / f"{gid}.json").write_text(
            json.dumps(
                {
                    "patent_id": gid,
                    "original_lang": lang,
                    "url": f"https://patents.google.com/patent/{gid}/{lang}",
                    **orig_doc,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        (ALIGN_DIR / f"{gid}.json").write_text(
            json.dumps(
                {
                    "patent_id": gid,
                    "original_lang": lang,
                    "english_url": f"https://patents.google.com/patent/{gid}/en",
                    "original_url": f"https://patents.google.com/patent/{gid}/{lang}",
                    "units": units,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        blob = stored_blob(gid)
        rows = collect_evidence(gid)
        for rec in rows:
            rec["original_lang"] = lang
            rec["quote_in_stored_fulltext"] = norm(rec["english_quote"]).lower() in blob
            matched = match_quote(rec["english_quote"], units, stored, sentences, rec["card_loc"])
            rec.update(matched)
            rec["card_loc_matches_resolved"] = bool(rec["card_loc"] and rec["resolved_loc"] and loc_key(rec["card_loc"]) == loc_key(rec["resolved_loc"]))
        all_rows.extend(rows)
        patents.append(
            {
                "patent_id": gid,
                "original_lang": lang,
                "W2_relation": rel,
                "selection_source": source_name,
                "stored_numbered": stored_numbered,
                "n_original_paras": len(orig_doc["description"]),
                "n_original_claims": len(orig_doc["claims"]),
                "n_aligned_units": len(units),
                "n_evidence": len(rows),
            }
        )
        stamp(
            f"{gid} units={len(units)} evidence={len(rows)} "
            f"exact={sum(1 for r in rows if 'exact' in r['match_method'])} "
            f"recover={sum(1 for r in rows if r['match_method']=='recovered_sentence')} "
            f"token={sum(1 for r in rows if r['match_method']=='token_overlap')} "
            f"miss={sum(1 for r in rows if r['match_method']=='unmatched')}"
        )

    (OUT / "patents.json").write_text(json.dumps(patents, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "evidence_matches.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    fieldnames = [
        "patent_id",
        "original_lang",
        "W2_relation",
        "selection_source",
        "source",
        "source_key",
        "function_id",
        "evidence_index",
        "card_loc",
        "english_quote",
        "quote_in_stored_fulltext",
        "match_method",
        "match_score",
        "n_hits",
        "resolved_loc",
        "card_loc_matches_resolved",
        "english_unit",
        "live_english_unit",
        "original_unit",
        "recovered_sentence",
        "fact_answer",
        "fact_status",
        "fact_reason",
        "c_relation",
        "verb",
        "object",
        "role",
    ]
    with (OUT / "evidence_matches.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for rec in all_rows:
            w.writerow(rec)
    write_report(all_rows, patents)
    stamp(f"done patents={len(patents)} evidence={len(all_rows)}")


if __name__ == "__main__":
    main()
