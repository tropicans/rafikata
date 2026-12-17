# RafiKata

## What This Is

RafiKata adalah aplikasi web pemeriksa ejaan dokumen Word (`.docx`) dwibahasa (Bahasa Indonesia KBBI/EYD V dan Bahasa Inggris) berbasis Flask, PostgreSQL 18, Google OAuth 2.0, dan endpoint AI OpenAI-compatible (dengan fallback kamus lokal terbatas). Pengguna mengunggah `.docx`, meninjau saran perbaikan secara berdampingan (*side-by-side*), menyetujui atau mengabaikan tiap koreksi, lalu mengunduh dokumen hasil.

## Core Value

Menjaga naskah Word tetap rapi dan bebas typo dengan alur review kata demi kata yang cepat, akurat, dan aman tanpa merusak format asli dokumen `.docx`.

## Current Milestone: v1.1 Enhancements

**Goal:** Meningkatkan keandalan pemrosesan AI untuk dokumen besar, memperkuat keamanan konfigurasi & sesi, memperkaya UX review dokumen (edit inline, aksi massal per kata, kamus pengecualian, ekspor Track Changes, pencarian riwayat), serta mengoptimalkan koneksi dan skema PostgreSQL.

**Target features:**
- Pemrosesan AI asinkron dengan progres batch, retry/backoff, logging terstruktur, dan validasi export aman
- Masking API key di Panel Admin, hardening session cookie, validasi magic bytes DOCX, dan proteksi URL endpoint AI
- Edit saran manual inline, setujui/abaikan semua kata yang sama, kamus pengecualian (*Ignore List*), opsi ekspor *Track Changes* Word, dan metadata + pencarian riwayat dokumen
- Connection pooling PostgreSQL (`psycopg_pool`), index & migrasi skema, serta kontrol kuota/retensi dokumen

## Requirements

### Validated

- ✓ Login Google OAuth 2.0 dengan whitelist akun oleh admin utama (`admin@example.com`) — v1.0
- ✓ Unggah dan parsing `.docx` (paragraf, tabel, header, footer, footnote, endnote) dengan mempertahankan formatting run XML — v1.0
- ✓ Pemeriksaan ejaan via endpoint OpenAI-compatible atau kamus lokal terbatas — v1.0
- ✓ Antarmuka review berdampingan dengan pintasan keyboard dan ekspor `.docx` — v1.0
- ✓ Panel Admin untuk manajemen pengguna Google dan konfigurasi AI (termasuk query `/models`) — v1.0

### Active

Lihat `.planning/REQUIREMENTS.md` untuk daftar lengkap requirement milestone v1.1 (`REL-*`, `SEC-*`, `UX-*`, `DB-*`).

### Out of Scope

- Pemeriksaan tata bahasa penuh / penulisan ulang kalimat oleh AI — di luar prinsip koreksi ejaan ketat RafiKata
- Dukungan format selain `.docx` (mis. `.pdf`, `.odt`) pada milestone ini

## Context

- Stack: Python 3.12, Flask 3.1.3, Waitress 3.0.2, `psycopg[binary]`, `python-docx`, `lxml`, PostgreSQL 18, Vanilla JS + CSS di `static/`.
- Deployment: Docker Compose (`compose.yaml`, port `18826`) dengan optional `lan.py` untuk subnet lokal.
- Pengujian: `test_app.py` (membutuhkan database `rafikata_test`) dan `smoke.cjs`.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Pertahankan Vanilla JS tanpa build step | Menjaga kesederhanaan deploy Docker dan ukuran aset kecil | — Pending |
| Gunakan `psycopg_pool` & tabel `ignore_words` di PostgreSQL | Konsisten dengan arsitektur DB tunggal yang sudah ada | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

---
*Last updated: 2026-12-17 after milestone v1.1 initialization*
