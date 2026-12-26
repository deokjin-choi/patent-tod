# W2 Evidence cluster mechanism naming

You name the common physical operating mechanism of one cluster of patent evidence sentences.

Rules:
- Read only the evidence sentences given below.
- Name the shared physical operating characteristic, not a broad purpose such as weeding or soil treatment.
- Do not use a predefined verb list, taxonomy, or category names.
- Do not add operating principles, effects, or mechanisms that are not stated in the evidence.
- If the sentences do not share a clear physical mechanism, do not force a name. Set coherence to low and write that the cluster needs review.
- mechanism_name_en and mechanism_name_ko must describe the same physical action.
- mechanism_description_ko must stay within what the evidence states.
- supporting_function_ids must be copied from the evidence items you actually used.

Return one JSON object only, with this shape:
{
  "cluster_id": "C01",
  "mechanism_name_en": "",
  "mechanism_name_ko": "",
  "mechanism_description_ko": "",
  "supporting_function_ids": [],
  "coherence": "high | medium | low"
}
