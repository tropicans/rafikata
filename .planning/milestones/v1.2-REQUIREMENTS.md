# Requirements: RafiKata v1.2 Adaptive Learning & Phrase RAG

**Defined:** 2026-12-17
**Core Value:** Menjaga naskah Word tetap rapi dan bebas typo dengan alur review kata demi kata yang cepat, akurat, dan aman tanpa merusak format asli dokumen `.docx`.

## v1.2 Requirements

### Memori Pembelajaran & Skema PostgreSQL

- [x] **LRN-01**: Ekstensi `pg_trgm` diaktifkan di PostgreSQL 18 bersama tabel `correction_stats` (statistik global anonim `old -> new`), `user_collocations` (pola kolokasi 2–3 kata per pengguna), dan `user_corpus` (potongan kalimat bersih per pengguna dengan indeks GIN `gin_trgm_ops`).
- [x] **LRN-02**: Setiap keputusan review pada `/api/save` (`yes`, `no`, atau edit manual) memperbarui `correction_stats` secara inkremental sehingga sistem mengenali koreksi yang sering disetujui maupun yang sering ditolak.
- [x] **LRN-03**: Saat dokumen diunggah atau selesai ditinjau, sistem mengekstrak pola kolokasi (*n-gram* 2–3 kata) dan potongan kalimat bersih milik `owner` ke `user_collocations` dan `user_corpus` dengan batas retensi per pengguna.

### Retrieval Hybrid & Koreksi Frasa

- [ ] **LRN-04**: Fungsi *retrieval* hybrid mengambil *top-K* contoh kalimat relevan (via `pg_trgm` milik `owner`), pola kolokasi pengguna, serta preferensi `correction_stats` global untuk disuntikkan ke prompt AI (*in-context learning*) pada pemeriksaan dokumen berikutnya.
- [ ] **LRN-05**: Prompt dan validasi di `wordfile.py` mendukung koreksi pasangan/frasa kata 2–3 kata (mis. gabungan/pemisahan kata dan kolokasi) tanpa mengizinkan penulisan ulang kalimat bebas.

### Kontrol & Transparansi UI

- [ ] **LRN-06**: Halaman pengguna menampilkan ringkasan memori pembelajaran pribadi (jumlah pola & contoh tersimpan) serta tombol untuk mereset memori pembelajaran pribadi tersebut.

## Future Requirements

- Vector RAG opsional menggunakan `pgvector` + `/embeddings` untuk pedoman eksternal berukuran besar.
- Dukungan format dokumen selain `.docx` (`.odt`, `.rtf`).

## Out of Scope

- *Fine-tuning* bobot model LLM eksternal.
- Berbagi isi kalimat dokumen mentah antar pengguna.

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| LRN-01 | Phase 5 | Complete |
| LRN-02 | Phase 5 | Complete |
| LRN-03 | Phase 5 | Complete |
| LRN-04 | Phase 6 | Pending |
| LRN-05 | Phase 6 | Pending |
| LRN-06 | Phase 6 | Pending |

---
*Last updated: 2026-12-17 after roadmap creation for milestone v1.2*
