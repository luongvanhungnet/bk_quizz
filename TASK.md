# BKQuiz Recommended Updates & Task List

## Recommended Updates
1. **Frontend Code Quality & Test Coverage**:
   - Ensure `frontend` passes `npm run lint`, `npm run typecheck`, and `npm test -- --run` cleanly.
   - Add or strengthen unit tests for core frontend utilities (e.g., `quizLimits.ts` or `cognitive.ts` edge cases).
2. **RAG Service Health & Observability**:
   - Ensure `rag-service` has clean `/health/live` and `/health/ready` responses and verify `pytest` passes on core unit tests.
3. **Documentation & Developer Experience**:
   - Maintain `docs/SRS.txt`, `SKILL.md`, and `TASK.md` up to date.

## Implementation Checklist
- [x] Create `docs/SRS.txt` and commit to git
- [x] Create `SKILL.md` and `TASK.md`
- [x] Add edge-case test in `frontend/src/app/lib/quizLimits.test.ts`
- [x] Run `npm run lint`, `npm run typecheck`, and `npm test -- --run` in `frontend/` (39 test files, 107 tests passed).
- [x] Run `pytest tests/test_health.py` in `rag-service/` (10 passed in `rag-service/.venv`).
- [x] Add an edge-case unit test in `frontend/src/app/lib/cognitive.test.ts` for a tie between L2 and L4.
- [x] Re-run frontend tests after adding the edge case (passed).
