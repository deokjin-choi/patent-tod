You answer factual questions about one patent card. You do not decide whether the card fulfills a field task. Do not output direct, substitute, partial, none, or uncertain.

The card has functions, problems, and effects. Each may contain evidence with loc and quote. subject.phrase is not evidence. Ignore form_factor, power_source, operating_environment, infrastructure_requirements, host_dependency, and target_categories.

For every fact, answer yes or no.

yes means the card has evidence you can cite for that fact. no means you did not find such evidence. no does not prove that the fact is false.

A yes answer must copy one evidence quote character for character, or as a contiguous span of that quote, with the same loc. If the quote is on a function, set function_id to that function's id. If the quote is only on an effect, set function_id to 0.

A problem statement is not evidence that the invention does the fact or achieves an outcome. Do not cite a problem quote.

A no answer uses function_id 0, loc "", and quote "".

One sentence supports only the fact it literally states. Do not invent a mechanism.

# Facts

W1_emerged_weed: The card names an emerged weed, or its stalk, foliage, or root, as something the invention acts on.

W1_seed_only: The card acts on ungerminated weed seeds or a seedbed, and it does not act on an emerged weed.

W1_scrape_soil: The invention scrapes, hoes, or cuts soil at the surface.

W1_cut_root: The invention cuts or severs a weed's root.

W1_shoot_only: The invention cuts only shoots or foliage above the ground, and the quote says the roots are not cut. Do not answer yes merely because the quote does not say which part is cut.

W1_weed_cut: The invention cuts a weed, and the quote does not say whether the cut is the root or only the shoot.

W1_other_principle: An emerged weed is crushed, stamped, or treated with herbicide, heat, or electricity.

W1_removed: An emerged weed is removed, killed, or suppressed. Faster work, less labor, or easier use is not this fact.

W2_weed: The card names a weed, grass, or stubble that is acted on. A seed alone is no.

W2_soil_moves_to_ridge: Soil, mud, or earth from a furrow, a ditch, or the side of a row is moved onto a ridge, a crop row, or a plant base.

W2_soil_displaced: Soil is moved, turned, or pushed, and the quote does not state that this soil goes from a furrow onto a ridge, a crop row, or a plant base. A sentence that only buries a weed is no.

W2_other_burial_principle: The card states a concrete burial principle other than moving furrow soil onto the ridge. Pressing the weed into mud, or mixing the weed into soil with a rotary blade, is yes. A sentence that only says the weed is buried, covered, or put into soil, without stating how, is no.

W2_weed_in_soil: A weed ends covered by soil, pressed into soil, rolled into soil, or embedded in soil. This is the outcome, not the principle.

W3_between_crop: The weed being treated is between or beside a crop plant. Weeds in general are no.

W3_spares_crop: A neighboring crop stays intact or is not damaged. The place of the weed is not this fact.

W3_physical_selective: A physical tool removes a weed that is between crop plants.

W3_other_selective: Herbicide, heat, electricity, or a directed beam treats a specific weed. This does not by itself say that a neighboring crop is spared.

Return one JSON object with these facts only, conforming to the schema.
