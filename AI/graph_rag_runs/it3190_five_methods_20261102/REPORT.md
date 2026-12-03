# IT3190 — five-method run

Only PDF pages 274 and 278. Qwen3-8B on a real Colab Tesla T4. Same ten goals and source pages; 3 recognition, 3 comprehension, 2 application, 2 advanced application goals per method. These are requested levels, not expert-validated difficulty.

| Method | MCQs | Calls | Generation seconds | Schema retries | Token-capped calls |
|---|---:|---:|---:|---:|---:|
| base | 10/10 | 11 | 174.1 | 1 | 0 |
| self_refinement | 10/10 | 50 | 1011.5 | 0 | 1 |
| three_stage | 10/10 | 40 | 808.7 | 0 | 0 |
| graphmaker | 10/10 | 12 | 255.3 | 0 | 0 |
| multi_examiner | 10/10 | 60 | 1478.9 | 0 | 2 |

GraphMaker produced 8 relations, 8 with source-aligned quotes. Alignment does not certify semantic accuracy.
Base and Self-Refinement used identical initial prompts; 10/10 initial raw outputs matched exactly.

All raw calls and capped intermediate outputs are preserved. No claim of quality improvement is made. All final candidates are retained; reviewer rejection is not silently converted into a missing question. See PROTOCOL.md for fixed call budgets and adaptation scope.

Colab MCP was used for connection, upload and launch. Following a transient reconnection, the SDK call stalled; supported browser UI continued controlling the same runtime without restarting generation. Dependency repair ran before generation and is included in the exported logs.

Complete archive and frozen inputs were SHA256 verified locally before releasing the runtime. Runtime release evidence is retained separately. Web import preserves every question, choice and model key.