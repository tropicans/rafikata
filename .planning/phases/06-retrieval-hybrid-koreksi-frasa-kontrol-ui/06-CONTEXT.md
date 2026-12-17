# Phase 6: Retrieval Hybrid, Koreksi Frasa & Kontrol UI - Context

**Gathered:** 2026-12-17
**Status:** Decided (Recommended defaults)

## Decisions

### Retrieval Hybrid (`LRN-04`)
- `retrieve_learning_context(conn, uid, lines)` mengambil:
  1. **Statistik global anonim (`correction_stats`):** Top koreksi yang sering disetujui (`accepted_count > rejected_count`) dan top koreksi yang sering ditolak (`rejected_count >= 2` dan `rejected_count > accepted_count`).
  2. **Kolokasi pengguna (`user_collocations`):** Top frasa milik `uid` yang cocok dengan kata-kata pada `lines` (menggunakan `similarity(phrase, query)` / `freq desc`).
  3. **Contoh korpus pengguna (`user_corpus`):** Top 5 potongan kalimat milik `uid` yang paling mirip dengan cuplikan `lines` via operator trigram `%` / `similarity(snippet, query) desc`.
- Konteks ini diformat ringkas dan disuntikkan ke prompt AI melalui parameter opsional `learned_context` pada `wordfile.check(lines, cfg, ..., learned_context=...)` dan `wordfile.ask(cfg, batch, ..., learned_context=...)`.

### Perluasan Prompt & Validasi Frasa 2–3 Kata (`LRN-05`)
- `PROMPT` di `wordfile.py` diperluas agar mengizinkan koreksi ejaan & pasangan/frasa kata 2–3 kata (seperti gabungan/pemisahan kata `di kirim` → `dikirim` dan kolokasi baku), sambil tetap melarang penulisan ulang kalimat bebas.
- Regex validasi `old` dan `new` di `wordfile.check()` diperluas untuk menerima frasa hingga 3 kata (`r"[\w’'-]{1,80}(?: [\w’'-]{1,40}){0,2}"`).

### Kontrol & Transparansi Memori di UI (`LRN-06`)
- Endpoint `learning_stats` mengembalikan jumlah `collocations`, `snippets`, dan `global_patterns` milik `uid`.
- Endpoint `reset_learning` menghapus `user_collocations` dan `user_corpus` milik `uid`.
- Halaman utama menampilkan kartu ringkas **Memori Pembelajaran AI** dengan jumlah pola/contoh tersimpan dan tombol **Reset memori pribadi**.
