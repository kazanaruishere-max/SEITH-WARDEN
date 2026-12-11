# Task 01 — Implementasi Gate Verifier Sumber Primer (`verify_pmk37_sources.py`)

**Goal:** Membangun penegakan teknis (*fail-closed gate*) agar `data/kb/pmk37_config.json` tidak dapat diubah menjadi `PRIMARY` sebelum `docs/sources/pmk_37_2025.txt` dan `docs/sources/peng_46_2026.txt` tersedia dan terikat per baris di `data/kb/pmk37_rules.json`.

## Status
**Siap diimplementasikan kapan saja** (tidak bergantung pada teks resmi; justru memastikan mode `UNVERIFIED` tetap terkunci aman).

## Target Perubahan

1. **`tools/verify_pmk37_sources.py` (Zone 2 `tools/`, `fn < 50 baris`):**
   - Fungsi `verify_pmk37_sources(root: Path | None = None) -> dict`:
     - Cek `docs/sources/pmk_37_2025.txt` dan `docs/sources/peng_46_2026.txt` ada dan tidak kosong (`min_bytes > 200`), hitung `sha256`.
     - Baca `data/kb/pmk37_config.json` dan `data/kb/pmk37_rules.json`.
     - Jika `pmk37_config.json["status"] == "UNVERIFIED"` dan file sumber belum ada → kembalikan `{"status": "LOCKED_UNVERIFIED", "can_promote_to_primary": False, "missing_sources": [...]}`.
     - Jika `pmk37_config.json["status"] == "PRIMARY"`:
       - Wajib kedua file sumber ada.
       - Setiap item di `pmk37_rules.json` wajib memiliki `confidence == "PRIMARY"`, `pasal != "BELUM_DIVERIFIKASI"`, `source_file`, `source_line` (1-based int), dan `quote` (substring yang cocok pada baris `source_line` ±1 di file sumber).
       - Jika ada satu saja gagal → kembalikan `{"status": "FAILED", "can_promote_to_primary": False, "errors": [...]}` dan exit code `1`.
2. **`tests/test_verify_pmk37_sources.py` (TDD Red → Green):**
   - Test kondisi saat ini (`UNVERIFIED` tanpa `docs/sources/`) → `LOCKED_UNVERIFIED`, `can_promote_to_primary == False`.
   - Test skenario melanggar Tier-0 (`status="PRIMARY"` tapi `docs/sources/` kosong) → `FAILED`.
   - Test skenario valid (temp dir dengan file sumber dummy + `source_line` + `quote` cocok + `status="PRIMARY"`) → `PRIMARY_VERIFIED`, `can_promote_to_primary == True`.

## Verifikasi Wajib

```bash
uv run python -m unittest tests/test_verify_pmk37_sources.py
uv run python tools/verify_pmk37_sources.py
uvx ruff check .
```
