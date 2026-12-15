"""사실 질문의 답만 받아 W1–W3 관계를 계산한다.

모델은 사실만 답한다. 관계 이름은 derive_relation 이 붙인다.
yes 는 채택 가능한 근거가 있다는 뜻이다. no 는 근거를 확인하지 못했다는 뜻이고,
그 사실이 거짓이라는 증명은 아니다. 그래서 채택되지 않은 사실만으로
object, action, outcome 을 no 로 두지 않는다. 관련 사실이 비면 칸은 unclear 이고
관계는 대개 uncertain 이다.

다만 칸을 채울 때는 채택된 사실의 질문 문장이 이미 말하는 함의를 쓴다.
예: W1_removed 는 이미 난 잡초를 다루므로 대상 yes 로 올린다.

인용 검사가 보는 것은 그 문장이 가리킨 기능 또는 효과에 있는가다.
그 문장이 사실을 의미적으로 지지하는지는 보지 않는다. 그 판단은 프롬프트의 질문이다.
문제 문장은 발명이 기능이나 결과를 달성했다는 근거가 아니다.

청구 지지는 행위·결과를 정하는 채택 사실 가운데 청구 참조가 있는 기능이
하나라도 있으면 참이다. 효과 단독은 청구 지지가 아니다.
청구 참조는 법적 권리범위 전체를 입증하지 않는다.
"""

from __future__ import annotations

import json
from pathlib import Path

from derive_relation import derive_relation

PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "fulfillment_facts.md"
SCHEMA_PATH = Path(__file__).resolve().parent / "prompts" / "fulfillment_facts.schema.json"
TASKS = ("W1", "W2", "W3")
# 연속 부분 문자열은 짧은 우연 일치를 막기 위해 12자를 유지한다.
# 카드 인용과 완전히 같은 짧은 문장은 길이로 거절하지 않는다.
SPAN_MIN = 12

# 행위·결과를 정하는 사실. 대상만 가리키는 사실은 여기 없다.
DECISIVE = {
    "W1": ["W1_scrape_soil", "W1_cut_root", "W1_shoot_only", "W1_weed_cut", "W1_other_principle", "W1_removed", "W1_seed_only"],
    "W2": ["W2_soil_moves_to_ridge", "W2_soil_displaced", "W2_other_burial_principle", "W2_weed_in_soil"],
    "W3": ["W3_physical_selective", "W3_other_selective", "W3_spares_crop"],
}


def load_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _match_quote(evidence: list, loc: str, quote: str) -> str:
    contained = False
    for ev in evidence or []:
        if (ev.get("loc") or "") != loc:
            continue
        have = ev.get("quote") or ""
        if quote == have:
            return "exact"
        if quote in have:
            contained = True
    if contained and len(quote) >= SPAN_MIN:
        return "span"
    if contained:
        return "span_too_short"
    return ""


def inspect_fact(card: dict, facts: dict, key: str) -> dict:
    """yes 가 거절되면 이유를 남긴다. no 는 부정 사실이 아니다."""
    item = facts.get(key) or {}
    base = {"key": key, "function_id": int(item.get("function_id") or 0), "loc": item.get("loc") or "", "quote": item.get("quote") or ""}
    if item.get("answer") != "yes":
        return base | {"status": "not_asserted", "reason": "answer_no", "source": ""}
    loc = base["loc"]
    quote = (base["quote"] or "").strip()
    fid = base["function_id"]
    if not loc or not quote:
        return base | {"status": "rejected", "reason": "missing_quote", "source": ""}
    if fid:
        fn = next((fn for fn in card.get("functions") or [] if fn.get("id") == fid), None)
        if fn is None:
            return base | {"status": "rejected", "reason": "unknown_function", "source": ""}
        kind = _match_quote(fn.get("evidence") or [], loc, quote)
        if kind in ("exact", "span"):
            return base | {"status": "accepted", "reason": kind, "source": "function"}
        if kind == "span_too_short":
            return base | {"status": "rejected", "reason": "span_too_short", "source": ""}
        return base | {"status": "rejected", "reason": "quote_not_on_function", "source": ""}
    for effect in card.get("effects") or []:
        kind = _match_quote(effect.get("evidence") or [], loc, quote)
        if kind in ("exact", "span"):
            return base | {"status": "accepted", "reason": kind, "source": "effect"}
        if kind == "span_too_short":
            return base | {"status": "rejected", "reason": "span_too_short", "source": ""}
    for problem in card.get("problems") or []:
        kind = _match_quote(problem.get("evidence") or [], loc, quote)
        if kind in ("exact", "span", "span_too_short"):
            return base | {"status": "rejected", "reason": "problem_not_achievement", "source": "problem"}
    return base | {"status": "rejected", "reason": "quote_not_in_card", "source": ""}


def accepted(card: dict, facts: dict, key: str) -> bool:
    return inspect_fact(card, facts, key)["status"] == "accepted"


def _ids(card: dict, facts: dict, keys: list[str]) -> list[int]:
    found = []
    for key in keys:
        info = inspect_fact(card, facts, key)
        if info["status"] != "accepted" or not info["function_id"]:
            continue
        if info["function_id"] not in found:
            found.append(info["function_id"])
    return found


def _function_ids(card: dict, facts: dict, keys: list[str]) -> list[int]:
    return _ids(card, facts, keys)


def claim_supported_for(card: dict, facts: dict, keys: list[str]) -> bool:
    """결정 사실 중 청구 참조가 있는 기능이 하나라도 있으면 참. 효과 단독은 청구 지지가 아니다."""
    by_id = {fn.get("id"): fn for fn in card.get("functions") or []}
    for key in keys:
        info = inspect_fact(card, facts, key)
        if info["status"] != "accepted" or not info["function_id"]:
            continue
        claim = (by_id.get(info["function_id"]) or {}).get("claim")
        if claim not in (None, "", "none"):
            return True
    return False


def _same_mechanism(card: dict, facts: dict, keys: list[str]) -> bool:
    ids = _function_ids(card, facts, keys)
    return len(set(ids)) <= 1


def _task(obj: str, act: str, out: str, ids: list[int], claim_ok: bool, **extra) -> dict:
    relation = derive_relation(
        {"object_match": obj, "action_match": act, "outcome_match": out},
        claim_ok,
    )
    task = {
        "object_match": obj,
        "action_match": act,
        "outcome_match": out,
        "card_functions": ids,
        "relation": relation,
        "claim_supported": claim_ok,
    }
    task.update(extra)
    return task


def aggregate(card: dict, facts: dict) -> dict:
    audit = [inspect_fact(card, facts, key) for key in _fact_keys(facts)]
    out = {
        "W1": _w1(card, facts),
        "W2": _w2(card, facts),
        "W3": _w3(card, facts),
        "fact_audit": audit,
    }
    return out


def _fact_keys(facts: dict) -> list[str]:
    return list(facts.keys())


def _w1(card: dict, facts: dict) -> dict:
    emerged = accepted(card, facts, "W1_emerged_weed")
    seed_only = accepted(card, facts, "W1_seed_only")
    scrape = accepted(card, facts, "W1_scrape_soil")
    cut_root = accepted(card, facts, "W1_cut_root")
    shoot = accepted(card, facts, "W1_shoot_only")
    weed_cut = accepted(card, facts, "W1_weed_cut")
    other = accepted(card, facts, "W1_other_principle")
    removed = accepted(card, facts, "W1_removed")
    ids = _ids(card, facts, ["W1_emerged_weed", "W1_seed_only", "W1_scrape_soil", "W1_cut_root", "W1_shoot_only", "W1_weed_cut", "W1_other_principle", "W1_removed"])
    claim_ok = claim_supported_for(card, facts, DECISIVE["W1"])
    # removed/other/cut/shoot 질문 문장은 이미 난 잡초를 말한다. scrape·weed_cut 만으로는 올리지 않는다.
    named = emerged or removed or other or shoot or cut_root
    if seed_only and not named:
        return _task("no", "unclear", "unclear", ids, claim_ok)
    obj = "yes" if named else "unclear"
    if scrape and cut_root:
        act = "yes"
    elif shoot or weed_cut or scrape or cut_root:
        act = "incomplete"
    elif other:
        act = "no"
    else:
        act = "unclear"
    out = "yes" if removed else "unclear"
    return _task(obj, act, out, ids, claim_ok)


def _w2(card: dict, facts: dict) -> dict:
    weed = accepted(card, facts, "W2_weed")
    soil_move = accepted(card, facts, "W2_soil_moves_to_ridge")
    displaced = accepted(card, facts, "W2_soil_displaced")
    other = accepted(card, facts, "W2_other_burial_principle")
    buried = accepted(card, facts, "W2_weed_in_soil")
    ids = _ids(card, facts, ["W2_weed", "W2_soil_moves_to_ridge", "W2_soil_displaced", "W2_other_burial_principle", "W2_weed_in_soil"])
    claim_ok = claim_supported_for(card, facts, DECISIVE["W2"])
    # other 질문 문장은 잡초를 진흙에 누르거나 섞는 것이다.
    obj = "yes" if weed or buried or other else "unclear"
    if soil_move:
        act = "yes"
    elif displaced:
        act = "incomplete"
    elif other or buried:
        act = "no"
    else:
        act = "unclear"
    out = "yes" if buried else "unclear"
    same = True
    if act == "yes" and out == "yes" and not _same_mechanism(card, facts, ["W2_soil_moves_to_ridge", "W2_weed_in_soil"]):
        out = "unclear"
        same = False
    return _task(obj, act, out, ids, claim_ok, mechanism_same=same)


def _w3(card: dict, facts: dict) -> dict:
    between = accepted(card, facts, "W3_between_crop")
    spares = accepted(card, facts, "W3_spares_crop")
    physical = accepted(card, facts, "W3_physical_selective")
    other = accepted(card, facts, "W3_other_selective")
    ids = _ids(card, facts, ["W3_between_crop", "W3_spares_crop", "W3_physical_selective", "W3_other_selective"])
    claim_ok = claim_supported_for(card, facts, DECISIVE["W3"])
    # physical 질문 문장은 작물 사이 잡초를 이미 말한다.
    between_eff = between or physical
    obj = "yes" if between_eff else "unclear"
    if physical and between_eff:
        act = "yes"
    elif other and not physical:
        act = "no"
    else:
        act = "unclear"
    out = "yes" if spares else "unclear"
    if act == "yes" and out == "yes" and not _same_mechanism(card, facts, ["W3_physical_selective", "W3_spares_crop"]):
        out = "unclear"
    if act == "no" and out == "yes" and not _same_mechanism(card, facts, ["W3_other_selective", "W3_spares_crop"]):
        out = "unclear"
    return _task(obj, act, out, ids, claim_ok)
