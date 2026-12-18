# Roadmap: RafiKata

## Overview

Pada **v1.3 UX Refinement & Mobile Review**, pengguna dapat mengikuti saran dari satu paragraf ke paragraf lain tanpa kehilangan konteks. Alur masuk, menu akun, dan kontrol tinjauan menyesuaikan ukuran layar. Pengujian akhir mencakup ketujuh kebutuhan pada ponsel dan desktop.

## Milestones

- ✅ **v1.0 Baseline** - Fondasi aplikasi Flask, Google OAuth, parsing `.docx`, dan review berdampingan (shipped prior to GSD tracking)
- ✅ **v1.1 Enhancements** - Phases 1–4 (shipped 2026-12-17)
- ✅ **v1.2 Adaptive Learning & Phrase RAG** - Phases 5–6 (shipped 2026-12-17)
- ✅ **v1.3 UX Refinement & Mobile Review** - Phases 7–10 (selesai 2026-12-18)

## Phases

<details>
<summary>✅ v1.1 Enhancements (Phases 1–4) - SHIPPED 2026-12-17</summary>

- [x] **Phase 1: Fondasi Database & Kontrol Retensi** - Connection pooling PostgreSQL, migrasi skema/index v1.1, dan kuota dokumen per pengguna
- [x] **Phase 2: Keamanan Konfigurasi & Validasi Input** - Masking API key admin, hardening session cookie, validasi magic bytes DOCX, dan proteksi URL endpoint AI
- [x] **Phase 3: Keandalan Pemrosesan AI & Ekspor Aman** - Pemrosesan AI asinkron dengan progres batch, retry/backoff, logging terstruktur, dan validasi offset ekspor aman
- [x] **Phase 4: Peningkatan UX Review, Kamus Pengecualian & Ekspor** - Edit saran inline, aksi massal per kata, Ignore List, ekspor Track Changes, serta metadata dan pencarian riwayat

</details>

<details>
<summary>✅ v1.2 Adaptive Learning & Phrase RAG (Phases 5–6) - SHIPPED 2026-12-17</summary>

**Milestone Goal:** Membuat RafiKata belajar secara otomatis dari dokumen yang terus diunggah dan keputusan review pengguna menggunakan Hybrid SQL + `pg_trgm` di PostgreSQL 18, dengan isolasi privasi per pengguna dan statistik kata anonim global, serta mendukung koreksi pasangan/frasa kata (2–3 kata).

- [x] **Phase 5: Memori Pembelajaran & Ekstraksi Korpus** - Aktivasi `pg_trgm`, skema memori pembelajaran PostgreSQL 18, perekaman statistik `/api/save`, serta ekstraksi kolokasi dan korpus kalimat per pengguna
- [x] **Phase 6: Retrieval Hybrid, Koreksi Frasa & Kontrol UI** - Retrieval hybrid *top-K* untuk *in-context learning* AI, dukungan koreksi frasa 2–3 kata di `wordfile.py`, serta ringkasan dan reset memori di UI

[Arsip roadmap v1.2](./milestones/v1.2-ROADMAP.md)

</details>

### ✅ v1.3 UX Refinement & Mobile Review

- [x] **Phase 7: Mobile Review** - Ikuti saran aktif dan kembali ke kontrol tanpa kehilangan konteks kalimat.
- [x] **Phase 8: Responsive Layout** - Jangkau tombol masuk, menu akun, dan tindakan tinjauan pada layar kecil.
- [x] **Phase 9: Accessibility & Recovery** - Temukan jalan keluar saat akses ditolak dan telusuri judul dengan pembaca layar.
- [x] **Phase 10: UX Polish & Regression** - Perjelas hasil pencarian, label kamus, dan contoh koreksi serta periksa alur lengkap pada tiga ukuran layar.

## Phase Details

### Phase 7: Mobile Review
**Goal**: Pengguna ponsel dapat membaca konteks setiap saran dan mengambil keputusan meskipun letak koreksi berjauhan.
**Depends on**: Nothing
**Requirements**: REV-01
**Success Criteria** (what must be TRUE):
  1. Saat berpindah antara saran di paragraf 1 dan 16, pengguna melihat cuplikan kalimat yang sesuai dengan saran aktif.
  2. Pengguna dapat menuju paragraf yang memuat saran dan kembali ke kontrol keputusan dengan saran yang sama tetap aktif.
  3. Setelah menyetujui, mengabaikan, atau membatalkan keputusan, pengguna melihat cuplikan dan dapat menjangkau kontrol untuk saran yang kini aktif.
  4. Tindakan utama adalah menyetujui saran selama tinjauan berlangsung dan mengunduh dokumen setelah semua saran diputuskan. Jika keputusan terakhir dibatalkan, tindakan persetujuan kembali menjadi pilihan utama.
**Plans**: 1/1 — [07-01](./phases/07-mobile-review/07-01-SUMMARY.md)
**UI hint**: yes

### Phase 8: Responsive Layout
**Goal**: Pengguna ponsel dapat masuk, mengelola akun, dan menjangkau tindakan tinjauan pada layar kecil.
**Depends on**: Phase 7
**Requirements**: LAY-01, LAY-02
**Success Criteria** (what must be TRUE):
  1. Pada layar 320 × 568, pengguna melihat seluruh tombol masuk saat halaman pertama dibuka tanpa menggulir.
  2. Dari satu menu ringkas, pengguna dapat melihat akun, membuka pengaturan sesuai peran, mengganti tema, dan keluar.
  3. Pengguna dapat mengetuk kontrol keputusan saat meninjau saran di ponsel tanpa tertutup menu atau terpotong tepi layar.
**Plans**: 1/1 — [08-01](./phases/08-responsive-layout/08-01-SUMMARY.md)
**UI hint**: yes

### Phase 9: Accessibility & Recovery
**Goal**: Pengguna dapat melanjutkan setelah penolakan akses dan menelusuri struktur halaman dengan pembaca layar.
**Depends on**: Phase 8
**Requirements**: ACC-01, ACC-02
**Success Criteria** (what must be TRUE):
  1. Setelah akses ditolak, pengguna dapat memilih akun Google lain untuk mencoba masuk kembali.
  2. Dari pesan penolakan yang sama, pengguna dapat membaca cara meminta akses kepada admin.
  3. Dengan navigasi judul pada pembaca layar, pengguna menemukan judul utama dokumen dan menelusuri bagian serta subbagian pengaturan dalam urutan yang logis.
**Plans**: 1/1 — [09-01](./phases/09-accessibility-recovery/09-01-SUMMARY.md)
**UI hint**: yes

### Phase 10: UX Polish & Regression
**Goal**: Pengguna memahami hasil pencarian, fungsi kamus, dan contoh koreksi serta dapat menyelesaikan tinjauan secara konsisten di ponsel dan desktop.
**Depends on**: Phase 9
**Requirements**: FIND-01, DEMO-01
**Success Criteria** (what must be TRUE):
  1. Saat mencari dokumen, pengguna melihat jumlah hasil dibandingkan total dokumen, termasuk angka nol saat tidak ada kecocokan.
  2. Label kolom kamus tetap terlihat saat kolom kosong maupun setelah pengguna mengetik.
  3. Pada ponsel, pengguna melihat contoh koreksi singkat setelah tombol masuk. Deskripsi tinjauan sesuai dengan tata letak yang terlihat di ponsel maupun desktop.
  4. Pada 320 × 568, 390 × 844, dan 1440 × 900, pengguna dapat menjalankan seluruh alur dalam tujuh kebutuhan v1.3. Untuk koreksi di paragraf 1 dan 16, hasil persetujuan, pengabaian, dan pembatalan tetap sesuai dengan keputusan pengguna, dan berkas `.docx` yang diunduh mempertahankan format aslinya.
**Plans**: 1/1 — [10-01](./phases/10-ux-polish-regression/10-01-SUMMARY.md)
**UI hint**: yes

## Progress

Urutan pelaksanaan v1.3 adalah 7 → 8 → 9 → 10.

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 1. Fondasi Database & Kontrol Retensi | v1.1 | 1/1 | Complete | 2026-12-17 |
| 2. Keamanan Konfigurasi & Validasi Input | v1.1 | 1/1 | Complete | 2026-12-17 |
| 3. Keandalan Pemrosesan AI & Ekspor Aman | v1.1 | 1/1 | Complete | 2026-12-17 |
| 4. Peningkatan UX Review, Kamus Pengecualian & Ekspor | v1.1 | 1/1 | Complete | 2026-12-17 |
| 5. Memori Pembelajaran & Ekstraksi Korpus | v1.2 | 1/1 | Complete | 2026-12-17 |
| 6. Retrieval Hybrid, Koreksi Frasa & Kontrol UI | v1.2 | 1/1 | Complete | 2026-12-17 |
| 7. Mobile Review | v1.3 | 1/1 | Complete | 2026-12-18 |
| 8. Responsive Layout | v1.3 | 1/1 | Complete | 2026-12-18 |
| 9. Accessibility & Recovery | v1.3 | 1/1 | Complete | 2026-12-18 |
| 10. UX Polish & Regression | v1.3 | 1/1 | Complete | 2026-12-18 |
