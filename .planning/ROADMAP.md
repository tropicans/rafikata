# Roadmap: RafiKata

## Overview

Milestone **v1.2 Adaptive Learning & Phrase RAG** membuat RafiKata belajar secara otomatis dari dokumen yang diunggah dan keputusan review pengguna menggunakan Hybrid SQL + `pg_trgm` di PostgreSQL 18, dengan isolasi privasi per pengguna, statistik kata anonim global, dukungan koreksi frasa 2–3 kata, serta kontrol transparansi di UI.

## Milestones

- ✅ **v1.0 Baseline** - Fondasi aplikasi Flask, Google OAuth, parsing `.docx`, dan review berdampingan (shipped prior to GSD tracking)
- ✅ **v1.1 Enhancements** - Phases 1–4 (shipped 2026-12-17)
- ✅ **v1.2 Adaptive Learning & Phrase RAG** - Phases 5–6 (shipped 2026-12-17)

## Phases

<details>
<summary>✅ v1.1 Enhancements (Phases 1–4) - SHIPPED 2026-12-17</summary>

- [x] **Phase 1: Fondasi Database & Kontrol Retensi** - Connection pooling PostgreSQL, migrasi skema/index v1.1, dan kuota dokumen per pengguna
- [x] **Phase 2: Keamanan Konfigurasi & Validasi Input** - Masking API key admin, hardening session cookie, validasi magic bytes DOCX, dan proteksi URL endpoint AI
- [x] **Phase 3: Keandalan Pemrosesan AI & Ekspor Aman** - Pemrosesan AI asinkron dengan progres batch, retry/backoff, logging terstruktur, dan validasi offset ekspor aman
- [x] **Phase 4: Peningkatan UX Review, Kamus Pengecualian & Ekspor** - Edit saran inline, aksi massal per kata, Ignore List, ekspor Track Changes, serta metadata dan pencarian riwayat

</details>

### 🚧 v1.2 Adaptive Learning & Phrase RAG (In Progress)

**Milestone Goal:** Membuat RafiKata belajar secara otomatis dari dokumen yang terus diunggah dan keputusan review pengguna menggunakan Hybrid SQL + `pg_trgm` di PostgreSQL 18, dengan isolasi privasi per pengguna dan statistik kata anonim global, serta mendukung koreksi pasangan/frasa kata (2–3 kata).

- [x] **Phase 5: Memori Pembelajaran & Ekstraksi Korpus** - Aktivasi `pg_trgm`, skema memori pembelajaran PostgreSQL 18, perekaman statistik `/api/save`, serta ekstraksi kolokasi dan korpus kalimat per pengguna
- [x] **Phase 6: Retrieval Hybrid, Koreksi Frasa & Kontrol UI** - Retrieval hybrid *top-K* untuk *in-context learning* AI, dukungan koreksi frasa 2–3 kata di `wordfile.py`, serta ringkasan dan reset memori di UI

## Phase Details

### Phase 5: Memori Pembelajaran & Ekstraksi Korpus
**Goal**: Fondasi memori pembelajaran PostgreSQL 18 aktif dan sistem otomatis merekam statistik koreksi global anonim serta korpus kalimat dan kolokasi milik pengguna dari aktivitas review dan unggahan dokumen.
**Depends on**: Phase 4
**Requirements**: LRN-01, LRN-02, LRN-03
**Success Criteria** (what must be TRUE):
  1. Ekstensi `pg_trgm` aktif di PostgreSQL 18 bersama tabel `correction_stats` (statistik global anonim `old -> new`), `user_collocations` (pola kolokasi 2–3 kata per pengguna), dan `user_corpus` (potongan kalimat bersih per pengguna dengan indeks GIN `gin_trgm_ops`).
  2. Setiap keputusan review pada `/api/save` (`yes`, `no`, atau edit manual) memperbarui `correction_stats` secara inkremental sehingga koreksi yang sering disetujui maupun yang sering ditolak tercatat akurat.
  3. Saat dokumen diunggah atau selesai ditinjau, sistem mengekstrak pola kolokasi (*n-gram* 2–3 kata) dan potongan kalimat bersih milik `owner` ke `user_collocations` dan `user_corpus` dengan batas retensi per pengguna yang terjaga.
**Plans**: TBD

### Phase 6: Retrieval Hybrid, Koreksi Frasa & Kontrol UI
**Goal**: Pemeriksaan AI memanfaatkan memori pembelajaran pribadi dan statistik global melalui retrieval hybrid, mendukung koreksi frasa 2–3 kata secara aman, dan pengguna dapat memantau serta mereset memori pribadinya di UI.
**Depends on**: Phase 5
**Requirements**: LRN-04, LRN-05, LRN-06
**Success Criteria** (what must be TRUE):
  1. Pemeriksaan dokumen mengambil *top-K* contoh kalimat relevan milik `owner` (via `pg_trgm`), pola kolokasi pengguna, serta preferensi `correction_stats` global dan menyuntikkannya ke prompt AI tanpa membocorkan data pengguna lain.
  2. Prompt dan validasi di `wordfile.py` mendeteksi serta mengoreksi pasangan/frasa kata 2–3 kata (mis. gabungan/pemisahan kata dan kolokasi) sambil tetap menolak penulisan ulang kalimat bebas.
  3. Halaman pengguna menampilkan ringkasan memori pembelajaran pribadi (jumlah pola kolokasi dan contoh kalimat tersimpan) serta tombol reset yang menghapus memori pembelajaran milik pengguna tersebut.
**Plans**: TBD
**UI hint**: yes

## Progress

**Execution Order:**
Phases execute in numeric order: 5 → 6

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 1. Fondasi Database & Kontrol Retensi | v1.1 | 1/1 | Complete | 2026-12-17 |
| 2. Keamanan Konfigurasi & Validasi Input | v1.1 | 1/1 | Complete | 2026-12-17 |
| 3. Keandalan Pemrosesan AI & Ekspor Aman | v1.1 | 1/1 | Complete | 2026-12-17 |
| 4. Peningkatan UX Review, Kamus Pengecualian & Ekspor | v1.1 | 1/1 | Complete | 2026-12-17 |
| 5. Memori Pembelajaran & Ekstraksi Korpus | v1.2 | 1/1 | Complete | 2026-12-17 |
| 6. Retrieval Hybrid, Koreksi Frasa & Kontrol UI | v1.2 | 1/1 | Complete | 2026-12-17 |
