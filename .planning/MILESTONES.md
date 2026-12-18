# Milestones

## v1.3 UX Refinement & Mobile Review (2026-12-18)

Fase 7–10 selesai di Docker lokal. Tujuh kebutuhan mencakup konteks koreksi, navigasi seluler, pemulihan login, aksesibilitas, pencarian dan contoh dokumen. [Verifikasi](v1.3-MILESTONE-AUDIT.md).

## v1.2 Adaptive Learning & Phrase RAG (Shipped: 2026-12-17)

**Phases completed:** Phases 5–6 (6/6 requirements)

**Key accomplishments:**
- **Learning Memory & Corpus Extraction (`LRN-01..03`):** Activated `pg_trgm` in PostgreSQL 18 with `correction_stats` (anonymous global stats), `user_collocations`, and `user_corpus` (`gin_trgm_ops` GIN indexes), incremental decision tracking in `/api/save`, and automatic n-gram/snippet extraction with per-user retention.
- **Hybrid RAG, Phrase Fixes, & UI Control (`LRN-04..06`):** `retrieve_learning_context()` injects *top-K* user-isolated context + global stats into AI prompts, `wordfile.py` supports 1–3 word compound/collocation fixes, and UI displays personal learning stats with a reset button.

## v1.1 Enhancements (Shipped: 2026-12-17)

**Phases completed:** Phases 1–4 (16/16 requirements)

**Key accomplishments:**
- **Database & Retention (`DB-01..03`):** `psycopg_pool.ConnectionPool`, `docs` indexes & `created_at`, `ignore_words` & `jobs` tables, and per-user document quota pruning.
- **Security & Validation (`SEC-01..04`):** Masked admin API key, adaptive `HttpOnly`/`Secure` cookies, DOCX ZIP magic-bytes check, and AI endpoint SSRF protection.
- **AI Reliability & Safe Export (`REL-01..04`):** Async AI jobs with batch polling, exponential backoff retries, structured logging, and safe `ValueError` export bounds check.
- **Review UX & Features (`UX-01..05`):** Inline suggestion edits, batch same-word actions, personal & global Ignore List, Word Track Changes export, and history search & stats.

## v1.0 Baseline (Shipped prior to GSD tracking)

**Core delivered:**
- Aplikasi web RafiKata dengan Flask + PostgreSQL 18 + Docker Compose
- Autentikasi Google OAuth 2.0 + Panel Admin
- Parsing & ekspor `.docx` berbasis `lxml` yang mempertahankan formatting run
- Antarmuka review berdampingan dengan dukungan mode gelap dan pintasan keyboard
