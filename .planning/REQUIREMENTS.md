# Requirements: RafiKata v1.1 Enhancements

**Defined:** 2026-12-17
**Core Value:** Menjaga naskah Word tetap rapi dan bebas typo dengan alur review kata demi kata yang cepat, akurat, dan aman tanpa merusak format asli dokumen `.docx`.

## v1.1 Requirements

### Keandalan & Performa AI

- [x] **REL-01**: Pemeriksaan AI pada dokumen berjalan asinkron di background dengan tracking progres per batch dan polling dari UI agar dokumen besar tidak memicu timeout HTTP.
- [x] **REL-02**: Pemanggilan endpoint AI (`ask()`) menerapkan retry dengan exponential backoff untuk error sementara (`429`, `502`, `503`, timeout/koneksi).
- [x] **REL-03**: Server mencatat error penting (OAuth callback, `query_models`, `upload`/AI check, `export`) menggunakan `logging` terstruktur tanpa membocorkan kredensial.
- [x] **REL-04**: Fungsi `wordfile.export()` mengganti `assert` dengan validasi offset eksplisit yang aman dan mengembalikan error terkendali jika terjadi ketidakcocokan.

### Keamanan & Konfigurasi

- [x] **SEC-01**: Endpoint `admin_data` mengembalikan `ai_api_key` dalam bentuk tersamar (masked), dan `save_ai` hanya memperbarui key di database bila admin mengirim nilai baru.
- [x] **SEC-02**: Konfigurasi Flask mengaktifkan `SESSION_COOKIE_HTTPONLY=True` dan `SESSION_COOKIE_SECURE` secara adaptif saat request datang melalui HTTPS/proxy.
- [x] **SEC-03**: Endpoint `upload` memvalidasi *magic bytes* ZIP (`PK\x03\x04`) pada berkas yang diunggah selain memeriksa ekstensi `.docx`.
- [x] **SEC-04**: Validasi URL endpoint AI pada `query_models` dan `save_ai` menolak skema non-HTTP(S) serta host metadata cloud internal (mis. `169.254.169.254`), sambil tetap mengizinkan endpoint lokal yang sah seperti `host.docker.internal` atau `127.0.0.1` untuk pengujian.

### Fitur & UX Review Dokumen

- [x] **UX-01**: Pengguna dapat menyunting teks saran perbaikan (`new`) secara inline di panel review sebelum menyetujuinya.
- [x] **UX-02**: Pengguna dapat menyetujui atau mengabaikan seluruh kemunculan kata yang sama (`old` -> `new`) dalam satu dokumen dengan satu aksi.
- [x] **UX-03**: Pengguna dapat menambahkan kata ke kamus pengecualian (*Ignore List*) per pengguna (dan admin untuk daftar global) sehingga kata tersebut tidak ditandai lagi pada pemeriksaan berikutnya.
- [x] **UX-04**: Pengguna dapat mengunduh hasil `.docx` dalam mode penggantian langsung atau mode *Track Changes* Word (`<w:ins>` / `<w:del>`).
- [x] **UX-05**: Riwayat dokumen menyimpan dan menampilkan waktu unggah (`created_at`) serta ringkasan jumlah saran/disetujui, dan menyediakan kotak pencarian/filter di beranda.

### Database & Kualitas Kode

- [x] **DB-01**: Backend menggunakan `psycopg_pool.ConnectionPool` untuk koneksi PostgreSQL menggantikan pembukaan koneksi baru per request.
- [x] **DB-02**: Skema database menambahkan index `docs(owner, seq desc)`, kolom `created_at` pada `docs`, tabel `ignore_words`, dan struktur tracking job pemeriksaan.
- [x] **DB-03**: Sistem menerapkan batas kuota dokumen per pengguna (atau pembersihan otomatis dokumen tertua/terlampaui) agar penyimpanan `bytea` di PostgreSQL terkendali.

## Future Requirements

- Dukungan format dokumen selain `.docx` (`.odt`, `.rtf`).
- Kolaborasi multi-reviewer pada satu dokumen.

## Out of Scope

- Penulisan ulang kalimat atau koreksi tata bahasa bebas oleh AI.

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| DB-01 | Phase 1 | Complete |
| DB-02 | Phase 1 | Complete |
| DB-03 | Phase 1 | Complete |
| SEC-01 | Phase 2 | Complete |
| SEC-02 | Phase 2 | Complete |
| SEC-03 | Phase 2 | Complete |
| SEC-04 | Phase 2 | Complete |
| REL-01 | Phase 3 | Complete |
| REL-02 | Phase 3 | Complete |
| REL-03 | Phase 3 | Complete |
| REL-04 | Phase 3 | Complete |
| UX-01 | Phase 4 | Complete |
| UX-02 | Phase 4 | Complete |
| UX-03 | Phase 4 | Complete |
| UX-04 | Phase 4 | Complete |
| UX-05 | Phase 4 | Complete |

---
*Last updated: 2026-12-17 after milestone v1.1 roadmap creation*