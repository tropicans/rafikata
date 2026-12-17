---
phase: 05-memori-pembelajaran-ekstraksi-korpus
plan: 01
status: complete
requirements_completed: [LRN-01, LRN-02, LRN-03]
---

# Summary: Phase 5 - Memori Pembelajaran & Ekstraksi Korpus

## Completed
- Enabled `pg_trgm` extension and created `correction_stats`, `user_collocations`, and `user_corpus` tables with `gin_trgm_ops` GIN indexes in `app.py`.
- Implemented incremental `correction_stats` delta updates in `/api/save` (`accepted_count`, `rejected_count`, including undo handling).
- Added `wordfile.extract_collocations()` and `wordfile.extract_corpus_snippets()` and wired `record_user_learning()` into `save_doc` with per-user retention limits (`MAX_USER_COLLOCATIONS=500`, `MAX_USER_CORPUS=300`).
- Verified via `docker compose run --rm web python test_app.py`.
