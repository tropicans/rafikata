---
phase: 02-keamanan-konfigurasi-validasi-input
status: passed
verified_at: 2026-12-17
---

# Verification: Phase 2

- **SEC-01**: Verified `admin_data` returns masked key (`tes••••cret`) and `save_ai` / `query_models` preserve/reuse the stored key when blank.
- **SEC-02**: Verified `Set-Cookie` includes `HttpOnly` and `Secure` when `CF-Visitor: {"scheme":"https"}` is present.
- **SEC-03**: Verified `upload` rejects non-ZIP payload disguised with `.docx` extension.
- **SEC-04**: Verified `save_ai` rejects `ftp://`, `169.254.169.254`, and `metadata.google.internal`.
- **Command**: `docker compose run --rm web python test_app.py` -> exit code 0.
