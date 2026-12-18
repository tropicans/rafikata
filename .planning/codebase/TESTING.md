---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
# Pola Pengujian

**Analysis Date:** 2026-12-18

## Kerangka Pengujian

- `test_app.py` berjalan sebagai skrip Python dengan `assert` bawaan dan `unittest.mock.patch`. `Dockerfile` memakai Python 3.12.
- `smoke.cjs` memakai Playwright melalui Node.js dan kanal Chrome. Manifest versi Node dan Playwright tidak terdeteksi.
- **Isolasi database wajib diperhatikan.** Saat diimpor, `test_app.py` mengatur PGDATABASE ke `rafikata_test` lalu menjalankan TRUNCATE dengan RESTART IDENTITY CASCADE. Pastikan koneksi menuju database uji yang boleh dikosongkan.
- Hindari opsi Python `-O` karena pemeriksaan `assert` di `test_app.py` akan dilewati.

**Perintah dari `README.md`**

```powershell
# Buat sekali jika database uji belum ada dan layanan db aktif
docker compose exec db createdb -U rafikata rafikata_test
docker compose run --rm web python test_app.py
```

`Dockerfile` menyalin skrip dan aplikasi ke image. Pastikan image web memuat perubahan yang diuji.

Untuk `smoke.cjs`, jalankan server terisolasi dan atur `TEST_PORT` ke port server tersebut. Contoh untuk port 5000 dengan Playwright dan Chrome tersedia.

```powershell
$env:TEST_PORT = '5000'
node smoke.cjs
```

## Organisasi Berkas

- `test_app.py` berisi pengujian fungsi dan integrasi dalam satu alur berurutan.
- `smoke.cjs` memeriksa halaman login melalui browser.
- Keduanya berada di akar proyek bersama `app.py`.

## Struktur Pengujian

`test_app.py` menyiapkan pengguna admin dalam konteks Flask lalu memakai satu klien bersama. Perhatikan sesi pengguna aktif saat menyisipkan kasus.

```python
c = app.test_client()

def post(act, **data):
    r = c.post('/api/' + act, headers={'X-Rafi': '1'}, data=data)
    assert r.status_code == 200 and not (r.json if r.is_json else {}).get('error'), r.data[:200]
    return r.json if r.is_json else r.data
```

- Pakai `post` untuk jalur sukses di `test_app.py`. Gunakan `c.post` langsung saat memeriksa penolakan.
- Tambahkan skenario yang memakai server simulasi sebelum `server.shutdown()` di `test_app.py`. Pemanggilan ini berada di akhir alur sukses.
- `smoke.cjs` menutup browser dalam blok `finally`.

## Simulasi Dependensi

- `google_login_as` di `test_app.py` mengambil state dari redirect asli lalu mengganti pertukaran kode dan verifikasi token dengan `patch`.
- `Mock` di `test_app.py` melayani permintaan model dan chat melalui HTTPServer lokal pada port dinamis.
- Pertahankan PostgreSQL, klien Flask, dan pembacaan DOCX asli dalam alur integrasi `test_app.py`.
- Untuk pengujian percobaan ulang, `flaky_post` di `test_app.py` mengembalikan 429 dua kali lalu 200. Periksa jumlah panggilan.

```python
with patch('wordfile.requests.post', side_effect=flaky_post):
    assert wordfile.ask({'url': endpoint_base, 'model': 'test-model', 'key': 'k'}, {0: 'halo'}, max_retries=2, backoff_base=0.01) == []
assert len(calls) == 3
```

## Data Uji

Buat DOCX dalam memori seperti kasus spasi di `test_app.py`. Kembalikan posisi buffer ke awal sebelum unggah.

```python
d_sp = wordfile.Document()
d_sp.add_paragraph('kepada DPR  RI serta   ')
buf_sp = io.BytesIO()
d_sp.save(buf_sp)
buf_sp.seek(0)
sp_id = post('upload', file=(buf_sp, 'spasi.docx'))['id']
```

Untuk ekspor matriks, `test_app.py` membuka ulang byte hasil dengan `wordfile.Document(io.BytesIO(mx_bytes))` dan memeriksa jumlah tabel serta baris.

## Cakupan

Ambang cakupan, perintah laporan cakupan dan mode pemantauan otomatis tidak terdeteksi di `README.md` maupun `test_app.py`.

## Jenis Pengujian

- **Unit** — `test_app.py` memanggil fungsi konsistensi, koreksi tanda baca dan ekspor di `wordfile.py` secara langsung.
- **Integrasi** — `test_app.py` menguji login simulasi, hak akses, pemrosesan dokumen, pembelajaran dan unduhan.
- **Browser** — `smoke.cjs` menunggu tautan login Google dan mencetak label. Alur masuk interaktif dan peninjauan dokumen tidak tercakup.

## Pola Umum

- **Asinkron** — `smoke.cjs` menggunakan `await p.waitForSelector('a.google-btn[href="/auth/google"]')` dengan batas waktu bawaan halaman 4.000 ms. Kesalahan halaman diteruskan ke `console.error`.
- **Kesalahan** — `test_app.py` memeriksa status 403 dan 404 secara langsung serta menangkap `ValueError` untuk posisi ekspor yang keliru.

---

*Testing analysis: 2026-12-18*
