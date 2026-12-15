"""모델 호출 없이 사실 집계만 검사한다."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aggregate_facts import aggregate, inspect_fact

CARD = Path("/mnt/e/patent-tod/05_data/agri/weeding-patents-detail-2004-2026-simplefamily/card_v5/gemma4_31b-it-q4_K_M/CN104145603A.json")
PRESS = "some weeds are also cut up with a hay cutter to have pressed enter in earth"
WEED = "a front press box is installed. A front press box only thicker iron wire bending forms, and middlely weeds above can be overwhelmed"


def fact(answer="no", function_id=0, loc="", quote=""):
    return {"answer": answer, "function_id": function_id, "loc": loc, "quote": quote}


def blank():
    keys = [
        "W1_emerged_weed", "W1_seed_only", "W1_scrape_soil", "W1_cut_root", "W1_shoot_only", "W1_weed_cut",
        "W1_other_principle", "W1_removed", "W2_weed", "W2_soil_moves_to_ridge", "W2_soil_displaced",
        "W2_other_burial_principle", "W2_weed_in_soil", "W3_between_crop", "W3_spares_crop",
        "W3_physical_selective", "W3_other_selective",
    ]
    return {key: fact() for key in keys}


def fn(fid, quote, loc="[C1]", claim="[C1]", role="main"):
    return {
        "id": fid,
        "verb": "remove",
        "object": "weeds",
        "means": "blade",
        "claim": claim,
        "role": role,
        "evidence": [{"loc": loc, "quote": quote}],
    }


def card_with(*functions, problems=None, effects=None):
    return {"functions": list(functions), "problems": problems or [], "effects": effects or []}


class AggregateFactsTest(unittest.TestCase):
    def test_press_into_earth_is_w2_substitute(self):
        """잡초를 잘라 흙 속으로 누르는 원리는 W2 대체다. 특허번호로 분기하지 않는다."""
        card = json.loads(CARD.read_text(encoding="utf-8"))["output"]
        facts = blank()
        facts["W2_weed"] = fact("yes", 2, "[P0009]", WEED)
        facts["W2_other_burial_principle"] = fact("yes", 3, "[P0008]", PRESS)
        facts["W2_weed_in_soil"] = fact("yes", 3, "[P0008]", PRESS)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["object_match"], "yes")
        self.assertEqual(got["action_match"], "no")
        self.assertEqual(got["outcome_match"], "yes")
        self.assertEqual(got["relation"], "substitute")
        self.assertTrue(got["claim_supported"])

    def test_furrow_soil_to_ridge_is_w2_direct(self):
        quote = "furrow soil is moved onto the ridge and covers the weeds"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", quote)
        facts["W2_soil_moves_to_ridge"] = fact("yes", 1, "[C1]", quote)
        facts["W2_weed_in_soil"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual((got["object_match"], got["action_match"], got["outcome_match"], got["relation"]), ("yes", "yes", "yes", "direct"))

    def test_burial_outcome_without_named_principle_is_substitute(self):
        quote = "the weeds are buried in the soil after the pass"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", quote)
        facts["W2_weed_in_soil"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["object_match"], "yes")
        self.assertEqual(got["action_match"], "no")
        self.assertEqual(got["outcome_match"], "yes")
        self.assertEqual(got["relation"], "substitute")

    def test_soil_move_without_burial_outcome_is_uncertain(self):
        quote = "soil from the furrow is moved onto the crop row"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", quote)
        facts["W2_soil_moves_to_ridge"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["action_match"], "yes")
        self.assertEqual(got["outcome_match"], "unclear")
        self.assertEqual(got["relation"], "uncertain")

    def test_problem_quote_does_not_establish_outcome(self):
        quote = "weeds remain because nothing presses them into the earth"
        card = card_with(problems=[{"evidence": [{"loc": "[P0001]", "quote": quote}]}])
        facts = blank()
        facts["W2_weed_in_soil"] = fact("yes", 0, "[P0001]", quote)
        info = inspect_fact(card, facts, "W2_weed_in_soil")
        self.assertEqual(info["reason"], "problem_not_achievement")
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["outcome_match"], "unclear")
        self.assertNotEqual(got["relation"], "substitute")

    def test_quote_on_wrong_function_is_rejected(self):
        quote = "some weeds are also cut up with a hay cutter to have pressed enter in earth"
        card = json.loads(CARD.read_text(encoding="utf-8"))["output"]
        facts = blank()
        facts["W2_other_burial_principle"] = fact("yes", 2, "[P0008]", quote)
        info = inspect_fact(card, facts, "W2_other_burial_principle")
        self.assertEqual(info["status"], "rejected")
        self.assertEqual(info["reason"], "quote_not_on_function")
        self.assertFalse(aggregate(card, facts)["W2"]["action_match"] == "no")

    def test_missing_claim_support_is_uncertain(self):
        quote = "the cutter presses cut weeds into the mud"
        card = card_with(fn(1, quote, claim="none"))
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", quote)
        facts["W2_other_burial_principle"] = fact("yes", 1, "[C1]", quote)
        facts["W2_weed_in_soil"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["action_match"], "no")
        self.assertEqual(got["outcome_match"], "yes")
        self.assertFalse(got["claim_supported"])
        self.assertEqual(got["relation"], "uncertain")

    def test_generic_weed_cut_is_partial_and_place_is_not_crop_safety(self):
        cut = "the blade cuts the weeds in the row"
        place = "weeds standing between the crop plants are in the tool path"
        card = card_with(fn(1, cut), fn(2, place))
        facts = blank()
        facts["W1_emerged_weed"] = fact("yes", 1, "[C1]", cut)
        facts["W1_weed_cut"] = fact("yes", 1, "[C1]", cut)
        facts["W1_removed"] = fact("yes", 1, "[C1]", cut)
        facts["W3_between_crop"] = fact("yes", 2, "[C1]", place)
        facts["W3_physical_selective"] = fact("yes", 2, "[C1]", place)
        got = aggregate(card, facts)
        self.assertEqual(got["W1"]["action_match"], "incomplete")
        self.assertNotEqual(got["W1"]["action_match"], "yes")
        self.assertEqual(got["W3"]["object_match"], "yes")
        self.assertEqual(got["W3"]["outcome_match"], "unclear")
        self.assertEqual(got["W3"]["relation"], "uncertain")

    def test_exact_short_quote_is_kept_and_short_span_is_not(self):
        card = card_with(fn(1, "bury weeds"))
        facts = blank()
        facts["W2_weed_in_soil"] = fact("yes", 1, "[C1]", "bury weeds")
        self.assertEqual(inspect_fact(card, facts, "W2_weed_in_soil")["status"], "accepted")
        facts["W2_weed_in_soil"] = fact("yes", 1, "[C1]", "bury")
        self.assertEqual(inspect_fact(card, facts, "W2_weed_in_soil")["reason"], "span_too_short")

    def test_effect_quote_can_support_burial_outcome(self):
        quote = "the weeds are covered by the soil thrown onto the ridge"
        card = card_with(
            fn(1, "furrow soil is moved onto the ridge"),
            effects=[{"evidence": [{"loc": "[E1]", "quote": quote}]}],
        )
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", "furrow soil is moved onto the ridge")
        facts["W2_soil_moves_to_ridge"] = fact("yes", 1, "[C1]", "furrow soil is moved onto the ridge")
        facts["W2_weed_in_soil"] = fact("yes", 0, "[E1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["outcome_match"], "yes")
        self.assertEqual(got["relation"], "direct")
        self.assertTrue(got["claim_supported"])

    def test_soil_displaced_without_ridge_is_partial_not_missing_info(self):
        quote = "the tool turns soil beside the crop but does not say where it goes"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", quote)
        facts["W2_soil_displaced"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["action_match"], "incomplete")
        self.assertEqual(got["outcome_match"], "unclear")
        self.assertEqual(got["relation"], "partial")

    def test_unrelated_functions_do_not_make_w2_direct(self):
        move = "furrow soil is moved onto the ridge beside the crop"
        bury = "weeds collected elsewhere are later buried in soil"
        card = card_with(fn(1, move), fn(2, bury))
        facts = blank()
        facts["W2_weed"] = fact("yes", 2, "[C1]", bury)
        facts["W2_soil_moves_to_ridge"] = fact("yes", 1, "[C1]", move)
        facts["W2_weed_in_soil"] = fact("yes", 2, "[C1]", bury)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["action_match"], "yes")
        self.assertEqual(got["outcome_match"], "unclear")
        self.assertNotEqual(got["relation"], "direct")

    def test_removed_without_emerged_can_be_substitute(self):
        quote = "the roller crushes emerged weeds until they die"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W1_other_principle"] = fact("yes", 1, "[C1]", quote)
        facts["W1_removed"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W1"]
        self.assertEqual(got["object_match"], "yes")
        self.assertEqual(got["action_match"], "no")
        self.assertEqual(got["outcome_match"], "yes")
        self.assertEqual(got["relation"], "substitute")

    def test_weed_name_alone_stays_uncertain_for_w2(self):
        quote = "the blade removes weeds from the field surface"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W2_weed"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W2"]
        self.assertEqual(got["object_match"], "yes")
        self.assertEqual(got["action_match"], "unclear")
        self.assertEqual(got["outcome_match"], "unclear")
        self.assertEqual(got["relation"], "uncertain")

    def test_physical_selective_implies_between_for_w3_object(self):
        quote = "a finger weeder pulls weeds that stand between crop plants"
        card = card_with(fn(1, quote))
        facts = blank()
        facts["W3_physical_selective"] = fact("yes", 1, "[C1]", quote)
        facts["W3_spares_crop"] = fact("yes", 1, "[C1]", quote)
        got = aggregate(card, facts)["W3"]
        self.assertEqual(got["object_match"], "yes")
        self.assertEqual(got["action_match"], "yes")
        self.assertEqual(got["outcome_match"], "yes")
        self.assertEqual(got["relation"], "direct")

    def test_empty_w3_facts_stay_uncertain(self):
        card = card_with(fn(1, "a handle joins two tool heads"))
        got = aggregate(card, blank())["W3"]
        self.assertEqual(got["object_match"], "unclear")
        self.assertEqual(got["relation"], "uncertain")


if __name__ == "__main__":
    unittest.main()
