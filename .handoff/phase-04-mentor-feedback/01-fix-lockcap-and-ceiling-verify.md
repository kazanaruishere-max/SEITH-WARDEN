# Task 01 — Fix Bug Lock Cap 100% di `ceiling_verify.py` & SOP Flow

**Goal:** Memperbaiki bug di mana klausul `"Lock Cap 100%"` salah diklasifikasikan sebagai `VIOLATION` karena verifier hanya mengenal plafon `0.10` (`RATE_CAP`).

## Masalah Nyata (Dari Audit & Feedback Mentor)

1. Di `flows/seith_warden_flow.json` (`CustomComponent-verifier` / `DeterministicVerifierComponent`), `ceiling = 0.10` di-hardcode sehingga `"Lock Cap 100%"` menghasilkan `val = 100.0 > 0.10` → `VIOLATION`.
2. Di `tools/ceiling_verify.py`, `verify_ceiling(text, param="daily_rate_percent")` memakai default `daily_rate_percent` jika `param` tidak diisi, sehingga pemanggilan tanpa `param` pada teks `"Lock Cap 100%"` juga salah menilai `100.0 > 0.1`.

## Target Perubahan

1. **`tools/ceiling_verify.py`:**
   - Tambahkan deteksi otomatis parameter (`infer_param(text)`): jika mengandung kata kunci lock cap (`lock cap`, `plafon denda`, `akumulasi`, `pokok`, `ayat 3`) gunakan `lock_cap_percent` (ceiling `100`, `PADK 2026 Pasal 12 Ayat 3`); jika mengandung bunga harian (`bunga`, `rate`, `per hari`, `/hari`, `ayat 1`) gunakan `daily_rate_percent` (ceiling `0.1`, `PADK 2026 Pasal 12 Ayat 1`).
   - Dukung juga fungsi `verify_all_ceilings(text)` untuk klausul yang menyebut bunga harian DAN lock cap sekaligus dalam satu kalimat.
   - Pertahankan backward-compatibility `verify_ceiling(text, param=...)` jika `param` diberikan eksplisit.
2. **`flows/seith_warden_flow.json` (`CustomComponent-verifier`):**
   - Sinkronkan kode inline `DeterministicVerifierComponent` agar mendeteksi `LOCK_CAP` (`100.0%`, `PADK 2026 Pasal 12 Ayat 3`) vs `RATE_CAP` (`0.10%`, `PADK 2026 Pasal 12 Ayat 1`) serta multi-parameter, tanpa hardcode `ceiling = 0.10`.
   - Re-import flow ke Langflow Desktop `:7860` via API (bukan edit `database.db`).
3. **TDD (`tests/test_ceiling_verify.py`):**
   - Red → Green untuk: `"Lock Cap 100%"` (`COMPLIANT`), `"Lock Cap 120%"` (`VIOLATION`), `"Bunga 0,10%/hari"` (`COMPLIANT`), `"Bunga 0,25%/hari"` (`VIOLATION`), `"Bunga 0,08%/hari dan Lock Cap 100%"` (`COMPLIANT`), `"bunga kompetitif"` (`PERLU_VERIFIKASI_MANUAL`).

## Verifikasi Wajib

```bash
uv run python tools/ceiling_verify.py
uv run python -m unittest tests/test_ceiling_verify.py
uv run python -m json.tool flows/seith_warden_flow.json > $null
uvx ruff check .
```
Plus `Graph.from_payload` pada `flows/seith_warden_flow.json` dan live-check Langflow `:7860` untuk `"Lock Cap 100%"` → `COMPLIANT`.
