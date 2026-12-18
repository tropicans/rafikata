# RafiKata

Aplikasi web dan PostgreSQL 18 berjalan di Docker Compose. Jalankan Docker Desktop lalu gunakan `docker compose up -d --build` dan buka http://127.0.0.1:18826.

## Konfigurasi

Pada instalasi baru salin `.env.example` ke `.env` dan isi `POSTGRES_PASSWORD` serta `SESSION_SECRET` dengan dua rahasia acak berbeda. Jika `.env` sudah ada, pertahankan kedua nilai. Perubahan kata sandi di file tidak otomatis mengubah akun PostgreSQL yang telah dibuat.

### Login Google & Admin

- Isi `GOOGLE_CLIENT_ID` dan `GOOGLE_CLIENT_SECRET` di `.env` dari Google Cloud Console (OAuth 2.0 Client ID tipe Web Application).
- Tambahkan **Authorized redirect URI** di Google Cloud Console:
  - `http://127.0.0.1:18826/auth/google/callback`
  - `http://localhost:18826/auth/google/callback`
- Sebelum menjalankan aplikasi, isi `ADMIN_EMAIL` di `.env` dengan alamat akun Google admin utama (contoh `ADMIN_EMAIL=admin@example.com`). Jalankan `docker compose up -d --build` untuk menerapkan perubahan. Aplikasi membuat akun tersebut jika belum ada dan memberikan hak admin. Mengganti alamat ini tidak mencabut hak admin akun lama.
- Untuk mengizinkan akun Google lain masuk, admin mendaftarkan email Google tersebut melalui **Panel Admin** (`Pengaturan`).

### Konfigurasi AI

- Endpoint, API key, dan model AI dapat diatur langsung dari **Panel Admin** (tersimpan di PostgreSQL). Gunakan tombol **Query Model** di Panel Admin untuk mengambil daftar model dari endpoint `/models` menggunakan API key yang dimasukkan.
- Nilai awal saat database kosong juga dapat diisi melalui `AI_ENDPOINT`, `AI_API_KEY`, dan `AI_MODEL` di `.env`. Gunakan HTTPS untuk layanan eksternal, atau `host.docker.internal` untuk layanan di komputer host Docker Desktop.
- Endpoint kosong mengaktifkan kamus lokal terbatas. Saat AI aktif, teks termasuk header dan footer dikirim ke penyedia.

Jalankan `docker compose up -d --force-recreate web` setelah mengedit `.env`. Jangan bagikan `.env`.

## Jaringan

Docker hanya menerbitkan port web di localhost. `Mulai.cmd` juga menjalankan `lan.py` dengan Python 3.11+ di Windows untuk meneruskan http://10.0.42.217:18826 dari subnet 10.0.42.0/24. Jalankan hanya satu salinan. Tutup penerus saat menghentikan web. HTTP tanpa enkripsi hanya untuk jaringan tepercaya. Gunakan HTTPS sebelum penggunaan melalui jaringan publik.

## Data

Volume `pgdata` menyimpan akun, dokumen, keputusan, dan pengaturan AI. Gunakan `docker compose down` untuk berhenti tanpa menghapus volume. Jangan tambahkan `-v`. SQLite di `data/pre-docker.sqlite` adalah cadangan sebelum migrasi. Lindungi direktori `data`. Untuk impor satu kali ke database kosong dari PowerShell gunakan `docker compose run --rm -v "${PWD}/data:/legacy:ro" web python migrate.py`.

## Uji

Buat database kosong dengan `docker compose exec db createdb -U rafikata rafikata_test` lalu jalankan `docker compose run --rm web python test_app.py`. Tes menguji Google login (mock), Panel Admin, query model, pemrosesan DOCX, dan endpoint AI simulasi. Gunakan `smoke.cjs` dengan `TEST_PORT` yang mengarah ke server uji terisolasi untuk memeriksa halaman login.
