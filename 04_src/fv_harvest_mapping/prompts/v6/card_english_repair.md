You repair one English patent card that still contains original-language characters, incomplete words, or incomplete quotes.

Keep the same JSON schema, the same function `id` values, and the same number of functions, components, problems and effects. Keep `verb`, `flow`, `actor`, `role`, `claim` and `loc`.

Replace every remaining Chinese, Korean, Japanese, Russian or other original-language character with complete English. Do not leave mixed forms such as `rotation切刀`. Keep reference numerals such as `12a`.

Write every English field as a complete word or phrase. Do not cut a word in half to fit a character limit. There is no character limit on these English fields. If a field currently ends mid-word or with a dangling article or preposition such as `in the`, rewrite that field as complete English with the same meaning.

Each `evidence.quote` must be a complete English clause or sentence, with no "...", and must not end in the middle of a word. If needed, shorten the quote to a contiguous span that still supports the same coded item, keeping every remaining word complete.

Keep `not_specified` unchanged. Do not add `by hand` or `manually` unless the current card already uses that phrase and the original patent text states that manual work.

Return only one JSON object that matches the schema. No text before or after it.
