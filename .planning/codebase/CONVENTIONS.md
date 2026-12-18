---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
# Konvensi Kode

**Analysis Date:** 2026-12-18

## Pola Penamaan

**Berkas**
- Letakkan modul Python di akar proyek seperti `app.py` dan `wordfile.py`.
- Pisahkan markup, gaya, dan perilaku di `static/index.html`, `static/style.css`, dan `static/ui.js`.

**Fungsi**
- Gunakan snake_case untuk `is_https_request` di `app.py` dan `extract_doc_consistency` di `wordfile.py`.
- Gunakan camelCase untuk `applyTheme` dan `openDoc` di `static/ui.js`.

**Variabel**
- Gunakan huruf kapital untuk konstanta seperti `RETRY_STATUSES` di `wordfile.py`.
- Pertahankan nama perintah API seperti `download_matrix` di `static/ui.js` dan `test_app.py`.

**Tipe**
- Gunakan PascalCase untuk kelas seperti `AdaptiveSessionInterface` di `app.py`.
- Pertahankan kunci kamus koreksi `p`, `old`, `new`, `cat` dan `reason` yang diuji di `test_app.py`.

## Gaya Kode

**Pemformatan**
- Ikuti indentasi empat spasi di `app.py` dan dua spasi di `static/ui.js`.
- Gunakan tanda petik tunggal untuk string sederhana. `static/ui.js` umumnya menghilangkan titik koma akhir.
- Konfigurasi pemformat otomatis dan linter proyek tidak terdeteksi di akar proyek bersama `requirements.txt`.

## Organisasi Impor

1. Kelompokkan impor pustaka standar pendek dalam satu baris seperti `app.py`.
2. Gunakan alias untuk membedakan `http_requests` dan `google_requests` di `app.py`.
3. Impor modul lokal `wordfile` di `app.py` dan panggil fungsi melalui nama modul.
4. Pertahankan pengaturan lingkungan uji sebelum impor aplikasi di `test_app.py`.

## Penanganan Kesalahan

- Alirkan kegagalan OAuth melalui parameter `auth_error` pada pengalihan di `app.py`.
- Gunakan `api` di `static/ui.js` untuk memuat ulang halaman pada 401 dan membedakan 413 dari kegagalan umum.
- Bungkus aksi asinkron dengan `run` di `static/ui.js`. Kirim elemen formulir agar pesan muncul di `.form-error` dengan `role="alert"`.
- Pertahankan `ValueError` saat posisi teks ekspor tidak cocok sesuai kontrak `test_app.py`.

## Pencatatan Log

- Atur level melalui `LOG_LEVEL` di `app.py`. Gunakan `logging.getLogger('rafikata')` juga di `wordfile.py`.
- Ikuti contoh callback OAuth di `app.py` yang mencatat nama tipe pengecualian tanpa isi respons.

## Komentar

- Jelaskan kondisi khusus dan hasil yang diharapkan seperti komentar pengujian proxy dan ekspor di `test_app.py`.
- Pola JSDoc atau TSDoc tidak terdeteksi di `static/ui.js`.

## Desain Fungsi

- Pisahkan operasi jaringan `ask` dari pemeriksaan `check` dan ekspor `export` di `wordfile.py`.
- Gunakan argumen bernama untuk opsi seperti `max_retries` dan `backoff_base` sesuai `test_app.py`.
- Kirim objek atau FormData ke `api(cmd, data = {})` di `static/ui.js`. Unduhan menghasilkan Blob dan aksi lain menghasilkan data JSON.
- Gunakan `esc` di `static/ui.js` untuk menyisipkan teks dinamis dalam HTML.

## Desain Modul

- Pertahankan batas antara HTTP dan sesi di `app.py` serta pengolahan dokumen di `wordfile.py`.
- Gunakan fungsi tingkat berkas di `static/ui.js`. Modul agregator ekspor tidak terdeteksi.

---

*Convention analysis: 2026-12-18*
