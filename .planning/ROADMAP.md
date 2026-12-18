# Roadmap: RafiKata

## Overview

Pada v1.4, pengguna ponsel dapat membedakan versi setiap paragraf, meringkas panel untuk membaca naskah, lalu melanjutkan suntingan dan mengunduh hasilnya.

## Milestones

- ✅ **v1.0 Baseline** — Pemeriksaan ejaan dokumen Word.
- ✅ **v1.1 Enhancements** — Fase 1–4. [Riwayat](./MILESTONES.md)
- ✅ **v1.2 Adaptive Learning & Phrase RAG** — Fase 5–6. [Arsip](./milestones/v1.2-ROADMAP.md)
- ✅ **v1.3 UX Refinement & Mobile Review** — Fase 7–10. [Arsip](./milestones/v1.3-ROADMAP.md)
- 🚧 **v1.4 Mobile Reading & Review** — Fase 11–13. [Kebutuhan](./REQUIREMENTS.md)

## Phases

- [ ] **Phase 11: Mobile Labels** - Kenali teks asli dan hasil koreksi pada setiap paragraf.
- [ ] **Phase 12: Compact Review** - Ringkas panel dan lanjutkan tinjauan tanpa kehilangan suntingan.
- [ ] **Phase 13: Keyboard & Journey Validation** - Uji penyuntingan dengan keyboard virtual dan alur dari masuk hingga unduh.

## Phase Details

### Phase 11: Mobile Labels
**Goal**: Pengguna ponsel dapat mengenali kedua versi paragraf tanpa mengandalkan warna.
**Depends on**: Nothing
**Requirements**: TXT-01
**Success Criteria** (what must be TRUE):
  1. Di ponsel, setiap pasangan paragraf menampilkan label “Teks asli” dan “Hasil koreksi”, termasuk ketika isinya sama.
  2. Di desktop, kedua versi tetap terlihat berdampingan dalam dua kolom.
**Plans**: TBD
**UI hint**: yes

### Phase 12: Compact Review
**Goal**: Pengguna dapat memperluas ruang baca dan kembali menyunting pada paragraf yang sama.
**Depends on**: Phase 11
**Requirements**: PNL-01
**Success Criteria** (what must be TRUE):
  1. Saat panel diringkas, pengguna melihat lebih banyak naskah dan tetap dapat menjangkau navigasi serta tombol untuk membuka panel.
  2. Setelah panel dibuka kembali, paragraf aktif dan suntingan yang belum dikonfirmasi tetap sama.
  3. Keputusan menyetujui atau mengabaikan saran serta pilihan Track Changes tetap berlaku setelah panel diringkas dan dibuka kembali.
**Plans**: TBD
**UI hint**: yes

### Phase 13: Keyboard & Journey Validation
**Goal**: Pengguna ponsel dapat menyunting saran dengan keyboard virtual dan mengunduh dokumen sesuai keputusan tinjauan.
**Depends on**: Phase 12
**Requirements**: KEY-01, E2E-01
**Success Criteria** (what must be TRUE):
  1. Di ponsel Android dan iPhone fisik, pengguna dapat melihat kolom aktif dan menjangkau kontrol penyuntingan saat keyboard virtual terbuka.
  2. Pengguna dapat masuk dengan akun Google terdaftar yang diizinkan untuk pengujian, mengunggah contoh `.docx`, dan melihat saran setelah pemrosesan AI selesai.
  3. Pengguna dapat menyetujui dan mengabaikan saran, lalu membuka hasil unduhan yang mencerminkan keputusan tersebut.
**Plans**: TBD
**UI hint**: yes

Catat hasil uji otomatis terisolasi dan emulasi terpisah dari hasil Android fisik, iPhone fisik, dan alur dengan akun Google nyata yang diizinkan. Tandai setiap uji yang belum dijalankan sebagai “belum diuji”.

## Progress

| Phase | Milestone | Plans Complete | Status | Completed |
|-------|-----------|----------------|--------|-----------|
| 11. Mobile Labels | v1.4 | 0/TBD | Not started | - |
| 12. Compact Review | v1.4 | 0/TBD | Not started | - |
| 13. Keyboard & Journey Validation | v1.4 | 0/TBD | Not started | - |
