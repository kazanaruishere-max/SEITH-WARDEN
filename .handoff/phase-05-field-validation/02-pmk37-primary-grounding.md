# Task 02 — Grounding Sumber Primer Resmi PMK 37/2025 & PENG-46/2026

**Goal:** Memverifikasi seluruh aturan Seller Guard terhadap teks resmi pemerintah dan mempromosikan `data/kb/pmk37_config.json` dari `UNVERIFIED` menjadi `PRIMARY` secara sah sesuai Tier-0.

## Prasyarat (Diambil Founder dari Web Resmi Pemerintah)
- Simpan salinan teks resmi (konversi bersih dari PDF JDIH Kemenkeu / DJP `pajak.go.id`) ke:
  1. `docs/sources/pmk_37_2025.txt` (Peraturan Menteri Keuangan Nomor 37 Tahun 2025)
  2. `docs/sources/peng_46_2026.txt` (Pengumuman DJP Nomor PENG-46/PJ.09/2026 atau dokumen suspensi/efektif terkait)

## Langkah Implementasi (Setelah File Tersedia)

1. **Verifikasi Parameter di `data/kb/pmk37_config.json`:**
   - Isi `effective_date`, `suspension_window` (`start`..`end`), `threshold_idr`, `rate_cap_percent`, `verified_at` (tanggal verifikasi nyata), dan `source` (judul resmi + URL resmi).
   - Pastikan logika batas ambang di `tools/seller_guard_engine.py` (`>` vs `>=` Rp500.000.000) sesuai bunyi pasal resmi.
2. **Ikat Kutipan Baris di `data/kb/pmk37_rules.json`:**
   - Untuk setiap `rule_id` (`R-RATE-CAP`, `R-EXEMPT-OP-500M`, `R-THRESHOLD-NEXT-MONTH`, `R-BADAN-NO-THRESHOLD`, `R-SUSPENSION-REFUND`), isi:
     - `pasal`: nomor pasal/ayat resmi (bukan `"BELUM_DIVERIFIKASI"`).
     - `source_file`: `"docs/sources/pmk_37_2025.txt"` atau `"docs/sources/peng_46_2026.txt"`.
     - `source_line`: nomor baris (1-based) tempat bunyi aturan berada.
     - `quote`: kutipan teks persis dari baris tersebut.
     - `confidence`: `"PRIMARY"`.
3. **Promosi Status & Pelepasan Banner `[UNVERIFIED]`:**
   - Ubah `pmk37_config.json["status"]` menjadi `"PRIMARY"` hanya setelah `tools/verify_pmk37_sources.py` lolos 100%.
   - Perbarui `flows/seith_warden_seller_guard.json` (`CustomComponent-verifier`) agar memprioritaskan `data/kb/pmk37_config.json` ketika `status == "PRIMARY"`, dan tetap menampilkan `[DUMMY DATASET]` bila memakai CSV dummy.

## Verifikasi Wajib

```bash
uv run python tools/verify_pmk37_sources.py   # wajib PRIMARY_VERIFIED (exit 0)
uv run python tests/test_seller_guard.py
uv run python tests/test_e2e_seller_guard.py
uv run python -m unittest tests/test_edge_cases.py
uvx ruff check .
```
