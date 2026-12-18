---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
<!-- refreshed: 2026-12-18 -->
# Arsitektur RafiKata

**Analysis Date:** 2026-12-18

## Gambaran sistem

```text
Peramban  static/index.html + static/ui.js + static/style.css
    |  POST /api/<action>                    | GET /auth/google
    v                                        v
Waitress → Flask (app.py) ←──────────────── Google OAuth
    |                      |
    |                      +── wordfile.py → layanan AI opsional
    |                             |
    v                             v
PostgreSQL                  DOCX dan matriks koreksi
```

## Tanggung jawab komponen

| Komponen | Tanggung jawab | Berkas |
|---|---|---|
| Antarmuka | Menampilkan daftar, pengaturan, kemajuan dan keputusan | `static/ui.js` |
| Aplikasi | Mengatur sesi, otorisasi, pekerjaan, retensi dan transaksi | `app.py` |
| Mesin koreksi | Membaca paragraf, memeriksa teks dan membuat keluaran | `wordfile.py` |
| Migrasi | Menyalin data SQLite ke PostgreSQL | `migrate.py` |
| Akses LAN | Meneruskan koneksi TCP melalui asyncio | `lan.py` |

## Pola arsitektur

RafiKata memakai monolit Flask dengan antarmuka JavaScript satu halaman. `app.py` menyajikan halaman awal dan memusatkan operasi formulir di `api(action)`. `wordfile.py` menerima teks, konfigurasi dan fungsi pelapor kemajuan secara eksplisit.

## Lapisan

- **Presentasi** — `static/index.html` memuat antarmuka. Gunakan `api()` di `static/ui.js:46` untuk membentuk FormData dan menyertakan header `X-Rafi`.
- **Aplikasi** — `app.py:400` membaca sesi dan formulir. Tempatkan pemeriksaan peran sebelum operasi administratif dan pemeriksaan pemilik sebelum akses dokumen.
- **Pemrosesan** — `wordfile.py:272` menjalankan aturan spasi pada setiap kelompok teks. Jika konfigurasi AI tersedia, `ask()` memasok saran. Jika kosong, fungsi menggunakan kamus `WORDS`.
- **Penyimpanan** — `app.py:63` menyediakan pool psycopg. `db()` meminjam koneksi melalui `g`, lalu `close()` mengembalikannya ketika konteks berakhir. Skema SQL berada di `app.py:195–265`.

## Alur data

### Unggah dan pemeriksaan

1. `static/ui.js:366` memeriksa ukuran dan ekstensi, lalu mengirim berkas atau permintaan contoh beserta host AI. Antarmuka meminta mode asinkron bila AI aktif.
2. `app.py:600` memeriksa ekstensi, batas 10 MiB, tanda ZIP, keterbacaan DOCX dan kecocokan host. `wordfile.py:33` menghasilkan urutan paragraf yang dipakai sepanjang peninjauan.
3. `app.py:630–650` mengambil pengecualian dan konteks pembelajaran. Permintaan AI asinkron memperoleh `job_id`. Jalur sinkron memanggil `check()` langsung di `app.py:671`.
4. `app.py:616–628` menyimpan berkas asli dan saran, memangkas riwayat per pemilik dan mencatat pembelajaran dalam satu transaksi.
5. `static/ui.js:379–397` meminta `job_status` setiap 600 ms hingga selesai atau gagal. Jalur sinkron langsung menggunakan ID dokumen.

### Peninjauan dan ekspor

1. `app.py:677–684` mencari dokumen berdasarkan pemilik dan ID. `open` membaca ulang paragraf asli. `static/ui.js:405` mengelompokkan indeks saran berdasarkan paragraf.
2. `static/ui.js:510` membentuk daftar keputusan lengkap beserta penggantian manual berdasarkan indeks. `app.py:685–713` memeriksa panjang, status dan isi edit, lalu menyimpan perubahan bersama selisih statistik.
3. `app.py:714–730` meneruskan hanya saran berstatus `yes` ke `wordfile.py:75` untuk ekspor dengan opsi pelacakan perubahan. Ekspor matriks menerima semua saran di `wordfile.py:345`.

**Pengelolaan keadaan** — `static/ui.js` menyimpan `doc` dan `idx` untuk tampilan. `app.py` menyimpan identitas di sesi, data asli di `docs.raw`, daftar saran sebagai JSON di `docs.changes` dan kemajuan di `jobs`.

## Abstraksi utama

- **Saran** — `wordfile.py:272` menyusun `p` (indeks paragraf), `a` (posisi awal), `old`, `new`, `cat` dan `reason`. Pertahankan urutan saran karena `app.py:685` memasangkan status berdasarkan indeks.
- **Konteks pembelajaran** — `app.py:94–171` menangani kolokasi, cuplikan dan statistik. `wordfile.py:275` menggabungkan konteks tersebut dengan konsistensi dokumen.
- **Pelaporan kemajuan** — `wordfile.py:272` menerima `progress_cb` opsional. Pertahankan akses SQL di fungsi pemanggil dalam `app.py:643–650`.

## Titik masuk

- `Dockerfile` menjalankan `python app.py`. `app.py:737` membuka Waitress pada port 18826 dengan delapan utas.
- `app.py:289` melayani `/`. `app.py:331` dan `app.py:350` memulai dan menyelesaikan autentikasi Google.
- `Mulai.cmd` membangun dan menjalankan layanan Compose serta memanggil `lan.py`. `migrate.py` merupakan titik masuk pemindahan data tersendiri.

## Batasan arsitektur

- **Utas** — `app.py:643–667` memakai utas daemon per pekerjaan AI asinkron dengan koneksi pool tersendiri. Status tersimpan di PostgreSQL, tetapi eksekusi bergantung pada proses aplikasi.
- **Keadaan global** — `app.py` membuat aplikasi dan pool pada tingkat modul. Impor dari `migrate.py` juga menjalankan inisialisasi modul.
- **Impor melingkar** — Tidak terdeteksi pada rantai `migrate.py` → `app.py` → `wordfile.py`.
- **Transaksi** — `app.py:64` mengaktifkan autocommit. Bungkus perubahan yang harus berhasil bersama dalam `conn.transaction()` seperti `save_doc()`.

## Antipola

### Mencampur operasi dengan cakupan izin berbeda

`app.py:400` menggabungkan status publik, aksi admin dan operasi dokumen dalam satu fungsi. Cabang baru di bawah pencarian dokumen `app.py:677` ikut mewajibkan ID. Letakkan aksi sesuai cakupan autentikasi dan kebutuhan ID.

### Menganggap semua unduhan berhasil

`static/ui.js:46` membaca respons unduhan yang berhasil sebagai Blob sebelum memeriksa JSON. Respons galat JSON berstatus 200 akan dianggap berkas. Gunakan status HTTP gagal untuk kegagalan ekspor di `app.py` dan periksa penanganannya di klien.

## Penanganan galat

- `app.py:609–614` mencatat jenis kegagalan pembacaan dan mengembalikan pesan pengguna. `app.py:656–665` mencatat kegagalan pekerjaan asinkron.
- `static/ui.js:46` memuat ulang halaman pada 401, membedakan 413, dan melempar galat aplikasi dari JSON. `static/ui.js:366` membersihkan indikator unggah melalui `finally`.

## Aspek lintas lapisan

- **Log** — Gunakan logger di `app.py` dan `wordfile.py` untuk diagnosis. Ikuti contoh `app.py:611` yang mencatat tipe pengecualian.
- **Validasi** — Pertahankan pemeriksaan server di `app.py:600` sekalipun `static/ui.js:366` membatasi pilihan berkas.
- **Autentikasi** — `app.py:331–396` menangani state OAuth dan identitas Google. `app.py:401–450` membaca pengguna dari sesi dan membatasi aksi admin.

---

*Architecture analysis: 2026-12-18*
