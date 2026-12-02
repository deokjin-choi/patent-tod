"""관계 이름은 모델이 내지 않는다. 세 일치 칸과 청구 지지로 계산한다.

모델 출력은 prompts/fulfillment_w.md 와 fulfillment_w.schema.json 이다.
claim 이 none 인 기능만 인용된 작업은 청구 지지가 없다.
"""

from __future__ import annotations

import json
from pathlib import Path

PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "fulfillment_w.md"
SCHEMA_PATH = Path(__file__).resolve().parent / "prompts" / "fulfillment_w.schema.json"
TASKS = ("W1", "W2", "W3")


def load_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def derive_relation(task, claim_supported):
    obj = task["object_match"]
    act = task["action_match"]
    out = task["outcome_match"]

    # Different target or incompatible outcome
    if obj == "no" or out == "no":
        return "none"

    # Insufficient claim support
    if not claim_supported:
        return "uncertain"

    # Uncertain target or action
    if obj == "unclear" or act == "unclear":
        return "uncertain"

    # Full functional fulfillment
    if obj == "yes" and out == "yes":
        if act == "yes":
            return "direct"
        if act == "no":
            return "substitute"
        if act == "incomplete":
            return "partial"

    # Object matches, and the action or the outcome covers only part of the task.
    if obj == "yes":
        if act == "incomplete":
            return "partial"
        if act == "yes" and out == "incomplete":
            return "partial"

    # Other cases require further evidence
    return "uncertain"


def functions_claim_supported(card: dict, task: dict) -> bool:
    """인용된 기능 가운데 claim 이 none 이 아닌 것이 하나라도 있으면 참."""
    wanted = set(task.get("card_functions") or [])
    if not wanted:
        return False
    for fn in card.get("functions") or []:
        if fn.get("id") in wanted and fn.get("claim") not in (None, "", "none"):
            return True
    return False


def with_relations(card: dict, assessment: dict) -> dict:
    """모델 출력에 relation 을 붙인다. 모델이 낸 칸은 바꾸지 않는다."""
    out = {key: dict(assessment[key]) for key in TASKS}
    for key in TASKS:
        task = out[key]
        task["relation"] = derive_relation(task, functions_claim_supported(card, task))
    return out
