# Phase 2: Keamanan Konfigurasi & Validasi Input - Context

**Gathered:** 2026-12-17
**Status:** Decided (Recommended defaults)

## Decisions

### Masking API Key (`SEC-01`)
- `admin_data` mengembalikan `api_key` tersamar (`sk-••••1234`) + `has_api_key: bool`.
- Input API Key di Panel Admin dikosongkan (`value=""`) dengan placeholder yang menampilkan key tersamar bila sudah tersimpan.
- `save_ai` mempertahankan `ai_api_key` lama bila input dikosongkan (dan `endpoint` tidak dikosongkan), serta hanya menimpa jika admin memasukkan key baru.
- `query_models` memakai `ai_api_key` tersimpan bila input `api_key` dikosongkan dan `endpoint` sama dengan `ai_endpoint` tersimpan.

### Session Cookie Hardening (`SEC-02`)
- `SESSION_COOKIE_HTTPONLY = True` dan `SESSION_COOKIE_SAMESITE = 'Lax'`.
- `SessionInterface` kustom mengaktifkan flag `Secure` pada cookie sesi secara adaptif ketika request datang melalui HTTPS (`request.is_secure`, `X-Forwarded-Proto: https`, atau `CF-Visitor: {"scheme":"https"}`), tanpa memutus login HTTP lokal (`127.0.0.1:18826`).

### Validasi Magic Bytes DOCX (`SEC-03`)
- `upload` memvalidasi `raw[:4] == b'PK\x03\x04'` sebelum memanggil `wordfile.parse(raw)`.

### Proteksi URL Endpoint AI (`SEC-04`)
- `validate_ai_endpoint(url)` memastikan skema `http`/`https`, hostname valid, dan menolak host metadata cloud (`169.254.0.0/16`, `metadata.google.internal`, `metadata.goog`, `0.0.0.0`), sambil tetap mengizinkan `host.docker.internal` dan `127.0.0.1`.
