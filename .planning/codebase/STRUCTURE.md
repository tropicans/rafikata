---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
# Struktur repositori RafiKata

**Analysis Date:** 2026-12-18

## Tata letak direktori

```text
checktypo/
├── app.py             Aplikasi Flask, API dan PostgreSQL
├── wordfile.py        Pemrosesan DOCX dan komunikasi AI
├── static/
│   ├── index.html     Kerangka halaman
│   ├── style.css      Tampilan
│   └── ui.js          Interaksi dan permintaan API
├── migrate.py         Impor SQLite
├── lan.py             Penerusan koneksi TCP
├── Mulai.cmd          Peluncur Windows
├── test_app.py        Pengujian Python
├── smoke.cjs          Pengujian peramban
├── requirements.txt   Dependensi Python
├── Dockerfile         Pembuatan citra aplikasi
├── compose.yaml       Definisi layanan
├── .dockerignore      Pengecualian konteks build
├── .gitignore         Pengecualian Git
├── README.md          Dokumentasi proyek
└── .planning/          Dokumen perencanaan dan verifikasi
```

## Fungsi direktori

- **Akar repositori** — Modul Python berada sejajar. `app.py` mengimpor `wordfile.py` dan `migrate.py` mengimpor aplikasi serta fungsi koneksi dari `app.py`.
- **Antarmuka** — `static/index.html`, `static/style.css` dan `static/ui.js` disalin bersama oleh `Dockerfile`. Tampilan daftar, pengaturan dan tinjauan dibentuk oleh JavaScript.
- **Perencanaan** — `.planning/PROJECT.md`, `.planning/REQUIREMENTS.md` dan `.planning/ROADMAP.md` memuat konteks proyek. `.planning/phases/` mengelompokkan rencana dan verifikasi per fase. `.planning/quick/` menampung tugas singkat.

## Lokasi berkas utama

### Titik masuk

- `Mulai.cmd` menjalankan Docker Compose dan memulai `lan.py`.
- `app.py:737` menjalankan Waitress. Rute halaman utama berada di `app.py:289`.
- `migrate.py` membuka sumber SQLite hanya baca dan mengunci tabel tujuan selama pemeriksaan migrasi.

### Konfigurasi

- `requirements.txt` mencantumkan paket yang dipasang oleh `Dockerfile`.
- `compose.yaml` memuat konfigurasi layanan. `app.py` membaca konfigurasi proses dan pengaturan database melalui `get_settings()` serta `ai_config()`.
- `.dockerignore` dan `.gitignore` mengatur dua cakupan pengecualian terpisah.

### Logika inti

| Kebutuhan | Lokasi | Fungsi atau bagian |
|---|---|---|
| Pool dan kueri | `app.py:63–93` | `db`, `close`, `one`, `get_settings` |
| Pembelajaran | `app.py:94–171` | `record_user_learning`, `update_correction_stats`, `retrieve_learning_context` |
| Skema | `app.py:195–265` | Deklarasi tabel PostgreSQL |
| Administrasi | `app.py:448–533` | Pengguna, model dan pengaturan AI |
| Pengecualian | `app.py:544–589` | Daftar, penambahan dan penghapusan |
| Pekerjaan dan dokumen | `app.py:590–735` | Status, unggah, tinjau dan ekspor |
| DOCX | `wordfile.py:33–145` | `parse`, `_make_run`, `export` |
| Penyedia AI | `wordfile.py:146–242` | `chat_url`, `models_url`, `list_models`, `_parse_fixes`, `ask` |
| Pemeriksaan | `wordfile.py:243–344` | `batch_lines`, `extract_doc_consistency`, `check` |
| Matriks dan korpus | `wordfile.py:345` dan `wordfile.py:372` | `export_matrix`, `extract_collocations`, `extract_corpus_snippets` |
| Layar | `static/ui.js:150` dan `static/ui.js:260` | `home`, `settings` |
| Tinjauan | `static/ui.js:366–510` | `upload`, `openDoc`, `draw`, `decide` |

### Pengujian

- `test_app.py` menyediakan `post()`, `google_login_as()`, server HTTP `Mock` dan simulasi kegagalan `FlakyResp`.
- `smoke.cjs` memakai Chromium melalui Playwright. Jalankan dari lingkungan yang menyediakan Playwright karena `Dockerfile` hanya menyalin skrip uji Python.

## Konvensi penamaan

- **Berkas** — Ikuti nama modul Python huruf kecil seperti `wordfile.py` dan awalan `test_` seperti `test_app.py`. Pertahankan ekstensi CommonJS untuk `smoke.cjs`.
- **Direktori** — Gunakan `static/` untuk aset peramban. Direktori fase memakai nomor dua digit dan nama dengan tanda hubung seperti `.planning/phases/05-memori-pembelajaran-ekstraksi-korpus/`.
- **Fungsi** — Gunakan snake_case seperti `extract_doc_consistency` di `wordfile.py` dan camelCase seperti `renderDocsList` di `static/ui.js`. Gunakan nama aksi yang sama di kedua sisi, misalnya `job_status`.

## Lokasi penambahan kode

### Fitur baru

- Tambahkan operasi server dalam `app.py` pada cabang izin yang sesuai. Hubungkan melalui `api()` di `static/ui.js`. Tambahkan pengujian perilaku server di `test_app.py` dan alur peramban di `smoke.cjs`.
- Untuk aturan koreksi, ikuti struktur saran `check()` di `wordfile.py:272`. Uji posisi teks dan hasil ekspor di `test_app.py`.
- Untuk format unduhan, tempatkan pembuat berkas dekat `wordfile.py:345`, pengiriman respons dekat `app.py:714`, dan penanganan Blob di `static/ui.js:46`.

### Komponen atau modul baru

- Letakkan modul Python di akar bersama `app.py`. Tambahkan nama modul ke instruksi `COPY` di `Dockerfile` karena daftar berkas Python ditulis eksplisit.
- Tempatkan komponen tampilan dinamis dekat fungsi layar terkait di `static/ui.js` dan aturan visual di `static/style.css`. Hubungkan aset tambahan dari `static/index.html` bila perlu.

### Utilitas bersama

- Tempatkan bantuan SQL dekat `app.py:72` dan manipulasi teks atau XML di `wordfile.py`. Pertahankan arah impor dari aplikasi menuju mesin koreksi.
- Pakai `note()`, `api()` dan `run()` di `static/ui.js:33–86` untuk pemberitahuan, permintaan dan penanganan interaksi.

## Direktori khusus

| Direktori | Fungsi | Dibuat otomatis | Dilacak Git |
|---|---|---|---|
| `static/` | Sumber antarmuka dalam `Dockerfile` | Tidak | Ya |
| `.planning/phases/` | Artefak perencanaan fase | Melalui alur perencanaan | Ya |
| `__pycache__/` | Cache bytecode Python | Ya | Tidak, lihat `.gitignore` |
| `data/`, `.deps/`, `.testdata/` | Jalur lokal dalam `.gitignore` | Tidak terdeteksi | Tidak |

---

*Structure analysis: 2026-12-18*
