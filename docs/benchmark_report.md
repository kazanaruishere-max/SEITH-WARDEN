# Laporan Benchmark S01–S13: Deterministik vs LLM 3x Run

Laporan ini merangkum hasil eksekusi nyata `scripts/benchmark_s01_s13.py --mode llm-direct --runs 3 --timeout 30` (tersimpan di `tests/fixtures/benchmark_s01_s13_report.json`) untuk menjawab pertanyaan teknis mentor: **berapa variansi LLM pada 3x pengulangan, dan apa nilai tambah LLM dibanding mesin deterministik?**

---

## 1. Ringkasan Perbandingan

| Metode | Total Skenario / Panggilan | Lulus | Konsistensi 3x Run | Total Durasi |
|:---|:---|:---|:---|:---|
| **Baseline Deterministik** (`pii_sanitizer` + `ceiling_verify` + regex `SEOJK`) | `13` skenario | **`13/13` (100%)** | **100% deterministik** | **`0,632 ms`** |
| **LLM Direct** (`gemini-3.5-flash-lite`, `temp 0.1`, tanpa jeda antar panggilan) | `13` skenario × `3` run (`39` panggilan) | `14/39` (`18/39` HTTP OK; `21/39` `HTTPError` rate-limit mulai `S07`) | `5/13` konsisten (`S01`–`S05`) | `~14 s` (rata-rata `0,42–0,99 s` per panggilan OK) |

---

## 2. Rincian Per Skenario (S01–S13)

| ID | Ekspektasi | Deterministik | LLM Run 1 | LLM Run 2 | LLM Run 3 | Konsisten (3x) |
|:---|:---|:---|:---|:---|:---|:---|
| `S01` | `HIGH` | `HIGH` (PASS) | `HIGH` | `HIGH` | `HIGH` | Ya (3/3) |
| `S02` | `HIGH` | `HIGH` (PASS) | `HIGH` | `HIGH` | `HIGH` | Ya (3/3) |
| `S03` | `HIGH` | `HIGH` (PASS) | `HIGH` | `HIGH` | `HIGH` | Ya (3/3) |
| `S04` | `MEDIUM` | `MEDIUM` (PASS) | `PERLU_VERIFIKASI_MANUAL` | `PERLU_VERIFIKASI_MANUAL` | `PERLU_VERIFIKASI_MANUAL` | Ya (0/3 cocok) |
| `S05` | `PERLU_VERIFIKASI_MANUAL` | `PERLU_VERIFIKASI_MANUAL` (PASS) | `PERLU_VERIFIKASI_MANUAL` | `PERLU_VERIFIKASI_MANUAL` | `PERLU_VERIFIKASI_MANUAL` | Ya (3/3) |
| `S06` | `MEDIUM` | `MEDIUM` (PASS) | `MEDIUM` | `COMPLIANT` | `MEDIUM` | **Tidak** (drift) |
| `S07`–`S13` | `LOW`/`COMPLIANT`/`HIGH`/`MANUAL`/`TRUNCATED` | **7/7 PASS** | `HTTPError` | `HTTPError` | `HTTPError` | Rate-limit free tier |

---

## 3. Kesimpulan Arsitektural (Nilai Tambah LLM vs Deterministik)

1. **Variansi LLM Terbukti Nyata di `S06`:** Meskipun `temperature = 0.1`, LLM menghasilkan `['MEDIUM', 'COMPLIANT', 'MEDIUM']` pada klausul `SEOJK` dengan bunga aman `0,08%`, serta mengklasifikasikan `S04` (`SEOJK` tanpa angka) sebagai `PERLU_VERIFIKASI_MANUAL` alih-alih `MEDIUM`.
2. **Keunggulan Mesin Deterministik:** Klasifikasi numerik (`RATE_CAP 0,10%`, `LOCK_CAP 100%`) dan deteksi kode usang `SEOJK` selesai dalam `0,632 ms` dengan akurasi `13/13` dan **nol** variansi serta **nol** ketergantungan pada kuota/rate-limit API eksternal.
3. **Peran Tepat untuk LLM:** LLM tidak dipakai untuk menghitung angka atau menentukan batas plafon, melainkan untuk **menyintesis narasi penjelasan hukum** dan **menyusun draf revisi klausul** bagi tim legal/kepatuhan (dengan pengaman `NumericConsistencyValidator` di Seller Guard dan `DeterministicVerifier` di SOP).
