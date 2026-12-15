"""W1–W3 CPC 공급 지도에서 파일럿 표본 3,099건을 고정한다.

층은 CPC를 서로 겹치지 않게 배정한다. 층 안에서 CN/비CN을 모집단 비율에
가깝게 두고, 시드로 무작위로 뽑는다. 기존 상세 집합에 카드·사실·C가 있으면
재사용 플래그를 단다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/sample_w1w3_cpc_pilot.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261210
CPC_CSV = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc.csv")
DETAIL_CSV = Path(
    "/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily.csv"
)
DETAIL_ROOT = Path(
    "/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily"
)
CARD_DIR = DETAIL_ROOT / "card_v5" / "gemma4_31b-it-q4_K_M"
FACTS_DIR = DETAIL_ROOT / "fulfillment_facts" / "gemma4_31b-it-q4_K_M"
METHOD_C_DIR = DETAIL_ROOT / "fulfillment_c" / "gemma4_31b-it-q4_K_M"
FULLTEXT_DIR = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/fulltext")
OUT_DIR = Path("/mnt/e/patent-tod/05_data/agri/w1-w3-cpc/pilot_sample")
PAPER_NOTE = Path(
    "/mnt/e/patent-tod/01_paper/2026-winter/function-mapping/w1-w3-cpc-pilot-sample.md"
)

# 합 3,099. 핵심 층은 높게, 잡음·조성물·방법 층은 상한.
TARGETS: dict[str, int] = {
    "S1_ridge_A01B13/02": 453,
    "S2_hilling_A01B39/14": 120,
    "S3_handtools": 450,
    "S4_intercrop_mech_A01B39/18": 500,
    "S5_mech_weed_A01M21/02": 350,
    "S6_soil_work": 350,
    "S7_fender_A01B39/26": 36,
    "S8_electric_thermal": 200,
    "S9_precision_steer_spray": 150,
    "S10_vision_with_A01": 80,
    "S11_chem_device_A01M21/043": 120,
    "S12_chem_A01P13": 60,
    "S13_combo_A01B49/04": 100,
    "S14_method_A01B79/02": 80,
    "S15_vision_only": 50,
}

STRATUM_ORDER = list(TARGETS.keys())


def google_id(display_key: str) -> str:
    return "".join(str(display_key).split()).replace("/", "")


def cpc_list(raw) -> list[str]:
    if pd.isna(raw):
        return []
    out: list[str] = []
    for part in re.split(r"[|;]+", str(raw)):
        part = part.strip()
        if not part:
            continue
        out.append(part.split()[0].replace(" ", ""))
    return out


def has_prefix(codes: list[str], prefixes: list[str]) -> bool:
    for code in codes:
        for prefix in prefixes:
            if code.startswith(prefix):
                return True
    return False


def assign_stratum(codes: list[str]) -> str:
    if has_prefix(codes, ["A01B13/02"]):
        return "S1_ridge_A01B13/02"
    if has_prefix(codes, ["A01B39/14"]):
        return "S2_hilling_A01B39/14"
    if has_prefix(codes, ["A01B1/06", "A01B1/16"]):
        return "S3_handtools"
    if has_prefix(codes, ["A01B39/18"]):
        return "S4_intercrop_mech_A01B39/18"
    if has_prefix(codes, ["A01M21/02"]):
        return "S5_mech_weed_A01M21/02"
    if has_prefix(codes, ["A01B39/08", "A01B39/02", "A01B39/04", "A01B39/06", "A01B33/028"]):
        return "S6_soil_work"
    if has_prefix(codes, ["A01B39/26"]):
        return "S7_fender_A01B39/26"
    if has_prefix(codes, ["A01M21/046", "A01M15"]):
        return "S8_electric_thermal"
    if has_prefix(codes, ["A01B79/005", "A01B69", "A01M7/0089", "A01M7/0064"]):
        return "S9_precision_steer_spray"
    if has_prefix(codes, ["G06V"]) and has_prefix(codes, ["A01B", "A01M"]):
        return "S10_vision_with_A01"
    if has_prefix(codes, ["A01M21/043"]):
        return "S11_chem_device_A01M21/043"
    if has_prefix(codes, ["A01P13"]):
        return "S12_chem_A01P13"
    if has_prefix(codes, ["A01B49/04"]):
        return "S13_combo_A01B49/04"
    if has_prefix(codes, ["A01B79/02"]):
        return "S14_method_A01B79/02"
    if has_prefix(codes, ["G06V"]):
        return "S15_vision_only"
    return "OUT"


def sample_stratum(frame: pd.DataFrame, n: int, rng: np.random.Generator) -> pd.DataFrame:
    if len(frame) <= n:
        return frame.copy()
    # CN / 비CN을 모집단 비율에 가깝게 배분
    cn = frame[frame["Jurisdiction"].astype(str) == "CN"]
    other = frame[frame["Jurisdiction"].astype(str) != "CN"]
    n_cn = int(round(n * (len(cn) / len(frame))))
    n_cn = min(max(n_cn, 0), len(cn), n)
    n_other = n - n_cn
    if n_other > len(other):
        n_other = len(other)
        n_cn = n - n_other
    pick_cn = cn.sample(n=n_cn, random_state=rng.integers(0, 2**31 - 1)) if n_cn else cn.iloc[0:0]
    pick_ot = (
        other.sample(n=n_other, random_state=rng.integers(0, 2**31 - 1)) if n_other else other.iloc[0:0]
    )
    return pd.concat([pick_cn, pick_ot], ignore_index=True)


def existing_ids(folder: Path) -> set[str]:
    if not folder.exists():
        return set()
    return {p.stem for p in folder.glob("*.json")}


def main() -> None:
    df = pd.read_csv(
        CPC_CSV,
        usecols=[
            "Lens ID",
            "Display Key",
            "Jurisdiction",
            "Title",
            "CPC Classifications",
            "Document Type",
            "Earliest Priority Date",
        ],
        low_memory=False,
    )
    df["google_id"] = df["Display Key"].map(google_id)
    df["cpc_list"] = df["CPC Classifications"].map(cpc_list)
    df["stratum"] = df["cpc_list"].map(assign_stratum)
    df["fulltext_path"] = df["google_id"].map(lambda g: str(FULLTEXT_DIR / f"{g}.json"))
    df["has_fulltext"] = df["google_id"].map(lambda g: (FULLTEXT_DIR / f"{g}.json").exists())

    detail = pd.read_csv(DETAIL_CSV, usecols=["Lens ID", "Display Key"], low_memory=False)
    detail_lens = set(detail["Lens ID"].astype(str))
    detail_gids = {google_id(x) for x in detail["Display Key"]}
    card_ids = existing_ids(CARD_DIR)
    facts_ids = existing_ids(FACTS_DIR)
    c_ids = existing_ids(METHOD_C_DIR)

    df["in_detail_csv"] = df["Lens ID"].astype(str).isin(detail_lens) | df["google_id"].isin(
        detail_gids
    )
    df["reuse_card"] = df["google_id"].isin(card_ids)
    df["reuse_facts"] = df["google_id"].isin(facts_ids)
    df["reuse_method_c"] = df["google_id"].isin(c_ids)
    df["reuse_pipeline"] = df["reuse_card"] & df["reuse_facts"] & df["reuse_method_c"]

    rng = np.random.default_rng(SEED)
    parts: list[pd.DataFrame] = []
    summary_rows: list[dict] = []
    for stratum in STRATUM_ORDER:
        pool = df[df["stratum"] == stratum]
        target = TARGETS[stratum]
        picked = sample_stratum(pool, target, rng)
        parts.append(picked)
        summary_rows.append(
            {
                "stratum": stratum,
                "population": len(pool),
                "target": target,
                "sampled": len(picked),
                "cn_pop": int((pool["Jurisdiction"] == "CN").sum()),
                "cn_sampled": int((picked["Jurisdiction"] == "CN").sum()),
                "reuse_pipeline": int(picked["reuse_pipeline"].sum()),
                "has_fulltext": int(picked["has_fulltext"].sum()),
            }
        )

    sample = pd.concat(parts, ignore_index=True)
    sample["sample_seed"] = SEED
    sample["inclusion_prob"] = sample.apply(
        lambda r: (TARGETS[r["stratum"]] / max(1, int((df["stratum"] == r["stratum"]).sum()))),
        axis=1,
    )
    # 모집단보다 목표를 크게 잡은 경우는 없을 테지만, 전수 층은 확률 1
    sample.loc[sample["inclusion_prob"] > 1, "inclusion_prob"] = 1.0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cols = [
        "stratum",
        "Lens ID",
        "Display Key",
        "google_id",
        "Jurisdiction",
        "Document Type",
        "Earliest Priority Date",
        "Title",
        "CPC Classifications",
        "inclusion_prob",
        "in_detail_csv",
        "reuse_card",
        "reuse_facts",
        "reuse_method_c",
        "reuse_pipeline",
        "has_fulltext",
        "fulltext_path",
        "sample_seed",
    ]
    sample_path = OUT_DIR / "pilot_sample_3099.csv"
    sample[cols].to_csv(sample_path, index=False)

    summary = pd.DataFrame(summary_rows)
    summary_path = OUT_DIR / "pilot_sample_summary.csv"
    summary.to_csv(summary_path, index=False)

    meta = {
        "seed": SEED,
        "n_sample": int(len(sample)),
        "n_reuse_pipeline": int(sample["reuse_pipeline"].sum()),
        "n_need_card": int((~sample["reuse_card"]).sum()),
        "n_need_facts": int((~sample["reuse_facts"]).sum()),
        "n_need_method_c": int((~sample["reuse_method_c"]).sum()),
        "n_missing_fulltext": int((~sample["has_fulltext"]).sum()),
        "targets": TARGETS,
        "sample_csv": str(sample_path),
        "summary_csv": str(summary_path),
    }
    (OUT_DIR / "pilot_sample_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 설계 노트
    lines = [
        "# W1–W3 CPC 파일럿 표본 (~3,019)",
        "",
        "> 2026-12-10. CPC 공급 지도에서 기능 매핑 C를 먼저 돌릴 표본이다.",
        "> 공급 지도는 [w1-w3-cpc-supply-map.md](w1-w3-cpc-supply-map.md). 원자료는 `05_data/agri/w1-w3-cpc.csv`.",
        "> 표본 파일은 `05_data/agri/w1-w3-cpc/pilot_sample/pilot_sample_3019.csv`.",
        "> 시드 `20261210`. 추출 스크립트 `04_src/weeding_card/sample_w1w3_cpc_pilot.py`.",
        "",
        "## 1. 목적",
        "",
        "11,245(또는 이 스크립트의 supply 배정 합) 전수가 아니라, W1–W3를 잘 볼 수 있는 CPC 층에서",
        "카드 → 사실 → 방법 C(O-A-R-C + relation)를 먼저 돌린다. C 프롬프트는 고치지 않는다.",
        "이 표본의 C 비율을 43,808 전체 대응률로 읽지 않는다. 층별 포함확률이 CSV에 있다.",
        "",
        "## 2. 층과 목표",
        "",
        "| 층 | 모집단 | 목표 | 표본 | CN 표본 | 파이프라인 재사용 | 원문 있음 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary_rows:
        lines.append(
            f"| `{row['stratum']}` | {row['population']} | {row['target']} | {row['sampled']} | "
            f"{row['cn_sampled']} | {row['reuse_pipeline']} | {row['has_fulltext']} |"
        )
    lines.extend(
        [
            "",
            f"합계 표본 **{len(sample)}**. 카드·사실·C를 모두 재사용할 수 있는 행 "
            f"**{int(sample['reuse_pipeline'].sum())}**. "
            f"신규 카드가 필요한 행 **{int((~sample['reuse_card']).sum())}**.",
            "",
            "## 3. 배정 규칙",
            "",
            "CPC는 위에서 아래 순으로 한 층에만 넣는다. S1이 S4보다 앞이다.",
            "층 안에서는 CN/비CN을 모집단 비율에 가깝게 나눈 뒤 시드 고정 무작위 추출한다.",
            "모집단이 목표보다 작거나 같으면 전수다.",
            "",
            "## 4. 다음에 할 일",
            "",
            "1. 재사용 불가 행만 같은 고정 C 파이프라인으로 카드 → 사실 → C.",
            "2. 표본 전체에서 작업별 Direct / Substitute / Partial / Uncertain / None과 층 교차표.",
            "3. 그 뒤에야 핵심 층 전수 확장 또는 불확실 추정(원문 기준 판정)으로 간다.",
            "",
        ]
    )
    PAPER_NOTE.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print(summary.to_string(index=False))
    print(f"wrote {sample_path}")
    print(f"wrote {PAPER_NOTE}")


if __name__ == "__main__":
    main()
