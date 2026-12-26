"""관련 기능 129개의 evidence.quote에서 action_phrase를 뽑아 다시 군집화한다.

입력은 카드 evidence.quote만 사용한다. 기존 means는 유지한다.
원본 카드·팩트·방법 C와 기존 군집 산출은 수정하지 않는다.

실행:
  conda run -n scenario-space python -u 04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py --stage extract
  conda run -n scenario-space python -u 04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py --stage cluster
  conda run -n scenario-space python -u 04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py --stage select --method ... --params ... --reason ...
  conda run -n scenario-space python -u 04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py --stage name
  conda run -n scenario-space python -u 04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py --stage report
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_w2_evidence_cluster as base
import run_w2_evidence_cluster_relevant as relevant

ROOT = Path("/mnt/e/patent-tod")
DATA = ROOT / "05_data/agri/w1-w3-cpc"
SRC_RELEVANT = DATA / "w2_evidence_cluster_relevant"
OUT = DATA / "w2_evidence_cluster_action_phrase"
FIG = OUT / "figures"
REPORT_PATH = ROOT / "01_paper/2026-winter/function-mapping/w2-evidence-cluster-action-phrase.md"
PHRASE_REPORT = ROOT / "01_paper/2026-winter/function-mapping/w2-evidence-action-phrase.md"
FIG_PAPER = ROOT / "01_paper/2026-winter/function-mapping/w2-evidence-cluster-action-phrase-figures"
PROMPT_PATH = HERE / "prompts" / "w2_function_action_phrase.md"
SCHEMA_PATH = HERE / "prompts" / "w2_function_action_phrase.schema.json"
EXPECTED_N = 129

os.environ.setdefault("HF_HOME", "/mnt/d/hf_cache")

base.OUT = OUT
base.FIG = FIG
base.REPORT_PATH = REPORT_PATH
relevant.OUT = OUT
relevant.FIG = FIG
relevant.REPORT_PATH = REPORT_PATH
relevant.FIG_PAPER = FIG_PAPER


def stamp(msg: str) -> None:
    base.stamp(msg)


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def load_relevant_functions() -> pd.DataFrame:
    path = SRC_RELEVANT / "01_functions.csv"
    fn = pd.read_csv(path)
    if len(fn) != EXPECTED_N:
        raise SystemExit(f"관련 기능 수가 {EXPECTED_N}이 아니다: {len(fn)}")
    return fn


def gemma_action_phrase(quote: str) -> dict:
    system = PROMPT_PATH.read_text(encoding="utf-8")
    schema = load_schema()
    user = f"QUOTE:\n{quote}"
    body = {
        "model": base.GEMMA_MODEL,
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
    r = requests.post(base.OLLAMA_URL, json=body, timeout=1800)
    r.raise_for_status()
    res = r.json()
    content = res.get("message", {}).get("content", "")
    parsed, errors = None, []
    try:
        parsed = json.loads(content)
        errors = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in Draft202012Validator(schema).iter_errors(parsed)]
    except json.JSONDecodeError as exc:
        errors = [f"JSON 해석 실패: {exc}"]
    phrase = ""
    if parsed:
        phrase = str(parsed.get("action_phrase") or "").strip()
    if not phrase:
        phrase = "UNCLEAR"
        if parsed is None:
            parsed = {
                "action_phrase": "UNCLEAR",
                "actions": [],
                "object": "",
                "place_or_result": "",
                "dropped_means": [],
                "status": "unclear",
            }
    return {
        "seconds": round(time.time() - t0, 1),
        "schema_errors": errors,
        "output": parsed,
        "action_phrase": phrase,
        "raw": content if errors else None,
        "prompt_tokens": res.get("prompt_eval_count") or 0,
        "output_tokens": res.get("eval_count") or 0,
    }


def run_extract() -> pd.DataFrame:
    OUT.mkdir(parents=True, exist_ok=True)
    fn = load_relevant_functions()
    out_json = OUT / "01_action_phrase.json"
    done = {}
    if out_json.exists():
        done = {rec["function_id"]: rec for rec in base.load_json(out_json)}
    results = []
    for rec in fn.to_dict("records"):
        fid = rec["function_id"]
        quote = str(rec.get("evidence.quote") or "").strip()
        if fid in done and done[fid].get("output") and not done[fid].get("schema_errors"):
            results.append(done[fid])
            stamp(f"extract reuse {fid}")
            continue
        if not quote:
            item = {
                "function_id": fid,
                "patent_id": rec["patent_id"],
                "evidence.quote": quote,
                "seconds": 0,
                "schema_errors": [],
                "output": {
                    "action_phrase": "UNCLEAR",
                    "actions": [],
                    "object": "",
                    "place_or_result": "",
                    "dropped_means": [],
                    "status": "unclear",
                },
                "action_phrase": "UNCLEAR",
            }
            results.append(item)
            base.write_json(out_json, results)
            stamp(f"extract empty {fid}")
            continue
        stamp(f"extract start {fid}")
        got = gemma_action_phrase(quote)
        item = {
            "function_id": fid,
            "patent_id": rec["patent_id"],
            "evidence.quote": quote,
            **got,
        }
        results.append(item)
        base.write_json(out_json, results)
        stamp(f"extract done {fid} {got['seconds']}s {got['action_phrase'][:60]} errors={got['schema_errors']}")
    base.write_json(out_json, results)
    phrase_map = {rec["function_id"]: rec for rec in results}
    rows = []
    for rec in fn.to_dict("records"):
        item = phrase_map[rec["function_id"]]
        out = item.get("output") or {}
        rows.append(
            {
                **rec,
                "source.quote": rec["evidence.quote"],
                "action_phrase": item.get("action_phrase") or "UNCLEAR",
                "action_status": out.get("status") or "",
                "actions": "|".join(out.get("actions") or []),
                "action_object": out.get("object") or "",
                "place_or_result": out.get("place_or_result") or "",
                "dropped_means": "|".join(out.get("dropped_means") or []),
                "schema_errors": "|".join(item.get("schema_errors") or []),
            }
        )
    out_fn = pd.DataFrame(rows)
    out_fn.to_csv(OUT / "01_functions.csv", index=False)
    patents = pd.read_csv(SRC_RELEVANT / "01_patents.csv")
    links = pd.read_csv(SRC_RELEVANT / "01_function_links.csv")
    patents.to_csv(OUT / "01_patents.csv", index=False)
    links.to_csv(OUT / "01_function_links.csv", index=False)
    write_phrase_report(out_fn)
    stamp(
        f"extract done n={len(out_fn)} unclear={(out_fn.action_phrase=='UNCLEAR').sum()} "
        f"no_action={(out_fn.action_status=='no_action').sum()} unique_phrase={out_fn.action_phrase.nunique()}"
    )
    return out_fn


def write_phrase_report(fn: pd.DataFrame) -> None:
    lines = [
        "# W2 Related 관련 기능 129개 action_phrase",
        "",
        f"> {base.now().strftime('%Y-%m-%d')}. 입력은 각 기능의 카드 `evidence.quote`만 사용했다.",
        f"> 모델은 Mac Studio `{base.GEMMA_MODEL}`, 온도 0, think 끔.",
        "> 모델 출력은 고치지 않았다. 기존 `means`는 바꾸지 않았다.",
        "> 원본 카드·팩트·방법 C는 수정하지 않았다.",
        "",
        f"- 기능 {len(fn)}개, 고유 action_phrase {fn['action_phrase'].nunique()}개",
        f"- status ok {(fn.action_status=='ok').sum()}개, no_action {(fn.action_status=='no_action').sum()}개, unclear {(fn.action_status=='unclear').sum()}개",
        "",
        "| 기능 | role | 기존 means | evidence.quote | action_phrase | status |",
        "|---|---|---|---|---|---|",
    ]
    for rec in fn.to_dict("records"):
        quote = str(rec["source.quote"]).replace("|", "\\|")
        phrase = str(rec["action_phrase"]).replace("|", "\\|")
        means = str(rec["means"]).replace("|", "\\|")
        lines.append(
            f"| {rec['function_id']} | {rec['role']} | {means} | {quote} | {phrase} | {rec['action_status']} |"
        )
    lines.append("")
    PHRASE_REPORT.write_text("\n".join(lines), encoding="utf-8")
    stamp(f"phrase report {PHRASE_REPORT}")


def clustering_units_action(fn: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (pid, phrase), g in fn.groupby(["patent_id", "action_phrase"], sort=False):
        rows.append(
            {
                "unit_id": f"U{len(rows)+1:03d}",
                "patent_id": pid,
                "evidence.quote": phrase,
                "action_phrase": phrase,
                "source.quote": " || ".join(dict.fromkeys(g["source.quote"].astype(str).tolist())),
                "n_functions": int(len(g)),
                "function_ids": "|".join(g["function_id"].tolist()),
                "W2_relation": g["W2_relation"].iloc[0],
            }
        )
    units = pd.DataFrame(rows)
    units.to_csv(OUT / "02_units.csv", index=False)
    stamp(f"units={len(units)} collapsed_duplicate_functions={int((units['n_functions']>1).sum())}")
    return units


def run_cluster() -> None:
    fn = pd.read_csv(OUT / "01_functions.csv")
    if "action_phrase" not in fn.columns:
        raise SystemExit("action_phrase가 없다. 먼저 --stage extract 를 실행한다")
    units = clustering_units_action(fn)
    # embed_units reads evidence.quote, which here holds action_phrase
    work = fn.copy()
    work["evidence.quote"] = work["action_phrase"]
    vecs = base.embed_units(units)
    base.function_embeddings(work, units, vecs)
    relevant.compare_without_override(units, vecs)
    stamp("cluster comparison done; selection pending")


def run_select(method: str, params: str, reason: str) -> None:
    relevant.run_select(method, params, reason)
    params_doc = base.load_json(OUT / "00_params.json")
    params_doc["embedding_input"] = "action_phrase only"
    params_doc["duplicate_rule"] = "same patent_id + identical action_phrase collapsed for clustering; functions remain linked"
    params_doc["action_phrase_source"] = "Gemma extraction from card evidence.quote"
    base.write_json(OUT / "00_params.json", params_doc)


def write_action_report() -> None:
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
    integ = pd.read_csv(OUT / "05_integrated.csv")

    base.write_report(params, selected, compare, detail, names, status, means_tbl, demand, review, integ)
    text = REPORT_PATH.read_text(encoding="utf-8")
    text = text.replace(
        "# W2 Related 73건 Evidence 군집 기술현황",
        "# W2 Related 73건 관련 기능 action_phrase 군집 기술현황",
        1,
    )
    text = text.replace(
        "대상은 W2 Related 73건의 카드 functions 전체다.",
        "대상은 W2 Related 73건에서 Facts와 Method C에 연결된 기능 129개다. "
        "임베딩 입력은 카드 `evidence.quote`에서 뽑은 `action_phrase`다. "
        "관련 기능의 기존 Evidence 군집은 `w2-evidence-cluster-relevant.md`에 있다.",
        1,
    )
    text = text.replace(
        "임베딩 입력은 `evidence.quote`만 사용했다. 기술동작 사전, 요약, 표준화, 딕셔너리 매핑은 하지 않았다.",
        "임베딩 입력은 `action_phrase`만 사용했다. action_phrase는 Gemma가 `evidence.quote`만 보고 만든 동작 구절이다. 기존 `means`는 군집 입력에 넣지 않았다.",
        1,
    )
    text = text.replace(
        "> 군집 명명에만 Mac Studio",
        "> action_phrase 추출과 군집 명명에 Mac Studio",
        1,
    )
    text = text.replace(
        "산출은 `05_data/agri/w1-w3-cpc/w2_evidence_cluster/`에 있다.",
        "산출은 `05_data/agri/w1-w3-cpc/w2_evidence_cluster_action_phrase/`에 있다.",
        1,
    )
    text = text.replace(
        "작동 방식은 Evidence 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 실제 Evidence이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.",
        "작동 방식은 action_phrase 군집의 공통 특성을 Gemma가 명명한 값이다. 기술동작은 군집 중심에 가까운 action_phrase이고, 대표 구현 수단은 그 대표 기능의 기존 `means`다.",
        1,
    )
    text = text.replace(
        "- 같은 특허 안에서 Evidence 문장이 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.",
        "- 같은 특허 안에서 action_phrase가 같으면 군집화에서는 한 단위로 두고, 원래 기능과의 연결은 유지했다.",
        1,
    )
    text = text.replace(
        "- 희소 기술과 이상치는 삭제하지 않았다.",
        "- 희소 기술과 이상치는 삭제하지 않았다.\n"
        f"- 선정 기능 {len(links)}개. Facts 연결 {int(links.from_facts.sum())}개, Method C 연결 {int(links.from_method_c.sum())}개, 양쪽 {int((links.from_facts & links.from_method_c).sum())}개.\n"
        f"- 카드 role은 main {int((fn.role=='main').sum())}개, auxiliary {int((fn.role=='auxiliary').sum())}개다.\n"
        f"- action_phrase status: ok {int((fn.action_status=='ok').sum())}개, no_action {int((fn.action_status=='no_action').sum())}개, unclear {int((fn.action_status=='unclear').sum())}개.\n"
        "- 선정 규칙: Facts W2 키 5개의 채택 `function_id`와, Method C W2 인용이 카드 기능 인용과 같거나 12자 이상 포함되는 기능의 합집합.",
        1,
    )
    auto = selected.get("auto_score_winner") or {}
    if auto and auto.get("method") == selected.get("method") and auto.get("params") == selected.get("params"):
        text = text.replace(
            "대표 Evidence의 기술 일관성을 본 뒤 최종 방법을 바꿨다.",
            "대표 action_phrase를 읽은 뒤에도 이 방법을 유지했다.",
            1,
        )
    text = text.replace("대표 Evidence", "대표 action_phrase")
    text = text.replace("실제 Evidence", "실제 action_phrase")
    text = text.replace("최근접 Evidence", "최근접 action_phrase")
    text = text.replace("## 3. 군집별 대표 Evidence와 명명", "## 3. 군집별 대표 action_phrase와 명명")
    text = text.replace(
        "- 실행 코드: `04_src/weeding_card/run_w2_evidence_cluster.py`",
        "- 실행 코드: `04_src/weeding_card/run_w2_evidence_cluster_action_phrase.py`\n"
        "- action_phrase 목록: `01_paper/2026-winter/function-mapping/w2-evidence-action-phrase.md`",
        1,
    )
    text = text.replace("figures/dendrogram_hac_average.png", "w2-evidence-cluster-action-phrase-figures/dendrogram_hac_average.png")
    text = text.replace("figures/dendrogram_hac_complete.png", "w2-evidence-cluster-action-phrase-figures/dendrogram_hac_complete.png")
    needle = "전체 비교표: `03_cluster_method_compare.csv`."
    figures = (
        needle
        + "\n\n![complete linkage dendrogram](w2-evidence-cluster-action-phrase-figures/dendrogram_hac_complete.png)\n\n"
        + "![average linkage dendrogram](w2-evidence-cluster-action-phrase-figures/dendrogram_hac_average.png)\n\n"
        + "![cluster sizes](w2-evidence-cluster-action-phrase-figures/cluster_sizes.png)\n\n"
        + "![PCA](w2-evidence-cluster-action-phrase-figures/pca_clusters.png)\n"
    )
    if needle in text and "w2-evidence-cluster-action-phrase-figures/pca_clusters.png" not in text:
        text = text.replace(needle, figures, 1)
    text = text.replace(
        " 덴드로그램: `w2-evidence-cluster-action-phrase-figures/dendrogram_hac_average.png`, `w2-evidence-cluster-action-phrase-figures/dendrogram_hac_complete.png`.",
        "",
        1,
    )
    comparison = """## 8. 관련 기능 Evidence 군집과 비교하면

관련 기능 129개의 기존 Evidence 군집은 complete linkage 거리 임계값 0.55, 군집 38개, Silhouette 0.120, 평균 군집 내 유사도 0.604, 안정성 ARI 0.486이었다. 같은 129개 기능의 `action_phrase`만 임베딩하면 같은 비교 격자에서 선정 결과가 임계값 0.55, 군집 33개, Silhouette 0.146, 평균 군집 내 유사도 0.611, 안정성 ARI 0.659로 바뀐다. 실루엣과 안정성은 올라갔지만, 0.146도 군집이 서로 멀리 떨어졌다는 뜻은 아니다.

`action_phrase`는 카드 `evidence.quote`에서 도구·주어를 빼고 동작·대상·장소를 남긴 구절이다. 평균 단어 수는 인용 13.1개에서 구절 7.5개로 줄었다. 기존 `means`는 바꾸지 않았고, 군집 입력에도 넣지 않았다. Gemma 출력은 고치지 않았다.

### 물리적 작동이 비교적 갈린 군집

| 군집 | Gemma 명칭 | 실루엣 | 읽히는 작동 |
|---|---|---:|---|
| C06 | 도랑 매립 및 다짐 | 0.389 | 고랑에 흙을 채우고 다짐 |
| C10 | 토양 성형(배토) | 0.345 | 두둑을 쌓고 흙을 덮음 |
| C13 | 식물을 토양 속으로 매립 및 전도 | 0.286 | 스파르티나를 파내고 흙으로 덮음 |
| C05 | 토양 파쇄 및 반전 | 0.280 | 흙을 풀거나 부숨 |
| C11 | 잡초 뿌리 절단 및 제거 | 0.279 | 뿌리를 자르거나 흙 속 잡초를 제거 |
| C15 | 경운 | 0.278 | 표토·천경·심층 회전 경운 |
| C04 | 잡초 토양 매립 | 0.168 | 자르고 누르고 굴려 흙·진흙 속에 묻음 |

C03 토양층 롤링 및 평탄화의 중심은 RU182865U1의 비슷한 구절 3개다.

### 아직 한 군집에 다른 작동이 남은 사례

- `C01` 잡초 토양 매립, 단위 13, 실루엣 0.111. 심층 매몰·혼합 매몰이 중심이지만 `weed and loosen soil in the seedling stage`와 `loosen the soil and combat weeds under fruit and berry bushes`도 같이 있다.
- `C02` 토양 중쇄, 단위 12. 흙을 풀고 제초하는 구절이 중심이지만 `mix cut and removed weeds with the turned soil in the farmland`와 `smash soil, smash weeds and mix weeds with the soil`도 같이 있다.
- `C03` 토양층 롤링 및 평탄화. 상층 풀기·하층 롤링 옆에 `dig to planting site, turn over Soil`와 `turn over stalk, undesirable root and soil of shallow-layer`가 있다.
- `C07` 기계적 잡초 교란, 실루엣 0.093, coherence medium. 줄 사이 절단·굴취와 `roll the weeds between the rows into the soil`, `convey stalks of legume weeds`가 같이 있다.
- `C08` 식물 잔해의 분쇄 및 토양 압입, 실루엣 -0.007. 그루터기 분쇄와 `press the pulled grass into the soil`가 한 군집이다.
- `C09` 잡초 변위 및 제거, 실루엣 -0.048, coherence medium. 옆으로 밀기, 긁어내기, 절단이 같이 있다.
- `C12` 짚 및 잡초 토양 혼입, coherence medium. 압입·흙벽 매몰 옆에 표면 잔재물 제거와 `treat straw weeds left in the last year`가 있다.
- `C22` 얕은 토양 반전 및 절단, 실루엣 -0.065, coherence medium. `intertillage to plant base portion hilling`와 부추 혼입 뿌리 절단이 두 구절로 묶였다.

흙 속으로 누르거나 묻는 구절은 이번에도 한 군집에 모이지 않았다. 심층·혼합 매몰은 C01, 절단·압입·구름 매몰은 C04, 뽑힌 풀 압입은 C08, 절단 후 삽입은 C11, 짚·잡초 압입은 C12, Direct의 겉흙 투척은 C23에 있다. 관련 기능 Evidence 군집에서 제초 케이지 구름이 복토 바퀴·롤러와 한 군집이었던 것과 달리, 도구 이름을 뺀 뒤에는 `roll the weeds between the rows into the soil`가 C07에 들어갔다.

Gemma 명칭은 저장값을 고치지 않았다. C01과 C04는 둘 다 `잡초 토양 매립`으로 나왔고, `토양 중쇄`처럼 어색한 출력도 그대로 두었다. C33 `weed more thoroughly`는 coherence low로 식별 불가다.

## 9. 산출 파일
"""
    text = text.replace("## 8. 산출 파일", comparison, 1)
    section_path = OUT / "07_stable_section.md"
    if section_path.exists() and "## 9. 카드 속성 기술현황" not in text:
        section = section_path.read_text(encoding="utf-8").rstrip() + "\n"
        text = text.replace("## 9. 산출 파일", section + "\n## 10. 산출 파일", 1)
        extra = (
            "- 8절 군집 카드 속성: `07_stable_card_status.csv`, `07_stable_center_means.csv`, "
            "`07_stable_patent_attributes.csv`, `07_stable_form_factor.csv`, `07_stable_power_source.csv`, "
            "`07_stable_host_dependency.csv`, `07_stable_operating_environment.csv`, "
            "`07_stable_infrastructure_requirements.csv`\n"
            "- 8절 군집 집계 코드: `04_src/weeding_card/build_w2_action_phrase_card_status.py`\n"
            "- 그림: `figures/`"
        )
        text = text.replace("- 그림: `figures/`", extra, 1)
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
    stamp(f"action phrase report written {REPORT_PATH}")


def run_report() -> None:
    fn_path = OUT / "01_functions.csv"
    original = pd.read_csv(fn_path)
    work = original.copy()
    work["evidence.quote"] = work["action_phrase"]
    work.to_csv(fn_path, index=False)
    try:
        base.run_report()
        write_action_report()
    finally:
        original.to_csv(fn_path, index=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["extract", "cluster", "select", "name", "report"], required=True)
    parser.add_argument("--method", default="")
    parser.add_argument("--params", default="")
    parser.add_argument("--reason", default="")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    if args.stage == "extract":
        if args.limit:
            # smoke path handled separately
            pass
        run_extract()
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
