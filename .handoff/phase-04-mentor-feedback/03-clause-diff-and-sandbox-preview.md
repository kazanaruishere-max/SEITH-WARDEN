# Task 03 — Fitur Enterprise Value-Add: Side-by-Side Diff & Single-Clause Sandbox

**Goal:** Menambahkan dua fitur utama rekomendasi ideation mentor agar SEITH-WARDEN siap diadopsi perusahaan: (1) perbandingan berdampingan (*Side-by-Side Clause Diff*) untuk persetujuan cepat tim legal, dan (2) mode simulasi terbatas (*Single-Clause Sandbox Preview*) dengan bukti redaksi PII lokal sebelum data menyentuh LLM.

## Target Perubahan

1. **Modul `tools/clause_diff.py` (Zone 2 `tools/`, `fn < 50 baris`):**
   - Fungsi `build_clause_diff(original_clause: str, revised_clause: str, metadata: dict) -> dict` dan `format_side_by_side_markdown(diff: dict) -> str`.
   - Output JSON terstruktur:
     - `original_clause` (teks klausul lama)
     - `revised_clause` (rekomendasi revisi patuh PADK)
     - `changed_tokens` (daftar nilai/kode pasal yang berubah, misal `0,25%/hari -> 0,10%/hari`, `SEOJK 10 -> PADK 12`)
     - `legal_basis` (sitasi pasal PADK)
     - `approval_status`: `"READY_FOR_LEGAL_APPROVAL"` (atau `"MANUAL_REVIEW_REQUIRED"` jika `PERLU_VERIFIKASI_MANUAL`)
     - `disclaimer`: `"Preliminary Advisory — Persetujuan final tetap di tangan Tim Hukum/Kepatuhan (HITL)."`
2. **Mode `Single-Clause Sandbox Preview` (`tools/sandbox_preview.py`):**
   - Menerima **maksimal 1 klausul** (tolak/peringatkan jika multi-pasal/dokumen penuh agar sesuai konsep uji coba terbatas).
   - Menjalankan `sanitize_sop_text` secara lokal terlebih dahulu dan mengembalikan **Privacy Audit Proof** (`pii_redacted_count`, `redacted_types`, `sanitized_preview`) sebelum dikirim ke verifier/LLM.
   - Mengembalikan hasil deterministik (`verify_all_ceilings`) + `clause_diff` jika tersedia.
3. **TDD (`tests/test_clause_diff_sandbox.py`):**
   - Uji `build_clause_diff` menghasilkan perbandingan berdampingan dan status `READY_FOR_LEGAL_APPROVAL` / `MANUAL_REVIEW_REQUIRED`.
   - Uji `sandbox_preview` meredaksi NIK/rekening/email secara lokal dan menolak input dokumen multi-pasal (>1 klausul atau >1.500 char) dengan pesan jelas.

## Verifikasi Wajib

```bash
uv run python -m unittest tests/test_clause_diff_sandbox.py
uv run python tools/pii_sanitizer.py
uvx ruff check .
```
