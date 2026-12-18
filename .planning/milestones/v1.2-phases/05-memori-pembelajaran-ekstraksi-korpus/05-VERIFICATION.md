---
phase: 05-memori-pembelajaran-ekstraksi-korpus
status: passed
verified_at: 2026-12-17
---

# Verification: Phase 5

- **LRN-01**: Verified `pg_trgm` extension and GIN trigram indexes (`idx_user_collocations_trgm`, `idx_user_corpus_trgm`) exist in PostgreSQL 18.
- **LRN-02**: Verified `/api/save` increments `accepted_count` and decrements on undo (`''`).
- **LRN-03**: Verified `user_collocations` and `user_corpus` are populated for the document owner on upload.
- **Command**: `docker compose run --rm web python test_app.py` -> exit code 0.
