"""992건에 대안 O-A-R-C 규칙을 적용해 비교표를 쓴다.

특허 JSON 과 aggregate_facts.py 는 바꾸지 않는다.
대상 명단은 이미 만들어진 w1_w3_map.csv 의 992건이다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/compare_oarc_variants.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aggregate_facts import accepted
from oarc_variants import VARIANTS, judge

ROOT = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily")
FACTS = ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
CARDS = ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
MAP = FACTS / "w1_w3_map.csv"
OUT = FACTS / "rule_variants"
TASKS = ("W1", "W2", "W3")
RELATIONS = ("direct", "substitute", "partial", "none", "uncertain")
FACT_KEYS = {
    "W1": ["W1_emerged_weed", "W1_seed_only", "W1_scrape_soil", "W1_cut_root", "W1_shoot_only", "W1_weed_cut", "W1_other_principle", "W1_removed"],
    "W2": ["W2_weed", "W2_soil_moves_to_ridge", "W2_soil_displaced", "W2_other_burial_principle", "W2_weed_in_soil"],
    "W3": ["W3_between_crop", "W3_spares_crop", "W3_physical_selective", "W3_other_selective"],
}


def cells(task: dict) -> tuple:
    claim = "yes" if task.get("claim_supported") else "no"
    return (task["object_match"], task["action_match"], task["outcome_match"], claim, task["relation"])


def load_cohort() -> list[dict]:
    rows = list(csv.DictReader(MAP.open(encoding="utf-8")))
    if len(rows) != 992:
        raise SystemExit(f"비교 명단이 992건이 아니다: {len(rows)} {MAP}")
    cohort = []
    mismatches = []
    for row in rows:
        gid = row["google_id"]
        doc = json.loads((FACTS / f"{gid}.json").read_text(encoding="utf-8"))
        card = json.loads((CARDS / f"{gid}.json").read_text(encoding="utf-8"))["output"]
        facts = doc["facts"]
        base = judge(card, facts, "baseline")
        for task in TASKS:
            got = cells(base[task])
            stored = (row[f"{task}_object"], row[f"{task}_action"], row[f"{task}_outcome"], row[f"{task}_claim"], row[f"{task}_relation"])
            if got != stored:
                mismatches.append((gid, task, stored, got))
        cohort.append({
            "google_id": gid,
            "phrase": (card.get("subject") or {}).get("phrase", ""),
            "card": card,
            "facts": facts,
            "baseline": base,
        })
    if mismatches:
        raise SystemExit(f"baseline 이 저장된 판정과 다르다: {mismatches[:5]}")
    return cohort


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cohort = load_cohort()
    judged = {name: [] for name in VARIANTS}
    for item in cohort:
        for name in VARIANTS:
            if name == "baseline":
                judged[name].append(item["baseline"])
            else:
                judged[name].append(judge(item["card"], item["facts"], name))

    n = len(cohort)
    with (OUT / "table1_relation.tsv").open("w", encoding="utf-8") as f:
        f.write("variant\ttask\trelation\tcount\tpct\n")
        for name in VARIANTS:
            for task in TASKS:
                counts = Counter(row[task]["relation"] for row in judged[name])
                for relation in RELATIONS:
                    count = counts[relation]
                    f.write(f"{name}\t{task}\t{relation}\t{count}\t{count / n:.1%}\n")

    with (OUT / "table2_uncertain.tsv").open("w", encoding="utf-8") as f:
        f.write("variant\ttask\tobject\taction\tresult\tclaim\trelation\tcount\n")
        for name in VARIANTS:
            for task in TASKS:
                counter = Counter()
                for row in judged[name]:
                    cell = cells(row[task])
                    if cell[4] != "uncertain":
                        continue
                    counter[cell[:4]] += 1
                for (obj, act, out, claim), count in counter.most_common():
                    f.write(f"{name}\t{task}\t{obj}\t{act}\t{out}\t{claim}\tuncertain\t{count}\n")

    with (OUT / "table3_changes.tsv").open("w", encoding="utf-8") as f:
        f.write("variant\ttask\tfrom_relation\tto_relation\tfrom_object\tfrom_action\tfrom_result\tfrom_claim\tto_object\tto_action\tto_result\tto_claim\tcount\n")
        for name in VARIANTS:
            if name == "baseline":
                continue
            for task in TASKS:
                counter = Counter()
                for base, alt in zip(judged["baseline"], judged[name]):
                    b = cells(base[task])
                    a = cells(alt[task])
                    if b == a:
                        continue
                    counter[(b[4], a[4], b[0], b[1], b[2], b[3], a[0], a[1], a[2], a[3])] += 1
                for key, count in counter.most_common():
                    f.write(name + "\t" + task + "\t" + "\t".join(key) + f"\t{count}\n")

    examples = []
    for name in VARIANTS:
        if name == "baseline":
            continue
        for task in TASKS:
            groups = {}
            for item, alt in zip(cohort, judged[name]):
                b = cells(item["baseline"][task])
                a = cells(alt[task])
                if b[4] == a[4]:
                    continue
                key = (b[4], a[4], b[:4], a[:4])
                groups.setdefault(key, []).append(item)
            for key, items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
                item = items[0]
                accepted_facts = []
                for fact_key in FACT_KEYS[task]:
                    if not accepted(item["card"], item["facts"], fact_key):
                        continue
                    raw = item["facts"][fact_key]
                    accepted_facts.append({
                        "key": fact_key,
                        "function_id": raw.get("function_id"),
                        "loc": raw.get("loc"),
                        "quote": raw.get("quote"),
                    })
                brel, arel, bcell, acell = key
                examples.append({
                    "variant": name,
                    "task": task,
                    "count": len(items),
                    "from_relation": brel,
                    "to_relation": arel,
                    "from": list(bcell),
                    "to": list(acell),
                    "google_id": item["google_id"],
                    "phrase": item["phrase"],
                    "accepted_facts": accepted_facts,
                })
    (OUT / "examples.json").write_text(json.dumps(examples, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"n={n}")
    print(f"out={OUT}")
    print(f"examples={len(examples)}")


if __name__ == "__main__":
    main()
