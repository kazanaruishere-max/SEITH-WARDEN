# Task 01 — Selaraskan Operator Ambang `> Rp500.000.000` Sesuai PMK 37/2025

**Goal:** Mengubah logika batas ambang di `tools/seller_guard_engine.py` dari `>= 500_000_000` menjadi strictly `> 500_000_000` agar sesuai persis dengan bunyi resmi **PMK 37/2025 Pasal 6 ayat (6)** (*"melebihi Rp500.000.000,00"*) dan **Pasal 10 ayat (1) huruf a** (*"sampai dengan Rp500.000.000,00"*).

## Target Perubahan

1. **`tools/seller_guard_engine.py`:**
   - Ubah pengecekan crossing threshold dari `>= threshold_idr` menjadi `> threshold_idr` (pastikan status `"TERLAMPAUI"` dan `crossed_date` hanya terpicu saat kumulatif **melebihi** `Rp500.000.000`).
   - Pastikan komposisi oracle 66 baris (`533.000.000`, `106.60%`, `crossed_date=2026-10-01` pada `ORD-2026-056`, `potential_claim=70.000`, `10` temuan) **tetap identik 100%**.
2. **`tests/test_edge_cases.py`:**
   - Perbarui `test_sg_exact_threshold_500m_no_overflow` untuk memverifikasi `pct == "100.00"`, `status != "TERLAMPAUI"`, `crossed_date is None`, dan **tidak ada** temuan `THRESHOLD_CROSSED_NOTIFY_REQUIRED`.
   - Pertahankan `test_sg_1_rupiah_above_threshold_500_000_001_triggers_notify` sebagai verifikasi batas atas (`>`).

## Verifikasi Wajib

```bash
uv run python -m unittest tests/test_edge_cases.py
uv run python tests/test_seller_guard.py
uv run python tests/test_e2e_seller_guard.py
uvx ruff check .
```
