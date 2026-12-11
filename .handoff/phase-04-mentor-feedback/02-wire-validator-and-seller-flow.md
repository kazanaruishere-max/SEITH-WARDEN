# Task 02 — Pasang `NumericConsistencyValidator`, Fix CSV 66 Baris, & Profil Dinamis

**Goal:** Memasang `NumericConsistencyValidator` di flow Seller Guard agar output LLM tidak melenceng dari angka `Decimal` (`seller_guard_engine.py`), memperbaiki pemotongan CSV 66 baris (`MAX_CHARS = 4000`), membaca Global Variables Langflow, dan menghilangkan hardcode profil seller.

## Masalah Nyata (Dari Audit, Feedback Mentor, & Live-Check Langkah 2)

1. `NumericConsistencyValidator` (`tools/seller_guard_validator.py`) hanya ada di `tests/`, belum dipasang di `flows/seith_warden_seller_guard.json`.
2. `CustomComponent-pii` memotong input pada `MAX_CHARS = 4000`, sedangkan `data/sop_dummy/sales_export_dummy.csv` berukuran `9.673` karakter (67 baris) sehingga audit gagal di runtime Langflow.
3. `CustomComponent-sheets_webhook` hanya membaca `os.environ.get("SELLER_GUARD_SHEETS_URL")` dan bukan `self.variables` (Global Variables Langflow Desktop).
4. Profil seller (`OP`, `UNDER_500`, `other_channel_ytd_gross="125000000"`, `nik`) masih di-hardcode di `CustomComponent-verifier`.

## Target Perubahan

1. **`flows/seith_warden_seller_guard.json`:**
   - **Node `CustomComponent-pii`:** Pisahkan batas teks bebas (4000 char) dari input CSV terstruktur (izinkan ukuran CSV memadai, misal hingga `100.000` char atau 1.000 baris, tetap sanitasi PII per baris + hash `INPUT_SHA256` dari raw CSV sebelum strip).
   - **Node `CustomComponent-verifier`:** Tambahkan input opsional `seller_profile_json` (JSON string) agar profil seller dinamis (fallback ke profil default demo hanya jika kosong, dengan penandaan eksplisit `"profile_source": "DEFAULT_DEMO"` vs `"INPUT_JSON"`). Pastikan `sys.path` menyertakan root repo bila dijalankan dari working directory Langflow Desktop.
   - **Node `CustomComponent-sheets_webhook`:** Panggil `NumericConsistencyValidator(findings)` terhadap teks output LLM (`Agent-RiskSynthesizer`) sebelum membentuk laporan final dan mengirim ke Sheets. Jika validator mendeteksi inkonsistensi angka (`> Rp1`), lampirkan status `NUMERIC_VALIDATION_FAILED` dan pakai angka deterministik dari `CustomComponent-verifier` sebagai *source of truth*. Baca `SELLER_GUARD_SHEETS_URL` dan `SELLER_GUARD_TOKEN` dari `self.variables` dengan fallback `os.environ`.
2. **TDD (`tests/test_seller_guard_flow_runtime.py` atau tambahan di `tests/test_seller_guard.py`):**
   - Uji input CSV 66 baris (`9.673` char) tidak terpotong di PII sanitizer flow.
   - Uji `NumericConsistencyValidator` menolak narasi LLM dengan selisih `> Rp1` dan meloloskan narasi konsisten.
   - Uji profil dinamis (`PKP` / `ABOVE_500` / `skb_valid=true`) mengubah kalkulasi sesuai aturan.

## Verifikasi Wajib

```bash
uv run python tests/test_seller_guard.py
uv run python tests/test_e2e_seller_guard.py
uv run python -m json.tool flows/seith_warden_seller_guard.json > $null
uvx ruff check .
```
Plus `Graph.from_payload` pada `flows/seith_warden_seller_guard.json` dan live-check CSV 66 baris di Langflow `:7860` → `106,60% OVERFLOW`, `10` temuan, `NumericConsistencyValidator: PASS`.
