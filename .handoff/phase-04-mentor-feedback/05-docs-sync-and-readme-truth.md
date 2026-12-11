# Task 05 — Sinkronisasi `README.md` & `docs/arsitektur.md` dengan Flow Aktual

**Goal:** Memastikan `README.md` dan `docs/arsitektur.md` 100% jujur dan sinkron dengan isi file flow JSON aktual serta hasil benchmark nyata Phase 04 (menghapus ketidaksesuaian yang disorot mentor).

## Masalah yang Harus Disinkronkan (Sesuai Feedback Mentor)

1. `README.md` tidak boleh menyebut komponen atau versi model yang tidak ada di dalam `flows/seith_warden_flow.json` dan `flows/seith_warden_seller_guard.json` (misal klaim Gemini 1.5 jika flow memakai model lain, dual-vector Chroma, atau `GraphLookup` jika tidak ada node-nya di JSON).
2. Dokumentasikan fitur baru hasil Phase 04 secara faktual:
   - Perbaikan `LOCK_CAP` 100% vs `RATE_CAP` 0,10%
   - Pemasangan `NumericConsistencyValidator` di flow Seller Guard
   - Modul `Side-by-Side Clause Diff` (`tools/clause_diff.py`) & `Single-Clause Sandbox Preview` (`tools/sandbox_preview.py`)
   - Ringkasan hasil +10 edge-case oracle dan benchmark `S01`–`S13` 3x run (angka durasi & variansi nyata dari Task 04)
3. Tetap patuhi **Tier-0**:
   - Tanpa harga/tier/ROI/TAM/ARR/"konsultan Rp35jt".
   - Pertahankan status `UNVERIFIED` dan banner `[DUMMY]` untuk Seller Guard selama `docs/sources/` belum terisi.
   - Jalankan cek `no-ai-slop` (tanpa kata/pola terlarang dan tanpa emoji).
4. Update `.handoff/README.md` dengan status `Phase 04 — done`.

## Verifikasi Wajib

```bash
uvx ruff check .
powershell -ExecutionPolicy Bypass -File scripts/verify.ps1
powershell -ExecutionPolicy Bypass -File scripts/verify_seller_guard.ps1
```
Plus grep audit untuk memastikan tidak ada klaim komponen fiktif, tidak ada angka harga/ROI/TAM/ARR, dan tidak ada kata AI slop pada `README.md` serta `docs/*.md`.
