# Phase 05 — Field Validation & Primary Source Grounding

**Goal:** Menutup tiga item lanjutan yang membutuhkan sumber regulasi resmi pemerintah atau validasi lapangan: (1) gate verifier sumber primer PMK 37, (2) grounding resmi `docs/sources/` → `PRIMARY`, dan (3) riset kompetitor + 5 wawancara + *usability testing* tim kepatuhan nyata.

**Referensi Panduan:** [docs/validation_checklist.md](../../docs/validation_checklist.md) · [docs/feedback_mentor.md](../../docs/feedback_mentor.md)

## WBS

| Task | Slice | Prasyarat | Status | File |
|:---|:---|:---|:---|:---|
| 01 | `pmk37-source-verifier-gate` | Tidak ada (siap dikerjakan sekarang) | done | [01-pmk37-source-verifier-gate.md](./01-pmk37-source-verifier-gate.md) |
| 02 | `pmk37-primary-grounding` | Butuh `docs/sources/pmk_37_2025.txt` & `peng_46_2026.txt` dari web resmi | done (`PRIMARY_VERIFIED`) | [02-pmk37-primary-grounding.md](./02-pmk37-primary-grounding.md) |
| 03 | `competitor-interview-and-usability` | Aktivitas riset & uji pakai oleh founder | pending (founder action) | [03-competitor-interview-and-usability.md](./03-competitor-interview-and-usability.md) |

## Catatan Tier-0
- Selama Task 02 belum selesai dan gate `tools/verify_pmk37_sources.py` belum mengembalikan `PRIMARY_VERIFIED`, `data/kb/pmk37_config.json` **tetap** berstatus `UNVERIFIED` dan banner `[PERINGATAN UNVERIFIED]` + `[DUMMY DATASET]` **tidak boleh dihapus**.
