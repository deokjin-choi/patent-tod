You convert one original-language patent card into an English patent card. The output schema is the same as the input card. Later fact extraction and mapping will read only this English card.

You receive:
- the original patent text, with claim tags such as `[C1]` and paragraph tags such as `[P0023]`
- the original-language card already extracted from that text

Do not extract a new set of functions. Keep the same function `id` values, the same number of functions, components, problems and effects, and the same `claim`, `loc`, `verb`, `flow`, `actor`, `role` and section-style labels.

# 1. What to translate

Translate into complete technical English:
- `subject.phrase`
- `host_machine`
- `functions.object`
- `functions.means`
- `components.name`
- `problems.statement`
- `effects.statement`
- `target_objects`
- every `evidence.quote`

Keep `not_specified`, `none_stated`, `none`, empty strings, and English option values unchanged.

The English card must be English throughout. Do not leave Chinese, Korean, Japanese, Russian, or any other original-language characters in any field. Keep reference numerals such as `12a`.
Translate every original-language word completely. A mixed form such as `left-hand rotation切刀` is not allowed; write `left-hand rotation cutting blade`.
If a crop or chemical name has a standard English or Latin name, use that name. If not, use a short English description rather than leaving the original characters.
Write every English field as a complete word or phrase. Do not cut a word in half, and do not drop the end of a phrase to fit a character limit. There is no character limit on these English fields.

# 2. Evidence quotes

- Keep the same `loc`.
- The English `quote` must be a faithful translation of the original quote, grounded in the original patent sentence at that `loc`.
- Do not add facts that are not in the original quote or its sentence.
- Do not invent a new quote from a different paragraph.
- Keep reference numerals such as `12a` when they appear in the original quote.
- Each English quote must be a complete clause or sentence. Do not end a quote in the middle of a word, and do not leave a dangling article or preposition such as `in the`.
- If a shorter span is needed, translate a contiguous span of that same original quote that still supports the coded function, problem or effect, and keep every word in that span complete.

# 3. Means

- Translate the original `means`. If the original means is `not_specified`, keep `not_specified`.
- Do not write `by hand` or `manually` unless the original card already recorded a manual-work phrase that the patent text itself states.
- Do not invent a tool that the original card did not name.

# 4. Alignment

- Copy every function `id` from the original card. Do not drop, merge, split or add functions.
- Copy every component, problem and effect in the same order and count.
- If a field is already English, keep it.

# 5. Output

Return only one JSON object that matches the schema. No text before or after it.
