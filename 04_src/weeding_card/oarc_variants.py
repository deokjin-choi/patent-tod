"""사실에서 Object, Action, Result, Claim 칸을 만드는 대안.

관계 이름은 derive_relation 그대로다. 인용 검사도 aggregate_facts 그대로다.
baseline 은 _w1, _w2, _w3 와 같다. 이 파일은 그 함수를 바꾸지 않는다.

대안은 채택된 사실의 질문 문장이 이미 말하는 함의만 칸에 반영한다.
근거가 없다는 이유만으로 unclear 를 incomplete 나 yes 로 올리지 않는다.
"""

from __future__ import annotations

from aggregate_facts import (
    DECISIVE,
    _ids,
    _same_mechanism,
    _task,
    _w1,
    _w2,
    _w3,
    accepted,
    claim_supported_for,
    inspect_fact,
)

VARIANTS = (
    "baseline",
    "obj_defined",
    "obj_weed_named",
    "claim_any",
    "w1_action_or",
    "combined_defined",
    "combined_wide",
)


def claim_any_for(card: dict, facts: dict, keys: list[str]) -> bool:
    """결정 사실 중 청구 참조가 있는 기능이 하나라도 있으면 참.

    baseline 은 채택된 결정 사실의 기능이 모두 청구를 가져야 한다.
    효과 단독은 여기도 청구 지지가 아니다.
    """
    by_id = {fn.get("id"): fn for fn in card.get("functions") or []}
    backed = []
    for key in keys:
        info = inspect_fact(card, facts, key)
        if info["status"] != "accepted" or not info["function_id"]:
            continue
        claim = (by_id.get(info["function_id"]) or {}).get("claim")
        backed.append(claim not in (None, "", "none"))
    return any(backed)


def _claim(card, facts, task, mode):
    if mode == "any":
        return claim_any_for(card, facts, DECISIVE[task])
    return claim_supported_for(card, facts, DECISIVE[task])


def w1(card, facts, object_mode="baseline", action_mode="and", claim_mode="all"):
    emerged = accepted(card, facts, "W1_emerged_weed")
    seed_only = accepted(card, facts, "W1_seed_only")
    scrape = accepted(card, facts, "W1_scrape_soil")
    cut_root = accepted(card, facts, "W1_cut_root")
    shoot = accepted(card, facts, "W1_shoot_only")
    weed_cut = accepted(card, facts, "W1_weed_cut")
    other = accepted(card, facts, "W1_other_principle")
    removed = accepted(card, facts, "W1_removed")
    ids = _ids(card, facts, ["W1_emerged_weed", "W1_seed_only", "W1_scrape_soil", "W1_cut_root", "W1_shoot_only", "W1_weed_cut", "W1_other_principle", "W1_removed"])
    claim_ok = _claim(card, facts, "W1", claim_mode)
    # 질문 문장이 이미 난 잡초를 말하는 사실. scrape 는 흙만 말하므로 넣지 않는다.
    named = emerged or other or removed or shoot or cut_root
    if object_mode == "weed_named":
        named = named or weed_cut
    if object_mode == "baseline":
        if seed_only and not emerged:
            return _task("no", "unclear", "unclear", ids, claim_ok)
        obj = "yes" if emerged else "unclear"
    else:
        if seed_only and not named:
            return _task("no", "unclear", "unclear", ids, claim_ok)
        obj = "yes" if named else "unclear"
    if action_mode == "or":
        # 현장 작업은 긁기와 뿌리 절단의 둘 다다. 이 분기는 그 AND 를 완화하는 비교용이다.
        if scrape or cut_root:
            act = "yes"
        elif shoot or weed_cut:
            act = "incomplete"
        elif other:
            act = "no"
        else:
            act = "unclear"
    else:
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


def w2(card, facts, object_mode="baseline", claim_mode="all"):
    weed = accepted(card, facts, "W2_weed")
    soil_move = accepted(card, facts, "W2_soil_moves_to_ridge")
    displaced = accepted(card, facts, "W2_soil_displaced")
    other = accepted(card, facts, "W2_other_burial_principle")
    buried = accepted(card, facts, "W2_weed_in_soil")
    ids = _ids(card, facts, ["W2_weed", "W2_soil_moves_to_ridge", "W2_soil_displaced", "W2_other_burial_principle", "W2_weed_in_soil"])
    claim_ok = _claim(card, facts, "W2", claim_mode)
    # other 의 질문 문장은 잡초를 진흙에 누르거나 로터리로 섞는 것이다. 흙만 옮긴 사실은 잡초를 말하지 않는다.
    obj = "yes" if weed or buried or (object_mode == "defined" and other) else "unclear"
    if soil_move:
        act = "yes"
    elif displaced:
        act = "incomplete"
    elif buried:
        act = "no"
    else:
        act = "unclear"
    out = "yes" if buried else "unclear"
    same = True
    if act == "yes" and out == "yes" and not _same_mechanism(card, facts, ["W2_soil_moves_to_ridge", "W2_weed_in_soil"]):
        out = "unclear"
        same = False
    return _task(obj, act, out, ids, claim_ok, mechanism_same=same)


def w3(card, facts, object_mode="baseline", claim_mode="all"):
    between = accepted(card, facts, "W3_between_crop")
    spares = accepted(card, facts, "W3_spares_crop")
    physical = accepted(card, facts, "W3_physical_selective")
    other = accepted(card, facts, "W3_other_selective")
    ids = _ids(card, facts, ["W3_between_crop", "W3_spares_crop", "W3_physical_selective", "W3_other_selective"])
    claim_ok = _claim(card, facts, "W3", claim_mode)
    # physical 의 질문 문장은 작물 사이의 잡초를 물리 도구로 제거하는 것이다.
    between_eff = between or (object_mode == "defined" and physical)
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


def judge(card: dict, facts: dict, name: str) -> dict:
    if name == "baseline":
        return {"W1": _w1(card, facts), "W2": _w2(card, facts), "W3": _w3(card, facts)}
    if name == "obj_defined":
        return {"W1": w1(card, facts, object_mode="defined"), "W2": w2(card, facts, object_mode="defined"), "W3": w3(card, facts, object_mode="defined")}
    if name == "obj_weed_named":
        return {"W1": w1(card, facts, object_mode="weed_named"), "W2": w2(card, facts, object_mode="defined"), "W3": w3(card, facts, object_mode="defined")}
    if name == "claim_any":
        return {"W1": w1(card, facts, claim_mode="any"), "W2": w2(card, facts, claim_mode="any"), "W3": w3(card, facts, claim_mode="any")}
    if name == "w1_action_or":
        return {"W1": w1(card, facts, action_mode="or"), "W2": _w2(card, facts), "W3": _w3(card, facts)}
    if name == "combined_defined":
        return {
            "W1": w1(card, facts, object_mode="defined", claim_mode="any"),
            "W2": w2(card, facts, object_mode="defined", claim_mode="any"),
            "W3": w3(card, facts, object_mode="defined", claim_mode="any"),
        }
    if name == "combined_wide":
        return {
            "W1": w1(card, facts, object_mode="weed_named", action_mode="or", claim_mode="any"),
            "W2": w2(card, facts, object_mode="defined", claim_mode="any"),
            "W3": w3(card, facts, object_mode="defined", claim_mode="any"),
        }
    raise KeyError(name)
