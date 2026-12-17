# Phase 1: Fondasi Database & Kontrol Retensi - Context

**Gathered:** 2026-12-17
**Status:** Decided (Recommended defaults)

## Decisions

### Connection Pooling (`DB-01`)
- Gunakan `psycopg_pool.ConnectionPool` (`psycopg-pool>=3.2,<4`) dengan `min_size=1`, `max_size=10`, `check=ConnectionPool.check_connection`, serta `kwargs={'autocommit': True, 'row_factory': dict_row}`.
- `db()` mengambil koneksi dari `pool.getconn()` dan `teardown_appcontext` mengembalikannya via `pool.putconn(conn)`.
- Sediakan akses `pool.connection()` untuk thread latar belakang (Fase 3).

### Skema & Index (`DB-02`)
- Tambah `created_at timestamptz not null default now()` pada `docs`.
- Tambah index `idx_docs_owner_seq on docs(owner, seq desc)`.
- Tambah tabel `ignore_words` (mendukung global `owner IS NULL` dan per-user `owner IS NOT NULL`) dengan unique partial index pada `(word)` dan `(owner, word)`.
- Tambah tabel `jobs` untuk pelacakan status pemeriksaan AI asinkron di Fase 3.

### Kontrol Retensi / Kuota (`DB-03`)
- Terapkan batas kuota dokumen per pengguna via `MAX_DOCS_PER_USER` (default `25`).
- Setiap unggahan baru otomatis memangkas dokumen terlama milik pengguna tersebut di luar batas kuota agar penyimpanan `bytea` terkendali.
