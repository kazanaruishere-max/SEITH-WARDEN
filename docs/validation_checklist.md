# Checklist Validasi Eksternal & Sumber Primer — SEITH-WARDEN

Dokumen ini merupakan pengingat (*reminder*) dan panduan praktis untuk tiga item non-kode / eksternal yang dibutuhkan sebelum SEITH-WARDEN dilepas ke pengguna perusahaan secara penuh.

---

## 1. Verifikasi Sumber Primer Regulasi (PMK 37/2025 & PENG-46/2026)

**Status Saat Ini:** **TERVERIFIKASI (`PRIMARY_VERIFIED`)** melalui `uv run python tools/verify_pmk37_sources.py` (`data/kb/pmk37_config.json` = `PRIMARY`, kutipan pasal & baris terikat ke `docs/sources/pmk_37_2025.txt` dan `docs/sources/peng_46_2026.txt`). Label `[DUMMY DATASET]` tetap dipertahankan saat memproses data dummy `sales_export_dummy.csv`.

**Syarat Pelepasan Status `UNVERIFIED` → `PRIMARY`:**
1. Simpan salinan teks resmi yang dapat ditelusuri di:
   - `docs/sources/pmk_37_2025.txt`
   - `docs/sources/peng_46_2026.txt`
2. Verifikasi seluruh parameter aturan pada `data/kb/pmk37_config.json` dan `data/kb/pmk37_rules.json` (tarif 0,5%, ambang Rp500.000.000, aturan efektif `M+1`, jendela suspensi, dan operator batas ambang `>` vs `>=`) dengan menyertakan kutipan nomor pasal dan baris sumber resmi.
3. Jalankan ulang seluruh suite test Seller Guard (`test_seller_guard.py`, `test_e2e_seller_guard.py`, `test_edge_cases.py`) setelah pembaruan konfigurasi.

---

## 2. Riset Kompetitor & Wawancara Minimal 5 Profesional Keuangan

**Tujuan:** Menemukan celah layanan yang belum ditangani tools *financial monitoring* / *RegTech* yang ada dan memvalidasi *pain point* harian tim kepatuhan/legal.

### 2.1 Matriks Pemetaan Kompetitor (Untuk Diisi)

| Nama Kompetitor / Solusi | Fokus Utama | Kelebihan | Celah yang Belum Terlayani (Gap untuk SEITH-WARDEN) |
|:---|:---|:---|:---|
| *(Isi: mis. platform GRC / RegTech / konsultan)* | | | |

### 2.2 Panduan Pertanyaan Wawancara (Target: Min. 5 Responden)
Target responden: Compliance Officer, Tim Legal Fintech Lending (Pindar), Risk Manager, atau Tax/Finance Lead Marketplace Seller.

1. Berapa lama waktu rata-rata yang dibutuhkan tim Anda saat meninjau SOP internal ketika terbit regulasi baru OJK/pajak?
2. Bagian mana yang paling sering memicu kesalahan atau terlewat (pencarian pasal usang, perhitungan batas angka, atau penyusunan kalimat revisi)?
3. Apa syarat minimum agar tim Anda bersedia mempercayai hasil pra-audit otomatis tanpa harus membaca ulang seluruh dokumen dari nol?
4. Apakah format perbandingan berdampingan (*Side-by-Side Diff*) dan mode uji coba 1 klausul (*Sandbox Preview* dengan redaksi PII lokal) cukup menjawab kekhawatiran kerahasiaan dokumen?
5. Fitur atau integrasi alur kerja apa (misal Google Sheets, Slack, atau ekspor dokumen persetujuan) yang paling menentukan keputusan adopsi di perusahaan Anda?

### 2.3 Log Wawancara

| No | Peran / Jenis Institusi | Tanggal | Pain Point Utama | Temuan Kunci & Keputusan Produk |
|:---|:---|:---|:---|:---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

---

## 3. Protokol Usability Testing (Tim Kepatuhan / Legal Nyata)

**Tujuan:** Mengukur langsung apakah sistem mempercepat kerja tim kepatuhan dan membangun kepercayaan tanpa peninjauan manual berulang.

**Skenario Uji Coba via Compliance Officer Workbench (`uv run python tools/workbench_server.py` → `http://127.0.0.1:8765`):**
1. **Tab 1 — Uji Privasi (Sandbox 1 Klausul):** Minta responden menempel 1 klausul SOP pada Tab 1 dan memeriksa `PII Redacted` (redaksi NIK/email lokal sebelum analisis).
2. **Tab 1 & 2 — Uji Persetujuan (Side-by-Side Diff & Export):** Minta responden meninjau tabel perbandingan klausul lama vs rekomendasi revisi, mengklik `Approve Revisi` (HITL), serta mengunduh laporan `.md`/`.csv` pada Tab 2.
3. **Tab 3 — Uji Rekonsiliasi (Seller Guard):** Minta responden menempel CSV transaksi pada Tab 3 dan memeriksa `Bar Threshold`, jumlah temuan, `Potential Claim`, serta hash `SHA-256`.

**Metrik yang Dicatat:**
- Durasi tinjau manual vs durasi dengan SEITH-WARDEN (ukur dengan *stopwatch* / log waktu nyata).
- Tingkat kepercayaan responden terhadap hasil deterministik + sitasi pasal (skala 1–5).
- Bagian output yang masih membingungkan atau memerlukan verifikasi ulang.
