# BKQuiz Project Skill & Engineering Guide

## Overview
BKQuiz is a monorepo AI-powered document-to-quiz and classroom learning platform:
- **Frontend (`frontend/`)**: React 18, TypeScript, Vite 6, Tailwind CSS 4, TanStack React Query, KaTeX, ECharts, STOMP/Ably.
- **Backend (`backend/`)**: Java 17, Spring Boot 4.1, Spring Security, JPA, Flyway (`V1`–`V32`), PostgreSQL/pgvector, MinIO/S3 & local storage, ClamAV, Resend.
- **RAG Service (`rag-service/`)**: Python FastAPI, Alembic, Qdrant, Redis, Google Gemini / Ollama.

## Key Conventions
- **Localization**: All user-facing error messages and validation messages must be in **Vietnamese**.
- **Security**:
  - Never log secrets, JWTs, or refresh tokens.
  - Passwords use BCrypt strength 12.
  - Unverified emails cannot call AI generation, publish content, or join classrooms.
  - No endpoint may create or escalate to `ADMIN` (admin is bootstrapped via `ADMIN_BOOTSTRAP_ENABLED`).
  - Uploaded files are virus-scanned (ClamAV) and served via short-lived signed URLs.
- **Database**: Schema changes must use Flyway (`backend/src/main/resources/db/migration/`) or Alembic (`rag-service/migrations/`). Never modify existing applied migrations.

## Build, Lint & Test Commands
- **Frontend**:
  - `cd frontend && npm run lint`
  - `cd frontend && npm run typecheck`
  - `cd frontend && npm test -- --run`
  - `cd frontend && npm run build`
- **Backend**:
  - `cd backend && ./mvnw verify` (or `.\mvnw.cmd verify` on Windows)
- **RAG Service**:
  - `cd rag-service && pytest`
