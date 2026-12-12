# Task 03 — Benchmark S01–S13 3x Run (Deterministik vs LLM)

**Goal:** Menjalankan evaluasi penuh skenario `S01`–`S13` sebanyak **3 kali pengulangan** dengan LLM (baik via Langflow `:7860` dengan timeout memadai maupun mode `--mode llm-direct` ke Gemini API) untuk mengukur variansi output LLM, durasi eksekusi nyata, dan nilai tambah agen di luar narasi.

## Target Perubahan

1. **`scripts/benchmark_s01_s13.py`:**
   - Tambahkan mode `--mode llm-direct` (memanggil Gemini API langsung menggunakan `GOOGLE_API_KEY` dari `.env` tanpa overhead timeout Langflow jika diperlukan) selain `--mode live` (Langflow `:7860`).
   - Hitung metrik: akurasi per skenario (`S01`–`S13`), **konsistensi 3x run** (`consistent_runs / 13`), rata-rata latensi per klausul (detik), serta perbandingan **Deterministik murni** vs **LLM Agent**.
2. **`docs/benchmark_report.md`:**
   - Ringkas hasil aktual dari `tests/fixtures/benchmark_s01_s13_report.json` secara jujur (jika ada skenario gagal/timeout, laporkan apa adanya).

## Verifikasi Wajib

```bash
uv run python scripts/benchmark_s01_s13.py --mode deterministic
uv run python scripts/benchmark_s01_s13.py --mode llm-direct --runs 3
uvx ruff check .
```
