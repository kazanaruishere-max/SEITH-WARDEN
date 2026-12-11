# Task 04 — +10 Edge-Case Oracle & Benchmark S01–S13 (3x Run dengan vs tanpa LLM)

**Goal:** Memperluas pengujian deterministik dengan +10 kasus tepi aturan dan menjalankan evaluasi S01–S13 melalui flow Langflow sungguhan (3x pengulangan) untuk mengukur variansi LLM, nilai tambah agentik di luar narasi, serta durasi eksekusi nyata.

## Target Perubahan

1. **+10 Kasus Edge-Case Oracle (`tests/test_edge_cases.py` + `tests/fixtures/edge_cases_oracle.json`):**
   - Seller Guard (5+ kasus tepi):
     - Kumulatif **tepat di ambang** `Rp500.000.000` (`100,00%`, belum `OVERFLOW`)
     - Selisih `Rp1` di bawah ambang (`Rp499.999.999` → `99,99998%` / `BELUM_TERLAMPAUI`)
     - Selisih `Rp1` di atas ambang (`Rp500.000.001` → `TERLAMPAUI` + `NOTIFY_REQUIRED`)
     - Transaksi tepat pada `effective_date` vs 1 hari sebelum `effective_date`
     - Toleransi pembulatan `Rp1` pada `NumericConsistencyValidator` (selisih `Rp1` PASS, selisih `Rp2` FAIL)
   - SOP PADK (5+ kasus tepi):
     - Bunga tepat `0,10%/hari` (`COMPLIANT`) vs `0,101%/hari` (`VIOLATION`)
     - `"Lock Cap 100%"` tepat (`COMPLIANT`) vs `"Lock Cap 100,5%"` (`VIOLATION`)
     - Variasi format penulisan SOP (angka desimal titik `0.25%` vs koma `0,25%`, spasi sebelum `%`, format tabel/poin)
     - Klausul multi-parameter dalam satu kalimat (`0,08%/hari` + `Lock Cap 120%` → `VIOLATION` pada `LOCK_CAP`)
     - Klausul tanpa angka (`"bunga mengikuti pasar"` → `PERLU_VERIFIKASI_MANUAL`)
2. **Harness Evaluasi S01–S13 (`scripts/benchmark_s01_s13.py`):**
   - Menjalankan skenario `S01`–`S13` (`tests/test_scenarios.json`) melalui:
     (a) **Baseline Deterministik (tanpa LLM):** `pii_sanitizer` + `ceiling_verify`
     (b) **Full Langflow Agent Flow (dengan LLM):** 3x run per skenario ke endpoint `/api/v1/run/{flow_id}`
   - Mencatat: `pass/fail` per skenario, konsistensi antar 3x run (variansi klasifikasi `risk_level` & JSON validity), perbandingan **dengan vs tanpa agent**, serta **durasi eksekusi nyata (detik)** sebagai bukti empiris klaim kecepatan.
   - Output laporan tersimpan ke `tests/fixtures/benchmark_s01_s13_report.json` (atau markdown ringkas di `docs/benchmark_report.md` tanpa klaim palsu; jika Langflow timeout/error, catat status apa adanya).

## Verifikasi Wajib

```bash
uv run python -m unittest tests/test_edge_cases.py
uv run python scripts/benchmark_s01_s13.py --mode deterministic
uv run python scripts/benchmark_s01_s13.py --mode live --runs 3
uvx ruff check .
```
