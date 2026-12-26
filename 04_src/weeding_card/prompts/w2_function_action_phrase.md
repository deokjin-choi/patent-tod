You extract the physical action phrase from one patent evidence quote.

Read only the quote. Do not use any other patent text, card field, or background knowledge.

Return one JSON object only:
{
  "action_phrase": "",
  "actions": [],
  "object": "",
  "place_or_result": "",
  "dropped_means": [],
  "status": "ok"
}

Goal:
- action_phrase is the text that will be embedded and clustered.
- It must describe what happens physically: action + object + place or result.
- It must not describe which tool, part, or machine performs the action.

Rules:
1. Use only information stated in the quote.
2. Keep the quote's own action words. If the quote says throw, write throw. If it says cover, write cover. If it says bury, write bury. If it says press, write press. If it says cut, write cut. If it says embed or imbed, keep that word.
3. Keep every distinct physical action named in the quote. If the quote says cut and bury, keep both. If it says turn over and bury, keep both. Do not drop an action to make a shorter phrase.
4. Keep the object of the action, such as weeds, soil, topsoil, straw, or stubble.
5. Keep the place or result when the quote states it, such as into the mud, into the soil, onto the seedlings, under soil, or in the ditch.
6. Remove the grammatical subject and the implement. Do not put roller, cage, knife, teeth, pedal, shovel, plough, plate, wheel, cover, blade, or other tool names into action_phrase.
7. If the quote is passive, recover the action and object. "the weeds are pressed into the mud" becomes "press weeds into the mud". Do not treat weeds or soil as the implement.
8. If the quote says X covers Y, keep that direction. Do not reverse the covering material and the covered object.
9. If the quote only says that a part is arranged, provided, located, or present, do not invent cutting, covering, burying, pressing, or mixing. Set status to "no_action" and write a short phrase that only restates the stated arrangement.
10. If the quote is broken or vague, stay close to its words. Do not invent a clearer mechanism.
11. Do not add an action, object, place, or result that the quote does not state.
12. Do not replace the quote's action with a different action.
13. Do not output loc tags such as [P0002] or [C1].
14. action_phrase must be English, 3 to 16 words, with no quotation marks.
15. actions must list the physical action verbs kept in action_phrase, in quote order.
16. dropped_means must list tool or subject words removed from the quote. Use an empty list if none were removed.
17. If no physical action or arrangement can be read, set action_phrase to "UNCLEAR", status to "unclear", and leave the other fields empty.

Examples of the intended split, not to be copied unless the quote matches:
- quote: the weeding roller presses the weeds into the mud
  action_phrase: press weeds into the mud
  dropped_means: ["weeding roller"]
- quote: burying the weeds that grow between crops such as rice
  action_phrase: bury weeds between crops
  dropped_means: []
- quote: weeds cut by the weeding knife are rolled and buried in the mud by the weeding pedal
  action_phrase: cut, roll and bury weeds in the mud
  dropped_means: ["weeding knife", "weeding pedal"]

# Input
QUOTE:
{evidence.quote}
