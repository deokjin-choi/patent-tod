"""수행 판정 결과를 W1–W3 매핑 표로 모은다.

관계 이름은 각 결과 파일의 relations 를 쓴다. 카드의 형태·동력은 판정에 쓰지 않았고,
매핑 뒤 구성을 볼 때만 붙인다.

실행:
  conda run -n scenario-space python 04_src/weeding_card/summarize_fulfillment.py
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily")
FUL = ROOT / "fulfillment_w" / "gemma4_31b-it-q4_K_M"
CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
OUT_CSV = FUL / "w1_w3_map.csv"
TASKS = ("W1", "W2", "W3")
HELD = ("direct", "substitute", "partial")


def as_text(value) -> str:
    if isinstance(value, list):
        return "|".join(str(v) for v in value)
    return "" if value is None else str(value)


def jurisdiction(gid: str) -> str:
    i = 0
    while i < len(gid) and gid[i].isalpha():
        i += 1
    return gid[:i] or "?"


def main() -> None:
    rows = []
    rel = {w: Counter() for w in TASKS}
    joint = Counter()
    held_n = Counter()
    uncertain_why = {w: Counter() for w in TASKS}
    means = {w: {k: Counter() for k in HELD} for w in TASKS}
    verbs = {w: {k: Counter() for k in HELD} for w in TASKS}
    form_w1 = Counter()
    power_w1 = Counter()
    quote_n = quote_bad = 0
    w2_direct = []

    for path in sorted(FUL.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("status") != "ok" or not doc.get("relations"):
            continue
        card_doc = json.loads((CARDS / path.name).read_text(encoding="utf-8"))
        card = card_doc["output"]
        by_id = {fn.get("id"): fn for fn in card.get("functions") or []}
        legal = set()
        for block in ("functions", "problems", "effects"):
            for item in card.get(block) or []:
                for ev in item.get("evidence") or []:
                    legal.add((ev.get("loc"), ev.get("quote")))
        gid = doc["google_id"]
        sig = []
        flat = {"google_id": gid, "phrase": (card.get("subject") or {}).get("phrase", ""), "jurisdiction": jurisdiction(gid), "form_factor": as_text(card.get("form_factor")), "power_source": as_text(card.get("power_source"))}
        any_held = False
        for w in TASKS:
            task = doc["relations"][w]
            relation = task["relation"]
            rel[w][relation] += 1
            sig.append(relation)
            flat[f"{w}_relation"] = relation
            flat[f"{w}_object"] = task["object_match"]
            flat[f"{w}_action"] = task["action_match"]
            flat[f"{w}_outcome"] = task["outcome_match"]
            flat[f"{w}_functions"] = " ".join(str(i) for i in task.get("card_functions") or [])
            if relation in HELD:
                any_held = True
                for fid in task.get("card_functions") or []:
                    fn = by_id.get(fid) or {}
                    if fn.get("means"):
                        means[w][relation][as_text(fn["means"])] += 1
                    if fn.get("verb"):
                        verbs[w][relation][as_text(fn["verb"])] += 1
            if relation == "uncertain":
                if task["object_match"] == "unclear":
                    uncertain_why[w]["object_unclear"] += 1
                elif task["action_match"] == "unclear":
                    uncertain_why[w]["action_unclear"] += 1
                elif task["outcome_match"] in ("unclear", "incomplete"):
                    uncertain_why[w]["outcome_open"] += 1
                else:
                    uncertain_why[w]["other"] += 1
            for ev in (doc.get("output") or {}).get(w, {}).get("evidence") or []:
                quote_n += 1
                if (ev.get("loc"), ev.get("quote")) not in legal:
                    quote_bad += 1
        if sig[1] == "direct":
            w2_direct.append((gid, flat["phrase"]))
        held_n["any_held" if any_held else "no_held"] += 1
        joint[tuple(sig)] += 1
        form_w1[(flat["form_factor"], sig[0])] += 1
        power_w1[(flat["power_source"], sig[0])] += 1
        rows.append(flat)

    fields = ["google_id", "jurisdiction", "phrase", "form_factor", "power_source"]
    for w in TASKS:
        fields += [f"{w}_relation", f"{w}_object", f"{w}_action", f"{w}_outcome", f"{w}_functions"]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    n = len(rows)
    print(f"n={n}")
    print(f"csv={OUT_CSV}")
    print(f"quotes={quote_n} not_exact={quote_bad}")
    print(f"any_direct_substitute_or_partial={held_n['any_held']} none_of_those={held_n['no_held']}")
    for w in TASKS:
        print(f"## {w}")
        for name, count in rel[w].most_common():
            print(f"  {name} {count} {count / n:.1%}")
        print("  uncertain", dict(uncertain_why[w]))
    print("## joint top")
    for sig, count in joint.most_common(12):
        print(f"  {count:4} {count / n:.1%} {sig}")
    for w in TASKS:
        print(f"## {w} means")
        for relation in HELD:
            top = means[w][relation].most_common(8)
            if top:
                print(f"  {relation}", top)
            top_v = verbs[w][relation].most_common(6)
            if top_v:
                print(f"  {relation} verbs", top_v)
    print("## W1 form_factor")
    forms = sorted({k[0] for k in form_w1})
    for form in forms:
        total = sum(form_w1[(form, r)] for r in rel["W1"])
        bits = " ".join(f"{r}={form_w1[(form, r)]}" for r in ("direct", "substitute", "partial", "none", "uncertain") if form_w1[(form, r)])
        print(f"  {form or '(empty)'} n={total} {bits}")
    print("## W1 power")
    powers = sorted({k[0] for k in power_w1})
    for power in powers:
        total = sum(power_w1[(power, r)] for r in rel["W1"])
        bits = " ".join(f"{r}={power_w1[(power, r)]}" for r in ("direct", "substitute", "partial", "none", "uncertain") if power_w1[(power, r)])
        print(f"  {power or '(empty)'} n={total} {bits}")
    print("## W2 direct")
    for gid, phrase in w2_direct:
        print(f"  {gid} {phrase}")


if __name__ == "__main__":
    main()
