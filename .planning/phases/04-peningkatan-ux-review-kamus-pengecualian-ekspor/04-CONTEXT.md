# Phase 4: Peningkatan UX Review, Kamus Pengecualian & Ekspor - Context

**Gathered:** 2026-12-17
**Status:** Decided (Recommended defaults)

## Decisions

### Edit Saran Inline & Aksi Massal (`UX-01`, `UX-02`)
- Panel kontrol review menampilkan input teks inline untuk `c.new` saat saran masih tertunda sehingga pengguna dapat menyunting koreksi sebelum menyetujui.
- Endpoint `save` menerima parameter opsional `edits` (JSON map indeks -> teks baru) dengan validasi panjang & karakter aman.
- Tombol `Setujui semua "<kata>"` dan `Abaikan semua "<kata>"` muncul saat terdapat >1 kemunculan tertunda untuk pasangan `old -> new` yang sama.

### Kamus Pengecualian (`UX-03`)
- Tambah endpoint `list_ignore`, `add_ignore`, dan `delete_ignore` yang membaca/menulis tabel `ignore_words` (per user dan global untuk admin).
- `wordfile.check()` menerima `ignore_words` gabungan (global + milik user) pada unggahan sinkron maupun asinkron.
- Di panel review tersedia tombol `Selalu abaikan` untuk menambahkan kata ke `ignore_words` sekaligus mengabaikan semua kemunculan tertunda di dokumen aktif. Daftar kamus pengecualian juga dapat dikelola di beranda dan Panel Admin.

### Ekspor Track Changes (`UX-04`)
- `wordfile.export(..., track_changes=False)` mendukung mode *Track Changes* Word (`<w:del><w:r><w:delText>` dan `<w:ins><w:r><w:t>` dengan `w:author="RafiKata"`).
- UI menyediakan pilihan mode unduhan (penggantian langsung vs *Track Changes*).

### Metadata & Pencarian Riwayat (`UX-05`)
- `state` mengembalikan `created_at` dan ringkasan statistik (`total`, `approved`, `pending`) untuk setiap dokumen.
- Beranda menampilkan tanggal unggah, ringkasan statistik, dan kotak pencarian langsung (*live filter*).
