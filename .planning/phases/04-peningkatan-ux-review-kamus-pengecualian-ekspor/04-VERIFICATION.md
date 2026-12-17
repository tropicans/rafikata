---
phase: 04-peningkatan-ux-review-kamus-pengecualian-ekspor
status: passed
verified_at: 2026-12-17
---

# Verification: Phase 4

- **UX-01**: Verified `/api/save` with `edits` updates `c['new']` and persists in DB.
- **UX-02**: Verified `same_yes` / `same_no` batch actions in `static/ui.js`.
- **UX-03**: Verified personal and global `ignore_words` filter out matching words on subsequent uploads.
- **UX-04**: Verified `download` with `track_changes=1` emits `<w:del ...>` and `<w:ins ...>` in `word/document.xml`.
- **UX-05**: Verified `/api/state` returns `created_at`, `total`, `approved`, `pending` and `#doc-search` filters rows in `static/ui.js`.
- **Command**: `docker compose run --rm web python test_app.py` -> exit code 0.
