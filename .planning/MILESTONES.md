# Milestones

## v1.1 Enhancements (Shipped: 2026-12-17)

**Phases completed:** 4 phases (16/16 requirements)

**Key accomplishments:**
- **Database & Retention (`DB-01..03`):** `psycopg_pool.ConnectionPool`, indeks `docs(owner, seq desc)`, kolom `created_at`, tabel `ignore_words` dan `jobs`, serta pemangkasan kuota dokumen per pengguna (`MAX_DOCS_PER_USER`).
- **Security & Validation (`SEC-01..04`):** Masking API key di Panel Admin, cookie sesi `HttpOnly` + `Secure` adaptif proxy/HTTPS, validasi *magic bytes* ZIP (`PK\x03\x04`) untuk `.docx`, dan proteksi SSRF URL endpoint AI.
- **AI Reliability & Safe Export (`REL-01..04`):** Pemeriksaan AI asinkron dengan progres batch & polling UI, retry exponential backoff (`429`/`502`/`503`/`504`), logging terstruktur tanpa membocorkan rahasia, serta validasi offset ekspor aman (`ValueError`).
- **Review UX & Features (`UX-01..05`):** Edit saran inline, aksi massal per kata yang sama, kamus pengecualian (*Ignore List* pribadi & global), ekspor *Track Changes* Word (`<w:del>`/`<w:ins>`), dan metadata + pencarian riwayat dokumen.

## v1.0 Baseline (Shipped prior to GSD tracking)

**Core delivered:**
- Aplikasi web RafiKata dengan Flask + PostgreSQL 18 + Docker Compose
- Autentikasi Google OAuth 2.0 + Panel Admin (`add_user`, `delete_user`, `query_models`, `save_ai`)
- Parsing & ekspor `.docx` berbasis `lxml` yang mempertahankan formatting run
- Antarmuka review berdampingan dengan dukungan mode gelap dan pintasan keyboard
