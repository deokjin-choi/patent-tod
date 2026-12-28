"""W1 Related 미국 98건 중 Facts·Method C에 연결된 기능만 다시 군집화한다.

선정 규칙은 이전 확인과 같다.
- Facts W1 키 8개의 채택 function_id
- Method C W1 evidence 인용과 카드 기능 인용의 완전 일치, 또는 12자 이상 상호 포함
합집합이 137개가 아니면 중단한다.

임베딩·비교 격자·명명 규칙은 run_w1_evidence_cluster.py 와 같다.
원본 카드·팩트·방법 C는 수정하지 않는다. 미국 특허만 대상으로 한다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster_relevant.py --stage extract
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster_relevant.py --stage cluster
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster_relevant.py --stage select
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster_relevant.py --stage name
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster_relevant.py --stage report
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_w1_evidence_cluster as base
from aggregate_facts import inspect_fact

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
OUT = DATA / "w1_evidence_cluster_relevant"
FIG = OUT / "figures"
REPORT_PATH = ROOT / "01_paper/2026-winter/function-mapping/w1-evidence-cluster-relevant.md"
FIG_PAPER = ROOT / "01_paper/2026-winter/function-mapping/w1-evidence-cluster-relevant-figures"

W1_KEYS = [
    "W1_emerged_weed",
    "W1_seed_only",
    "W1_scrape_soil",
    "W1_cut_root",
    "W1_shoot_only",
    "W1_weed_cut",
    "W1_other_principle",
    "W1_removed",
]
SPAN_MIN = 12
EXPECTED_N = 137

base.OUT = OUT
base.FIG = FIG
base.REPORT_PATH = REPORT_PATH


def facts_path(gid: str, source: str) -> Path:
    folder = base.PILOT if source == "pilot_sample" else base.ENRICH
    return folder / "fulfillment_facts/gemma4_31b-it-q4_K_M" / f"{gid}.json"


def accepted_function_ids(card: dict, facts: dict) -> list[int]:
    found = []
    for key in W1_KEYS:
        info = inspect_fact(card, facts, key)
        if info["status"] != "accepted" or not info["function_id"]:
            continue
        if info["function_id"] not in found:
            found.append(int(info["function_id"]))
    return found


def c_linked_ids(functions: list[dict], evidence: list[dict]) -> list[int]:
    linked = []
    for ev in evidence or []:
        quote = (ev.get("quote") or "").strip()
        if not quote:
            continue
        for fn in functions:
            fid = int(fn.get("id"))
            for item in fn.get("evidence") or []:
                have = (item.get("quote") or "").strip()
                if not have:
                    continue
                hit = quote == have
                if not hit and len(quote) >= SPAN_MIN and quote in have:
                    hit = True
                if not hit and len(have) >= SPAN_MIN and have in quote:
                    hit = True
                if hit and fid not in linked:
                    linked.append(fid)
                    break
    return linked


def extract_relevant() -> pd.DataFrame:
    records = []
    patents = []
    link_rows = []
    for gid, rel, source in base.related_ids():
        card_doc = base.load_json(base.card_path(gid)[0])
        card = card_doc.get("output") or {}
        facts_doc = base.load_json(facts_path(gid, source))
        facts = facts_doc.get("facts") or {}
        cdoc = base.load_json(base.c_path(gid))
        w1 = (cdoc.get("relations") or {}).get("W1") or {}
        functions = card.get("functions") or []
        fact_ids = set(accepted_function_ids(card, facts))
        c_ids = set(c_linked_ids(functions, w1.get("evidence") or []))
        keep = fact_ids | c_ids
        patents.append(
            {
                "patent_id": gid,
                "W1_relation": rel,
                "selection_source": source,
                "form_factor": card.get("form_factor"),
                "power_source": card.get("power_source"),
                "host_dependency": card.get("host_dependency"),
                "W1_object": w1.get("object_match"),
                "W1_action": w1.get("action_match"),
                "W1_outcome": w1.get("outcome_match"),
                "n_functions_all": len(functions),
                "n_functions_kept": len(keep),
            }
        )
        for fn in functions:
            fid_no = int(fn.get("id"))
            if fid_no not in keep:
                continue
            loc, quote = base.quote_text(fn)
            fid = f"{gid}#{fid_no}"
            from_facts = fid_no in fact_ids
            from_c = fid_no in c_ids
            records.append(
                {
                    "patent_id": gid,
                    "function_id": fid,
                    "function_no": fid_no,
                    "verb": fn.get("verb") or "",
                    "object": fn.get("object") or "",
                    "means": fn.get("means") or "",
                    "role": fn.get("role") or "",
                    "evidence.loc": loc,
                    "evidence.quote": quote,
                    "W1_relation": rel,
                    "selection_source": source,
                    "form_factor": card.get("form_factor") or "",
                    "power_source": json.dumps(card.get("power_source") or [], ensure_ascii=False),
                    "host_dependency": card.get("host_dependency") or "",
                    "from_facts": from_facts,
                    "from_method_c": from_c,
                }
            )
            link_rows.append(
                {
                    "patent_id": gid,
                    "function_id": fid,
                    "role": fn.get("role") or "",
                    "from_facts": from_facts,
                    "from_method_c": from_c,
                    "evidence.quote": quote,
                }
            )
    fn = pd.DataFrame(records)
    if len(fn) != EXPECTED_N:
        raise SystemExit(f"관련 기능 수가 {EXPECTED_N}이 아니다: {len(fn)}")
    if fn["patent_id"].nunique() != 96:
        raise SystemExit(f"관련 기능이 있는 특허 수가 96이 아니다: {fn['patent_id'].nunique()}")
    OUT.mkdir(parents=True, exist_ok=True)
    fn.to_csv(OUT / "01_functions.csv", index=False)
    pd.DataFrame(patents).to_csv(OUT / "01_patents.csv", index=False)
    pd.DataFrame(link_rows).to_csv(OUT / "01_function_links.csv", index=False)
    base.stamp(
        f"extract relevant patents={fn['patent_id'].nunique()} functions={len(fn)} "
        f"main={(fn.role=='main').sum()} auxiliary={(fn.role=='auxiliary').sum()}"
    )
    return fn


def compare_without_override(units: pd.DataFrame, vecs: np.ndarray) -> pd.DataFrame:
    sim = vecs @ vecs.T
    rows = []
    best = None
    for method, params in base.candidate_grid():
        labels = base.fit_labels(method, params, vecs, sim)
        stats = base.cluster_stats(labels, sim)
        stab = base.stability_ari(method, params, vecs, labels, sim)
        score = base.score_candidate(stats, stab)
        rec = {
            "method": method,
            "params": base.param_text(method, params),
            **stats,
            "stability_ari": stab,
            "selection_score": score,
        }
        rows.append(rec)
        sil = stats["silhouette"]
        sil_txt = "nan" if sil != sil else f"{sil:.3f}"
        intra = stats["mean_intra_similarity"]
        intra_txt = "nan" if intra != intra else f"{intra:.3f}"
        base.stamp(
            f"compare {method} {rec['params']} k={stats['n_clusters']} "
            f"sil={sil_txt} intra={intra_txt} noise={stats['unclassified']} "
            f"stab={stab:.3f} score={score:.3f}"
        )
        if best is None or score > best["selection_score"]:
            best = rec
    table = pd.DataFrame(rows).sort_values("selection_score", ascending=False)
    table["선정 여부"] = [
        "자동점수 1위" if (r.method == best["method"] and r.params == best["params"]) else ""
        for r in table.itertuples(index=False)
    ]
    table.to_csv(OUT / "03_cluster_method_compare.csv", index=False)
    base.write_json(
        OUT / "03_auto_score_winner.json",
        {"method": best["method"], "params": best["params"], "selection_score": best["selection_score"], **{k: best[k] for k in best if k not in {"method", "params"}}},
    )
    base.stamp(f"auto {best['method']} {best['params']} score={best['selection_score']:.3f}")
    return table


def run_cluster() -> None:
    fn = extract_relevant()
    units = base.clustering_units(fn)
    vecs = base.embed_units(units)
    base.function_embeddings(fn, units, vecs)
    compare_without_override(units, vecs)
    base.stamp("cluster comparison done; selection pending")


def parse_params(method: str, params: str) -> dict:
    if method.startswith("hac"):
        return {"distance_threshold": float(params.split("=", 1)[1])}
    if method == "kmeans":
        return {"k": int(params.split("=", 1)[1])}
    out = {}
    for part in params.split(","):
        key, value = part.strip().split("=")
        out[key] = int(value)
    return out


def run_select(method: str, params: str, reason: str) -> None:
    units = pd.read_csv(OUT / "02_units.csv")
    vecs = np.load(OUT / "02_unit_embeddings.npy")
    sim = vecs @ vecs.T
    parsed = parse_params(method, params)
    labels = base.fit_labels(method, parsed, vecs, sim)
    stats = base.cluster_stats(labels, sim)
    stab = base.stability_ari(method, parsed, vecs, labels, sim)
    auto = base.load_json(OUT / "03_auto_score_winner.json")
    selected = {
        "method": method,
        "params": params,
        **stats,
        "stability_ari": stab,
        "selection_score": base.score_candidate(stats, stab),
        "auto_score_winner": {
            "method": auto["method"],
            "params": auto["params"],
            "selection_score": auto["selection_score"],
        },
        "selection_reason": reason,
    }
    table = pd.read_csv(OUT / "03_cluster_method_compare.csv")
    table["선정 여부"] = [
        "선정" if (r.method == method and r.params == params) else ("자동점수 1위" if (r.method == auto["method"] and r.params == auto["params"] and not (method == auto["method"] and params == auto["params"])) else "")
        for r in table.itertuples(index=False)
    ]
    if method == auto["method"] and params == auto["params"]:
        table["선정 여부"] = ["선정" if (r.method == method and r.params == params) else "" for r in table.itertuples(index=False)]
    table.to_csv(OUT / "03_cluster_method_compare.csv", index=False)
    base.write_json(OUT / "03_selected_method.json", selected)
    unit_clusters, detail, members = base.assign_cluster_ids(units, labels, vecs)
    base.plot_figures(units, vecs, unit_clusters)
    fn = pd.read_csv(OUT / "01_functions.csv")
    params_doc = {
        "date": base.now().isoformat(),
        "n_patents": base.N_PATENTS,
        "n_functions": int(len(fn)),
        "n_units": int(len(units)),
        "function_filter": "Facts W1 accepted function_id union Method C W1 evidence link",
        "expected_functions": EXPECTED_N,
        "embedding_model": base.ST_MODEL,
        "embedding_input": "evidence.quote only",
        "normalize_embeddings": True,
        "similarity": "cosine",
        "duplicate_rule": "same patent_id + identical evidence.quote collapsed for clustering; functions remain linked",
        "selected": selected,
        "gemma_model": base.GEMMA_MODEL,
        "seed": base.SEED,
    }
    base.write_json(OUT / "00_params.json", params_doc)
    base.stamp(f"selected {method} {params} k={stats['n_clusters']} sil={stats['silhouette']:.3f}")


def write_relevant_report() -> None:
    params = base.load_json(OUT / "00_params.json")
    selected = base.load_json(OUT / "03_selected_method.json")
    compare = pd.read_csv(OUT / "03_cluster_method_compare.csv")
    detail = pd.read_csv(OUT / "03_cluster_detail.csv")
    names = pd.read_csv(OUT / "04_gemma_names.csv")
    status = pd.read_csv(OUT / "06_status_by_mechanism.csv")
    means_tbl = pd.read_csv(OUT / "06_means_by_mechanism.csv")
    demand = pd.read_csv(OUT / "06_demand_by_mechanism.csv")
    review = base.load_json(OUT / "06_review.json")
    links = pd.read_csv(OUT / "01_function_links.csv")
    fn = pd.read_csv(OUT / "01_functions.csv")

    # reuse the original writer pieces by temporarily pointing REPORT_PATH,
    # then rewrite the header and add the filter section.
    base.write_report(params, selected, compare, detail, names, status, means_tbl, demand, review, fn)
    text = REPORT_PATH.read_text(encoding="utf-8")
    text = text.replace(
        "# W1 Related 미국 98건 Evidence 군집 기술현황",
        "# W1 Related 미국 98건 관련 기능 Evidence 군집 기술현황",
        1,
    )
    text = text.replace(
        "대상은 W1 Related 미국 특허 98건의 카드 functions 전체다.",
        "대상은 W1 Related 미국 특허 98건에서 Facts와 Method C에 연결된 기능 137개다.",
        1,
    )
    text = text.replace(
        "산출은 `05_data/agri/w1-w3-cpc/w1_evidence_cluster/`에 있다.",
        "산출은 `05_data/agri/w1-w3-cpc/w1_evidence_cluster_relevant/`에 있다.",
        1,
    )
    text = text.replace(
        "대표 Evidence의 기술 일관성을 본 뒤 최종 방법을 바꿨다.",
        "대표 Evidence를 읽은 뒤에도 이 방법을 유지했다.",
        1,
    )
    text = text.replace(
        "- 희소 기술과 이상치는 삭제하지 않았다.",
        "- 희소 기술과 이상치는 삭제하지 않았다.\n"
        f"- 선정 기능 {len(links)}개. Facts 연결 {int(links.from_facts.sum())}개, Method C 연결 {int(links.from_method_c.sum())}개, 양쪽 {int((links.from_facts & links.from_method_c).sum())}개.\n"
        f"- 카드 role은 main {int((fn.role=='main').sum())}개, auxiliary {int((fn.role=='auxiliary').sum())}개다. 보조 기능을 역할만으로 빼지는 않았다.\n"
        "- 선정 규칙: Facts W1 키 8개의 채택 `function_id`와, Method C W1 인용이 카드 기능 인용과 같거나 12자 이상 포함되는 기능의 합집합.",
        1,
    )
    text = text.replace(
        "- 실행 코드: `04_src/weeding_card/run_w1_evidence_cluster.py`",
        "- 실행 코드: `04_src/weeding_card/run_w1_evidence_cluster_relevant.py`",
        1,
    )
    text = text.replace("figures/dendrogram_hac_average.png", "w1-evidence-cluster-relevant-figures/dendrogram_hac_average.png")
    text = text.replace("figures/dendrogram_hac_complete.png", "w1-evidence-cluster-relevant-figures/dendrogram_hac_complete.png")
    # original writer does not embed figure images; add them after the comparison note
    needle = "전체 비교표: `03_cluster_method_compare.csv`."
    figures = (
        needle
        + "\n\n![complete linkage dendrogram](w1-evidence-cluster-relevant-figures/dendrogram_hac_complete.png)\n\n"
        + "![average linkage dendrogram](w1-evidence-cluster-relevant-figures/dendrogram_hac_average.png)\n\n"
        + "![cluster sizes](w1-evidence-cluster-relevant-figures/cluster_sizes.png)\n\n"
        + "![PCA](w1-evidence-cluster-relevant-figures/pca_clusters.png)\n"
    )
    if needle in text and "w1-evidence-cluster-relevant-figures/pca_clusters.png" not in text:
        text = text.replace(needle, figures, 1)
    REPORT_PATH.write_text(text, encoding="utf-8")
    FIG_PAPER.mkdir(parents=True, exist_ok=True)
    for name in (
        "dendrogram_hac_average.png",
        "dendrogram_hac_complete.png",
        "pca_clusters.png",
        "cluster_sizes.png",
    ):
        src = FIG / name
        if src.exists():
            (FIG_PAPER / name).write_bytes(src.read_bytes())
    base.stamp(f"relevant report written {REPORT_PATH}")


def run_report() -> None:
    base.run_report()
    write_relevant_report()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["extract", "cluster", "select", "name", "report"], required=True)
    parser.add_argument("--method", default="")
    parser.add_argument("--params", default="")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    if args.stage == "extract":
        extract_relevant()
    elif args.stage == "cluster":
        run_cluster()
    elif args.stage == "select":
        if not args.method or not args.params or not args.reason:
            raise SystemExit("select 에는 --method --params --reason 이 필요하다")
        run_select(args.method, args.params, args.reason)
    elif args.stage == "name":
        base.run_name()
    elif args.stage == "report":
        run_report()


if __name__ == "__main__":
    main()
