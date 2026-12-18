---
last_mapped_commit: 86627f2da3295570d9ed3393792c05b7d9b9935c
last_mapped_at: 2026-12-18
---
# Codebase Concerns

**Analysis Date:** 2026-12-18

## Tech Debt

**Penanganan API terpusat**
- Fungsi `api()` di `app.py:401` mencakup administrasi, unggahan, pekerjaan AI, penyimpanan keputusan, serta ekspor.
- Fungsi bersarang `run_job()` di `app.py:641` bergantung pada variabel dari cabang unggahan. Pengujian pekerja secara terpisah memerlukan penyiapan konteks yang luas.
- Pisahkan pemrosesan pekerjaan dari penguraian formulir di `app.py`. Pertahankan kontrak respons yang diuji oleh `test_app.py:192`.

## Known Bugs

**Statistik koreksi tertinggal saat teks pengganti berubah**
- Analisis statis pada `app.py:685-714` menunjukkan bahwa aplikasi menimpa nilai `new` sebelum menghitung selisih keputusan.
- Setujui satu saran, simpan, lalu ganti teks saran dan simpan dengan status tetap `yes`. Kondisi `prev_s != s` melewatkan perubahan pasangan kata.
- Akibatnya, hitungan tetap melekat pada pasangan lama yang ikut menentukan konteks AI di `app.py:137`.
- Solusi sementara untuk satu sesi adalah mengosongkan keputusan dan menyimpannya sebelum mengganti teks lalu menyetujui kembali.
- Simpan pasangan dan status awal di `app.py`. Dalam transaksi yang sama, kurangi kontribusi awal dan tambahkan kontribusi akhir jika pasangan atau status berubah. Gunakan normalisasi `update_correction_stats()` di `app.py:120`.

## Security Considerations

**Cakupan data pembelajaran**
- Di `app.py:137-169`, frasa dan cuplikan disaring menurut pemilik. Statistik pasangan kata bersifat global dan dapat masuk ke konteks AI pengguna lain.
- Pastikan kebijakan penggunaan data menjelaskan cakupan global tersebut. Uji pemisahan cuplikan dua pengguna di `test_app.py:296` dengan penanda sintetis.

## Performance Bottlenecks

**Koneksi tertahan selama permintaan AI**
- Di `app.py:641-655`, satu pekerja memegang koneksi selama `wordfile.check()`, termasuk saat layanan eksternal lambat.
- Pinjam koneksi hanya ketika memperbarui progres dan menyimpan hasil. Ukur waktu tunggu koneksi serta latensi pemeriksaan status dengan layanan tiruan di `test_app.py:85`.

**Pemeringkatan korpus**
- Kueri di `app.py:155-166` mengurutkan kandidat berdasarkan `similarity()` lalu mengambil delapan frasa dan empat cuplikan.
- Uji indeks di `test_app.py:283` memeriksa keberadaan indeks. Penggunaan indeks untuk pengurutan belum terukur.
- Bandingkan rencana `EXPLAIN (ANALYZE, BUFFERS)` pada korpus kecil dan besar. Pertahankan urutan sekunder saat mengoptimalkan kueri di `app.py`.

## Fragile Areas

**Penyimpanan bersamaan**
- Pembacaan dokumen di `app.py:677` mendahului transaksi penyimpanan di `app.py:705`. Dua tab dapat menghitung perubahan dari keputusan awal yang sama.
- Gunakan versi dokumen untuk mendeteksi penyimpanan usang. Uji dua penyimpanan serentak di `test_app.py` dan cocokkan statistik dengan keputusan yang tersimpan.

## Scaling Limits

- Pool di `app.py:64-66` dibatasi sepuluh koneksi per proses. Setiap unggahan AI asinkron membuat satu utas daemon di `app.py:667`.
- Sepuluh pekerjaan aktif dapat memakai seluruh koneksi. Angka ini merupakan batas konfigurasi, bukan hasil uji beban.
- Batasi pekerja serentak dan sisakan kapasitas untuk permintaan interaktif di `app.py`. Ukur antrean sebelum menaikkan ukuran pool.

## Dependencies at Risk

- `smoke.cjs:1-4` membutuhkan modul Playwright dan kanal Chrome. Manifes Node dan berkas pengunci versi tidak terdeteksi di akar repositori.
- Catat versi yang diuji dan kunci dependensi Node agar pengujian antarmuka dapat diulang. `requirements.txt` hanya mencakup dependensi Python.

## Missing Critical Features

- Pemulihan pekerjaan terputus tidak terdeteksi pada alur `app.py:633-668`. Proses yang berhenti dapat meninggalkan status `running` karena utas daemon ikut berhenti.
- Tambahkan rekonsiliasi berdasarkan waktu pembaruan terakhir dan tanda aktivitas pekerja. Uji penghentian pekerja sebelum penyimpanan hasil di `test_app.py`.

## Test Coverage Gaps

- **Tinggi** — `test_app.py:263-289` menguji suntingan dan pembatalan. Tambahkan perubahan teks setelah persetujuan, perubahan bersamaan dengan penolakan, serta penyimpanan berulang tanpa perubahan.
- **Tinggi** — `test_app.py:192-206` menguji pemantauan pekerjaan. Tambahkan beberapa pekerjaan lambat serentak sambil mengukur respons endpoint status.
- **Sedang** — `test_app.py:6-15` menetapkan basis data uji lalu mengosongkan tabel saat modul dimuat. Gunakan basis data terisolasi per proses uji untuk menghindari benturan antarproses.
- Temuan berdasarkan telaah statis. Pengujian integrasi dan pengukuran beban tidak dijalankan dalam pemetaan ini.

---

*Concerns audit: 2026-12-18*
