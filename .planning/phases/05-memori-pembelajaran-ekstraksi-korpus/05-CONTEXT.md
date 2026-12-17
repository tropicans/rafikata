# Phase 5: Memori Pembelajaran & Ekstraksi Korpus - Context

**Gathered:** 2026-12-17
**Status:** Decided (Recommended defaults)

## Decisions

### Skema Pembelajaran PostgreSQL 18 (`LRN-01`)
- Aktifkan `CREATE EXTENSION IF NOT EXISTS pg_trgm`.
- Buat tabel `correction_stats` (global anonim: `old_word`, `new_word`, `accepted_count`, `rejected_count`), `user_collocations` (per `owner`: `phrase`, `freq`), dan `user_corpus` (per `owner`: `doc_id`, `snippet`) dengan indeks GIN `gin_trgm_ops`.

### Sinyal Keputusan Review (`LRN-02`)
- `/api/save` menghitung delta perubahan status (`''`, `'yes'`, `'no'`) per item dan memperbarui `correction_stats` secara inkremental (ternormalisasi huruf kecil).

### Ekstraksi Korpus & Kolokasi (`LRN-03`)
- `wordfile.extract_collocations()` dan `wordfile.extract_corpus_snippets()` mengekstrak *n-gram* 2–3 kata dan potongan kalimat bersih (`20..400` karakter) dari dokumen.
- `record_user_learning()` menyimpan data milik `owner` dengan batas retensi (`MAX_USER_COLLOCATIONS=500`, `MAX_USER_CORPUS=300`) agar tabel tetap ringan.
