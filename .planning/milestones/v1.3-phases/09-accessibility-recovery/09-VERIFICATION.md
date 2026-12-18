---
phase: 09-accessibility-recovery
verified: 2026-12-18T08:06:30.7119657Z
status: passed
score: 3/3
---

# Verifikasi fase 09

Panduan dapat dibuka pada tiga ukuran. Tautan mengarah ke /auth/google. axe-core tidak lagi melaporkan judul utama hilang atau lompatan heading.

## Kriteria yang diperiksa

- [x] Setelah akses ditolak, pengguna dapat memilih akun Google lain untuk mencoba masuk kembali.
- [x] Dari pesan penolakan yang sama, pengguna dapat membaca cara meminta akses kepada admin.
- [x] Dengan navigasi judul pada pembaca layar, pengguna menemukan judul utama dokumen dan menelusuri bagian serta subbagian pengaturan dalam urutan yang logis.

Bukti pengujian tersedia di [laporan v1.3](../../../v1.3-MILESTONE-AUDIT.md) dan [uji browser](../../../../test_ux.cjs). Pengujian memakai data contoh dan pemeriksaan otomatis, tanpa sesi Google nyata.
