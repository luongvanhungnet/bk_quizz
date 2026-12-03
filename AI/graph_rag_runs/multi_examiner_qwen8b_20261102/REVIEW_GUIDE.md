# Review guide

Apply the same four criteria as previous BKQuiz pilots: clear goal-aligned question; source-supported model answer; exactly one semantically correct choice; plausible distinct distractors. Invalid JSON/schema and null fail a positive task. A negative task needs actual model JSON null, not host rejection.

Choose all source-defensible letters before seeing model key. Synonyms, subsets and overlapping categories can make more than one choice correct. Literal quotation alignment and valid JSON are not proof of semantic correctness. Judge against native slide text, plus explicit hypothetical facts given in the question or frozen goal. The small external corpus supports pedagogical exploration but cannot establish a missing slide-specific number.

Actual Bloom is separate from the requested label: remember_understand, apply, analyze, evaluate, design_selection, create, unclassifiable. A definition with the word analyze remains recall. Simple execution or substitution is apply. Analyze requires relating/decomposing scenario components; evaluate requires judging alternatives or a claim against explicit criteria. Selecting one prewritten design is a design_selection proxy and does not establish actual creation by a learner.

Keep every output, including failed revisions and gate rejections. Do not select favorable examples only. Reviewer is Codex with prior project knowledge, not an independent teacher; hidden labels/key do not guarantee full blinding. Freeze source grades before reading the condition mapping. Reuse partial grades only when exact packet-content SHA matches.

HOTS-01 conservatively checks unstated likelihood positivity: common zero likelihoods may produce two zero posteriors when other hypotheses account for the observation. Under an additional common-positive-likelihood assumption, the intended No would follow. Record this ambiguity explicitly; do not change source grades after opening condition labels. Quality failures of those outputs also involve mismatched/overlapping alternatives, so the comparison must not rest only on this edge case.
