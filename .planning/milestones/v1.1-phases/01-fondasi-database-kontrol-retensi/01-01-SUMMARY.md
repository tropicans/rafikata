---
phase: 01-fondasi-database-kontrol-retensi
plan: 01
status: complete
requirements_completed: [DB-01, DB-02, DB-03]
---

# Summary: Phase 1 - Fondasi Database & Kontrol Retensi

## Completed
- Added `psycopg-pool>=3.2,<4` to `requirements.txt` and replaced per-request `psycopg.connect` with `ConnectionPool` (`min_size=1, max_size=10, check=ConnectionPool.check_connection`) in `app.py`.
- Added v1.1 schema migrations in `app.py`: `docs.created_at`, `idx_docs_owner_seq`, `ignore_words` (with global & per-user unique partial indexes), and `jobs` table (`idx_jobs_owner_created`).
- Implemented per-user document retention pruning (`MAX_DOCS_PER_USER`, default `25`) on `upload`.
- Verified via `docker compose build web` and `docker compose run --rm web python test_app.py`.
