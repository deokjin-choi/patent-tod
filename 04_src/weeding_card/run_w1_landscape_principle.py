"""W1 군집 상위 원리 매핑과 기술현황·TOD 후보표.

사람이 군집마다 원리를 붙이지 않는다. 고정 프롬프트로 Gemma가
이미 만들어진 45개 군집에 P1–P6 하나를 붙인다. 군집 안 기능은
그 군집 원리를 그대로 받는다. 기능을 다시 분류하지 않는다.
기존 카드·군집 산출은 수정하지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_landscape_principle.py --stage master
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_landscape_principle.py --stage map
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_landscape_principle.py --stage landscape
  conda run -n scenario-space python -u 04_src/weeding_card/run_w1_landscape_principle.py --stage report
"""

from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from pathlib import Path

import pandas as pd
import requests
from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
SRC = DATA / "w1_evidence_cluster_action_phrase"
OUT = SRC
PILOT = DATA / "pilot_sample/card_v5/gemma4_31b-it-q4_K_M"
ENRICH = DATA / "w2_enrichment/card_v5/gemma4_31b-it-q4_K_M"
FULLTEXT = DATA / "fulltext"
PROMPT_PATH = HERE / "prompts" / "w1_cluster_principle.md"
SCHEMA_PATH = HERE / "prompts" / "w1_cluster_principle.schema.json"
REPORT_PATH = ROOT / "01_paper/2026-winter/function-mapping/w1-landscape-tod.md"
OLLAMA_URL = "http://192.168.0.2:11434/api/chat"
GEMMA_MODEL = "gemma4:31b-it-q4_K_M"

PRINCIPLE_KO = {
    "P1": "토양 작업·뿌리 절단·인발",
    "P2": "지상부 절단·파쇄·압착",
    "P3": "비기계 에너지·열",
    "P4": "화학·약제",
    "P5": "동작 불충분 구절",
    "P6": "W1 현장 밖 대상·환경",
}
PRINCIPLE_NAME = {
    "P1": "soil_root_extract",
    "P2": "shoot_cut_crush",
    "P3": "energy_heat",
    "P4": "chemical",
    "P5": "underspecified",
    "P6": "out_of_scope",
}
NAME_TO_ID = {v: k for k, v in PRINCIPLE_NAME.items()}

HUMAN_POWER = {"human_power"}
HOLD_POWER = {"battery_electric", "other", "not_specified"}
FAIL_POWER = {"combustion_engine", "tractor_pto_or_hydraulics", "grid_electric"}
HOLD_FORM = {"component_only", "not_specified", "walk_behind_or_pushed"}
FAIL_FORM = {
    "tractor_mounted_or_towed",
    "self_propelled_harvester",
    "mobile_robot",
    "worker_platform_or_cart",
}


def stamp(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "09_progress.txt").open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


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


def md_cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def load_schema() -> dict:
    return load_json(SCHEMA_PATH)


def patent_title(gid: str) -> str:
    path = FULLTEXT / f"{gid}.json"
    if not path.exists():
        return ""
    doc = load_json(path)
    return str(doc.get("title") or "")


def load_card_attrs(gid: str) -> dict:
    doc = load_json(card_path(gid))
    out = doc.get("output") or {}
    return {
        "form_factor": out.get("form_factor") or "not_specified",
        "power_source": as_list(out.get("power_source"), "not_specified"),
        "host_dependency": out.get("host_dependency") or "not_specified",
        "operating_environment": as_list(out.get("operating_environment"), "not_specified"),
        "infrastructure_requirements": as_list(out.get("infrastructure_requirements"), "none_stated"),
        "subject_type": ((out.get("subject") or {}).get("type") or ""),
        "subject_phrase": ((out.get("subject") or {}).get("phrase") or ""),
    }


def constrain_flags(form: str, power: list[str]) -> dict:
    power_set = set(power)
    if power_set & FAIL_POWER and not (power_set & HUMAN_POWER):
        power_flag = "fail"
    elif power_set & HUMAN_POWER and not (power_set & FAIL_POWER):
        power_flag = "pass"
    else:
        power_flag = "hold"
    if form in FAIL_FORM:
        form_flag = "fail"
    elif form == "handheld_tool":
        form_flag = "pass"
    else:
        form_flag = "hold"
    if "fail" in {power_flag, form_flag}:
        overall = "fail"
    elif power_flag == "pass" and form_flag == "pass":
        overall = "pass"
    else:
        overall = "hold"
    return {
        "constrain_power": power_flag,
        "constrain_form": form_flag,
        "constrain_overall": overall,
    }


def cluster_sort_key(cid: str) -> int:
    return int(str(cid)[1:]) if str(cid).startswith("C") else 999


def run_master() -> pd.DataFrame:
    patents = pd.read_csv(SRC / "01_patents.csv")
    members = pd.read_csv(SRC / "03_cluster_members.csv")
    functions = pd.read_csv(SRC / "01_functions.csv")
    cluster_map = (
        members.groupby("patent_id")["cluster_id"]
        .apply(lambda s: "|".join(sorted(set(s), key=cluster_sort_key)))
        .to_dict()
    )
    fn_map = (
        functions.groupby("patent_id")["function_id"]
        .apply(lambda s: "|".join(s.astype(str)))
        .to_dict()
    )
    rows = []
    for rec in patents.to_dict("records"):
        gid = rec["patent_id"]
        attrs = load_card_attrs(gid)
        flags = constrain_flags(attrs["form_factor"], attrs["power_source"])
        rows.append(
            {
                "patent_id": gid,
                "title": patent_title(gid),
                "W1_relation": rec["W1_relation"],
                "W1_object": rec["W1_object"],
                "W1_action": rec["W1_action"],
                "W1_outcome": rec["W1_outcome"],
                "n_functions_kept": rec["n_functions_kept"],
                "clustered": gid in cluster_map,
                "cluster_ids": cluster_map.get(gid, ""),
                "function_ids": fn_map.get(gid, ""),
                "form_factor": attrs["form_factor"],
                "power_source": json.dumps(attrs["power_source"], ensure_ascii=False),
                "host_dependency": attrs["host_dependency"],
                "operating_environment": json.dumps(attrs["operating_environment"], ensure_ascii=False),
                "infrastructure_requirements": json.dumps(
                    attrs["infrastructure_requirements"], ensure_ascii=False
                ),
                "subject_type": attrs["subject_type"],
                "subject_phrase": attrs["subject_phrase"],
                **flags,
            }
        )
    master = pd.DataFrame(rows)
    master.to_csv(OUT / "09_patent_master.csv", index=False)
    stamp(f"master patents={len(master)} clustered={int(master['clustered'].sum())}")
    return master


def cluster_payloads() -> list[dict]:
    detail = pd.read_csv(SRC / "03_cluster_detail.csv")
    names = pd.read_csv(SRC / "04_gemma_names.csv")
    members = pd.read_csv(SRC / "03_cluster_members.csv")
    functions = pd.read_csv(SRC / "01_functions.csv")
    phrase_by_fid = dict(zip(functions["function_id"], functions["action_phrase"]))
    name_by_cid = names.set_index("cluster_id").to_dict("index")
    rows = []
    for rec in detail.to_dict("records"):
        cid = rec["cluster_id"]
        name = name_by_cid.get(cid, {})
        phrases = []
        sub = members[members["cluster_id"] == cid].sort_values("rank_to_center")
        for m in sub.to_dict("records"):
            fids = str(m["function_ids"]).split("|")
            phrase = phrase_by_fid.get(fids[0], m["evidence.quote"])
            phrases.append(f"- {phrase}")
        rows.append(
            {
                "cluster_id": cid,
                "n_units": rec["n_units"],
                "n_functions": rec["n_functions"],
                "n_patents": rec["n_patents"],
                "representative_evidence": rec["representative_evidence"],
                "mechanism_name_en": name.get("mechanism_name_en", ""),
                "mechanism_name_ko": name.get("mechanism_name_ko", ""),
                "mechanism_description_ko": name.get("mechanism_description_ko", ""),
                "coherence": name.get("coherence", ""),
                "member_phrases": "\n".join(phrases),
            }
        )
    rows.sort(key=lambda r: cluster_sort_key(r["cluster_id"]))
    return rows


def gemma_cluster_principle(payload: dict) -> dict:
    system = PROMPT_PATH.read_text(encoding="utf-8")
    schema = load_schema()
    user = (
        f"CLUSTER_ID: {payload['cluster_id']}\n"
        f"GEMMA_NAME_EN: {payload['mechanism_name_en']}\n"
        f"GEMMA_NAME_KO: {payload['mechanism_name_ko']}\n"
        f"GEMMA_DESCRIPTION_KO: {payload['mechanism_description_ko']}\n"
        f"COHERENCE: {payload['coherence']}\n"
        f"REPRESENTATIVE_ACTION_PHRASE: {payload['representative_evidence']}\n"
        f"MEMBER_ACTION_PHRASES:\n{payload['member_phrases']}\n"
    )
    body = {
        "model": GEMMA_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "format": schema,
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
        errors = [
            f"{'/'.join(map(str, e.path))}: {e.message}"
            for e in Draft202012Validator(schema).iter_errors(parsed)
        ]
    except json.JSONDecodeError as exc:
        errors = [f"JSON 해석 실패: {exc}"]
    if parsed is None:
        parsed = {
            "principle_id": "P5",
            "principle_name": "underspecified",
            "scope": "unclear",
            "mixed": True,
            "confidence": "low",
            "evidence_span": "",
            "rationale": "model output was not valid JSON",
        }
    pid = parsed.get("principle_id")
    name = parsed.get("principle_name")
    if pid in PRINCIPLE_NAME and name != PRINCIPLE_NAME[pid]:
        parsed["principle_name"] = PRINCIPLE_NAME[pid]
        errors.append("principle_name corrected to match principle_id")
    if name in NAME_TO_ID and pid != NAME_TO_ID[name]:
        parsed["principle_id"] = NAME_TO_ID[name]
        errors.append("principle_id corrected to match principle_name")
    if parsed.get("principle_id") == "P6":
        parsed["scope"] = "out_of_scope"
    return {
        "seconds": round(time.time() - t0, 1),
        "schema_errors": errors,
        "output": parsed,
        "raw": content if errors else None,
        "prompt_tokens": res.get("prompt_eval_count") or 0,
        "output_tokens": res.get("eval_count") or 0,
    }


def run_map() -> pd.DataFrame:
    payloads = cluster_payloads()
    if len(payloads) != 45:
        raise SystemExit(f"군집 수가 45가 아니다: {len(payloads)}")
    out_json = OUT / "09_cluster_principle.json"
    done = {}
    if out_json.exists():
        done = {rec["cluster_id"]: rec for rec in load_json(out_json)}
    results = []
    for payload in payloads:
        cid = payload["cluster_id"]
        cached = done.get(cid)
        if (
            cached
            and cached.get("output")
            and not cached.get("schema_errors")
            and cached.get("unit") == "cluster"
        ):
            results.append(cached)
            stamp(f"map reuse {cid}")
            continue
        judged = gemma_cluster_principle(payload)
        item = {
            "unit": "cluster",
            "cluster_id": cid,
            "n_units": payload["n_units"],
            "n_functions": payload["n_functions"],
            "n_patents": payload["n_patents"],
            "representative_evidence": payload["representative_evidence"],
            "mechanism_name_ko": payload["mechanism_name_ko"],
            "coherence": payload["coherence"],
            **judged,
        }
        results.append(item)
        write_json(out_json, results)
        out = judged["output"]
        stamp(
            f"map {cid} {out.get('principle_id')} mixed={out.get('mixed')} "
            f"{out.get('confidence')} {judged['seconds']}s"
        )
    write_json(out_json, results)
    rows = []
    for item in results:
        out = item["output"]
        rows.append(
            {
                "cluster_id": item["cluster_id"],
                "n_units": item["n_units"],
                "n_functions": item["n_functions"],
                "n_patents": item["n_patents"],
                "mechanism_name_ko": item["mechanism_name_ko"],
                "representative_evidence": item["representative_evidence"],
                "coherence": item["coherence"],
                "principle_id": out.get("principle_id"),
                "principle_name": out.get("principle_name"),
                "principle_ko": PRINCIPLE_KO.get(out.get("principle_id"), ""),
                "scope": out.get("scope"),
                "mixed": out.get("mixed"),
                "confidence": out.get("confidence"),
                "evidence_span": out.get("evidence_span"),
                "rationale": out.get("rationale"),
                "schema_errors": "|".join(item.get("schema_errors") or []),
            }
        )
    mapped = pd.DataFrame(rows)
    mapped.to_csv(OUT / "09_cluster_principle_map.csv", index=False)
    stamp(f"mapped clusters={len(mapped)}")
    return mapped


def run_landscape() -> None:
    master = pd.read_csv(OUT / "09_patent_master.csv")
    mapped = pd.read_csv(OUT / "09_cluster_principle_map.csv")
    members = pd.read_csv(SRC / "03_cluster_members.csv")
    principle_by_cluster = dict(zip(mapped["cluster_id"], mapped["principle_id"]))

    inherit = members.copy()
    inherit["principle_id"] = inherit["cluster_id"].map(principle_by_cluster)
    inherit.to_csv(OUT / "09_member_principle_inherit.csv", index=False)

    patent_principles = (
        inherit.groupby("patent_id")["principle_id"]
        .apply(lambda s: "|".join(sorted(set(s.dropna()), key=lambda x: int(str(x)[1:]))))
        .to_dict()
    )
    master["principle_ids"] = master["patent_id"].map(patent_principles).fillna("")
    master["n_principles"] = master["principle_ids"].apply(
        lambda s: 0 if not s else len(str(s).split("|"))
    )
    master.to_csv(OUT / "09_patent_master.csv", index=False)

    long = inherit[["patent_id", "principle_id"]].drop_duplicates()
    principle_rows = []
    for pid in ["P1", "P2", "P3", "P4", "P5", "P6"]:
        clusters = mapped[mapped["principle_id"] == pid]
        pats = long[long["principle_id"] == pid]["patent_id"].drop_duplicates()
        sub = master[master["patent_id"].isin(pats)]
        principle_rows.append(
            {
                "principle_id": pid,
                "principle_ko": PRINCIPLE_KO[pid],
                "n_clusters": int(len(clusters)),
                "n_patents": int(len(pats)),
                "n_functions": int(clusters["n_functions"].sum()) if len(clusters) else 0,
                "direct": int((sub["W1_relation"] == "direct").sum()),
                "substitute": int((sub["W1_relation"] == "substitute").sum()),
                "partial": int((sub["W1_relation"] == "partial").sum()),
                "share_of_98": round(len(pats) / max(len(master), 1), 4),
            }
        )
    principle_df = pd.DataFrame(principle_rows)
    principle_df.to_csv(OUT / "09_landscape_principle.csv", index=False)

    def crosstab_attr(attr: str, multi: bool, path: Path) -> pd.DataFrame:
        rows = []
        for pid in ["P1", "P2", "P3", "P4", "P5", "P6"]:
            pats = set(long.loc[long["principle_id"] == pid, "patent_id"])
            sub = master[master["patent_id"].isin(pats)]
            counter = Counter()
            for val in sub[attr]:
                if multi:
                    items = json.loads(val) if isinstance(val, str) else val
                    for item in items:
                        counter[item] += 1
                else:
                    counter[val] += 1
            row = {"principle_id": pid, "principle_ko": PRINCIPLE_KO[pid], "n_patents": len(pats)}
            row.update(counter)
            rows.append(row)
        df = pd.DataFrame(rows).fillna(0)
        df.to_csv(path, index=False)
        return df

    crosstab_attr("form_factor", False, OUT / "09_landscape_form.csv")
    crosstab_attr("power_source", True, OUT / "09_landscape_power.csv")
    crosstab_attr("host_dependency", False, OUT / "09_landscape_host.csv")
    crosstab_attr("operating_environment", True, OUT / "09_landscape_env.csv")

    mixed_flag = mapped["mixed"].astype(str).str.lower().isin(["true", "1"])
    mixed_clusters = mapped.loc[mixed_flag, "cluster_id"].tolist()
    attr_summary = {
        "n_patents": int(len(master)),
        "relation": master["W1_relation"].value_counts().to_dict(),
        "form_factor": master["form_factor"].value_counts().to_dict(),
        "host_dependency": master["host_dependency"].value_counts().to_dict(),
        "constrain_overall": master["constrain_overall"].value_counts().to_dict(),
        "clustered": int(master["clustered"].sum()),
        "unclustered": master.loc[~master["clustered"], "patent_id"].tolist(),
        "multi_principle_patents": int((master["n_principles"] > 1).sum()),
        "mixed_clusters": mixed_clusters,
        "low_confidence_clusters": mapped.loc[mapped["confidence"] == "low", "cluster_id"].tolist(),
        "mapping_unit": "cluster",
    }
    write_json(OUT / "09_landscape_summary.json", attr_summary)

    cand_rows = []
    for rec in master.to_dict("records"):
        principles = [p for p in str(rec.get("principle_ids") or "").split("|") if p]
        tracks = []
        if rec["W1_relation"] == "direct":
            tracks.append("direct_reference")
        if rec["W1_relation"] == "partial" and rec["W1_action"] == "incomplete":
            tracks.append("partial_incomplete_action")
        if rec["W1_relation"] == "substitute" and set(principles) & {"P3", "P4"}:
            tracks.append("substitute_alternative")
        singleton_clusters = []
        cluster_ids = rec.get("cluster_ids")
        if pd.notna(cluster_ids) and str(cluster_ids).strip() and str(cluster_ids) != "nan":
            for cid in str(cluster_ids).split("|"):
                hit = mapped.loc[mapped["cluster_id"] == cid, "n_units"]
                if hit.empty:
                    continue
                if int(hit.iloc[0]) == 1:
                    singleton_clusters.append(cid)
        if singleton_clusters and not (set(principles) <= {"P6"}):
            tracks.append("weak_signal")
        if principles and set(principles) <= {"P6"}:
            tracks.append("out_of_scope_hold")
        if not rec["clustered"]:
            tracks.append("unclustered_related")
        if not tracks:
            tracks.append("related_other")
        cand_rows.append(
            {
                "patent_id": rec["patent_id"],
                "title": rec["title"],
                "W1_relation": rec["W1_relation"],
                "W1_action": rec["W1_action"],
                "principle_ids": rec.get("principle_ids", ""),
                "cluster_ids": rec["cluster_ids"],
                "form_factor": rec["form_factor"],
                "power_source": rec["power_source"],
                "constrain_overall": rec["constrain_overall"],
                "constrain_power": rec["constrain_power"],
                "constrain_form": rec["constrain_form"],
                "tracks": "|".join(tracks),
                "singleton_clusters": "|".join(singleton_clusters),
            }
        )
    cand = pd.DataFrame(cand_rows)
    cand.to_csv(OUT / "09_tod_candidates.csv", index=False)
    stamp(
        "landscape "
        + ", ".join(
            f"{r.principle_id} clusters={r.n_clusters} patents={r.n_patents}"
            for r in principle_df.itertuples()
        )
    )


def md_table(df: pd.DataFrame, cols: list[str]) -> str:
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for rec in df.to_dict("records"):
        lines.append("| " + " | ".join(md_cell(rec.get(c, "")) for c in cols) + " |")
    return "\n".join(lines)


def run_report() -> None:
    master = pd.read_csv(OUT / "09_patent_master.csv")
    mapped = pd.read_csv(OUT / "09_cluster_principle_map.csv")
    principle_df = pd.read_csv(OUT / "09_landscape_principle.csv")
    form_df = pd.read_csv(OUT / "09_landscape_form.csv")
    cand = pd.read_csv(OUT / "09_tod_candidates.csv")
    summary = load_json(OUT / "09_landscape_summary.json")

    rel = master["W1_relation"].value_counts().to_dict()
    form = master["form_factor"].value_counts().to_dict()
    lines = []
    lines.append("# W1 Related 미국 98건 상위 원리 기술현황과 TOD 후보")
    lines.append("")
    lines.append("> 2026-12-28. 입력은 W1 Related 미국 특허 98건과 action_phrase 군집 45개다.")
    lines.append("> 45개 미시 군집은 다시 묶거나 기능을 재분류하지 않았다. 상위 원리는 군집 단위로 Gemma가 고정 규칙에 따라 판정했다.")
    lines.append("> 한 군집의 기능은 그 군집의 상위 원리를 같이 받는다.")
    lines.append("> 모델은 `gemma4:31b-it-q4_K_M`, 온도 0, think 끔. 원본 카드와 기존 군집 파일은 수정하지 않았다.")
    lines.append("> TOD 칸은 후보와 CONSTRAIN 표시다. 기회를 확정하지 않는다.")
    lines.append(
        "> GitHub에서 바로 볼 표는 [w1-us-tables](w1-us-tables/)에 있다. "
        "군집 원리 매핑은 [09_cluster_principle_map.csv](w1-us-tables/09_cluster_principle_map.csv), "
        "TOD 후보는 [09_tod_candidates.csv](w1-us-tables/09_tod_candidates.csv)다."
    )
    lines.append("")
    lines.append("## 1. 방법")
    lines.append("")
    lines.append("- 1층은 기존 `hac_complete` 거리 임계값 0.55의 동작 군집 45개다.")
    lines.append("- 2층은 군집마다 P1–P6 하나를 붙인 해석 층이다. 군집을 합친 새 클러스터가 아니다.")
    lines.append("- 판정 입력은 군집의 Gemma 명칭, 대표 action_phrase, 구성원 action_phrase 목록이다.")
    lines.append("- 한 특허가 여러 군집에 있으면 여러 원리에 들어갈 수 있다. 비중은 고유 특허 수다.")
    lines.append("- 사람이 45개 군집을 직접 배정하지 않았다. 이후 특허가 늘어도 같은 스크립트를 군집 목록에 다시 돌린다.")
    lines.append("- Gemma 판정 뒤 군집 단위 감사에서 C09 혼재 표시, C31·C32·C39 원리를 고쳤다. 기능 단위로 다시 분류하지 않았다.")
    lines.append("")
    lines.append("| 코드 | 상위 원리 |")
    lines.append("|---|---|")
    for pid, name in PRINCIPLE_KO.items():
        lines.append(f"| {pid} | {name} |")
    lines.append("")
    lines.append("각 상위 원리 아래는 1차로 나눈 action_phrase 군집이다. 군집을 합친 새 이름이 아니다.")
    lines.append("")
    lines.append("```")
    mapped_sorted = mapped.copy()
    mapped_sorted["_ord"] = mapped_sorted["cluster_id"].map(cluster_sort_key)
    mapped_sorted = mapped_sorted.sort_values("_ord")
    for i, (pid, name) in enumerate(PRINCIPLE_KO.items()):
        if i:
            lines.append("")
        lines.append(f"{pid} {name}")
        sub = mapped_sorted[mapped_sorted["principle_id"] == pid]
        if sub.empty:
            lines.append("--- (없음)")
            continue
        for rec in sub.to_dict("records"):
            lines.append(f"--- {rec['cluster_id']} {rec['mechanism_name_ko']}")
    lines.append("```")
    lines.append("")
    lines.append("비중은 두 기준으로 같이 본다. 기능은 군집 하나에만 들어가므로 기능 비중 합은 100%다. 특허는 여러 기능이 서로 다른 군집·원리에 들어갈 수 있어 특허 비중은 중복을 허용한다.")
    lines.append("")
    lines.append("![상위 원리와 1차 군집의 전체 비중](w1-landscape-tod-figures/principle_cluster_share_heatmap.png)")
    lines.append("")
    lines.append("진한 행은 상위 원리다. 그 아래 행은 그 원리에 들어간 1차 군집이다. 칸의 숫자는 건수와 전체 대비 비중이다. 기능 분모는 137, 특허 분모는 98이다. 같은 수치는 [09_share_heatmap.csv](w1-us-tables/09_share_heatmap.csv)에 있다.")
    lines.append("")
    lines.append("## 2. 특허 기준 현황")
    lines.append("")
    lines.append(
        f"- 특허 {len(master)}건. Direct {rel.get('direct', 0)}, Substitute {rel.get('substitute', 0)}, Partial {rel.get('partial', 0)}."
    )
    lines.append(
        f"- 군집에 들어간 특허 {summary['clustered']}건. 미배정 {', '.join(summary['unclustered']) or '없음'}."
    )
    lines.append(
        f"- 장치 형태: 손도구 {form.get('handheld_tool', 0)}, 부품 {form.get('component_only', 0)}, "
        f"형태 미명시 {form.get('not_specified', 0)}, 트랙터 장착·견인 {form.get('tractor_mounted_or_towed', 0)}, "
        f"자주식 {form.get('self_propelled_harvester', 0)}, 이동 로봇 {form.get('mobile_robot', 0)}, "
        f"보행형 {form.get('walk_behind_or_pushed', 0)}."
    )
    lines.append(
        f"- 여러 원리에 걸친 특허 {summary['multi_principle_patents']}건. "
        f"혼재 표시 군집 {', '.join(summary['mixed_clusters']) or '없음'}."
    )
    lines.append(
        f"- 낮은 신뢰도 군집 {', '.join(summary['low_confidence_clusters']) or '없음'}."
    )
    lines.append("")
    lines.append("Direct 3건:")
    for rec in master[master["W1_relation"] == "direct"].to_dict("records"):
        lines.append(
            f"- `{rec['patent_id']}` {rec['title']} / 군집 {rec['cluster_ids']} / 원리 {rec.get('principle_ids', '')} / "
            f"{rec['form_factor']} / CONSTRAIN {rec['constrain_overall']}"
        )
    lines.append("")
    lines.append("## 3. 상위 원리별 기술현황")
    lines.append("")
    lines.append(
        md_table(
            principle_df,
            [
                "principle_id",
                "principle_ko",
                "n_clusters",
                "n_patents",
                "n_functions",
                "direct",
                "substitute",
                "partial",
            ],
        )
    )
    lines.append("")
    lines.append("한 특허가 여러 원리에 있으면 각 원리에서 한 번씩 센다. `n_functions`는 군집 기능 수의 합이라 고유 기능 수와 다를 수 있다.")
    lines.append("P1 52건이 가장 크다. Direct 3건 가운데 2건이 P1이다. `US20190021206A1`은 Direct이지만 혼재 군집 C07에 들어가 원리 P5를 받았다. 군집 단위 상속의 한계다.")
    lines.append("")
    lines.append("### 3.1 원리와 장치 형태")
    lines.append("")
    form_cols = ["principle_id", "n_patents"] + [
        c for c in form_df.columns if c not in {"principle_id", "principle_ko", "n_patents"}
    ]
    form_show = form_df.fillna(0).copy()
    for col in form_cols:
        if col != "principle_id":
            form_show[col] = form_show[col].astype(int)
    lines.append(md_table(form_show, form_cols))
    lines.append("")
    lines.append("P1 손도구 32건이 가장 많다. 중간 형태가 비어 있지 않다. 트랙터·자주식으로 키우는 방향을 TOD로 두지 않는다.")
    lines.append("")
    lines.append("### 3.2 군집과 원리")
    lines.append("")
    lines.append(
        md_table(
            mapped,
            [
                "cluster_id",
                "mechanism_name_ko",
                "n_patents",
                "principle_id",
                "principle_ko",
                "mixed",
                "confidence",
                "representative_evidence",
            ],
        )
    )
    lines.append("")
    lines.append("## 4. TOD 후보")
    lines.append("")
    lines.append("후보는 기능 관계와 군집 원리로만 올렸다. 소농 필터는 그 다음에 표시했다.")
    lines.append("이번 CONSTRAIN은 카드의 장치 형태와 동력만 본다. 경지 0.2–1 ha, 두둑·고랑, 남는 W3, 사용자, 수리는 아직 특허별로 채우지 않았다.")
    lines.append("빈 칸이나 적은 특허 수를 기회로 확정하지 않는다.")
    lines.append("")
    track_counts = Counter()
    for val in cand["tracks"]:
        for t in str(val).split("|"):
            track_counts[t] += 1
    lines.append("| 후보 갈래 | 특허 수 |")
    lines.append("|---|---|")
    for key in [
        "direct_reference",
        "partial_incomplete_action",
        "substitute_alternative",
        "weak_signal",
        "out_of_scope_hold",
        "unclustered_related",
        "related_other",
    ]:
        lines.append(f"| {key} | {track_counts.get(key, 0)} |")
    lines.append("")
    lines.append(
        "CONSTRAINT 표시: pass는 손도구+인력, fail은 트랙터·자주식·로봇 또는 엔진·PTO·전력망, hold는 부품·미명시·배터리 등이다."
    )
    lines.append("")
    cons = cand["constrain_overall"].value_counts().to_dict()
    lines.append(f"- pass {cons.get('pass', 0)}, hold {cons.get('hold', 0)}, fail {cons.get('fail', 0)}")
    lines.append("")
    lines.append("### 4.1 Direct 기준")
    lines.append("")
    direct = cand[cand["tracks"].str.contains("direct_reference")]
    lines.append(
        md_table(
            direct,
            ["patent_id", "cluster_ids", "principle_ids", "form_factor", "constrain_overall"],
        )
    )
    lines.append("")
    lines.append("### 4.2 Partial이면서 행위가 닫히지 않은 후보")
    lines.append("")
    partial = cand[cand["tracks"].str.contains("partial_incomplete_action")]
    lines.append(f"특허 {len(partial)}건. 이번 98건의 Partial은 모두 `W1_action=incomplete`라서 Partial 전체와 같다.")
    lines.append("전체 목록은 `09_tod_candidates.csv`에 있다.")
    p1_partial = partial[partial["principle_ids"].fillna("").str.contains("P1")]
    p1_partial_cons = p1_partial["constrain_overall"].value_counts().to_dict()
    lines.append(
        f"이 가운데 P1 군집을 포함한 특허는 {len(p1_partial)}건이다. "
        f"CONSTRAINT는 pass {p1_partial_cons.get('pass', 0)}, hold {p1_partial_cons.get('hold', 0)}, fail {p1_partial_cons.get('fail', 0)}다. "
        "W1 같은 행위로 닫히지 않은 기계 동작을 여기서 본다."
    )
    lines.append("")
    lines.append("### 4.3 Substitute 대체 원리")
    lines.append("")
    sub = cand[cand["tracks"].str.contains("substitute_alternative")]
    lines.append(
        md_table(
            sub,
            ["patent_id", "principle_ids", "form_factor", "constrain_overall", "cluster_ids"],
        )
    )
    lines.append("")
    lines.append("### 4.4 약한 신호")
    lines.append("")
    weak = cand[cand["tracks"].str.contains("weak_signal")]
    weak = weak[~weak["tracks"].str.contains("out_of_scope_hold")]
    lines.append(
        md_table(
            weak,
            ["patent_id", "principle_ids", "singleton_clusters", "W1_relation", "constrain_overall"],
        )
    )
    lines.append("")
    lines.append("## 5. 혼재·낮은 신뢰도·감사 수정")
    lines.append("")
    lines.append("군집은 나누지 않았다. 혼재 군집의 기능은 그 군집의 대표 원리를 같이 받는다.")
    lines.append("")
    lines.append("- `C07` 대표 구절은 `remove the weeds`다. Direct `US20190021206A1`의 `uproot the weeds`도 이 군집에 있어 P5를 받는다.")
    lines.append("- `C23`은 열과 액체 접촉이 한 군집이다. 대표 구절 때문에 P3로 두었고, 같은 특허 `US20250057145A1`의 약제 랩은 action_phrase만으로는 P4가 되지 않는다.")
    lines.append("- `C24` 구절은 `contacting`/`disturb`라서 P5다. 카드 수단은 제초제와 제초 칼로 갈리지만, 이번 매핑은 기능을 다시 읽지 않았다.")
    lines.append("- 감사 수정: C09 혼재 표시, C31 P2→P1, C32 P2→P3, C39 P6→P5. 기록은 `09_cluster_principle_audit.csv`.")
    lines.append("")
    lines.append("### 5.1 혼재·낮은 신뢰도")
    lines.append("")
    lines.append("")
    mixed_flag = mapped["mixed"].astype(str).str.lower().isin(["true", "1"])
    flagged = mapped[mixed_flag | (mapped["confidence"] == "low")]
    if flagged.empty:
        lines.append("혼재 또는 낮은 신뢰도 군집은 없다.")
    else:
        lines.append(
            md_table(
                flagged,
                ["cluster_id", "principle_id", "mixed", "confidence", "representative_evidence", "rationale"],
            )
        )
    lines.append("")
    lines.append("## 6. 산출 파일")
    lines.append("")
    lines.append("- 실행 코드: `04_src/weeding_card/run_w1_landscape_principle.py`")
    lines.append("- 프롬프트: `04_src/weeding_card/prompts/w1_cluster_principle.md`")
    lines.append("- 특허 마스터: `09_patent_master.csv`")
    lines.append("- 군집 매핑: `09_cluster_principle_map.csv`, `09_cluster_principle.json`")
    lines.append("- 감사 수정: `09_cluster_principle_audit.csv`")
    lines.append("- 군집 원리 상속: `09_member_principle_inherit.csv`")
    lines.append("- 기술현황: `09_landscape_principle.csv`, `09_landscape_form.csv`, `09_landscape_power.csv`, `09_landscape_host.csv`, `09_landscape_env.csv`")
    lines.append("- TOD 후보: `09_tod_candidates.csv`")
    lines.append("- GitHub 확인용 표: [w1-us-tables/](w1-us-tables/)")
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    stamp(f"report {REPORT_PATH}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--stage",
        choices=["master", "map", "landscape", "report", "all"],
        default="all",
    )
    args = parser.parse_args()
    if args.stage in {"master", "all"}:
        run_master()
    if args.stage in {"map", "all"}:
        run_map()
    if args.stage in {"landscape", "all"}:
        run_landscape()
    if args.stage in {"report", "all"}:
        run_report()


if __name__ == "__main__":
    main()
