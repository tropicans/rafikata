---
phase: 06-retrieval-hybrid-koreksi-frasa-kontrol-ui
plan: 01
status: complete
requirements_completed: [LRN-04, LRN-05, LRN-06]
---

# Summary: Phase 6 - Retrieval Hybrid, Koreksi Frasa & Kontrol UI

## Completed
- Added `retrieve_learning_context(conn, uid, lines)` in `app.py` querying `pg_trgm` `similarity()` on `user_corpus` and `user_collocations` (isolated per `owner`) plus global anonymous `correction_stats`, and injected it into `wordfile.check()` / `wordfile.ask()`.
- Expanded `PROMPT` and `PHRASE_RE` in `wordfile.py` to support 1–3 word compound/collocation fixes while forbidding free-form sentence rewriting.
- Added `/api/learning_stats` and `/api/reset_learning` in `app.py` and rendered the **Memori Pembelajaran AI** panel in `static/ui.js`.
- Verified via `docker compose run --rm web python test_app.py` and `node -c static/ui.js`.
