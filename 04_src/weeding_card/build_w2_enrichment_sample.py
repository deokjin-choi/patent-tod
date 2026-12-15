"""이미 받은 w1-w3-cpc.csv에서 W2 기능 보완 후보를 뽑는다.

파일럿 CPC 층(S1/S2)은 두둑·토양 작업 위주라 기능 W2(잡초 매몰)가 거의
없었다. 제목·초록에서 잡초·매몰·북주기 말을 CPC와 조합해 후보를 다시 고른다.
파일럿 3,099건과 Lens ID가 겹치면 제외한다. C 프롬프트는 바꾸지 않는다.

우선순위 합집합:
  1) bury* ∩ weed*
  2) (ridging|hilling|earthing-up|earth-up) ∩ weed*
  3) (A01B39/18|A01M21/02|A01B39/20|A01B39/22) ∩ (ridging계열 ∪ bury계열)
  4) (A01B13/02*|A01B39/14) ∩ weed*  (대부분 파일럿에 이미 있음)

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/build_w2_enrichment_sample.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

CPC_CSV = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc.csv")
PILOT_CSV = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/pilot_sample/pilot_sample_3099.csv")
FULLTEXT = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/fulltext")
OUT_DIR = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/w2_enrichment")
PAPER = Path("/mnt/e/patent-tod/01_paper/2026-winter/function-mapping/w2-enrichment-sample.md")

PAT_WEED = re.compile(r"(?:\bweed(?:s|er|ing)?\b)", re.I)
PAT_RIDGING = re.compile(
    r"(?:ridging|hilling|earthing[\s-]?up|earth[\s-]?up)", re.I
)
PAT_BURY = re.compile(r"(?:\bbury\b|\bburied\b|\bburial\b|\bburying\b)", re.I)

CPC_RIDGE = ("A01B13/02", "A01B39/14")
CPC_MECH = ("A01B39/18", "A01M21/02", "A01B39/20", "A01B39/22")


def google_id(display_key: str) -> str:
    return "".join(str(display_key).split()).replace("/", "")


def cpc_list(raw) -> list[str]:
    if pd.isna(raw):
        return []
    out: list[str] = []
    for part in re.split(r"[|;]+", str(raw)):
        part = part.strip()
        if part:
            out.append(part.split()[0].replace(" ", ""))
    return out


def has_prefix(codes: list[str], prefixes: tuple[str, ...]) -> bool:
    return any(c.startswith(p) for c in codes for p in prefixes)


def main() -> None:
    df = pd.read_csv(
        CPC_CSV,
        usecols=[
            "Lens ID",
            "Display Key",
            "Jurisdiction",
            "Title",
            "Abstract",
            "CPC Classifications",
            "Document Type",
            "Earliest Priority Date",
        ],
        low_memory=False,
    )
    pilot = pd.read_csv(PILOT_CSV, usecols=["Lens ID", "google_id"], low_memory=False)
    pilot_lens = set(pilot["Lens ID"].astype(str))
    pilot_gid = set(pilot["google_id"].astype(str))

    df["google_id"] = df["Display Key"].map(google_id)
    df["cpc_list"] = df["CPC Classifications"].map(cpc_list)
    text = (df["Title"].fillna("") + " " + df["Abstract"].fillna("")).astype(str)

    df["kw_weed"] = text.map(lambda t: bool(PAT_WEED.search(t)))
    df["kw_ridging"] = text.map(lambda t: bool(PAT_RIDGING.search(t)))
    df["kw_bury"] = text.map(lambda t: bool(PAT_BURY.search(t)))
    df["cpc_ridge"] = df["cpc_list"].map(lambda L: has_prefix(L, CPC_RIDGE))
    df["cpc_mech"] = df["cpc_list"].map(lambda L: has_prefix(L, CPC_MECH))

    df["rule_1_bury_weed"] = df["kw_bury"] & df["kw_weed"]
    df["rule_2_ridging_weed"] = df["kw_ridging"] & df["kw_weed"]
    df["rule_3_mech_ridging_or_bury"] = df["cpc_mech"] & (df["kw_ridging"] | df["kw_bury"])
    df["rule_4_ridge_cpc_weed"] = df["cpc_ridge"] & df["kw_weed"]
    df["in_union"] = (
        df["rule_1_bury_weed"]
        | df["rule_2_ridging_weed"]
        | df["rule_3_mech_ridging_or_bury"]
        | df["rule_4_ridge_cpc_weed"]
    )
    df["in_pilot"] = df["Lens ID"].astype(str).isin(pilot_lens) | df["google_id"].isin(pilot_gid)
    df["has_fulltext"] = df["google_id"].map(lambda g: (FULLTEXT / f"{g}.json").exists())

    # 배정 태그: 여러 규칙에 걸려도 우선순위 번호만 남긴다
    def primary_rule(row) -> str:
        if row["rule_1_bury_weed"]:
            return "R1_bury_weed"
        if row["rule_2_ridging_weed"]:
            return "R2_ridging_weed"
        if row["rule_3_mech_ridging_or_bury"]:
            return "R3_mech_ridging_or_bury"
        if row["rule_4_ridge_cpc_weed"]:
            return "R4_ridge_cpc_weed"
        return ""

    cand = df[df["in_union"]].copy()
    cand["primary_rule"] = cand.apply(primary_rule, axis=1)
    cand["rules_hit"] = cand.apply(
        lambda r: "+".join(
            name
            for name, col in (
                ("R1", "rule_1_bury_weed"),
                ("R2", "rule_2_ridging_weed"),
                ("R3", "rule_3_mech_ridging_or_bury"),
                ("R4", "rule_4_ridge_cpc_weed"),
            )
            if r[col]
        ),
        axis=1,
    )

    enrich = cand[~cand["in_pilot"]].copy()
    enrich = enrich.sort_values(["primary_rule", "google_id"]).reset_index(drop=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cols = [
        "primary_rule",
        "rules_hit",
        "Lens ID",
        "Display Key",
        "google_id",
        "Jurisdiction",
        "Document Type",
        "Earliest Priority Date",
        "Title",
        "CPC Classifications",
        "kw_weed",
        "kw_ridging",
        "kw_bury",
        "cpc_ridge",
        "cpc_mech",
        "rule_1_bury_weed",
        "rule_2_ridging_weed",
        "rule_3_mech_ridging_or_bury",
        "rule_4_ridge_cpc_weed",
        "has_fulltext",
    ]
    sample_path = OUT_DIR / "w2_enrichment_sample.csv"
    enrich[cols].to_csv(sample_path, index=False)

    # 파이프라인이 기대하는 최소 열 + reuse 플래그(상세 집합에서만 재사용)
    pipe = enrich.rename(columns={})[
        [
            "Lens ID",
            "Display Key",
            "google_id",
            "Jurisdiction",
            "Document Type",
            "Earliest Priority Date",
            "Title",
            "CPC Classifications",
            "primary_rule",
            "has_fulltext",
        ]
    ].copy()
    pipe["stratum"] = pipe["primary_rule"]
    pipe["reuse_card"] = False
    pipe["reuse_facts"] = False
    pipe["reuse_method_c"] = False
    pipe["reuse_pipeline"] = False
    pipe["in_detail_csv"] = False
    pipe_path = OUT_DIR / "w2_enrichment_for_pipeline.csv"
    pipe.to_csv(pipe_path, index=False)

    summary = {
        "source_csv": str(CPC_CSV),
        "pilot_excluded": str(PILOT_CSV),
        "n_union_all": int(cand.shape[0]),
        "n_union_in_pilot": int(cand["in_pilot"].sum()),
        "n_enrichment": int(enrich.shape[0]),
        "n_missing_fulltext": int((~enrich["has_fulltext"]).sum()),
        "by_primary_rule": enrich["primary_rule"].value_counts().to_dict(),
        "rule_counts_all_union": {
            "R1_bury_weed": int(df["rule_1_bury_weed"].sum()),
            "R2_ridging_weed": int(df["rule_2_ridging_weed"].sum()),
            "R3_mech_ridging_or_bury": int(df["rule_3_mech_ridging_or_bury"].sum()),
            "R4_ridge_cpc_weed": int(df["rule_4_ridge_cpc_weed"].sum()),
        },
        "rule_counts_enrichment_only": {
            "R1": int(enrich["rule_1_bury_weed"].sum()),
            "R2": int(enrich["rule_2_ridging_weed"].sum()),
            "R3": int(enrich["rule_3_mech_ridging_or_bury"].sum()),
            "R4": int(enrich["rule_4_ridge_cpc_weed"].sum()),
        },
        "sample_csv": str(sample_path),
        "pipeline_csv": str(pipe_path),
    }
    (OUT_DIR / "w2_enrichment_meta.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines = [
        "# W2 기능 보완 표본 (CPC ∩ / 키워드)",
        "",
        "> 2026-12-14. 이미 받은 `w1-w3-cpc.csv`(43,808) 제목·초록에서 다시 골랐다. Lens 재검색이 아니다.",
        "> 배경: [w2-cpc-vs-llm-note.md](w2-cpc-vs-llm-note.md). 파일럿: [w1-w3-cpc-pilot-sample.md](w1-w3-cpc-pilot-sample.md).",
        "> 표본: `05_data/agri/w1-w3-cpc/w2_enrichment/w2_enrichment_sample.csv`.",
        "> 추출: `04_src/weeding_card/build_w2_enrichment_sample.py`.",
        "",
        "## 1. 왜 다시 고르나",
        "",
        "파일럿의 W2 CPC 층(`A01B13/02*`, `A01B39/14`)은 두둑·토양 작업은 많지만 기능 W2(잡초 매몰) Related는 거의 없었다.",
        "CPC만으로는 잡초 목적 객체가 빠진 문헌이 대부분이다. 같은 코퍼스에서 **잡초·매몰·북주기 키워드**를 끼워 재현율을 보완한다.",
        "방법 C 프롬프트·모델은 파일럿과 동일하다. 파일럿에 이미 넣은 Lens ID는 제외한다.",
        "",
        "## 2. 선정 규칙 (합집합, 우선순위 배정)",
        "",
        "| 규칙 | 조건 | 역할 |",
        "|---|---|---|",
        "| R1 | 제목·초록 `bury|buried|burial|burying` **그리고** `weed*` | 매몰+잡초 (정밀) |",
        "| R2 | `ridging|hilling|earthing-up|earth-up` **그리고** `weed*` | 북주기·배토 말+잡초 |",
        "| R3 | CPC `A01B39/18`·`A01M21/02`·`A01B39/20`·`A01B39/22` **그리고** (R 계열 또는 bury 계열) | 기계 제초 CPC에서 W2 언어 |",
        "| R4 | CPC `A01B13/02*`·`A01B39/14` **그리고** `weed*` | 두둑 CPC∩잡초 (대부분 파일럿에 있음) |",
        "",
        "한 문헌이 여러 규칙에 걸리면 primary는 R1>R2>R3>R4 순이다. `rules_hit`에 걸린 규칙을 모두 적는다.",
        "단독 `ridge`/`banking`/`row`는 쓰지 않는다.",
        "",
        "## 3. 건수",
        "",
        f"- 합집합(파일럿 포함): **{summary['n_union_all']}**",
        f"- 그중 파일럿과 겹침(제외): **{summary['n_union_in_pilot']}**",
        f"- **보완 표본(돌릴 것): {summary['n_enrichment']}**",
        f"- 원문 JSON 없음: **{summary['n_missing_fulltext']}**",
        "",
        "primary_rule 분포 (보완 표본):",
        "",
        "| primary | n |",
        "|---|---:|",
    ]
    for k, v in sorted(summary["by_primary_rule"].items()):
        lines.append(f"| `{k}` | {v} |")
    lines.extend(
        [
            "",
            "## 4. 실행",
            "",
            "```bash",
            "conda run -n scenario-space python -u 04_src/weeding_card/run_pilot_c_pipeline.py \\",
            "  --sample-csv 05_data/agri/w1-w3-cpc/w2_enrichment/w2_enrichment_for_pipeline.csv \\",
            "  --root 05_data/agri/w1-w3-cpc/w2_enrichment \\",
            "  --stage all",
            "```",
            "",
            "산출: 같은 폴더의 `card_v5/`, `fulfillment_facts/`, `fulfillment_c/`, `pilot_c_map.csv` 등.",
            "",
        ]
    )
    PAPER.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("wrote", sample_path)
    print("wrote", PAPER)


if __name__ == "__main__":
    main()
