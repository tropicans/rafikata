# Phase 3: Keandalan Pemrosesan AI & Ekspor Aman - Context

**Gathered:** 2026-12-17
**Status:** Decided (Recommended defaults)

## Decisions

### Pemrosesan AI Asinkron (`REL-01`)
- `wordfile.batch_lines(lines)` membagi paragraf ke batch ≤6.000 karakter.
- `upload` dengan `async=1` membuat entri di tabel `jobs`, menjalankan pemeriksaan di `threading.Thread` daemon dengan `pool.connection()`, memperbarui `done_batches`/`total_batches` per batch, lalu menyimpan dokumen ke `docs`.
- Endpoint `POST /api/job_status` mengembalikan status & progres job; `static/ui.js` melakukan polling hingga `done` atau `error` sambil menampilkan progres batch di UI.

### Retry & Backoff (`REL-02`)
- `wordfile.ask()` melakukan retry hingga 3 kali dengan exponential backoff (`backoff_base * 2**attempt`) untuk status HTTP `429`, `502`, `503`, `504` maupun `requests.RequestException`.

### Logging Terstruktur (`REL-03`)
- Gunakan `logging.getLogger('rafikata')` di `app.py` dan `wordfile.py` untuk mencatat error OAuth, `query_models`, `upload`/worker AI, dan `export` tanpa pernah mencatat API key atau secret.

### Validasi Offset Ekspor (`REL-04`)
- Ganti `assert line[a:b] == c['old']` di `wordfile.export()` dengan validasi batas indeks dan teks eksplisit yang melempar `ValueError`, serta ditangani di endpoint `download`.
