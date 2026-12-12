# Task 02 — Compliance Officer Workbench UI (Web App Lokal 3 Tab)

**Goal:** Membangun antarmuka web lokal ringan (`127.0.0.1:8765`) yang dapat langsung digunakan oleh Compliance Officer / Legal Counsel tanpa menyentuh CLI maupun kanvas Langflow.

## Prinsip Desain & Arsitektur
- **Ringan & Zero Bloat:** Gunakan Python stdlib (`http.server` + `json`) atau server lokal minimal di `tools/workbench_server.py` (Zone 2 `tools/`, `fn < 50 baris`) dengan frontend HTML/CSS/JS statis bersih (tanpa node_modules, tanpa framework berat, tanpa emoji).
- **3 Tab Utama:**
  1. **Tab 1 — Single-Clause Sandbox (Zero-Trust Trial):**
     - Input 1 klausul SOP → panggil `run_sandbox_preview()` → tampilkan **Privacy Audit Proof** (entitas PII yang ter-redaksi lokal), hasil deterministik (`RATE_CAP 0,10%` / `LOCK_CAP 100%`), tabel **Side-by-Side Diff** (*Klausul Lama* vs *Rekomendasi Revisi*), serta tombol **Approve / Reject (HITL)** yang menyimpan keputusan ke log JSON lokal.
  2. **Tab 2 — Batch SOP Audit & Legal Export:**
     - Input/upload file `.txt`/`.md` SOP (pisahkan per pasal) → jalankan `sanitize_sop_text` + `verify_all_ceilings` + `build_clause_diff` → tampilkan ringkasan risiko & tombol unduh **Laporan Audit (.md / .csv)**.
  3. **Tab 3 — Seller PPh 22 Guard:**
     - Upload/paste CSV transaksi + profil seller dinamis (`taxpayer_type`, `statement_status`, `skb_valid`, `other_channel_ytd_gross`) → tampilkan `Bar Threshold` visual + ASCII, `Potential Claim`, daftar temuan dengan sitasi `PMK 37/2025` (`PRIMARY_VERIFIED`), dan tombol kirim ke Google Sheets (honest `LIVE` / `SKIPPED`).
- **Keamanan:** Bind hanya ke `127.0.0.1`, sanitasi input/escape HTML anti-XSS, tidak membocorkan env/secret ke response UI.

## Verifikasi Wajib

```bash
uv run python -m unittest tests/test_workbench_server.py
uvx ruff check .
```
Plus smoke check HTTP `GET /` (`200`), `POST /api/sandbox`, `POST /api/sop-batch`, `POST /api/seller-audit`.
