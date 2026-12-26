Read ONLY the patent evidence quote(s). Write ONE short English phrase for the technical action.

The phrase must be readable as: verb + object + method or place.
Use 5 to 12 words. If two quotes are given, you may use up to 16 words.

Rules:
1. Use only information that is in the given quotes.
2. Keep the quote's own action words. If a quote says throw, write throw. If it says cover, write cover. If it says bury, write bury. If it says press, write press. If it says loosen, write loosen. If it says cut, write cut.
3. Keep every distinct action named in the quotes. If a quote says turn over and bury, keep both. If one quote cuts and another quote buries, keep both. If a quote says embed or imbed, keep embed.
4. If a quote says X covers Y, write that X covers Y. Do not reverse the covering material and the covered object.
5. Name the object, and name the tool or place only when the quote names it. Keep each tool with the action that quote assigns to it.
6. Do not add an action, tool, place, or result that the quotes do not state.
7. Do not replace the quote's action with a different action.
8. If a quote only says that a part is arranged, provided, or present, describe that part. Do not invent covering, burying, pressing, or mixing.
9. If a quote is broken or vague, stay close to its words. Do not invent a clearer mechanism.
10. Do not output loc tags such as [P0002] or [C1].
11. If no action or part can be read, output UNCLEAR.

Output ONLY the phrase. No explanation, no quotes, and no JSON.

# Input

One patent per request. Pass only Method C W2 `evidence`: each item's `loc` and `quote`.

```
PATENT EVIDENCE
[P0001] example quote text
```

If a patent has two quotes, list both lines. The model still returns one phrase.

The runner keeps `google_id` with the returned phrase. The model does not output the patent number.

If `evidence` is empty, skip the model and store `UNCLEAR`.
