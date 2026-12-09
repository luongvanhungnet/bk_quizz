# Recommended Updates for BKQuiz

1. **Frontend**:
   - Run `npm run lint`, `npm run typecheck`, and `npm test -- --run` in `frontend/` and fix any issues or add missing edge-case unit tests in `frontend/src/app/lib/quizLimits.test.ts`.
2. **RAG Service**:
   - Verify `rag-service/tests/test_health.py` passes and ensure health endpoints return consistent structured metadata.
3. **Repository Hygiene**:
   - Keep `SKILL.md`, `TASK.md`, and `docs/SRS.txt` synchronized with the codebase.
