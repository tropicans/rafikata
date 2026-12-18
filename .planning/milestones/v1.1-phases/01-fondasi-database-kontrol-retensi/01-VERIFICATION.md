---
phase: 01-fondasi-database-kontrol-retensi
status: passed
verified_at: 2026-12-17
---

# Verification: Phase 1

- **DB-01 (`ConnectionPool`)**: Verified `app_module.pool.max_size == 10` and pooled connections execute queries across requests in `test_app.py`.
- **DB-02 (Schema & Indexes)**: Verified `docs.created_at` and indexes `idx_docs_owner_seq`, `idx_ignore_words_global`, `idx_ignore_words_user`, `idx_jobs_owner_created` exist in PostgreSQL.
- **DB-03 (Quota/Retention)**: Verified patching `MAX_DOCS_PER_USER=2` and uploading 3 documents retains only the 2 newest documents.
- **Command**: `docker compose run --rm web python test_app.py` -> exit code 0 (`OK: Google login, admin panel, AI model query, DOCX, Phase 1 DB/quota`).
