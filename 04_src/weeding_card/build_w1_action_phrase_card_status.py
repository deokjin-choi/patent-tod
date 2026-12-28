"""8절에서 물리적 작동이 비교적 갈린 군집의 카드 속성 기술현황.

Means를 다시 군집화하지 않는다. 원본 카드의 form_factor, power_source,
host_dependency, operating_environment, infrastructure_requirements를
군집별 고유 특허 수로 센다. 대표 구현 수단은 군집 중심에 가까운
action_phrase 3개의 기존 means다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/build_w1_action_phrase_card_status.py
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
OUT = DATA / "w1_evidence_cluster_action_phrase"
PILOT = DATA / "pilot_sample/card_v5/gemma4_31b-it-q4_K_M"
ENRICH = DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M"
# 8절 표: 물리적 작동이 비교적 잘 갈린 군집. 표 순서를 그대로 쓴다.
CLUSTERS = ["C21", "C20", "C14", "C17", "C25", "C13", "C04", "C19", "C08"]
N_CENTER = 3
PREFIX = "07_stable"

FORM = [
    ("handheld_tool", "손도구"),
    ("walk_behind_or_pushed", "보행형"),
    ("worker_platform_or_cart", "탑승 플랫폼"),
    ("tractor_mounted_or_towed", "트랙터 장착·견인"),
    ("self_propelled_harvester", "자주식"),
    ("mobile_robot", "이동 로봇"),
    ("stationary_installation", "고정 설치"),
    ("component_only", "부품"),
    ("not_specified", "형태 미명시"),
]
POWER = [
    ("human_power", "인력"),
    ("battery_electric", "배터리"),
    ("combustion_engine", "내연기관"),
    ("tractor_pto_or_hydraulics", "트랙터 동력"),
    ("grid_electric", "전력망"),
    ("pneumatic_compressor", "압축공기"),
    ("other", "기타 동력"),
    ("not_specified", "동력 미명시"),
]
HOST = [
    ("standalone", "독립"),
    ("general_attachment", "범용 부착"),
    ("specific_platform", "특정 모기계"),
    ("not_specified", "의존성 미명시"),
]
ENV = [
    ("open_field", "노지"),
    ("orchard", "과수원"),
    ("vineyard", "포도원"),
    ("greenhouse_or_indoor", "온실·실내"),
    ("other", "기타 환경"),
    ("not_specified", "환경 미명시"),
]
INFRA = [
    ("trellis_or_planar_canopy", "지주·수관"),
    ("row_or_bed_layout", "이랑·줄"),
    ("rails_or_tracks", "레일·궤도"),
    ("precise_positioning_gps", "정밀측위"),
    ("network_connectivity", "네트워크"),
    ("other", "기타 인프라"),
    ("none_stated", "인프라 명시 없음"),
]


def card_path(gid: str) -> Path:
    for folder in (PILOT, ENRICH):
        path = folder / f"{gid}.json"
        if path.exists():
            return path
    raise FileNotFoundError(gid)


def as_list(value, default: str) -> list[str]:
    if value is None or value == "":
        return [default]
    if isinstance(value, list):
        items = [str(v) for v in value if str(v).strip()]
        return items or [default]
    return [str(value)]


def md_cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def load_cards(patent_ids: list[str]) -> dict[str, dict]:
    cards = {}
    for gid in patent_ids:
        doc = json.loads(card_path(gid).read_text(encoding="utf-8"))
        out = doc.get("output") or {}
        cards[gid] = {
            "form_factor": out.get("form_factor") or "not_specified",
            "power_source": as_list(out.get("power_source"), "not_specified"),
            "host_dependency": out.get("host_dependency") or "not_specified",
            "operating_environment": as_list(out.get("operating_environment"), "not_specified"),
            "infrastructure_requirements": as_list(out.get("infrastructure_requirements"), "none_stated"),
        }
    return cards


def center_means(cid: str, members: pd.DataFrame, integ: pd.DataFrame) -> tuple[str, list[dict]]:
    g = members[members["cluster_id"] == cid].sort_values("rank_to_center").head(N_CENTER)
    picked: list[str] = []
    trace = []
    for _, row in g.iterrows():
        for fid in str(row["function_ids"]).split("|"):
            hit = integ[integ["function_id"] == fid]
            means = "" if hit.empty else str(hit.iloc[0]["means"]).strip()
            trace.append(
                {
                    "cluster_id": cid,
                    "rank_to_center": int(row["rank_to_center"]),
                    "patent_id": row["patent_id"],
                    "function_id": fid,
                    "means": means,
                    "evidence.quote": row["evidence.quote"],
                    "centroid_similarity": row["centroid_similarity"],
                }
            )
            if means and means not in picked:
                picked.append(means)
    shown = ", ".join(f"`{m}`" for m in picked) if picked else "미기재"
    return shown, trace


def count_field(patents: list[str], cards: dict, field: str, multi: bool) -> Counter:
    counts: Counter = Counter()
    for gid in patents:
        raw = cards[gid][field]
        values = list(dict.fromkeys(raw if multi else [raw]))
        for value in values:
            counts[value] += 1
    return counts


def occurring(codebook: list[tuple[str, str]], used: set[str]) -> list[tuple[str, str]]:
    known = {code for code, _ in codebook}
    cols = [(code, label) for code, label in codebook if code in used]
    extra = sorted(used - known)
    cols.extend((code, code) for code in extra)
    return cols


def build_table(
    clusters: list[str],
    name_map: dict,
    patents_of: dict[str, list[str]],
    means_of: dict[str, str],
    cards: dict,
    field: str,
    codebook: list[tuple[str, str]],
    multi: bool,
) -> tuple[pd.DataFrame, list[tuple[str, str]]]:
    used: set[str] = set()
    raw = {}
    for cid in clusters:
        counts = count_field(patents_of[cid], cards, field, multi)
        raw[cid] = counts
        used.update(counts)
    cols = occurring(codebook, used)
    rows = []
    for cid in clusters:
        rec = {
            "cluster_id": cid,
            "mechanism_name_ko": name_map[cid],
            "n_patents": len(patents_of[cid]),
            "center_means": means_of[cid].replace("`", ""),
        }
        for code, label in cols:
            rec[code] = int(raw[cid].get(code, 0))
            rec[label] = rec[code]
        if not multi:
            total = sum(int(raw[cid].get(code, 0)) for code, _ in cols)
            if total != rec["n_patents"]:
                raise RuntimeError(f"{cid} {field} sum {total} != patents {rec['n_patents']}")
        rows.append(rec)
    return pd.DataFrame(rows), cols


def markdown_table(
    df: pd.DataFrame,
    cols: list[tuple[str, str]],
    means_of: dict[str, str] | None = None,
) -> str:
    headers = ["군집", "작동 방식", "관련 특허"]
    if means_of is not None:
        headers.append("대표 구현 수단")
    headers.extend(label for _, label in cols)
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for _, row in df.iterrows():
        cells = [
            row["cluster_id"],
            md_cell(row["mechanism_name_ko"]),
            str(int(row["n_patents"])),
        ]
        if means_of is not None:
            cells.append(md_cell(means_of[row["cluster_id"]]))
        cells.extend(str(int(row[code])) for code, _ in cols)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> None:
    if not CLUSTERS:
        raise SystemExit("CLUSTERS가 비어 있다")
    names = pd.read_csv(OUT / "04_gemma_names.csv")
    members = pd.read_csv(OUT / "03_cluster_members.csv")
    integ = pd.read_csv(OUT / "05_integrated.csv")
    name_map = names.set_index("cluster_id")["mechanism_name_ko"].to_dict()
    coherence = names.set_index("cluster_id")["coherence"].to_dict()

    patents_of = {}
    for cid in CLUSTERS:
        g = members[members["cluster_id"] == cid]
        patents_of[cid] = sorted(g["patent_id"].astype(str).unique().tolist())
    all_patents = sorted({gid for ids in patents_of.values() for gid in ids})
    cards = load_cards(all_patents)

    means_of = {}
    traces = []
    for cid in CLUSTERS:
        shown, trace = center_means(cid, members, integ)
        means_of[cid] = shown
        traces.extend(trace)
    pd.DataFrame(traces).to_csv(OUT / f"{PREFIX}_center_means.csv", index=False)

    specs = [
        ("form_factor", FORM, False, f"{PREFIX}_form_factor.csv"),
        ("power_source", POWER, True, f"{PREFIX}_power_source.csv"),
        ("host_dependency", HOST, False, f"{PREFIX}_host_dependency.csv"),
        ("operating_environment", ENV, True, f"{PREFIX}_operating_environment.csv"),
        ("infrastructure_requirements", INFRA, True, f"{PREFIX}_infrastructure_requirements.csv"),
    ]
    tables = {}
    for field, codebook, multi, filename in specs:
        df, cols = build_table(CLUSTERS, name_map, patents_of, means_of, cards, field, codebook, multi)
        keep = ["cluster_id", "mechanism_name_ko", "n_patents", "center_means"] + [code for code, _ in cols]
        df[keep].to_csv(OUT / filename, index=False)
        tables[field] = (df, cols, multi)

    overview_rows = []
    for cid in CLUSTERS:
        rec = {
            "cluster_id": cid,
            "mechanism_name_ko": name_map[cid],
            "coherence": coherence[cid],
            "n_patents": len(patents_of[cid]),
            "patent_ids": "|".join(patents_of[cid]),
            "center_means": means_of[cid].replace("`", ""),
        }
        for field, _, _, _ in specs:
            df, cols, _ = tables[field]
            row = df[df["cluster_id"] == cid].iloc[0]
            for code, _ in cols:
                rec[f"{field}:{code}"] = int(row[code])
        overview_rows.append(rec)
    pd.DataFrame(overview_rows).to_csv(OUT / f"{PREFIX}_card_status.csv", index=False)

    patent_rows = []
    for cid in CLUSTERS:
        for gid in patents_of[cid]:
            card = cards[gid]
            patent_rows.append(
                {
                    "cluster_id": cid,
                    "patent_id": gid,
                    "form_factor": card["form_factor"],
                    "power_source": json.dumps(card["power_source"], ensure_ascii=False),
                    "host_dependency": card["host_dependency"],
                    "operating_environment": json.dumps(card["operating_environment"], ensure_ascii=False),
                    "infrastructure_requirements": json.dumps(card["infrastructure_requirements"], ensure_ascii=False),
                }
            )
    pd.DataFrame(patent_rows).to_csv(OUT / f"{PREFIX}_patent_attributes.csv", index=False)

    multi_power = [gid for gid in all_patents if len(set(cards[gid]["power_source"])) > 1]
    multi_env = [gid for gid in all_patents if len(set(cards[gid]["operating_environment"])) > 1]
    multi_infra = [gid for gid in all_patents if len(set(cards[gid]["infrastructure_requirements"])) > 1]

    form_df, form_cols, _ = tables["form_factor"]
    power_df, power_cols, _ = tables["power_source"]
    host_df, host_cols, _ = tables["host_dependency"]
    env_df, env_cols, _ = tables["operating_environment"]
    infra_df, infra_cols, _ = tables["infrastructure_requirements"]

    unspecified_form = int(form_df["not_specified"].sum()) if "not_specified" in form_df.columns else 0
    form_slots = int(form_df["n_patents"].sum())
    unspecified_power = int(power_df["not_specified"].sum()) if "not_specified" in power_df.columns else 0
    none_infra = int(infra_df["none_stated"].sum()) if "none_stated" in infra_df.columns else 0

    lines = []
    lines.append("## 9. 카드 속성 기술현황")
    lines.append("")
    cluster_bits = ", ".join(f"`{cid}` {name_map[cid]}" for cid in CLUSTERS)
    lines.append(
        "대상은 8절에서 물리적 작동이 비교적 잘 갈린다고 본 군집이다. " + cluster_bits + "."
    )
    lines.append("")
    lines.append(
        "구현 수단은 다시 군집화하지 않았다. 특허 카드에 이미 있는 "
        "`form_factor`(장치 형태), `power_source`(동력원), `host_dependency`(모기계 의존성), "
        "`operating_environment`(작업 환경), `infrastructure_requirements`(필요 인프라)를 그대로 썼다."
    )
    lines.append("")
    lines.append("집계 규칙:")
    lines.append("")
    lines.append("- 관련 특허는 군집 안의 고유 특허 수다. 한 특허가 여러 군집에 있으면 각 군집에서 한 번씩 센다.")
    lines.append(
        "- 대표 구현 수단은 군집 중심에 가까운 action_phrase 3개의 카드 `means`다. "
        "동일 문자열만 빼고, 동의어는 합치지 않았다. 카드가 `not_specified` 또는 `none stated`로 둔 값도 그대로 적었다."
    )
    lines.append("- 장치 형태와 모기계 의존성은 특허당 값 하나다. 열의 합은 관련 특허 수와 같다.")
    lines.append(
        "- 동력원·작업 환경·필요 인프라는 카드가 복수 값을 허용한다. "
        "한 특허가 값마다 해당 열에 1건으로 들어가므로, 열의 합이 관련 특허 수보다 클 수 있다."
    )
    lines.append("- 미명시와 `none_stated`는 빼지 않았다. 이 구간에 한 번도 나오지 않은 허용값은 열에서 생략했다.")
    lines.append("")
    lines.append(
        f"이 군집들에 등장하는 고유 특허는 {len(all_patents)}건이다. "
        f"군집별 관련 특허를 더한 값은 {form_slots}건이다."
    )
    if multi_power:
        lines.append(
            "동력원이 둘 이상인 특허: " + ", ".join(f"`{gid}`" for gid in multi_power) + "."
        )
    if multi_env:
        lines.append(
            "작업 환경이 둘 이상인 특허: " + ", ".join(f"`{gid}`" for gid in multi_env) + "."
        )
    if multi_infra:
        lines.append(
            "필요 인프라가 둘 이상인 특허: " + ", ".join(f"`{gid}`" for gid in multi_infra) + "."
        )
    lines.append("")
    lines.append("### 9.1 장치 형태")
    lines.append("")
    form_legend = ", ".join(f"`{code}` {label}" for code, label in form_cols)
    lines.append("열 이름은 카드 허용값의 한국어 표기다. " + form_legend + ".")
    lines.append("")
    lines.append(markdown_table(form_df, form_cols, means_of))
    lines.append("")
    form_notes = []
    for _, row in form_df.iterrows():
        parts = [f"{label} {int(row[code])}" for code, label in form_cols if int(row[code])]
        form_notes.append(f"`{row['cluster_id']}` {row['mechanism_name_ko']}: " + ", ".join(parts))
    lines.append(
        f"군집별 관련 특허 {form_slots}건 가운데 형태 미명시는 {unspecified_form}건이다. "
        + ". ".join(form_notes)
        + "."
    )
    lines.append("")
    lines.append("### 9.2 동력원")
    lines.append("")
    lines.append("대표 구현 수단은 9.1과 같다.")
    lines.append("")
    lines.append(
        "인력은 장치 형태가 아니라 동력원이다. "
        + ", ".join(f"`{code}` {label}" for code, label in power_cols)
        + "."
    )
    lines.append("")
    lines.append(markdown_table(power_df, power_cols))
    lines.append("")
    power_notes = []
    for _, row in power_df.iterrows():
        parts = [f"{label} {int(row[code])}" for code, label in power_cols if int(row[code])]
        power_notes.append(f"`{row['cluster_id']}`: " + ", ".join(parts))
    lines.append(
        f"동력 미명시 칸의 합은 {unspecified_power}이다. "
        "복수 동력원을 허용하므로 이 합은 고유 특허 수가 아니다. "
        + ". ".join(power_notes)
        + "."
    )
    lines.append("")
    lines.append("### 9.3 모기계 의존성")
    lines.append("")
    lines.append("대표 구현 수단은 9.1과 같다.")
    lines.append("")
    lines.append(
        "`standalone` 독립, `general_attachment` 범용 부착, `specific_platform` 특정 모기계."
    )
    lines.append("")
    lines.append(markdown_table(host_df, host_cols))
    lines.append("")
    host_notes = []
    for _, row in host_df.iterrows():
        parts = [f"{label} {int(row[code])}" for code, label in host_cols if int(row[code])]
        host_notes.append(f"`{row['cluster_id']}` {row['mechanism_name_ko']}: " + ", ".join(parts))
    unspecified_host = int(host_df["not_specified"].sum()) if "not_specified" in host_df.columns else 0
    if unspecified_host:
        lines.append(f"의존성 미명시는 {unspecified_host}건이다. " + ". ".join(host_notes) + ".")
    else:
        lines.append("이 군집들에서는 의존성 미명시가 나오지 않았다. " + ". ".join(host_notes) + ".")
    lines.append("")
    lines.append("### 9.4 작업 환경")
    lines.append("")
    lines.append("대표 구현 수단은 9.1과 같다.")
    lines.append("")
    lines.append(
        ", ".join(f"`{code}` {label}" for code, label in env_cols) + "."
    )
    lines.append("")
    lines.append(markdown_table(env_df, env_cols))
    lines.append("")
    env_notes = []
    for _, row in env_df.iterrows():
        parts = [f"{label} {int(row[code])}" for code, label in env_cols if int(row[code])]
        env_notes.append(f"`{row['cluster_id']}` {row['mechanism_name_ko']}: " + ", ".join(parts))
    lines.append(". ".join(env_notes) + ".")
    lines.append("")
    lines.append("### 9.5 필요 인프라")
    lines.append("")
    lines.append("대표 구현 수단은 9.1과 같다.")
    lines.append("")
    missing_infra = [
        label
        for code, label in INFRA
        if code not in {c for c, _ in infra_cols}
    ]
    infra_sentence = "이 군집들에 나온 값은 " + ", ".join(f"`{code}` {label}" for code, label in infra_cols) + "뿐이다."
    if missing_infra:
        infra_sentence += " " + ", ".join(missing_infra) + "는 나오지 않았다."
    lines.append(infra_sentence)
    lines.append("")
    lines.append(markdown_table(infra_df, infra_cols))
    lines.append("")
    infra_notes = []
    for _, row in infra_df.iterrows():
        parts = [f"{label} {int(row[code])}" for code, label in infra_cols if int(row[code])]
        infra_notes.append(f"`{row['cluster_id']}` {row['mechanism_name_ko']}: " + ", ".join(parts))
    lines.append(
        f"인프라 명시 없음 칸의 합은 {none_infra}이다. " + ". ".join(infra_notes) + "."
    )
    lines.append("")
    lines.append(
        f"산출: `{PREFIX}_card_status.csv`, `{PREFIX}_center_means.csv`, "
        f"`{PREFIX}_patent_attributes.csv`, 그리고 속성표 CSV."
    )
    lines.append("")

    section_path = OUT / f"{PREFIX}_section.md"
    section_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"patents_union={len(all_patents)} cluster_patent_slots={form_slots}")
    print(f"unspecified_form={unspecified_form} unspecified_power_cells={unspecified_power} none_infra_cells={none_infra}")
    print(f"multi_power={multi_power}")
    print(f"multi_env={multi_env}")
    print(f"multi_infra={multi_infra}")
    print(f"wrote {section_path}")


if __name__ == "__main__":
    main()
