# IT3190: five-method quiz generation

This is a fresh paired generation experiment. Previous outputs are not reused.

- Only two native text page snapshots from IT3190, PDF pages 274 and 278 (slide numbers 23 and 27), are supplied. No IT4653 or IT3323 material is included.
- All five conditions use the same ten goals and pinned Qwen/Qwen3-8B revision, NF4 double quantization, FP16 computation, greedy decoding, thinking disabled, batch one on Colab T4.
- Target distribution per set: three recognition, three comprehension, two application, two advanced application (analysis/evaluation). These are requested levels, not a claim that every generated item achieves its target.
- No reference answer is supplied to any condition. The question stage of the three-stage condition predicts its own answer.
- Order: base, self-refinement, three-stage, GraphMaker, Multi-Examiner. One model is loaded for the whole experiment.
- Base: one full MCQ generation call.
- Self-refinement: initial MCQ followed by exactly two critique/revision cycles. A malformed revision does not overwrite a structurally valid previous candidate. Critic receives shuffled choices without the answer key.
- Three-stage: question and answer; source-grounded explanation/verification; three distractors and assembled MCQ; final critique recorded separately. Questions are retained for inspection even if the critic flags them.
- GraphMaker: real knowledge-graph-maker 0.2.1 extraction, at most four direct relations per page, using the same local model. Exact source quote alignment gates relation inclusion. Original source text remains present. Quote matching alone does not establish semantic correctness.
- Multi-Examiner is an adaptation, not the authors' original implementation or a paper reproduction. Four sequential roles share one model: Identificador, Explorador, Fabricator and Revisor. Tools include a logged lexical search over the two frozen source pages, the same GraphMaker graph and Bloom criteria. There is no external domain corpus or paid API. At most one revision, then a final critique. Rejections are recorded, not hidden by filtering the displayed candidate set.
- Each final output has at most one uniform schema retry if malformed or null. All original calls are retained. The host never fabricates a replacement question.
- Schema checks establish four text-distinct choices and one model-marked key. They do not establish correctness, semantic uniqueness, distractor plausibility or cognitive difficulty.
- Every model call stores full messages, output, token counts, token-cap flag and elapsed time. All stage results are checkpointed. Resume skips completed calls and questions.
- Export and locally verify the complete result archive before `runtime.unassign()`. Perform web import and any source review locally after GPU release.

The dependency bootstrap initially lacked GraphMaker's optional client imports. The first process stopped before model generation. A separate logged dependency repair installs registry packages and resumes the same frozen runtime. CUDA torch is preserved; unused GraphMaker dependency declarations may conflict with current Colab packages. Actual model execution is the relevant compatibility check, not a clean dependency resolver claim.
