"""A·B·C 판단 전이 행렬과 특허 단위 표를 만든다.

어느 방법이 맞는지 고르지 않는다. 입력은 Mac Studio Gemma Method C 비교표다.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/weeding-patents-detail-2004-2026-simplefamily"
TABLE = DATA / "fulfillment_c/gemma4_31b-it-q4_K_M/table3_patents.tsv"
FULLTEXT = DATA / "fulltext"
CARDS = DATA / "card_v5/gemma4_31b-it-q4_K_M"
FACTS = DATA / "fulfillment_facts/gemma4_31b-it-q4_K_M"
METHOD_A = DATA / "fulfillment_w/gemma4_31b-it-q4_K_M"
METHOD_C = DATA / "fulfillment_c/gemma4_31b-it-q4_K_M"
OUT = ROOT / "01_paper/2026-winter/function-mapping/transition-abc"

TASKS = ("W1", "W2", "W3")
DETAIL = ("Direct", "Substitute", "Partial", "Uncertain", "None")
MERGED = ("Related", "Uncertain", "None")
PAIRS = (("A", "B"), ("A", "C"), ("B", "C"))
RELATED = {"Direct", "Substitute", "Partial"}
LABEL = {
    "direct": "Direct",
    "substitute": "Substitute",
    "partial": "Partial",
    "uncertain": "Uncertain",
    "none": "None",
}


def bucket(label: str) -> str:
    return "Related" if label in RELATED else label


def pct(count: int, denom: int) -> float | None:
    if denom == 0:
        return None
    return 100.0 * count / denom


def fmt(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:.1f}%"


def fmt_pp(value: float | None) -> str:
    if value is None:
        return "N/A"
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.1f}%p"


def load_rows() -> list[dict]:
    with TABLE.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def judgments(rows: list[dict]) -> dict[str, dict[str, dict[str, str]]]:
    out = {task: {} for task in TASKS}
    invalid = []
    for row in rows:
        gid = row["google_id"]
        for task in TASKS:
            triple = {}
            for method in ("A", "B", "C"):
                raw = row[f"{task}_{method}_relation"]
                label = LABEL.get(raw)
                if label is None:
                    invalid.append((gid, task, method, raw))
                    label = raw
                triple[method] = label
            out[task][gid] = triple
    if invalid:
        raise SystemExit(f"유효하지 않은 관계: {invalid[:8]}")
    return out


def matrix(ids: list[str], judged: dict[str, dict[str, str]], src: str, dst: str, labels: tuple[str, ...], merge: bool) -> list[list[int]]:
    index = {label: i for i, label in enumerate(labels)}
    grid = [[0 for _ in labels] for _ in labels]
    for gid in ids:
        left = judged[gid][src]
        right = judged[gid][dst]
        if merge:
            left, right = bucket(left), bucket(right)
        grid[index[left]][index[right]] += 1
    return grid


def margins(grid: list[list[int]]) -> tuple[list[int], list[int], int]:
    rows = [sum(line) for line in grid]
    cols = [sum(grid[r][c] for r in range(len(grid))) for c in range(len(grid[0]))]
    return rows, cols, sum(rows)


def write_matrix_tsv(path: Path, labels: tuple[str, ...], grid: list[list[int]], kind: str) -> None:
    rows, cols, total = margins(grid)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["From / To", *labels, "Total"])
        for i, label in enumerate(labels):
            cells = []
            for j in range(len(labels)):
                if kind == "count":
                    cells.append(str(grid[i][j]))
                elif kind == "overall":
                    cells.append(fmt(pct(grid[i][j], total)))
                else:
                    cells.append(fmt(pct(grid[i][j], rows[i])))
            total_cell = str(rows[i]) if kind == "count" else fmt(pct(rows[i], total if kind == "overall" else rows[i]))
            writer.writerow([label, *cells, total_cell])
        if kind == "count":
            writer.writerow(["Total", *cols, total])
        elif kind == "overall":
            writer.writerow(["Total", *[fmt(pct(c, total)) for c in cols], fmt(pct(total, total))])
        else:
            writer.writerow(["Total", *["" for _ in labels], ""])


def markdown_table(labels: tuple[str, ...], grid: list[list[int]], kind: str) -> str:
    rows, cols, total = margins(grid)
    head = "| From / To | " + " | ".join(labels) + " | Total |"
    sep = "|---|" + "|".join("---:" for _ in labels) + "|---:|"
    body = []
    for i, label in enumerate(labels):
        cells = []
        for j in range(len(labels)):
            if kind == "count":
                cells.append(f"{grid[i][j]:,}")
            elif kind == "overall":
                cells.append(fmt(pct(grid[i][j], total)))
            else:
                cells.append(fmt(pct(grid[i][j], rows[i])))
        if kind == "count":
            end = f"{rows[i]:,}"
        elif kind == "overall":
            end = fmt(pct(rows[i], total))
        else:
            end = fmt(pct(rows[i], rows[i]))
        body.append("| " + label + " | " + " | ".join(cells) + f" | {end} |")
    if kind == "count":
        tail = "| Total | " + " | ".join(f"{c:,}" for c in cols) + f" | {total:,} |"
    elif kind == "overall":
        tail = "| Total | " + " | ".join(fmt(pct(c, total)) for c in cols) + " | 100.0% |"
    else:
        tail = "| Total | " + " | ".join("" for _ in labels) + " | |"
    return "\n".join([head, sep, *body, tail])


def metrics_for(grid_detail: list[list[int]], grid_merged: list[list[int]]) -> dict:
    d_index = {label: i for i, label in enumerate(DETAIL)}
    m_index = {label: i for i, label in enumerate(MERGED)}
    d_rows, d_cols, total = margins(grid_detail)
    m_rows, m_cols, _ = margins(grid_merged)
    same_detail = sum(grid_detail[i][i] for i in range(5))
    same_merged = sum(grid_merged[i][i] for i in range(3))
    unc_src = m_rows[m_index["Uncertain"]]
    unc_to_rel = grid_merged[m_index["Uncertain"]][m_index["Related"]]
    unc_to_none = grid_merged[m_index["Uncertain"]][m_index["None"]]
    unc_to_decided = unc_to_rel + unc_to_none
    decided_src = m_rows[m_index["Related"]] + m_rows[m_index["None"]]
    decided_to_unc = (
        grid_merged[m_index["Related"]][m_index["Uncertain"]]
        + grid_merged[m_index["None"]][m_index["Uncertain"]]
    )
    none_src = m_rows[m_index["None"]]
    none_to_rel = grid_merged[m_index["None"]][m_index["Related"]]
    rel_src = m_rows[m_index["Related"]]
    rel_to_none = grid_merged[m_index["Related"]][m_index["None"]]
    src_unc_share = pct(unc_src, total)
    dst_unc_share = pct(m_cols[m_index["Uncertain"]], total)
    src_rel_share = pct(rel_src, total)
    dst_rel_share = pct(m_cols[m_index["Related"]], total)
    src_none_share = pct(none_src, total)
    dst_none_share = pct(m_cols[m_index["None"]], total)
    src_decidable = None if src_unc_share is None else 100.0 - src_unc_share
    dst_decidable = None if dst_unc_share is None else 100.0 - dst_unc_share
    return {
        "detail_agree": pct(same_detail, total),
        "merged_agree": pct(same_merged, total),
        "unc_resolved": pct(unc_to_decided, unc_src),
        "unc_created": pct(decided_to_unc, decided_src),
        "unc_to_related": pct(unc_to_rel, unc_src),
        "unc_to_none": pct(unc_to_none, unc_src),
        "none_to_related": pct(none_to_rel, none_src),
        "related_to_none": pct(rel_to_none, rel_src),
        "src_decidable": src_decidable,
        "dst_decidable": dst_decidable,
        "decidable_change": None if src_decidable is None or dst_decidable is None else dst_decidable - src_decidable,
        "related_change": None if src_rel_share is None or dst_rel_share is None else dst_rel_share - src_rel_share,
        "none_change": None if src_none_share is None or dst_none_share is None else dst_none_share - src_none_share,
        "counts": {
            "unc_to_related": unc_to_rel,
            "unc_to_none": unc_to_none,
            "none_to_related": none_to_rel,
            "related_to_none": rel_to_none,
            "unc_src": unc_src,
            "none_src": none_src,
            "rel_src": rel_src,
            "decided_src": decided_src,
        },
        "src_counts": dict(zip(DETAIL, d_rows)),
        "dst_counts": dict(zip(DETAIL, d_cols)),
    }


def draw(path: Path, labels: tuple[str, ...], grid: list[list[int]], kind: str, title: str, vmax: float) -> None:
    rows, _, total = margins(grid)
    values = np.zeros((len(labels), len(labels)))
    mask = np.zeros_like(values, dtype=bool)
    annot = [["" for _ in labels] for _ in labels]
    for i in range(len(labels)):
        for j in range(len(labels)):
            if kind == "count":
                values[i, j] = grid[i][j]
                annot[i][j] = f"{grid[i][j]:,}"
            elif kind == "overall":
                value = pct(grid[i][j], total)
                values[i, j] = 0 if value is None else value
                annot[i][j] = fmt(value)
            else:
                value = pct(grid[i][j], rows[i])
                if value is None:
                    mask[i, j] = True
                    annot[i][j] = "N/A"
                else:
                    values[i, j] = value
                    annot[i][j] = fmt(value)
    fig, ax = plt.subplots(figsize=(7.2, 5.8))
    shown = np.ma.array(values, mask=mask)
    image = ax.imshow(shown, cmap="Blues", vmin=0, vmax=vmax)
    ax.set_xticks(range(len(labels)), labels, rotation=30, ha="right")
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xlabel("Arrival judgment")
    ax.set_ylabel("Departure judgment")
    ax.set_title(title)
    for i in range(len(labels)):
        for j in range(len(labels)):
            if mask[i, j]:
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, color="#e6e6e6"))
            color = "white" if (not mask[i, j] and vmax and values[i, j] > vmax * 0.55) else "black"
            ax.text(j, i, annot[i][j], ha="center", va="center", color=color, fontsize=8)
    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def rel_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def write_patents(rows: list[dict]) -> dict:
    missing_fulltext = 0
    out_path = OUT / "patent_transitions.csv"
    fields = [
        "patent_id",
        "task",
        "A",
        "B",
        "C",
        "A_to_B",
        "A_to_B_integrated",
        "A_to_C",
        "A_to_C_integrated",
        "B_to_C",
        "B_to_C_integrated",
        "title",
        "abstract",
        "card_phrase",
        "fulltext_path",
        "card_path",
        "facts_path",
        "method_a_path",
        "method_b_path",
        "method_c_path",
    ]
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            gid = row["google_id"]
            full = FULLTEXT / f"{gid}.json"
            title = abstract = ""
            full_rel = ""
            if full.exists():
                doc = json.loads(full.read_text(encoding="utf-8"))
                title = doc.get("title") or ""
                abstract = doc.get("abstract") or ""
                full_rel = rel_path(full)
            else:
                missing_fulltext += 1
            card = CARDS / f"{gid}.json"
            facts = FACTS / f"{gid}.json"
            method_a = METHOD_A / f"{gid}.json"
            method_c = METHOD_C / f"{gid}.json"
            for task in TASKS:
                a = LABEL[row[f"{task}_A_relation"]]
                b = LABEL[row[f"{task}_B_relation"]]
                c = LABEL[row[f"{task}_C_relation"]]
                writer.writerow({
                    "patent_id": gid,
                    "task": task,
                    "A": a,
                    "B": b,
                    "C": c,
                    "A_to_B": f"{a} → {b}",
                    "A_to_B_integrated": f"{bucket(a)} → {bucket(b)}",
                    "A_to_C": f"{a} → {c}",
                    "A_to_C_integrated": f"{bucket(a)} → {bucket(c)}",
                    "B_to_C": f"{b} → {c}",
                    "B_to_C_integrated": f"{bucket(b)} → {bucket(c)}",
                    "title": title,
                    "abstract": abstract,
                    "card_phrase": row.get("phrase") or "",
                    "fulltext_path": full_rel,
                    "card_path": rel_path(card) if card.exists() else "",
                    "facts_path": rel_path(facts) if facts.exists() else "",
                    "method_a_path": rel_path(method_a) if method_a.exists() else "",
                    "method_b_path": rel_path(facts) if facts.exists() else "",
                    "method_c_path": rel_path(method_c) if method_c.exists() else "",
                })
    return {"rows": len(rows) * 3, "missing_fulltext": missing_fulltext}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "matrices").mkdir(exist_ok=True)
    (OUT / "heatmaps").mkdir(exist_ok=True)
    rows = load_rows()
    ids = [row["google_id"] for row in rows]
    dupes = [gid for gid, n in Counter(ids).items() if n > 1]
    if dupes or len(ids) != 3328:
        raise SystemExit(f"특허 수 이상: n={len(ids)} 중복={dupes[:5]}")
    judged = judgments(rows)
    stored = {}
    checks = []
    for task in TASKS:
        for src, dst in PAIRS:
            key = f"{task}_{src}_to_{dst}"
            detail = matrix(ids, judged[task], src, dst, DETAIL, False)
            merged = matrix(ids, judged[task], src, dst, MERGED, True)
            d_rows, d_cols, d_total = margins(detail)
            m_rows, m_cols, m_total = margins(merged)
            if d_total != 3328 or m_total != 3328:
                raise SystemExit(f"{key} 합계가 3328이 아니다")
            if m_rows != collapsed_rows(detail) or m_cols != collapsed_cols(detail):
                raise SystemExit(f"{key} 통합 합이 상세 합과 다르다")
            checks.append({
                "key": key,
                "src_detail": dict(zip(DETAIL, d_rows)),
                "dst_detail": dict(zip(DETAIL, d_cols)),
                "src_merged": dict(zip(MERGED, m_rows)),
                "dst_merged": dict(zip(MERGED, m_cols)),
            })
            stored[key] = {"detail": detail, "merged": merged, "metrics": metrics_for(detail, merged)}
            for kind in ("count", "overall", "row"):
                write_matrix_tsv(OUT / "matrices" / f"{key}_detail_{kind}.tsv", DETAIL, detail, kind)
                write_matrix_tsv(OUT / "matrices" / f"{key}_merged_{kind}.tsv", MERGED, merged, kind)

    scales = {name: 0.0 for name in ("detail_count", "detail_overall", "detail_row", "merged_count", "merged_overall", "merged_row")}
    for item in stored.values():
        for family, grid, labels in (("detail", item["detail"], DETAIL), ("merged", item["merged"], MERGED)):
            row_totals, _, total = margins(grid)
            for i in range(len(labels)):
                for j in range(len(labels)):
                    scales[f"{family}_count"] = max(scales[f"{family}_count"], grid[i][j])
                    overall = pct(grid[i][j], total) or 0
                    scales[f"{family}_overall"] = max(scales[f"{family}_overall"], overall)
                    row_value = pct(grid[i][j], row_totals[i])
                    if row_value is not None:
                        scales[f"{family}_row"] = max(scales[f"{family}_row"], row_value)
    for key, item in stored.items():
        task, rest = key.split("_", 1)
        title_pair = rest.replace("_to_", " → ").replace("_", " ")
        draw(OUT / "heatmaps" / f"{key}_detail_count.png", DETAIL, item["detail"], "count", f"{task} {title_pair} detail count", scales["detail_count"])
        draw(OUT / "heatmaps" / f"{key}_detail_overall.png", DETAIL, item["detail"], "overall", f"{task} {title_pair} detail share of 3328", scales["detail_overall"])
        draw(OUT / "heatmaps" / f"{key}_detail_row.png", DETAIL, item["detail"], "row", f"{task} {title_pair} detail row share", scales["detail_row"])
        draw(OUT / "heatmaps" / f"{key}_merged_count.png", MERGED, item["merged"], "count", f"{task} {title_pair} merged count", scales["merged_count"])
        draw(OUT / "heatmaps" / f"{key}_merged_overall.png", MERGED, item["merged"], "overall", f"{task} {title_pair} merged share of 3328", scales["merged_overall"])
        draw(OUT / "heatmaps" / f"{key}_merged_row.png", MERGED, item["merged"], "row", f"{task} {title_pair} merged row share", scales["merged_row"])

    patent_info = write_patents(rows)
    payload = {
        "n": 3328,
        "duplicate_ids": dupes,
        "invalid_relations": 0,
        "patent_csv_rows": patent_info["rows"],
        "missing_fulltext": patent_info["missing_fulltext"],
        "scales": scales,
        "checks": checks,
        "results": {
            key: {
                "detail": item["detail"],
                "merged": item["merged"],
                "metrics": item["metrics"],
            }
            for key, item in stored.items()
        },
    }
    (OUT / "transition_payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "n": 3328,
        "missing_fulltext": patent_info["missing_fulltext"],
        "scales": scales,
        "metrics": {key: item["metrics"] for key, item in stored.items()},
    }, ensure_ascii=False, indent=1))


def collapsed_rows(detail: list[list[int]]) -> list[int]:
    related = sum(sum(detail[i]) for i in range(3))
    return [related, sum(detail[3]), sum(detail[4])]


def collapsed_cols(detail: list[list[int]]) -> list[int]:
    related = sum(detail[i][j] for i in range(5) for j in range(3))
    uncertain = sum(detail[i][3] for i in range(5))
    none = sum(detail[i][4] for i in range(5))
    return [related, uncertain, none]


PAIR_MEANING = {
    "A_to_B": "LLM 직접 판단에서 규칙 기반 판단으로 바꾼 변화",
    "A_to_C": "LLM 직접 판단에서 카드와 사실을 함께 읽은 판단으로 바꾼 변화",
    "B_to_C": "같은 관계 규칙을 유지한 채, 칸을 채우는 단계를 사실 규칙에서 모델 판단으로 바꾼 변화",
}


def write_report() -> None:
    payload = json.loads((OUT / "transition_payload.json").read_text(encoding="utf-8"))
    results = payload["results"]
    lines = [
        "# TOD 특허 매핑 방법별 판단 전이 분석",
        "",
        "공통 3,328건에 대해 A, B, C가 W1, W2, W3에 붙인 관계가 어디로 옮겼는지를 집계했다. 분포만으로는 같은 특허의 판단이 바뀌었는지 알 수 없어서, 특허 ID를 맞춰 전이 행렬을 만들었다.",
        "",
        "A는 Gemma가 카드만 보고 대상·행위·결과를 채운 뒤 같은 규칙이 관계를 붙인 결과다. B는 Gemma가 뽑은 사실 중 인용문이 확인된 것만 Python이 칸에 넣은 결과다. C는 같은 Gemma가 카드와 그 사실을 함께 읽고 칸을 채운 뒤 같은 규칙이 관계를 붙인 결과다. 로컬 Mistral 992건은 이 집계에 넣지 않았다. 사실 추출 3,331건 중 출력이 길이 제한에 걸린 3건은 C가 없어 빠졌다.",
        "",
        "Uncertain은 관련 여부를 정하지 못한 상태이고, None은 관련 없음으로 정한 상태다. 둘을 한 칸으로 묶지 않는다. Related는 Direct, Substitute, Partial을 합친 이름이다. 판단 가능률이 오르거나 Related가 늘어난 것을 정확도 향상으로 읽지 않는다. 어느 방법이 맞는지 여기서 고르지 않는다.",
        "",
        "## 데이터 확인",
        "",
        f"- 특허 {payload['n']:,}건, 중복 {len(payload['duplicate_ids'])}건, 유효하지 않은 관계 {payload['invalid_relations']}건.",
        f"- 원문 제목과 초록이 없는 특허 {payload['missing_fulltext']}건. 특허 단위 표는 {payload['patent_csv_rows']:,}행(특허 × 작업)이다.",
        "- 관계 순서는 Direct, Substitute, Partial, Uncertain, None으로 고정했다. 출발 건수가 0인 행의 비율은 N/A다.",
        "- 각 행렬의 행 합은 출발 방법의 분포와 같고, 열 합은 도착 방법의 분포와 같다. 상세 행렬을 Related로 접은 행·열 합은 통합 행렬과 같다.",
        "",
        "## 핵심 비교 지표",
        "",
        "비율은 전체 3,328건 또는 표에 적은 출발 건수를 분모로 한다. 변화량은 도착 비율에서 출발 비율을 뺀 값이다.",
        "",
        "| 작업 | 비교 | 상세 일치 | 통합 일치 | 불명 해소 | 불명→관련 | 불명→비관련 | 불명 발생 | 비관련→관련 | 관련 배제 | 판단 가능률 변화 | 관련 비율 변화 | 비관련 비율 변화 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for task in TASKS:
        for src, dst in PAIRS:
            key = f"{task}_{src}_to_{dst}"
            m = results[key]["metrics"]
            lines.append(
                "| {task} | {src} → {dst} | {da} | {ma} | {ur} | {utr} | {utn} | {uc} | {nr} | {rn} | {dc} | {rc} | {nc} |".format(
                    task=task,
                    src=src,
                    dst=dst,
                    da=fmt(m["detail_agree"]),
                    ma=fmt(m["merged_agree"]),
                    ur=fmt(m["unc_resolved"]),
                    utr=fmt(m["unc_to_related"]),
                    utn=fmt(m["unc_to_none"]),
                    uc=fmt(m["unc_created"]),
                    nr=fmt(m["none_to_related"]),
                    rn=fmt(m["related_to_none"]),
                    dc=fmt_pp(m["decidable_change"]),
                    rc=fmt_pp(m["related_change"]),
                    nc=fmt_pp(m["none_change"]),
                )
            )
    lines += [
        "",
        "불명 해소는 출발 Uncertain 가운데 Related 또는 None으로 간 비율이다. 불명 발생은 출발 Related와 None 가운데 Uncertain으로 간 비율이다. 비관련→관련은 출발 None 가운데 Related로 간 비율이고, 관련 배제는 출발 Related 가운데 None으로 간 비율이다.",
        "",
        "## 네 가지 전이의 건수",
        "",
        "| 작업 | 비교 | Uncertain → Related | Uncertain → None | None → Related | Related → None |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for task in TASKS:
        for src, dst in PAIRS:
            key = f"{task}_{src}_to_{dst}"
            c = results[key]["metrics"]["counts"]
            lines.append(
                f"| {task} | {src} → {dst} | {c['unc_to_related']:,} / {c['unc_src']:,} | {c['unc_to_none']:,} / {c['unc_src']:,} | {c['none_to_related']:,} / {c['none_src']:,} | {c['related_to_none']:,} / {c['rel_src']:,} |"
            )
    lines += [
        "",
        "W2와 W3에서 B의 None은 0건이다. 그 두 비교의 None → Related 분모는 0이므로 비율은 N/A다.",
        "",
        "## 판단이 어디로 움직였는가",
        "",
        "### W1",
        "",
        "A → B에서는 이미 내려진 판단이 Uncertain으로 돌아간다. 출발 Related와 None의 77.2%가 Uncertain이 되고, 판단 가능률은 52.3%p 준다. Uncertain → None은 0건이다. B는 비관련이라고 거의 말하지 않는다. Related → None도 0건이고, None → Related는 1,175건 중 51건이다.",
        "",
        "A → C의 상세 일치는 55.9%, 통합 일치는 76.2%다. 판단 가능률은 0.2%p만 변한다. 바뀐 자리는 Uncertain의 해소가 아니라 None과 Related 사이다. None 1,175건 중 139건이 Related가 되고, Related 1,181건 중 None이 된 것은 9건이다. 출발 Uncertain 972건 중 Related는 286건, None은 39건이다. 상세 칸에서는 A의 Direct 631건 중 541건이 C의 Partial이 된다. C가 Related를 더 많이 준 폭 +10.6%p는 Direct가 늘어난 결과가 아니다.",
        "",
        "B → C에서는 B의 Uncertain 2,714건 중 953건이 Related, 806건이 None이 된다. 해소는 관련과 비관련 양쪽으로 갈린다. B의 None 22건에서 Related로 간 특허는 0건이다.",
        "",
        "### W2",
        "",
        "A → C의 상세 일치는 83.8%다. 가장 큰 칸은 None → None 2,658건이다. 출발 Uncertain 267건 중 None은 107건, Related는 33건이다. None 3,038건 중 Related로 간 것은 23건이다. 관련 비율 변화는 +1.5%p다.",
        "",
        "A → B는 그 None을 Uncertain으로 바꾼다. 상세 일치는 6.7%이고, 비관련 비율은 91.3%p 준다. None → Related는 182건으로, A가 None이던 특허의 6.0%다. Related → None은 0건이다.",
        "",
        "B → C는 B의 Uncertain 3,087건 중 2,615건을 None으로, 10건을 Related로 보낸다. B가 Related로 본 241건 중 151건은 C에서 None이다. B의 None이 0건이라 None → Related는 계산하지 않는다. 판단 가능률 +78.1%p의 거의 전부는 None의 증가다. 관련 비율은 5.0%p 준다.",
        "",
        "### W3",
        "",
        "A → B의 상세 일치 63.2%는 Uncertain이 Uncertain으로 남는 칸이 크다. 출발 Uncertain 2,077건 중 Related로 해소된 것은 2건이고 None으로 해소된 것은 0건이다. None → Related와 Related → None도 0건이다. A의 None과 Related가 B에서 Uncertain으로 들어간다.",
        "",
        "A → C에서는 출발 Uncertain 2,077건 중 1,028건이 None, 12건이 Related가 된다. None → Related는 2건이다. Related → None은 14건으로, 출발 Related 289건의 4.8%다. 판단 가능률은 22.8%p 오르고, 비관련 비율은 29.4%p 오르며, 관련 비율은 6.6%p 준다.",
        "",
        "B → C에서는 Uncertain 3,298건 중 1,939건이 None, 40건이 Related가 된다. B의 Related 30건이 None이 된 경우는 0건이다. 판단 가능률 +59.5%p는 None +58.3%p와 Related +1.2%p로 나뉜다.",
        "",
        "## 결과물",
        "",
        "- 상세·통합 행렬의 건수, 전체 기준 비율, 행 기준 비율: `matrices/`",
        "- 히트맵 54장. 건수, 전체 비율, 행 비율은 각각 같은 색 범위를 쓴다: `heatmaps/`",
        "- 특허 단위 전이와 원문·카드·사실·방법별 JSON 경로: `patent_transitions.csv`",
        "",
        "정성 검증용 표본은 뽑지 않았다.",
        "",
        "## 부록. 전이 행렬",
        "",
    ]
    kind_title = {"count": "건수", "overall": "전체 기준 비율", "row": "행 기준 비율"}
    for task in TASKS:
        for src, dst in PAIRS:
            key = f"{task}_{src}_to_{dst}"
            pair = f"{src}_to_{dst}"
            lines.append(f"### {task} {src} → {dst}")
            lines.append("")
            lines.append(PAIR_MEANING[pair])
            lines.append("")
            for family, labels in (("detail", DETAIL), ("merged", MERGED)):
                heading = "상세 5×5" if family == "detail" else "통합 3×3"
                grid = results[key][family]
                for kind in ("count", "overall", "row"):
                    lines.append(f"#### {heading} {kind_title[kind]}")
                    lines.append("")
                    lines.append(markdown_table(labels, grid, kind))
                    lines.append("")
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(OUT / "report.md")


if __name__ == "__main__":
    if "--report-only" in sys.argv:
        write_report()
    else:
        main()
        write_report()
