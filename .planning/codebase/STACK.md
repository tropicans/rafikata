---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
# Tumpukan Teknologi

**Tanggal analisis** 2026-12-18

## Bahasa

**Utama**
- Python 3.12 dalam `Dockerfile` menjalankan HTTP dan SQL di `app.py`, pengolahan Word di `wordfile.py`, serta migrasi di `migrate.py`.

**Pendukung**
- JavaScript peramban di `static/ui.js` menggunakan Fetch untuk memanggil API. Struktur dan gaya ada di `static/index.html` dan `static/style.css`.
- SQL PostgreSQL tertanam di `app.py`. Skrip CommonJS `smoke.cjs` berjalan di Node.js.

## Lingkungan eksekusi

**Server**
- `Dockerfile` menggunakan citra `python:3.12-slim`, direktori `/app`, dan UID 10001.
- `app.py` menjalankan Waitress pada semua antarmuka di port 18826 dengan delapan utas.

**Pengelola paket**
- `Dockerfile` memasang dependensi melalui `pip install --no-cache-dir -r requirements.txt`.
- Versi pip dan berkas pengunci dependensi transitif tidak terdeteksi. Pertahankan batas versi di `requirements.txt`.

## Kerangka kerja

**Aplikasi**
- Flask 3.1.3 menangani rute, sesi, dan pengiriman berkas di `app.py`. Waitress 3.0.2 melayani WSGI sesuai `requirements.txt`.
- Middleware Werkzeug ProxyFix di `app.py` mempercayai satu lapisan penerusan protokol dan host.

**Pengujian**
- `test_app.py` menggunakan unittest.mock, server HTTP pustaka standar, dan basis data PostgreSQL khusus pengujian.
- `smoke.cjs` membutuhkan Playwright, Chrome, dan `TEST_PORT`. Versi Node.js dan Playwright tidak ditentukan dalam manifes proyek.

**Pembangunan**
- `compose.yaml` mengatur layanan kontainer. Peluncur Windows `Mulai.cmd` menjalankan `docker compose up -d --build`.
- `Dockerfile` menyalin `static/` langsung tanpa tahap kompilasi JavaScript.

## Dependensi utama

**Dokumen**
- `requirements.txt` menetapkan python-docx 1.2.0 dan lxml 6.2.1. `wordfile.py` menggunakan keduanya bersama zipfile dan BytesIO untuk memproses DOCX.

**Infrastruktur**
- PostgreSQL 18 di `compose.yaml` diakses melalui `psycopg[binary]>=3.2,<4` dan `psycopg-pool>=3.2,<4` di `requirements.txt`.
- `app.py` memakai google-auth >=2.35,<3 untuk verifikasi identitas. `app.py` dan `wordfile.py` memakai requests >=2.32,<3 sesuai `requirements.txt`.

## Konfigurasi

**Lingkungan**
- Siapkan `SESSION_SECRET` sebelum mengimpor `app.py`. Koneksi memakai variabel PostgreSQL dari `compose.yaml`.
- `app.py` membatasi permintaan hingga 11 MiB dan menetapkan batas bawaan 25 dokumen per pengguna melalui `MAX_DOCS_PER_USER`.

**Citra**
- Sesuaikan daftar COPY di `Dockerfile` saat menambah modul Python. Direktori `static/` disalin secara utuh.

## Persyaratan platform

**Pengembangan**
- Gunakan Docker Compose sesuai `Mulai.cmd` atau sediakan Python beserta paket `requirements.txt` dan PostgreSQL yang dapat dijangkau `app.py`.

**Produksi**
- Sediakan penyimpanan persisten untuk PostgreSQL di `compose.yaml`. Akses keluar diperlukan untuk login Google di `app.py` dan layanan AI yang dipilih di `wordfile.py`.

---

*Analisis teknologi 2026-12-18*
