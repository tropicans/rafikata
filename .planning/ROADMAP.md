# Roadmap: RafiKata

## Overview

Milestone v1.1 Enhancements meningkatkan keandalan pemrosesan AI untuk dokumen besar, memperkuat keamanan konfigurasi dan sesi, mengoptimalkan koneksi serta skema PostgreSQL, dan memperkaya pengalaman review dokumen di RafiKata. Perjalanan dimulai dari fondasi database dan kontrol retensi, dilanjutkan dengan penguatan keamanan input/konfigurasi, pemrosesan AI asinkron yang tahan gangguan serta ekspor aman, dan diakhiri dengan fitur UX review, kamus pengecualian, *Track Changes*, serta pencarian riwayat.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3, 4): Planned milestone work
- Decimal phases (e.g., 2.1): Urgent insertions (marked with INSERTED)

- [x] **Phase 1: Fondasi Database & Kontrol Retensi** - Connection pooling PostgreSQL, migrasi skema/index v1.1, dan kuota dokumen per pengguna
- [x] **Phase 2: Keamanan Konfigurasi & Validasi Input** - Masking API key admin, hardening session cookie, validasi magic bytes DOCX, dan proteksi URL endpoint AI
- [x] **Phase 3: Keandalan Pemrosesan AI & Ekspor Aman** - Pemrosesan AI asinkron dengan progres batch, retry/backoff, logging terstruktur, dan validasi offset ekspor aman
- [x] **Phase 4: Peningkatan UX Review, Kamus Pengecualian & Ekspor** - Edit saran inline, aksi massal per kata, Ignore List, ekspor Track Changes, serta metadata dan pencarian riwayat

## Phase Details

### Phase 1: Fondasi Database & Kontrol Retensi
**Goal**: Koneksi PostgreSQL efisien melalui connection pooling, skema mendukung seluruh fitur v1.1, dan penyimpanan dokumen tetap terkendali.
**Depends on**: Nothing (first phase)
**Requirements**: DB-01, DB-02, DB-03
**Success Criteria** (what must be TRUE):
  1. Aplikasi melayani request secara konkuren menggunakan `psycopg_pool.ConnectionPool` tanpa membuka koneksi PostgreSQL baru per request.
  2. Skema PostgreSQL memiliki index `docs(owner, seq desc)`, kolom `created_at` pada `docs`, tabel `ignore_words`, serta struktur tracking job pemeriksaan.
  3. Pengunggahan dokumen baru menegakkan batas kuota per pengguna dengan membersihkan dokumen tertua/terlampaui sehingga penyimpanan `bytea` terkendali.
**Plans**: TBD

### Phase 2: Keamanan Konfigurasi & Validasi Input
**Goal**: Kredensial AI, sesi pengguna, berkas unggahan, dan panggilan endpoint AI terlindungi dari kebocoran serta penyalahgunaan input.
**Depends on**: Phase 1
**Requirements**: SEC-01, SEC-02, SEC-03, SEC-04
**Success Criteria** (what must be TRUE):
  1. Endpoint `admin_data` mengembalikan `ai_api_key` dalam bentuk tersamar (masked), dan `save_ai` hanya memperbarui key di database bila admin mengirim nilai baru.
  2. Cookie sesi Flask mengaktifkan `SESSION_COOKIE_HTTPONLY=True` dan `SESSION_COOKIE_SECURE` secara adaptif saat request datang melalui HTTPS/proxy.
  3. Endpoint `upload` menolak berkas non-ZIP yang hanya berganti ekstensi `.docx` dengan memvalidasi *magic bytes* `PK\x03\x04`.
  4. Endpoint `query_models` dan `save_ai` menolak URL endpoint AI dengan skema non-HTTP(S) atau host metadata cloud internal (mis. `169.254.169.254`), sambil tetap mengizinkan endpoint lokal sah seperti `host.docker.internal` dan `127.0.0.1`.
**Plans**: TBD

### Phase 3: Keandalan Pemrosesan AI & Ekspor Aman
**Goal**: Pemeriksaan dokumen besar berjalan asinkron tanpa timeout HTTP, tahan terhadap error sementara AI, memiliki logging aman, dan ekspor `.docx` bebas crash.
**Depends on**: Phase 1
**Requirements**: REL-01, REL-02, REL-03, REL-04
**Success Criteria** (what must be TRUE):
  1. Pengguna dapat mengunggah dokumen besar dan memantau progres pemeriksaan AI per batch melalui polling UI tanpa memicu timeout HTTP.
  2. Pemanggilan endpoint AI (`ask()`) otomatis melakukan retry dengan exponential backoff untuk error sementara (`429`, `502`, `503`, timeout/koneksi).
  3. Error penting (OAuth callback, `query_models`, `upload`/AI check, `export`) tercatat di server menggunakan `logging` terstruktur tanpa membocorkan kredensial.
  4. Fungsi `wordfile.export()` menggunakan validasi offset eksplisit yang aman dan mengembalikan error terkendali jika terjadi ketidakcocokan.
**Plans**: TBD
**UI hint**: yes

### Phase 4: Peningkatan UX Review, Kamus Pengecualian & Ekspor
**Goal**: Pengguna memiliki kontrol penuh saat meninjau koreksi kata, mengelola pengecualian, mengekspor *Track Changes*, dan mencari riwayat dokumen.
**Depends on**: Phase 1, Phase 3
**Requirements**: UX-01, UX-02, UX-03, UX-04, UX-05
**Success Criteria** (what must be TRUE):
  1. Pengguna dapat menyunting teks saran perbaikan (`new`) secara inline di panel review sebelum menyetujuinya.
  2. Pengguna dapat menyetujui atau mengabaikan seluruh kemunculan kata yang sama (`old` -> `new`) dalam satu dokumen dengan satu aksi.
  3. Pengguna dapat menambahkan kata ke kamus pengecualian (*Ignore List*) per pengguna (dan admin untuk daftar global) sehingga kata tersebut tidak ditandai lagi pada pemeriksaan berikutnya.
  4. Pengguna dapat mengunduh hasil `.docx` dalam mode penggantian langsung atau mode *Track Changes* Word (`<w:ins>` / `<w:del>`).
  5. Riwayat dokumen di beranda menampilkan waktu unggah (`created_at`) serta ringkasan jumlah saran/disetujui, dan menyediakan kotak pencarian/filter yang berfungsi.
**Plans**: TBD
**UI hint**: yes

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Fondasi Database & Kontrol Retensi | 1/1 | Complete | 2026-12-17 |
| 2. Keamanan Konfigurasi & Validasi Input | 1/1 | Complete | 2026-12-17 |
| 3. Keandalan Pemrosesan AI & Ekspor Aman | 1/1 | Complete | 2026-12-17 |
| 4. Peningkatan UX Review, Kamus Pengecualian & Ekspor | 1/1 | Complete | 2026-12-17 |
