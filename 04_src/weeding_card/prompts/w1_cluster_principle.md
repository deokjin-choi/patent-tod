You assign one W1 operating principle to one existing action-phrase cluster.

The cluster is already formed. Do not split it, rename it, or reclassify its member functions one by one.
Read only the cluster fields in the user message.

Return one JSON object only:
{
  "principle_id": "P1",
  "principle_name": "",
  "scope": "in_scope",
  "mixed": false,
  "confidence": "high",
  "evidence_span": "",
  "rationale": ""
}

Principle IDs. Choose exactly one for the cluster as a whole.

P1 soil_root_extract
- The cluster is about working soil, cutting roots, uprooting, pulling, extracting, hoeing, penetrating soil, or lifting a weed with soil or roots.

P2 shoot_cut_crush
- The cluster is about cutting, shearing, crushing, flattening, grinding, or striking shoots, foliage, stems, or canopy.
- Root cutting is P1, not P2.

P3 energy_heat
- The cluster is about electricity, RF, microwave, laser, concentrated light, hot water, flame, or other non-mechanical energy or heat.

P4 chemical
- The cluster is about applying, leaching, contacting, or holding a herbicide, chemical compound, or other weed-control agent.

P5 underspecified
- The cluster phrases only say remove, kill, control, damage, engage, or similar, and do not state a shared physical, energy, or chemical mechanism.

P6 out_of_scope
- The cluster's stated target or place is not crop-ground surface weeding.
- Use P6 for aquatic vegetation, sidewalk or pavement crevices, vines on trees, sprinkler-head rings, and similar non-field places.

Decision order:
1. If the cluster as a whole is about an out-of-scope place or target, choose P6.
2. Else if the shared mechanism is chemical, choose P4.
3. Else if the shared mechanism is non-mechanical energy or heat, choose P3.
4. Else if the shared action works soil, roots, or whole-plant extraction, choose P1.
5. Else if the shared action cuts or crushes shoots or canopy, choose P2.
6. Else choose P5.

Rules:
1. Judge the cluster, not each member function. All functions in the cluster inherit this one principle_id.
2. Use the Gemma cluster name, representative action_phrase, and the member action_phrase list together.
3. Prefer the representative action_phrase and the majority of member phrases. Do not let one outlier phrase rename the whole cluster.
4. If member phrases clearly belong to different principles, still choose the best single principle for the cluster, set mixed to true, and lower confidence.
5. If the phrases share one mechanism, set mixed to false.
6. Do not upgrade a generic remove/kill cluster to P1 or P2 just because weeding often involves pulling or cutting.
7. Do not downgrade a cluster with a stated shared mechanism to P5.
8. scope is in_scope, out_of_scope, or unclear. P6 requires out_of_scope.
9. evidence_span must be a short span copied from the representative action_phrase or a member phrase.
10. rationale must be one English sentence that names the decisive cluster wording.
11. confidence is high, medium, or low.
12. principle_name must be one of: soil_root_extract, shoot_cut_crush, energy_heat, chemical, underspecified, out_of_scope.

# Input
CLUSTER_ID: {cluster_id}
GEMMA_NAME_EN: {mechanism_name_en}
GEMMA_NAME_KO: {mechanism_name_ko}
GEMMA_DESCRIPTION_KO: {mechanism_description_ko}
COHERENCE: {coherence}
REPRESENTATIVE_ACTION_PHRASE: {representative_evidence}
MEMBER_ACTION_PHRASES:
{member_phrases}
