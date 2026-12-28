"""W1 Related 미국 98건 Evidence 군집분석.

카드 functions의 evidence.quote만 임베딩한다. verb/object/means/W1_relation은
임베딩 입력에 넣지 않는다. 원본 카드·팩트·방법 C는 수정하지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster.py
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster.py --stage cluster
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster.py --stage name
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_evidence_cluster.py --stage report
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from jsonschema import Draft202012Validator
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import HDBSCAN, AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
PILOT = DATA / "pilot_sample"
ENRICH = DATA / "w2_enrichment"
OUT = DATA / "w1_evidence_cluster"
FIG = OUT / "figures"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "w2_cluster_mechanism_name.md"
REPORT_PATH = ROOT / "01_paper/2026-winter/function-mapping/w1-evidence-cluster.md"

ST_MODEL = "sentence-transformers/all-mpnet-base-v2"
OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
GEMMA_MODEL = "gemma4:31b-it-q4_K_M"
KST = timezone(timedelta(hours=9))
SEED = 42
RELATED = {"direct", "substitute", "partial"}
N_PATENTS = 98
# 점수만으로는 K-means k=8이 앞서지만, 대표 Evidence가 조향·구동과 매몰을 섞는다.
# 기술 일관성을 본 뒤 계층적 complete linkage, 거리 임계값 0.75를 최종 선정한다.
FINAL_METHOD = "hac_complete"
FINAL_PARAMS = {"distance_threshold": 0.75}

NAME_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "cluster_id",
        "mechanism_name_en",
        "mechanism_name_ko",
        "mechanism_description_ko",
        "supporting_function_ids",
        "coherence",
    ],
    "properties": {
        "cluster_id": {"type": "string"},
        "mechanism_name_en": {"type": "string"},
        "mechanism_name_ko": {"type": "string"},
        "mechanism_description_ko": {"type": "string"},
        "supporting_function_ids": {"type": "array", "items": {"type": "string"}},
        "coherence": {"type": "string", "enum": ["high", "medium", "low"]},
    },
}


def now() -> datetime:
    return datetime.now(KST)


def stamp(msg: str) -> None:
    line = f"{now().strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "progress.txt").open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def card_path(gid: str) -> tuple[Path, str]:
    for base, source in ((PILOT, "pilot_sample"), (ENRICH, "w2_enrichment")):
        path = base / "card_v5/gemma4_31b-it-q4_K_M" / f"{gid}.json"
        if path.exists():
            return path, source
    raise FileNotFoundError(gid)


def c_path(gid: str) -> Path:
    for base in (PILOT, ENRICH):
        path = base / "fulfillment_c/gemma4_31b-it-q4_K_M" / f"{gid}.json"
        if path.exists():
            return path
    raise FileNotFoundError(gid)


def related_ids() -> list[tuple[str, str, str]]:
    rows = []
    for base, source in ((PILOT, "pilot_sample"), (ENRICH, "w2_enrichment")):
        with (base / "pilot_c_map.csv").open(encoding="utf-8") as f:
            for rec in csv.DictReader(f):
                gid = rec["google_id"]
                rel = rec["W1_relation"]
                if rel in RELATED and gid.startswith("US"):
                    rows.append((gid, rel, source))
    rows.sort(key=lambda x: x[0])
    if len(rows) != N_PATENTS:
        raise SystemExit(f"W1 Related 미국 건수가 98이 아니다: {len(rows)}")
    return rows


def quote_text(fn: dict) -> tuple[str, str]:
    evs = fn.get("evidence") or []
    if not evs:
        return "", ""
    loc = " | ".join((ev.get("loc") or "").strip() for ev in evs)
    quote = " ".join((ev.get("quote") or "").strip() for ev in evs).strip()
    return loc, quote


def extract_functions() -> pd.DataFrame:
    records = []
    patents = []
    for gid, rel, source in related_ids():
        card = load_json(card_path(gid)[0])
        cdoc = load_json(c_path(gid))
        out = card.get("output") or {}
        w2 = ((cdoc.get("relations") or {}).get("W1") or {})
        patents.append(
            {
                "patent_id": gid,
                "W1_relation": rel,
                "selection_source": source,
                "form_factor": out.get("form_factor"),
                "power_source": out.get("power_source"),
                "host_dependency": out.get("host_dependency"),
                "W1_object": w2.get("object_match"),
                "W1_action": w2.get("action_match"),
                "W1_outcome": w2.get("outcome_match"),
            }
        )
        for fn in out.get("functions") or []:
            loc, quote = quote_text(fn)
            fid = f"{gid}#{fn.get('id')}"
            records.append(
                {
                    "patent_id": gid,
                    "function_id": fid,
                    "function_no": fn.get("id"),
                    "verb": fn.get("verb") or "",
                    "object": fn.get("object") or "",
                    "means": fn.get("means") or "",
                    "role": fn.get("role") or "",
                    "evidence.loc": loc,
                    "evidence.quote": quote,
                    "W1_relation": rel,
                    "selection_source": source,
                    "form_factor": out.get("form_factor") or "",
                    "power_source": json.dumps(out.get("power_source") or [], ensure_ascii=False),
                    "host_dependency": out.get("host_dependency") or "",
                }
            )
    fn = pd.DataFrame(records)
    pt = pd.DataFrame(patents)
    OUT.mkdir(parents=True, exist_ok=True)
    fn.to_csv(OUT / "01_functions.csv", index=False)
    pt.to_csv(OUT / "01_patents.csv", index=False)
    stamp(f"extract patents={len(pt)} functions={len(fn)} unique_quotes={fn['evidence.quote'].nunique()}")
    return fn


def clustering_units(fn: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (pid, quote), g in fn.groupby(["patent_id", "evidence.quote"], sort=False):
        rows.append(
            {
                "unit_id": f"U{len(rows)+1:03d}",
                "patent_id": pid,
                "evidence.quote": quote,
                "n_functions": int(len(g)),
                "function_ids": "|".join(g["function_id"].tolist()),
                "W1_relation": g["W1_relation"].iloc[0],
            }
        )
    units = pd.DataFrame(rows)
    units.to_csv(OUT / "02_units.csv", index=False)
    stamp(f"units={len(units)} collapsed_duplicate_functions={int((units['n_functions']>1).sum())}")
    return units


def embed_units(units: pd.DataFrame) -> np.ndarray:
    from sentence_transformers import SentenceTransformer
    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer(ST_MODEL, device=device, local_files_only=True)
    vecs = model.encode(
        units["evidence.quote"].tolist(),
        batch_size=32,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True,
    )
    vecs = np.asarray(vecs, dtype=np.float32)
    np.save(OUT / "02_unit_embeddings.npy", vecs)
    stamp(f"embed model={ST_MODEL} device={device} shape={vecs.shape}")
    return vecs


def function_embeddings(fn: pd.DataFrame, units: pd.DataFrame, unit_vecs: np.ndarray) -> np.ndarray:
    key_to_idx = {(pid, quote): i for i, (pid, quote) in enumerate(zip(units["patent_id"], units["evidence.quote"]))}
    idx = [key_to_idx[(pid, quote)] for pid, quote in zip(fn["patent_id"], fn["evidence.quote"])]
    fn_vecs = unit_vecs[idx]
    np.save(OUT / "02_function_embeddings.npy", fn_vecs)
    sim = fn_vecs @ fn_vecs.T
    np.save(OUT / "02_function_similarity.npy", sim.astype(np.float32))
    rows = []
    ids = fn["function_id"].tolist()
    quotes = fn["evidence.quote"].tolist()
    patents = fn["patent_id"].tolist()
    for i, fid in enumerate(ids):
        order = np.argsort(-sim[i])
        picked = []
        for j in order:
            if j == i:
                continue
            picked.append(
                {
                    "rank": len(picked) + 1,
                    "function_id": fid,
                    "neighbor_function_id": ids[j],
                    "neighbor_patent_id": patents[j],
                    "neighbor_quote": quotes[j],
                    "cosine": round(float(sim[i, j]), 6),
                }
            )
            if len(picked) == 5:
                break
        rows.extend(picked)
    pd.DataFrame(rows).to_csv(OUT / "02_function_neighbors_top5.csv", index=False)
    stamp("saved function embeddings, similarity, top5 neighbors")
    return fn_vecs


def intra_mean_similarity(sim: np.ndarray, labels: np.ndarray) -> float:
    vals = []
    for lab in sorted(set(labels.tolist())):
        if lab < 0:
            continue
        idx = np.where(labels == lab)[0]
        if len(idx) < 2:
            continue
        block = sim[np.ix_(idx, idx)]
        tri = block[np.triu_indices(len(idx), k=1)]
        vals.append(float(tri.mean()))
    return float(np.mean(vals)) if vals else float("nan")


def cluster_stats(labels: np.ndarray, sim: np.ndarray) -> dict:
    labels = np.asarray(labels)
    n = len(labels)
    noise = int(np.sum(labels < 0))
    assigned = labels[labels >= 0]
    counts = Counter(assigned.tolist())
    n_clusters = len(counts)
    sizes = list(counts.values())
    singletons = int(sum(1 for s in sizes if s == 1))
    sil = float("nan")
    mask = labels >= 0
    if n_clusters >= 2 and mask.sum() > n_clusters:
        try:
            dist = 1.0 - sim[np.ix_(mask, mask)]
            np.fill_diagonal(dist, 0.0)
            dist = np.clip(dist, 0.0, None)
            sil = float(silhouette_score(dist, labels[mask], metric="precomputed"))
        except Exception:
            sil = float("nan")
    return {
        "n_clusters": n_clusters,
        "silhouette": sil,
        "mean_intra_similarity": intra_mean_similarity(sim, labels),
        "unclassified": noise,
        "singleton_clusters": singletons,
        "singleton_units": singletons,
        "max_cluster_size": max(sizes) if sizes else 0,
        "min_cluster_size": min(sizes) if sizes else 0,
        "median_cluster_size": float(np.median(sizes)) if sizes else 0,
        "assigned_units": int(mask.sum()),
        "n_units": n,
    }


def relabel(labels: np.ndarray) -> np.ndarray:
    labels = np.asarray(labels)
    mapping = {}
    next_id = 0
    out = np.full_like(labels, -1)
    for lab in labels:
        if lab < 0:
            continue
        if lab not in mapping:
            mapping[lab] = next_id
            next_id += 1
        out[np.where(labels == lab)[0][0]]  # keep shape
    out = np.array([mapping.get(int(x), -1) for x in labels], dtype=int)
    return out


def fit_labels(method: str, params: dict, vecs: np.ndarray, sim: np.ndarray) -> np.ndarray:
    if method == "hac_average":
        model = AgglomerativeClustering(
            n_clusters=None,
            metric="cosine",
            linkage="average",
            distance_threshold=params["distance_threshold"],
        )
        return relabel(model.fit_predict(vecs))
    if method == "hac_complete":
        model = AgglomerativeClustering(
            n_clusters=None,
            metric="cosine",
            linkage="complete",
            distance_threshold=params["distance_threshold"],
        )
        return relabel(model.fit_predict(vecs))
    if method == "kmeans":
        model = KMeans(n_clusters=params["k"], n_init=20, random_state=SEED)
        return relabel(model.fit_predict(vecs))
    if method == "hdbscan":
        model = HDBSCAN(
            min_cluster_size=params["min_cluster_size"],
            min_samples=params["min_samples"],
            metric="euclidean",
            cluster_selection_method="eom",
            copy=True,
        )
        return np.asarray(model.fit_predict(vecs), dtype=int)
    raise ValueError(method)


def stability_ari(method: str, params: dict, vecs: np.ndarray, base_labels: np.ndarray, sim: np.ndarray) -> float:
    rng = np.random.default_rng(SEED)
    scores = []
    for i in range(8):
        noise = rng.normal(0, 0.015, size=vecs.shape).astype(np.float32)
        pert = vecs + noise
        pert = pert / np.clip(np.linalg.norm(pert, axis=1, keepdims=True), 1e-8, None)
        psim = pert @ pert.T
        try:
            lab = fit_labels(method, params, pert, psim)
        except Exception:
            continue
        scores.append(adjusted_rand_score(base_labels, lab))
    return float(np.mean(scores)) if scores else float("nan")


def candidate_grid() -> list[tuple[str, dict]]:
    grid = []
    for t in [0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]:
        grid.append(("hac_average", {"distance_threshold": t}))
        grid.append(("hac_complete", {"distance_threshold": t}))
    for k in [8, 10, 12, 14, 16, 18, 20, 24, 28]:
        grid.append(("kmeans", {"k": k}))
    for mcs in [3, 4, 5, 6, 8]:
        for ms in [1, 2, 3]:
            grid.append(("hdbscan", {"min_cluster_size": mcs, "min_samples": ms}))
    return grid


def param_text(method: str, params: dict) -> str:
    if method.startswith("hac"):
        return f"distance_threshold={params['distance_threshold']}"
    if method == "kmeans":
        return f"k={params['k']}"
    return f"min_cluster_size={params['min_cluster_size']}, min_samples={params['min_samples']}"


def score_candidate(stats: dict, stability: float) -> float:
    sil = stats["silhouette"] if not math.isnan(stats["silhouette"]) else -1
    intra = stats["mean_intra_similarity"] if not math.isnan(stats["mean_intra_similarity"]) else 0
    n = stats["n_units"]
    uncls = stats["unclassified"] / n
    single = stats["singleton_units"] / n
    max_share = stats["max_cluster_size"] / n
    k = stats["n_clusters"]
    # 군집 수를 고정하지 않되, 2개 거대 군집이나 과도한 단독 군집은 낮춘다.
    k_pen = 0.0
    if k < 6:
        k_pen = 0.15 * (6 - k)
    if k > 40:
        k_pen = 0.01 * (k - 40)
    stab = 0 if math.isnan(stability) else stability
    return (
        1.4 * sil
        + 1.0 * intra
        + 0.6 * stab
        - 0.8 * uncls
        - 0.5 * single
        - 0.7 * max(0.0, max_share - 0.28)
        - k_pen
    )


def compare_clusterings(units: pd.DataFrame, vecs: np.ndarray) -> tuple[pd.DataFrame, dict, np.ndarray]:
    sim = vecs @ vecs.T
    rows = []
    best = None
    best_labels = None
    for method, params in candidate_grid():
        labels = fit_labels(method, params, vecs, sim)
        stats = cluster_stats(labels, sim)
        stab = stability_ari(method, params, vecs, labels, sim)
        score = score_candidate(stats, stab)
        rec = {
            "method": method,
            "params": param_text(method, params),
            **stats,
            "stability_ari": stab,
            "selection_score": score,
        }
        rows.append(rec)
        stamp(
            f"compare {method} {rec['params']} k={stats['n_clusters']} "
            f"sil={stats['silhouette']:.3f} intra={stats['mean_intra_similarity']:.3f} "
            f"noise={stats['unclassified']} stab={stab:.3f} score={score:.3f}"
        )
        if best is None or score > best["selection_score"]:
            best = rec
            best_labels = labels
    table = pd.DataFrame(rows).sort_values("selection_score", ascending=False)
    auto = dict(best)
    final_labels = fit_labels(FINAL_METHOD, FINAL_PARAMS, vecs, sim)
    final_stats = cluster_stats(final_labels, sim)
    final_stab = stability_ari(FINAL_METHOD, FINAL_PARAMS, vecs, final_labels, sim)
    final = {
        "method": FINAL_METHOD,
        "params": param_text(FINAL_METHOD, FINAL_PARAMS),
        **final_stats,
        "stability_ari": final_stab,
        "selection_score": score_candidate(final_stats, final_stab),
        "auto_score_winner": {"method": auto["method"], "params": auto["params"], "selection_score": auto["selection_score"]},
        "selection_reason": (
            "자동 점수는 미분류 0과 낮은 단독 비율 때문에 K-means k=8을 앞에 두었다. "
            "그러나 대표 Evidence를 읽으면 조향·전동과 토양 작업이 한 군집에 섞인다. "
            "계층적 average linkage는 거리 임계값을 올려도 연쇄적으로 거대 군집을 만든다. "
            "complete linkage와 거리 임계값 0.75는 압입·절단·쇄토·북주기·고랑 메움·굴취 피복이 갈라지고, "
            "희소 사례와 단독 군집을 삭제하지 않는다."
        ),
    }
    table["선정 여부"] = [
        "선정" if (r.method == FINAL_METHOD and r.params == final["params"]) else ("자동점수 1위" if (r.method == auto["method"] and r.params == auto["params"]) else "")
        for r in table.itertuples(index=False)
    ]
    table.to_csv(OUT / "03_cluster_method_compare.csv", index=False)
    write_json(OUT / "03_selected_method.json", final)
    stamp(f"auto {auto['method']} {auto['params']} score={auto['selection_score']:.3f}")
    stamp(f"selected {final['method']} {final['params']} score={final['selection_score']:.3f}")
    return table, final, final_labels


def assign_cluster_ids(units: pd.DataFrame, labels: np.ndarray, vecs: np.ndarray) -> pd.DataFrame:
    sim = vecs @ vecs.T
    work = units.copy()
    work["raw_label"] = labels
    clusters = []
    assigned = work[work["raw_label"] >= 0]
    order = (
        assigned.groupby("raw_label")
        .size()
        .sort_values(ascending=False)
        .index.tolist()
    )
    label_to_cid = {lab: f"C{i:02d}" for i, lab in enumerate(order, start=1)}
    work["cluster_id"] = work["raw_label"].map(lambda x: label_to_cid.get(int(x), "U00"))
    detail_rows = []
    member_rows = []
    for cid, g in work.groupby("cluster_id"):
        idx = g.index.to_numpy()
        pts = vecs[idx]
        center = pts.mean(axis=0)
        center = center / np.clip(np.linalg.norm(center), 1e-8, None)
        sims = pts @ center
        order_idx = np.argsort(-sims)
        ranked = g.iloc[order_idx]
        ranked_sims = sims[order_idx]
        patents = sorted(g["patent_id"].unique().tolist())
        intra = float("nan")
        if len(idx) >= 2:
            block = sim[np.ix_(idx, idx)]
            intra = float(block[np.triu_indices(len(idx), k=1)].mean())
        min_pair = float("nan")
        if len(idx) >= 2:
            block = sim[np.ix_(idx, idx)]
            min_pair = float(block[np.triu_indices(len(idx), k=1)].min())
        hetero = bool(
            (not math.isnan(intra) and intra < 0.45)
            or (not math.isnan(min_pair) and min_pair < 0.25)
        )
        rep = ranked.iloc[0]
        detail_rows.append(
            {
                "cluster_id": cid,
                "n_units": int(len(g)),
                "n_functions": int(g["n_functions"].sum()),
                "n_patents": int(len(patents)),
                "representative_unit_id": rep["unit_id"],
                "representative_patent_id": rep["patent_id"],
                "representative_function_ids": rep["function_ids"],
                "representative_evidence": rep["evidence.quote"],
                "centroid_similarity": round(float(ranked_sims[0]), 6),
                "mean_intra_similarity": None if math.isnan(intra) else round(intra, 6),
                "min_pair_similarity": None if math.isnan(min_pair) else round(min_pair, 6),
                "heterogeneous_flag": hetero,
                "patent_ids": "|".join(patents),
            }
        )
        for rank, ((_, row), csim) in enumerate(zip(ranked.iterrows(), ranked_sims), start=1):
            member_rows.append(
                {
                    "cluster_id": cid,
                    "rank_to_center": rank,
                    "unit_id": row["unit_id"],
                    "patent_id": row["patent_id"],
                    "function_ids": row["function_ids"],
                    "evidence.quote": row["evidence.quote"],
                    "centroid_similarity": round(float(csim), 6),
                    "W1_relation": row["W1_relation"],
                    "n_functions": int(row["n_functions"]),
                }
            )
    detail = pd.DataFrame(detail_rows).sort_values(["cluster_id"])
    members = pd.DataFrame(member_rows)
    work.to_csv(OUT / "03_unit_clusters.csv", index=False)
    detail.to_csv(OUT / "03_cluster_detail.csv", index=False)
    members.to_csv(OUT / "03_cluster_members.csv", index=False)
    return work, detail, members


def plot_figures(units: pd.DataFrame, vecs: np.ndarray, unit_clusters: pd.DataFrame) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    dist = pdist(vecs, metric="cosine")
    for method, name in (("average", "hac_average"), ("complete", "hac_complete")):
        Z = linkage(dist, method=method)
        np.save(OUT / f"03_linkage_{name}.npy", Z)
        plt.figure(figsize=(16, 7))
        dendrogram(Z, no_labels=True, color_threshold=None)
        plt.title(f"Evidence HAC dendrogram ({method} linkage, cosine distance)")
        plt.xlabel("clustering unit")
        plt.ylabel("cosine distance")
        plt.tight_layout()
        plt.savefig(FIG / f"dendrogram_{name}.png", dpi=160)
        plt.close()
    pca = PCA(n_components=2, random_state=SEED)
    xy = pca.fit_transform(vecs)
    labels = unit_clusters["cluster_id"].tolist()
    uniq = sorted(set(labels), key=lambda x: (x == "U00", x))
    cmap = plt.get_cmap("tab20")
    plt.figure(figsize=(10, 8))
    for i, cid in enumerate(uniq):
        mask = np.array([lab == cid for lab in labels])
        plt.scatter(xy[mask, 0], xy[mask, 1], s=28, color=cmap(i % 20), label=cid, alpha=0.85)
    plt.legend(ncol=4, fontsize=8, frameon=False)
    plt.title("Evidence embedding PCA by selected cluster")
    plt.xlabel("PC1")
    plt.ylabel("PC2")
    plt.tight_layout()
    plt.savefig(FIG / "pca_clusters.png", dpi=160)
    plt.close()
    sizes = unit_clusters["cluster_id"].value_counts().sort_index()
    plt.figure(figsize=(10, 4))
    plt.bar(sizes.index.tolist(), sizes.values.tolist(), color="#4C78A8")
    plt.title("Selected cluster sizes (unique patent-evidence units)")
    plt.xlabel("cluster_id")
    plt.ylabel("units")
    plt.tight_layout()
    plt.savefig(FIG / "cluster_sizes.png", dpi=160)
    plt.close()
    stamp("saved dendrogram, PCA, size figures")


def run_cluster(reuse_embeddings: bool = False) -> None:
    if reuse_embeddings and (OUT / "02_unit_embeddings.npy").exists():
        fn = pd.read_csv(OUT / "01_functions.csv")
        units = pd.read_csv(OUT / "02_units.csv")
        vecs = np.load(OUT / "02_unit_embeddings.npy")
        stamp(f"reuse embeddings functions={len(fn)} units={len(units)} shape={vecs.shape}")
    else:
        fn = extract_functions()
        units = clustering_units(fn)
        vecs = embed_units(units)
        function_embeddings(fn, units, vecs)
    _, best, labels = compare_clusterings(units, vecs)
    unit_clusters, detail, members = assign_cluster_ids(units, labels, vecs)
    plot_figures(units, vecs, unit_clusters)
    params = {
        "date": now().isoformat(),
        "n_patents": N_PATENTS,
        "n_functions": int(len(fn)),
        "n_units": int(len(units)),
        "embedding_model": ST_MODEL,
        "embedding_input": "evidence.quote only",
        "normalize_embeddings": True,
        "similarity": "cosine",
        "duplicate_rule": "same patent_id + identical evidence.quote collapsed for clustering; functions remain linked",
        "selected": best,
        "gemma_model": GEMMA_MODEL,
        "seed": SEED,
        "model_choice": {
            "cache": "/mnt/d/hf_cache/hub",
            "candidates_local": [
                "sentence-transformers/all-mpnet-base-v2",
                "sentence-transformers/all-MiniLM-L6-v2",
                "sentence-transformers/paraphrase-MiniLM-L6-v2",
                "AI-Growth-Lab/PatentSBERTa",
            ],
            "selected": ST_MODEL,
            "reason": "MTEB clustering among cached general models; short English evidence quotes; better separation of physically different operations than PatentSBERTa on a local probe",
        },
    }
    write_json(OUT / "00_params.json", params)
    stamp("cluster stage done")


def gemma_name_cluster(cluster_id: str, reps: pd.DataFrame) -> dict:
    system = PROMPT_PATH.read_text(encoding="utf-8")
    lines = [f"cluster_id: {cluster_id}", "representative evidence:"]
    for i, (_, row) in enumerate(reps.iterrows(), start=1):
        fids = str(row["function_ids"]).replace("|", ", ")
        lines.append(f"{i}. function_ids={fids}")
        lines.append(f"   patent_id={row['patent_id']}")
        lines.append(f"   quote={row['evidence.quote']}")
    user = "\n".join(lines)
    body = {
        "model": GEMMA_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "format": NAME_SCHEMA,
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    }
    t0 = time.time()
    r = requests.post(OLLAMA_URL, json=body, timeout=1800)
    r.raise_for_status()
    res = r.json()
    content = res.get("message", {}).get("content", "")
    parsed, errors = None, []
    try:
        parsed = json.loads(content)
        errors = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in Draft202012Validator(NAME_SCHEMA).iter_errors(parsed)]
    except json.JSONDecodeError as exc:
        errors = [f"JSON 해석 실패: {exc}"]
    return {
        "cluster_id": cluster_id,
        "seconds": round(time.time() - t0, 1),
        "schema_errors": errors,
        "output": parsed,
        "raw": content if parsed is None else None,
        "prompt_tokens": res.get("prompt_eval_count") or 0,
        "output_tokens": res.get("eval_count") or 0,
    }


def run_name() -> None:
    members = pd.read_csv(OUT / "03_cluster_members.csv")
    detail = pd.read_csv(OUT / "03_cluster_detail.csv")
    out_path = OUT / "04_gemma_names.json"
    done = {}
    if out_path.exists():
        done = {rec["cluster_id"]: rec for rec in load_json(out_path)}
    results = []
    cluster_ids = detail["cluster_id"].tolist()
    for cid in cluster_ids:
        if cid in done and done[cid].get("output") and not done[cid].get("schema_errors"):
            results.append(done[cid])
            stamp(f"name reuse {cid}")
            continue
        g = members[members["cluster_id"] == cid].sort_values("rank_to_center")
        n_rep = 5 if len(g) >= 5 else max(1, min(3, len(g))) if len(g) < 3 else min(5, len(g))
        if len(g) >= 3:
            n_rep = min(5, len(g))
        reps = g.head(n_rep)
        stamp(f"name start {cid} n={len(g)} reps={len(reps)}")
        rec = gemma_name_cluster(cid, reps)
        rec["representative_function_ids"] = reps["function_ids"].tolist()
        rec["representative_quotes"] = reps["evidence.quote"].tolist()
        results.append(rec)
        write_json(out_path, results)
        name = ((rec.get("output") or {}).get("mechanism_name_ko") or "")[:40]
        stamp(f"name done {cid} {rec['seconds']}s {name} errors={rec['schema_errors']}")
    write_json(out_path, results)
    rows = []
    for rec in results:
        out = rec.get("output") or {}
        rows.append(
            {
                "cluster_id": rec["cluster_id"],
                "mechanism_name_en": out.get("mechanism_name_en", ""),
                "mechanism_name_ko": out.get("mechanism_name_ko", ""),
                "mechanism_description_ko": out.get("mechanism_description_ko", ""),
                "supporting_function_ids": "|".join(out.get("supporting_function_ids") or []),
                "coherence": out.get("coherence", ""),
                "schema_errors": "|".join(rec.get("schema_errors") or []),
            }
        )
    pd.DataFrame(rows).to_csv(OUT / "04_gemma_names.csv", index=False)
    stamp("name stage done")


def split_means(value: str) -> list[str]:
    text = (value or "").strip()
    if not text:
        return []
    return [text]


def run_report() -> None:
    fn = pd.read_csv(OUT / "01_functions.csv")
    patents = pd.read_csv(OUT / "01_patents.csv")
    units = pd.read_csv(OUT / "03_unit_clusters.csv")
    detail = pd.read_csv(OUT / "03_cluster_detail.csv")
    members = pd.read_csv(OUT / "03_cluster_members.csv")
    names = pd.read_csv(OUT / "04_gemma_names.csv")
    compare = pd.read_csv(OUT / "03_cluster_method_compare.csv")
    selected = load_json(OUT / "03_selected_method.json")
    params = load_json(OUT / "00_params.json")

    unit_map = {}
    for row in units.itertuples(index=False):
        for fid in str(row.function_ids).split("|"):
            unit_map[fid] = row.cluster_id
    name_map = names.set_index("cluster_id").to_dict(orient="index")
    detail_map = detail.set_index("cluster_id").to_dict(orient="index")

    integ = fn.copy()
    integ["cluster_id"] = integ["function_id"].map(unit_map)
    integ["mechanism_name_ko"] = integ["cluster_id"].map(lambda c: (name_map.get(c) or {}).get("mechanism_name_ko", ""))
    integ["mechanism_name_en"] = integ["cluster_id"].map(lambda c: (name_map.get(c) or {}).get("mechanism_name_en", ""))
    integ["coherence"] = integ["cluster_id"].map(lambda c: (name_map.get(c) or {}).get("coherence", ""))
    integ.to_csv(OUT / "05_integrated.csv", index=False)

    status_rows = []
    means_rows = []
    means_trace = []
    demand_rows = []
    for cid, g in integ.groupby("cluster_id"):
        ninfo = name_map.get(cid) or {}
        dinfo = detail_map.get(cid) or {}
        patents_c = sorted(g["patent_id"].unique().tolist())
        rel_counts = patents[patents["patent_id"].isin(patents_c)]["W1_relation"].value_counts().to_dict()
        means_vals = []
        unspecified = 0
        means_patents = defaultdict(set)
        means_functions = defaultdict(list)
        for _, row in g.iterrows():
            m = str(row["means"]).strip()
            if not m:
                unspecified += 1
                continue
            means_vals.append(m)
            means_patents[m].add(row["patent_id"])
            means_functions[m].append(row["function_id"])
        unique_means = list(dict.fromkeys(means_vals))
        status_rows.append(
            {
                "cluster_id": cid,
                "작동 방식": ninfo.get("mechanism_name_ko", ""),
                "mechanism_name_en": ninfo.get("mechanism_name_en", ""),
                "대표 기술동작": dinfo.get("representative_evidence", ""),
                "대표 구현 수단": "",
                "대표 특허": dinfo.get("representative_patent_id", ""),
                "대표 기능": dinfo.get("representative_function_ids", ""),
                "특허 수": len(patents_c),
                "비중": round(len(patents_c) / N_PATENTS, 4),
                "기능 수": int(len(g)),
                "coherence": ninfo.get("coherence", ""),
                "heterogeneous_flag": dinfo.get("heterogeneous_flag", False),
                "mechanism_description_ko": ninfo.get("mechanism_description_ko", ""),
            }
        )
        # representative means from representative function
        rep_fids = str(dinfo.get("representative_function_ids") or "").split("|")
        rep_means = []
        for fid in rep_fids:
            hit = integ[integ["function_id"] == fid]
            if len(hit):
                rep_means.append(str(hit.iloc[0]["means"]))
        status_rows[-1]["대표 구현 수단"] = " | ".join(dict.fromkeys(rep_means))
        means_rows.append(
            {
                "cluster_id": cid,
                "작동 방식": ninfo.get("mechanism_name_ko", ""),
                "활용 가능한 구현 수단": ", ".join(unique_means),
                "고유 수단 수": len(unique_means),
                "수단 미기재 기능 수": unspecified,
                "관련 특허 수": len(patents_c),
            }
        )
        for m in unique_means:
            means_trace.append(
                {
                    "cluster_id": cid,
                    "means": m,
                    "patent_ids": "|".join(sorted(means_patents[m])),
                    "function_ids": "|".join(means_functions[m]),
                    "n_patents": len(means_patents[m]),
                    "n_functions": len(means_functions[m]),
                }
            )
        demand_rows.append(
            {
                "cluster_id": cid,
                "작동 방식": ninfo.get("mechanism_name_ko", ""),
                "Direct": int(rel_counts.get("direct", 0)),
                "Substitute": int(rel_counts.get("substitute", 0)),
                "Partial": int(rel_counts.get("partial", 0)),
                "전체 고유 특허 수": len(patents_c),
            }
        )

    status = pd.DataFrame(status_rows).sort_values(["특허 수", "cluster_id"], ascending=[False, True])
    means_tbl = pd.DataFrame(means_rows)
    demand = pd.DataFrame(demand_rows)
    status.to_csv(OUT / "06_status_by_mechanism.csv", index=False)
    means_tbl.to_csv(OUT / "06_means_by_mechanism.csv", index=False)
    pd.DataFrame(means_trace).to_csv(OUT / "06_means_trace.csv", index=False)
    demand.to_csv(OUT / "06_demand_by_mechanism.csv", index=False)

    # qualitative review notes written after inspecting members
    review = inspect_clusters(integ, members, names, detail)
    write_json(OUT / "06_review.json", review)
    write_report(params, selected, compare, detail, names, status, means_tbl, demand, review, integ)
    stamp(f"report written {REPORT_PATH}")


def inspect_clusters(integ: pd.DataFrame, members: pd.DataFrame, names: pd.DataFrame, detail: pd.DataFrame) -> dict:
    notes = []
    mixed = []
    split = []
    name_map = names.set_index("cluster_id").to_dict(orient="index")
    for _, d in detail.iterrows():
        cid = d["cluster_id"]
        g = members[members["cluster_id"] == cid]
        quotes = g["evidence.quote"].tolist()
        ninfo = name_map.get(cid) or {}
        if bool(d["heterogeneous_flag"]) or ninfo.get("coherence") == "low":
            mixed.append(
                {
                    "cluster_id": cid,
                    "name": ninfo.get("mechanism_name_ko", ""),
                    "coherence": ninfo.get("coherence", ""),
                    "mean_intra_similarity": d["mean_intra_similarity"],
                    "min_pair_similarity": d["min_pair_similarity"],
                    "quotes": quotes[:8],
                }
            )
        notes.append(
            {
                "cluster_id": cid,
                "n_patents": int(d["n_patents"]),
                "name": ninfo.get("mechanism_name_ko", ""),
                "coherence": ninfo.get("coherence", ""),
                "representative": d["representative_evidence"],
            }
        )
    # similar quotes split across clusters: high neighbor similarity but different cluster
    neigh = pd.read_csv(OUT / "02_function_neighbors_top5.csv")
    fn_cluster = integ.set_index("function_id")["cluster_id"].to_dict()
    fn_quote = integ.set_index("function_id")["evidence.quote"].to_dict()
    for _, row in neigh.iterrows():
        if row["rank"] != 1:
            continue
        a, b = row["function_id"], row["neighbor_function_id"]
        if fn_cluster.get(a) != fn_cluster.get(b) and float(row["cosine"]) >= 0.80:
            split.append(
                {
                    "function_id": a,
                    "neighbor_function_id": b,
                    "cosine": float(row["cosine"]),
                    "cluster_a": fn_cluster.get(a),
                    "cluster_b": fn_cluster.get(b),
                    "quote_a": fn_quote.get(a),
                    "quote_b": fn_quote.get(b),
                }
            )
    return {"cluster_notes": notes, "mixed_or_low_coherence": mixed, "similar_but_split": split[:40]}


def md_table(df: pd.DataFrame, cols: list[str]) -> str:
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, row in df.iterrows():
        vals = []
        for c in cols:
            v = row[c]
            if isinstance(v, float):
                vals.append(f"{v:.3f}" if abs(v) < 10 else f"{v:.1f}")
            else:
                vals.append(str(v).replace("|", "/").replace("\n", " "))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def write_report(params, selected, compare, detail, names, status, means_tbl, demand, review, integ) -> None:
    top = compare.head(12).copy()
    named = names.merge(detail, on="cluster_id", how="left")
    lines = []
    lines.append("# W1 Related 미국 98건 Evidence 군집 기술현황")
    lines.append("")
    lines.append(f"> {now().strftime('%Y-%m-%d')}. 대상은 W1 Related 미국 특허 98건의 카드 functions 전체다.")
    lines.append("> 임베딩 입력은 `evidence.quote`만 사용했다. 기술동작 사전, 요약, 표준화, 딕셔너리 매핑은 하지 않았다.")
    lines.append(f"> 임베딩 모델은 로컬 캐시 `{params['embedding_model']}`이다.")
    lines.append(f"> 군집 명명에만 Mac Studio `{params['gemma_model']}`을 호출했다. 온도 0, think 끔.")
    lines.append("> 원본 카드·팩트·방법 C는 수정하지 않았다. 산출은 `05_data/agri/w1-w3-cpc/w1_evidence_cluster/`에 있다.")
    lines.append("")
    lines.append("작동 방식은 Evidence 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 실제 Evidence이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.")
    lines.append("")
    lines.append("## 1. 데이터")
    lines.append("")
    lines.append(f"- 특허 {params['n_patents']}건, 기능 {params['n_functions']}개, 군집 단위 {params['n_units']}개")
    lines.append("- 같은 특허 안에서 Evidence 문장이 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.")
    lines.append("- 희소 기술과 이상치는 삭제하지 않았다.")
    lines.append("")
    lines.append("## 2. 군집화 방법 비교")
    lines.append("")
    auto = selected.get("auto_score_winner") or {}
    lines.append(
        f"선정: `{selected['method']}` / {selected['params']}. "
        f"군집 수 {selected['n_clusters']}, Silhouette {selected['silhouette']:.3f}, "
        f"평균 군집 내 유사도 {selected['mean_intra_similarity']:.3f}, "
        f"미분류 {selected['unclassified']}, 안정성 ARI {selected['stability_ari']:.3f}."
    )
    if auto:
        lines.append(
            f"자동 점수 1위는 `{auto.get('method')}` / {auto.get('params')} 였다. "
            "대표 Evidence의 기술 일관성을 본 뒤 최종 방법을 바꿨다."
        )
    if selected.get("selection_reason"):
        lines.append(selected["selection_reason"])
    lines.append("")
    show = top.rename(
        columns={
            "method": "방법",
            "params": "파라미터",
            "n_clusters": "군집 수",
            "silhouette": "Silhouette",
            "mean_intra_similarity": "평균 군집 내 유사도",
            "unclassified": "미분류 수",
            "stability_ari": "안정성",
        }
    )
    show["선정 여부"] = [
        "선정" if (r["method"] == selected["method"] and r["params"] == selected["params"]) else ""
        for _, r in top.iterrows()
    ]
    lines.append(md_table(show, ["방법", "파라미터", "군집 수", "Silhouette", "평균 군집 내 유사도", "미분류 수", "안정성", "선정 여부"]))
    lines.append("")
    lines.append("전체 비교표: `03_cluster_method_compare.csv`. 덴드로그램: `figures/dendrogram_hac_average.png`, `figures/dendrogram_hac_complete.png`.")
    lines.append("")
    lines.append("## 3. 군집별 대표 Evidence와 명명")
    lines.append("")
    named_show = named.copy()
    named_show["대표 Evidence"] = named_show["representative_evidence"]
    named_show["중심 유사도"] = named_show["centroid_similarity"]
    named_show["기능 수"] = named_show["n_functions"]
    named_show["고유 특허 수"] = named_show["n_patents"]
    named_show["작동 방식"] = named_show["mechanism_name_ko"]
    named_show["coherence"] = named_show["coherence"]
    lines.append(md_table(named_show, ["cluster_id", "기능 수", "고유 특허 수", "작동 방식", "대표 Evidence", "중심 유사도", "coherence"]))
    lines.append("")
    lines.append("## 4. 작동 방식별 기술현황")
    lines.append("")
    st = status.copy()
    st["비중"] = st["비중"].map(lambda x: f"{100*float(x):.1f}%")
    lines.append(md_table(st, ["작동 방식", "대표 기술동작", "대표 구현 수단", "대표 특허", "특허 수", "비중"]))
    lines.append("")
    lines.append("비중은 전체 98건 대비이며, 한 특허가 여러 작동 방식에 들어갈 수 있다.")
    lines.append("")
    lines.append("## 5. 작동 방식과 구현 수단")
    lines.append("")
    lines.append(md_table(means_tbl, ["작동 방식", "활용 가능한 구현 수단", "고유 수단 수", "관련 특허 수"]))
    lines.append("")
    lines.append("수단 문자열은 동일 문자열만 중복 제거했다. 추적표는 `06_means_trace.csv`다.")
    lines.append("")
    lines.append("## 6. 작동 방식별 수요 충족 관계")
    lines.append("")
    lines.append(md_table(demand, ["작동 방식", "Direct", "Substitute", "Partial", "전체 고유 특허 수"]))
    lines.append("")
    lines.append("관계 이름은 기존 Method C `W1_relation`을 그대로 썼다.")
    lines.append("")
    lines.append("## 7. 기술적 일관성 검토")
    lines.append("")
    mixed = review.get("mixed_or_low_coherence") or []
    split = review.get("similar_but_split") or []
    if mixed:
        lines.append("이질적이거나 명명이 불분명한 군집:")
        lines.append("")
        for item in mixed:
            lines.append(
                f"- `{item['cluster_id']}` {item.get('name','')} "
                f"(coherence={item.get('coherence')}, intra={item.get('mean_intra_similarity')}, min={item.get('min_pair_similarity')})"
            )
            for q in item.get("quotes") or []:
                lines.append(f"  - {q}")
        lines.append("")
    else:
        lines.append("평균 유사도·최소 쌍 유사도·Gemma coherence 기준으로 별도 표시된 이질 군집은 없다.")
        lines.append("")
    if split:
        lines.append("유사도가 높은데 서로 다른 군집으로 나뉜 사례:")
        lines.append("")
        for item in split[:15]:
            lines.append(
                f"- {item['function_id']} ({item['cluster_a']}) ↔ {item['neighbor_function_id']} ({item['cluster_b']}), cosine={item['cosine']:.3f}"
            )
            lines.append(f"  - {item['quote_a']}")
            lines.append(f"  - {item['quote_b']}")
        lines.append("")
    else:
        lines.append("최근접 Evidence 유사도 0.80 이상인데 군집이 갈린 사례는 없다.")
        lines.append("")
    lines.append("## 8. 산출 파일")
    lines.append("")
    lines.append("- 실행 코드: `04_src/weeding_card/run_w1_evidence_cluster.py`")
    lines.append("- 파라미터: `00_params.json`")
    lines.append("- 기능 테이블: `01_functions.csv`")
    lines.append("- 임베딩·유사도: `02_unit_embeddings.npy`, `02_function_embeddings.npy`, `02_function_similarity.npy`, `02_function_neighbors_top5.csv`")
    lines.append("- 군집 비교·상세: `03_cluster_method_compare.csv`, `03_cluster_detail.csv`, `03_cluster_members.csv`")
    lines.append("- Gemma 명명: `04_gemma_names.json`, `04_gemma_names.csv`")
    lines.append("- 통합 테이블: `05_integrated.csv`")
    lines.append("- 기술현황: `06_status_by_mechanism.csv`, `06_means_by_mechanism.csv`, `06_demand_by_mechanism.csv`")
    lines.append("- 그림: `figures/`")
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["all", "cluster", "recluster", "name", "report"], default="all")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    if args.stage in {"all", "cluster"}:
        run_cluster(reuse_embeddings=False)
    if args.stage == "recluster":
        run_cluster(reuse_embeddings=True)
    if args.stage in {"all", "name"}:
        run_name()
    if args.stage in {"all", "report"}:
        run_report()


if __name__ == "__main__":
    main()
