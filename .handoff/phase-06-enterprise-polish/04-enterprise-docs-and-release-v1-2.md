# Task 04 — Enterprise Docs & Release v1.2

**Goal:** Memperbarui `README.md` (v1.2), panduan demo Workbench UI untuk *usability testing* (`docs/validation_checklist.md`), dan menjalankan seluruh verification gate sebelum push ke GitHub.

## Target Perubahan

1. **`README.md` (v1.2):**
   - Tambahkan cara menjalankan **Compliance Officer Workbench UI** (`uv run python tools/workbench_server.py`) beserta fitur 3 tab untuk calon pengguna perusahaan.
   - Cantumkan hasil benchmark 3x run dari `docs/benchmark_report.md` dan status operator ambang `> Rp500.000.000` (`PMK 37/2025 Pasal 6 ayat 6`).
2. **`docs/validation_checklist.md`:**
   - Arahkan skenario *usability testing* agar menggunakan **Compliance Officer Workbench UI** (`http://127.0.0.1:8765`) sehingga responden non-teknis dapat langsung menguji tanpa CLI.
3. **`.handoff/README.md`:**
   - Tandai `Phase 06 — done` setelah seluruh 8 Gate hijau.

## Verifikasi Wajib

```bash
uvx ruff check .
uv run python tools/verify_pmk37_sources.py
uv run python tools/pii_sanitizer.py
uv run python tools/ceiling_verify.py
uv run python tests/test_seller_guard.py
uv run python tests/test_e2e_seller_guard.py
uv run python -m unittest discover -s tests -p "test_*.py"
```
