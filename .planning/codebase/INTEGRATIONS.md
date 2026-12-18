---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
# Integrasi Eksternal

**Tanggal analisis** 2026-12-18

## API dan layanan eksternal

**Pemeriksaan bahasa**
- Gunakan layanan kompatibel Chat Completions. `wordfile.py` membentuk URL `/chat/completions` untuk POST dan `/models` untuk GET dari alamat konfigurasi.
- `wordfile.py` memakai requests dengan autentikasi Bearer jika kunci tersedia. Pengalihan otomatis dinonaktifkan pada kedua panggilan.
- Waktu tunggu di `wordfile.py` adalah 15 detik untuk daftar model dan 60 detik untuk pemeriksaan. Status 429, 502, 503, dan 504 memicu percobaan ulang selama batas percobaan memungkinkan.

**Identitas Google**
- `app.py` menggunakan otorisasi Google OAuth dengan cakupan `openid email profile`. Klien menggunakan requests dan google-auth.

## Penyimpanan data

**Basis data**
- `compose.yaml` menyediakan PostgreSQL 18 dengan volume `pgdata`. Gunakan `PGHOST`, `PGDATABASE`, `PGUSER`, dan `PGPASSWORD` untuk koneksi.
- `app.py` mengatur ConnectionPool dengan 1–10 koneksi, autocommit, dan dict_row. Gunakan `db()` untuk memperoleh koneksi dalam konteks Flask.
- `app.py` mendefinisikan tabel `users`, `docs`, `ignore_words`, `jobs`, dan `settings`. Data pembelajaran memakai `correction_stats`, `user_collocations`, dan `user_corpus`.
- `migrate.py` membuka sumber SQLite `/legacy/app.db` dalam mode baca saja untuk migrasi ke PostgreSQL.

**Berkas**
- `app.py` mengirim hasil ekspor dari BytesIO. Penyedia penyimpanan objek eksternal tidak terdeteksi di `app.py` atau `wordfile.py`.

**Cache**
- Layanan cache terpisah tidak terdeteksi di `compose.yaml`. `static/ui.js` menyimpan pilihan tema di localStorage dengan kunci `rafikata-theme`.

## Autentikasi dan identitas

**Penyedia**
- `app.py` memulai login di `/auth/google`, menukar kode di endpoint token Google, lalu memverifikasi token ID dengan `verify_oauth2_token` dan ID klien.
- `app.py` menggunakan AdaptiveSessionInterface dan cookie sesi HttpOnly dengan SameSite Lax. Periksa host dan protokol publik saat mengatur proksi karena ProxyFix membaca keduanya.

## Pemantauan dan observabilitas

**Pelacakan kesalahan**
- SDK pelacakan pihak ketiga tidak terdeteksi di `requirements.txt`.

**Log**
- `app.py` menggunakan logging Python dengan nama `rafikata` dan tingkat bawaan INFO. `wordfile.py` mencatat status serta jeda percobaan ulang AI.

## CI/CD dan penerapan

**Hosting**
- `Dockerfile` menjalankan `python app.py` melalui Waitress. `Mulai.cmd` membangun dan menjalankan layanan `compose.yaml`.

**Integrasi berkelanjutan**
- Alur CI tidak terdeteksi di `.github/workflows/`. Skrip yang tersedia adalah `test_app.py` dan `smoke.cjs`.

## Konfigurasi lingkungan

**Variabel**
- `app.py` memerlukan `SESSION_SECRET` saat inisialisasi. Sediakan `GOOGLE_CLIENT_ID` dan `GOOGLE_CLIENT_SECRET` untuk login.
- `app.py` mengisi pengaturan awal dari `AI_ENDPOINT`, `AI_API_KEY`, dan `AI_MODEL`. Karena INSERT memakai `ON CONFLICT DO NOTHING`, perubahan lingkungan tidak menimpa entri yang sudah ada.
- `LOG_LEVEL` dan `MAX_DOCS_PER_USER` bersifat opsional di `app.py`.

**Lokasi rahasia**
- `compose.yaml` memasok konfigurasi proses. `.env.example` tersedia sebagai contoh. Lindungi juga cadangan PostgreSQL karena `app.py` menyimpan kunci AI di tabel `settings`.

## Webhook dan callback

**Masuk**
- Daftarkan URL publik untuk GET `/auth/google/callback` sesuai rute di `app.py`. Permintaan POST `/api/<action>` berasal dari antarmuka `static/ui.js`.

**Keluar**
- Webhook keluar tidak terdeteksi. Panggilan HTTP di `app.py` dan `wordfile.py` digunakan untuk autentikasi dan layanan AI.

---

*Audit integrasi 2026-12-18*
