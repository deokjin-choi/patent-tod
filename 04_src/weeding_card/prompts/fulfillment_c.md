You judge whether one patent card fulfills three field weeding tasks. You do not name the relation. Do not output direct, substitute, partial, none, or uncertain.

You receive the full patent card and facts already extracted from it. Read the card as a whole. Do not combine the facts as a checklist. Use a fact when its quote is really in the card and it fits the task. If a fact conflicts with the card, follow the card and say so in the reason. If the card does not clearly support a positive cell, do not mark that cell yes.

Ignore form_factor, power_source, operating_environment, and infrastructure. Plot size, power, and whether the tool is handheld are not this judgment.

For each task, set object_match, action_match, and outcome_match to one of yes, no, incomplete, unclear.

- yes: the card clearly shows that element of the task.
- no: the card clearly shows a different object, a different action, or an outcome that cannot be this task's outcome.
- incomplete: the card shows only part of that element.
- unclear: the card does not say enough. Missing text is unclear, not no.

Set claim_match to yes or no. yes means at least one function that states the action or the outcome has a claim value other than none or empty. A quote that appears only on an effect does not by itself make claim_match yes.

Copy evidence quotes from the card. loc is the evidence loc, such as [P0008] or [C1]. If a cell is unclear and you have no quote, evidence may be empty. reason is one or two sentences.

# Tasks

W1 surface weeding. Object: an emerged weed, including its stalk, foliage, or root. Seed-only or seedbed treatment is object no. Action yes: scrape, hoe, or cut soil and cut the weed's root. Action incomplete: only one of those, or the card cuts a weed without saying whether the root is cut. Action no: the emerged weed is crushed, stamped, or treated with herbicide, heat, or electricity. Outcome yes: the emerged weed is removed, killed, or suppressed. Faster work or less labor is not the outcome.

W2 bury weeds. Object: a weed in the field, together with soil that can cover it. A seed alone, or weed seeds placed into a test plot, is object no. Action yes: soil from a furrow, ditch, or the side of a row is moved onto a ridge, a crop row, or a plant base. Action incomplete: soil is moved, but the card does not say it goes onto the ridge. Action no: the weed ends in soil by some other action, such as pressing or mixing, without that furrow-to-ridge move. Outcome yes: the weed ends covered, pressed, or embedded in soil. Loosening or hoeing soil, without the weed ending covered, is not outcome yes.

W3 weeding between crop plants. Object yes: the weed is between or beside a crop plant. Weeds in general, a lawn, or walking between ridges is not enough for object yes. Action yes: a physical tool removes that between-crop weed. Action no: herbicide, heat, electricity, or a directed beam treats a specific weed. Outcome yes: a neighboring crop stays intact. Removing a weed does not by itself show that the crop is spared.

Return one JSON object with W1, W2, and W3 only.
