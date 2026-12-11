# Task 03 — Riset Kompetitor, 5 Wawancara Profesional, & Usability Testing

**Goal:** Menutup masukan *Ideation* & *Validation* mentor (`docs/feedback_mentor.md`) melalui bukti pasar dan uji pakai langsung bersama tim kepatuhan/legal.

## Prasyarat & Panduan
Gunakan template di [docs/validation_checklist.md](../../docs/validation_checklist.md).

## Langkah Pelaksanaan

1. **Riset Kompetitor Financial Monitoring / RegTech:**
   - Petakan minimal 3–5 solusi yang ada di pasar (GRC, *compliance scanner*, atau konsultan) dan catat celah spesifik yang dijawab SEITH-WARDEN (kalkulasi `Decimal` terpisah dari LLM + `Side-by-Side Diff` + `Sandbox Preview` lokal).
2. **Wawancara Minimal 5 Profesional Keuangan / Kepatuhan:**
   - Dokumentasikan peran, institusi (dianonimkan jika perlu), tanggal, *pain point* utama, dan keputusan produk pada tabel log di `docs/validation_checklist.md`.
3. **Usability Testing (Tim Kepatuhan / Legal Nyata):**
   - Uji 3 skenario: `Sandbox Preview` (`tools/sandbox_preview.py`), `Side-by-Side Diff` (`tools/clause_diff.py`), dan rekonsiliasi `Seller Guard`.
   - Catat waktu tinjau (*stopwatch*) dan skor kepercayaan (1–5) serta temuan UX untuk iterasi produk berikutnya.

## Verifikasi Selesai
- Tabel kompetitor, log 5 wawancara, dan ringkasan hasil *usability testing* terisi lengkap di `docs/validation_checklist.md` (tanpa klaim harga/ROI/TAM palsu).
