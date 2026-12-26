#!/usr/bin/env python3
"""Rule-lexicon matching and SAO extraction on W2 Related evidence quotes."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
LEXICON_PATH = Path(__file__).resolve().parent / "w2_action_lexicon.json"
OUT_DIR = DATA / "w2_action_phrase/rule_sao"
C_ROOTS = [
    DATA / "pilot_sample/fulfillment_c/gemma4_31b-it-q4_K_M",
    DATA / "w2_enrichment/fulfillment_c/gemma4_31b-it-q4_K_M",
]
MAPS = [
    DATA / "pilot_sample/pilot_c_map.csv",
    DATA / "w2_enrichment/pilot_c_map.csv",
]
KST = timezone(timedelta(hours=9))
RELATIONS = ("direct", "substitute", "partial")
SKIP_VERBS = {
    "be",
    "have",
    "do",
    "can",
    "may",
    "will",
    "would",
    "shall",
    "provide",
    "use",
    "realize",
    "adopt",
    "perform",
    "complete",
    "locate",
    "arrange",
    "correspond",
    "increase",
    "set",
    "combine",
    "make",
    "drive",
    "leave",
    "treat",
    "grow",
    "hang",
}


def load_related() -> list[dict]:
    rows = []
    seen = set()
    for path in MAPS:
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                gid = row["google_id"]
                rel = row["W2_relation"]
                if rel not in RELATIONS or gid in seen:
                    continue
                seen.add(gid)
                evidence, c_path = load_evidence(gid)
                rows.append(
                    {
                        "google_id": gid,
                        "W2_relation": rel,
                        "c_path": c_path,
                        "evidence": evidence,
                    }
                )
    order = {name: i for i, name in enumerate(RELATIONS)}
    rows.sort(key=lambda r: (order[r["W2_relation"]], r["google_id"]))
    return rows


def load_evidence(gid: str) -> tuple[list[dict], str]:
    for root in C_ROOTS:
        path = root / f"{gid}.json"
        if not path.exists():
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        w2 = (doc.get("relations") or {}).get("W2") or (doc.get("output") or {}).get("W2") or {}
        evidence = []
        for item in w2.get("evidence") or []:
            loc = (item.get("loc") or "").strip()
            quote = (item.get("quote") or "").strip()
            if loc or quote:
                evidence.append({"loc": loc, "quote": quote})
        return evidence, str(path)
    raise FileNotFoundError(gid)


def load_lexicon() -> dict:
    return json.loads(LEXICON_PATH.read_text(encoding="utf-8"))


def compile_lexicon(lex: dict) -> dict[str, list[re.Pattern]]:
    compiled = {}
    for cat, patterns in lex["categories"].items():
        compiled[cat] = [re.compile(p, re.I) for p in patterns]
    return compiled


def negated(quote: str, start: int, window_words: list[str]) -> bool:
    prefix = quote[:start].lower()
    tokens = re.findall(r"[a-z]+(?:-[a-z]+)?", prefix)
    tail = tokens[-3:]
    joined = " ".join(tail)
    for cue in window_words:
        if " " in cue:
            if joined.endswith(cue) or cue in joined:
                return True
        elif cue in tail:
            return True
    return False


def match_quote(quote: str, compiled: dict, negation: list[str]) -> list[dict]:
    hits = []
    seen = set()
    for cat, patterns in compiled.items():
        for pat in patterns:
            for m in pat.finditer(quote):
                if negated(quote, m.start(), negation):
                    continue
                span = m.group(0)
                key = (cat, span.lower(), m.start())
                if key in seen:
                    continue
                seen.add(key)
                hits.append(
                    {
                        "label": cat,
                        "span": span,
                        "start": m.start(),
                        "end": m.end(),
                        "pattern": pat.pattern,
                    }
                )
    hits.sort(key=lambda h: (h["start"], h["label"]))
    return hits


def extract_sao(nlp, quote: str) -> list[dict]:
    doc = nlp(quote)
    triples = []
    seen = set()
    for token in doc:
        if token.pos_ != "VERB":
            continue
        action = token.lemma_.lower()
        if action in SKIP_VERBS or token.dep_ == "aux":
            continue
        if token.text.lower() in {"weeding", "tillage", "pressing"} and token.dep_ in {"amod", "compound", "nmod"}:
            continue
        subjects = []
        objects = []
        places = []
        for child in token.children:
            if child.dep_ in {"nsubj", "nsubjpass", "csubj"}:
                subjects.append(span_text(child))
                if child.dep_ == "nsubjpass":
                    objects.append(span_text(child))
            elif child.dep_ in {"dobj", "dative", "attr", "oprd"}:
                objects.append(span_text(child))
            elif child.dep_ == "prep":
                pobjs = [span_text(g) for g in child.children if g.dep_ == "pobj"]
                if pobjs:
                    places.append(f"{child.text.lower()} {' '.join(pobjs)}")
                # passive agent: buried by the pedal
                if child.text.lower() == "by":
                    subjects.extend(pobjs)
            elif child.dep_ == "agent":
                for g in child.children:
                    if g.dep_ == "pobj":
                        subjects.append(span_text(g))
        if not objects and not places:
            # keep verb-only if it is a clear action verb
            objects = [""]
        for obj in objects or [""]:
            rec = {
                "subject": "; ".join(unique(subjects)),
                "action": action,
                "object": obj,
                "place": "; ".join(unique(places)),
                "verb_text": token.text,
            }
            key = (rec["subject"], rec["action"], rec["object"], rec["place"])
            if key in seen:
                continue
            seen.add(key)
            triples.append(rec)
    return triples


def span_text(token) -> str:
    return " ".join(t.text for t in token.subtree if not t.is_punct).strip()


def unique(items: list[str]) -> list[str]:
    out = []
    seen = set()
    for item in items:
        key = item.lower()
        if not item or key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def patent_labels(quote_rows: list[dict]) -> list[str]:
    labels = []
    seen = set()
    for row in quote_rows:
        for lab in row["labels"]:
            if lab not in seen:
                seen.add(lab)
                labels.append(lab)
    return labels


def main() -> None:
    import spacy

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lex = load_lexicon()
    compiled = compile_lexicon(lex)
    related = load_related()
    if len(related) != 73:
        raise SystemExit(f"expected 73 patents, got {len(related)}")

    nlp = spacy.load("en_core_web_sm")
    quote_rows = []
    patent_rows = []
    unmatched = []
    ao_counter = Counter()
    sao_counter = Counter()
    label_by_rel = {rel: Counter() for rel in RELATIONS}
    unmatched_by_rel = Counter()

    for patent in related:
        qrows = []
        for ev in patent["evidence"]:
            hits = match_quote(ev["quote"], compiled, lex.get("negation_window") or [])
            labels = []
            for hit in hits:
                if hit["label"] not in labels:
                    labels.append(hit["label"])
            sao = extract_sao(nlp, ev["quote"])
            qrow = {
                "google_id": patent["google_id"],
                "W2_relation": patent["W2_relation"],
                "loc": ev["loc"],
                "quote": ev["quote"],
                "labels": labels,
                "matches": hits,
                "sao": sao,
            }
            qrows.append(qrow)
            quote_rows.append(qrow)
            if not labels:
                unmatched.append(qrow)
            for triple in sao:
                ao = (triple["action"], triple["object"] or "-")
                ao_counter[ao] += 1
                sao_counter[(triple["subject"] or "-", triple["action"], triple["object"] or "-")] += 1
        labels = patent_labels(qrows)
        patent_rows.append(
            {
                "google_id": patent["google_id"],
                "W2_relation": patent["W2_relation"],
                "labels": labels,
                "n_quotes": len(qrows),
                "quotes": qrows,
            }
        )
        if labels:
            for lab in labels:
                label_by_rel[patent["W2_relation"]][lab] += 1
        else:
            unmatched_by_rel[patent["W2_relation"]] += 1
            label_by_rel[patent["W2_relation"]]["UNMATCHED"] += 1

    cats = list(lex["categories"])
    payload = {
        "meta": {
            "created": datetime.now(KST).isoformat(timespec="seconds"),
            "n_patents": len(patent_rows),
            "n_quotes": len(quote_rows),
            "lexicon": str(LEXICON_PATH),
            "lexicon_version": lex.get("version"),
            "spacy_model": "en_core_web_sm",
        },
        "patents": patent_rows,
        "unmatched_quotes": [
            {
                "google_id": r["google_id"],
                "W2_relation": r["W2_relation"],
                "loc": r["loc"],
                "quote": r["quote"],
            }
            for r in unmatched
        ],
        "label_by_relation": {rel: dict(label_by_rel[rel]) for rel in RELATIONS},
        "ao_frequency": [
            {"action": a, "object": o, "n": n} for (a, o), n in ao_counter.most_common()
        ],
        "sao_frequency": [
            {"subject": s, "action": a, "object": o, "n": n}
            for (s, a, o), n in sao_counter.most_common()
        ],
    }
    (OUT_DIR / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    with (OUT_DIR / "rule_quotes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["google_id", "W2_relation", "loc", "quote", "labels", "spans"],
        )
        w.writeheader()
        for r in quote_rows:
            w.writerow(
                {
                    "google_id": r["google_id"],
                    "W2_relation": r["W2_relation"],
                    "loc": r["loc"],
                    "quote": r["quote"],
                    "labels": "|".join(r["labels"]),
                    "spans": "|".join(f"{m['label']}:{m['span']}" for m in r["matches"]),
                }
            )

    with (OUT_DIR / "rule_patents.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=["google_id", "W2_relation", "labels", "n_quotes"]
        )
        w.writeheader()
        for r in patent_rows:
            w.writerow(
                {
                    "google_id": r["google_id"],
                    "W2_relation": r["W2_relation"],
                    "labels": "|".join(r["labels"]),
                    "n_quotes": r["n_quotes"],
                }
            )

    with (OUT_DIR / "sao_quotes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "google_id",
                "W2_relation",
                "loc",
                "quote",
                "subject",
                "action",
                "object",
                "place",
            ],
        )
        w.writeheader()
        for r in quote_rows:
            if not r["sao"]:
                w.writerow(
                    {
                        "google_id": r["google_id"],
                        "W2_relation": r["W2_relation"],
                        "loc": r["loc"],
                        "quote": r["quote"],
                        "subject": "",
                        "action": "",
                        "object": "",
                        "place": "",
                    }
                )
                continue
            for t in r["sao"]:
                w.writerow(
                    {
                        "google_id": r["google_id"],
                        "W2_relation": r["W2_relation"],
                        "loc": r["loc"],
                        "quote": r["quote"],
                        "subject": t["subject"],
                        "action": t["action"],
                        "object": t["object"],
                        "place": t["place"],
                    }
                )

    print(f"patents {len(patent_rows)} quotes {len(quote_rows)}")
    print(f"unmatched quotes {len(unmatched)}")
    print("label counts patents:")
    total = Counter()
    for r in patent_rows:
        for lab in r["labels"] or ["UNMATCHED"]:
            total[lab] += 1
    for lab, n in total.most_common():
        print(f"  {lab} {n}")
    print("unmatched:")
    for r in unmatched:
        print(f"  {r['google_id']} {r['loc']} | {r['quote']}")
    print("top AO:")
    for (a, o), n in ao_counter.most_common(20):
        print(f"  {n:3} {a} | {o}")


if __name__ == "__main__":
    main()
