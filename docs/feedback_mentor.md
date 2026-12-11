# Rangkuman Kritik dan Feedback Mentor — SEITH-WARDEN

Dokumen ini mendokumentasikan seluruh kritik, masukan, dan harapan pengembangan dari mentor pada tahap **Preliminary Hackathon IBM SkillsBuild (25 Semifinalis)** berdasarkan sumber asli [SEITH - Azka.pdf](../SEITH%20-%20Azka.pdf), beserta pemetaan tindak lanjut teknis untuk pengembangan lanjutan menuju kesiapan adopsi perusahaan.

---

## 1. Section 1 — Ideation (Validasi Bisnis & Adopsi Perusahaan)

| Aspek | Kritik dan Masukan Mentor | Implikasi Pengembangan |
|:---|:---|:---|
| **Validasi Masalah** | Kerumitan penyesuaian aturan internal terhadap perubahan regulasi keuangan (pinjaman daring) adalah masalah bisnis berisiko tinggi dan mahal (sanksi administratif hingga pembekuan izin). Namun, validasi harus membuktikan sejauh mana tim kepatuhan internal percaya pada sistem otomatis tanpa peninjauan manual berulang. Ide di area *financial monitoring* perlu diperjelas agar fokus pada satu *pain point* spesifik (*compliance*), bukan generalis (*fraud detection* / *risk monitoring* umum). | Fokuskan narasi dan produk murni pada **audit kepatuhan regulasi spesifik** (POJK 40/2024, PADK 2026, PPh 22 PMK 37), dengan mekanisme *Human-in-the-Loop* (HITL) yang transparan agar tim kepatuhan tetap memegang kendali persetujuan akhir. |
| **Positioning Ide** | Pemisahan pemindaian acuan pasal lama dari kalkulasi batas angka bunga berbasis aturan pasti, ditambah audit trail otomatis dan eskalasi risiko tinggi, memberi diferensiasi jelas dibanding pembaca dokumen biasa. Namun, keunggulan produk harus dipertegas dibanding jasa konsultan hukum perbankan atau tim audit internal, serta ditajamkan pada tipe institusi, regulasi, atau jenis risiko spesifik. | Tajamkan positioning pada **otomasi pra-audit kepatuhan berkelanjutan** untuk institusi pinjaman daring skala kecil-menengah dan pelaku *marketplace* (bukan pengganti opini hukum final, melainkan akselerator kerja tim legal/kepatuhan internal). |
| **Problem-Solution Fit** | Kode deterministik untuk memeriksa batas bunga harian dan akumulasi denda tepat untuk menjaga akurasi tanpa kesalahan kalkulasi, dan pemetaan pasal lama memotong durasi kerja dari hari ke menit. Namun, efektivitas alur akan diuji oleh keberagaman format penulisan dan kerapian struktur dokumen SOP di tiap perusahaan. Koneksi teknis ke masalah spesifik harus diperjelas dan tidak terlalu umum. | Perkuat parser/ekstraktor agar tahan terhadap variasi format penulisan SOP (angka desimal koma/titik, rentang, multi-parameter dalam satu klausul) serta sertakan *benchmark* terukur. |
| **Go to Market** | Menyasarkan petugas kepatuhan, tim hukum, dan pengelola risiko di perusahaan pinjaman daring skala kecil-menengah melalui integrasi ke saluran komunikasi internal sudah terarah. Hambatan utama adalah kekhawatiran perusahaan atas kerahasiaan isi dokumen aturan internal jika diproses melalui platform pihak ketiga. | Terapkan *local-first* PII dan redaksi data sensitif sebelum pemanggilan LLM, serta sediakan mode simulasi terbatas agar calon klien dapat menguji sistem tanpa mengunggah keseluruhan dokumen rahasia. |
| **Rekomendasi (Next Steps)** | 1. Sediakan fitur **perbandingan berdampingan** (*side-by-side*) antara pasal aturan lama dan rekomendasi kalimat revisi terbaru agar tim hukum dapat langsung menyetujui perubahan.<br>2. Fokuskan pesan nilai pada mitigasi sanksi denda keuangan dan risiko pencabutan izin operasional.<br>3. Buat **modul simulasi pemeriksaan terbatas** pada satu bagian dokumen agar calon klien dapat menguji kecermatan sistem sebelum mengunggah seluruh dokumen.<br>4. Lakukan riset kompetitor mendalam di area *financial monitoring* dan wawancara minimal 5 profesional industri keuangan untuk memetakan *pain point* harian yang belum terlayani. | Bangun fitur *Side-by-Side Clause Diff* siap persetujuan legal, modul *Single-Clause Sandbox Preview*, serta dokumentasikan hasil riset kompetitor dan validasi pengguna. |

---

## 2. Section 2 — Technical (Kualitas Kode, AI, dan Pengujian)

### 2.1 Temuan Teknis dari Mentor

1. **Fondasi Deterministik Baik, Sisi Agentik Masih Sederhana**
   - Kalkulasi angka sensitif sudah terpusat di `tools/seller_guard_engine.py` menggunakan `Decimal` (tarif 0,5%, ambang Rp500 juta, toleransi Rp1), PII dibersihkan oleh `tools/pii_sanitizer.py`, dan tersedia verifikasi hitung tangan (`tests/fixtures/ORACLE_manual_2026-11-01.md`: kumulatif Rp533 juta = 106,60%).
   - Sisi AI pada flow masih menggunakan satu LLM untuk tiga agent (`RefMapper`, `RuleAuditor`, `RiskSynthesizer`) melalui *system prompt* saja, sementara slot *tools* pada ketiga agent kosong. Peran LLM saat ini terbatas pada pemetaan, audit bahasa klausul, dan sintesis narasi risiko.

2. **Inkonsistensi Dokumentasi (`README.md` vs Flow JSON)**
   - `README.md` sebelumnya masih menyebut komponen/konfigurasi yang tidak ada di dalam file flow JSON aktual (seperti versi model Gemini 1.5, dual-vector Chroma, dan node `GraphLookup`). Dokumentasi wajib diselaraskan penuh dengan implementasi flow yang sebenarnya.

3. **Bug & Celah Teknis Spesifik yang Harus Diperbaiki**
   - **`NumericConsistencyValidator` Belum Terpasang di Flow Seller:** Kelas validator sudah ada di `tools/seller_guard_validator.py` dan diuji di `tests/`, tetapi belum dipasang di flow Seller Guard (`flows/seith_warden_seller_guard.json`), sehingga penggunaan angka pada output LLM di laporan Seller belum tervalidasi secara runtime.
   - **Bug Verifier Inline untuk `"Lock Cap 100%"`:** Verifier inline pada flow SOP (`DeterministicVerifierComponent` di `flows/seith_warden_flow.json`) hanya mengenal plafon `0.10`. Akibatnya, klausul `"Lock Cap 100%"` yang berdiri sendiri berpotensi salah diklasifikasikan sebagai `VIOLATION` (`100.0 > 0.10`).
   - **Data & Profil Masih Dummy / `UNVERIFIED`:** SOP dummy masih terbatas 10 klausul, profil seller masih di-hardcode di node verifier, dan aturan PMK 37 pada `data/kb/pmk37_config.json` masih berstatus `SECONDARY` / `UNVERIFIED` (belum diverifikasi ke teks sumber primer resmi).

4. **Kesenjangan Pengujian Integrasi & Variansi LLM**
   - 21 tes yang berjalan (`test_seller_guard.py` 8 tes + `test_e2e_seller_guard.py` 13 tes) memanggil engine Python secara langsung tanpa melewati LLM.
   - Skenario `S01` sampai `S13` (`tests/test_scenarios.json`) baru divalidasi bentuk JSON-nya dengan `json.tool`, belum dijalankan secara otomatis melewati flow Langflow sungguhan.

### 2.2 Harapan Pengembangan ke Depan

1. **Evaluasi Flow Sungguhan & Pengukuran Nilai Tambah LLM:**
   - Jalankan skenario `S01` sampai `S13` melewati flow sungguhan, catat status lolos atau gagal per skenario, dan ulangi **3 kali** untuk mengukur variansi output LLM.
   - Bandingkan hasil **dengan dan tanpa agent** untuk menjawab secara objektif nilai tambah apa yang diberikan LLM di luar narasi.
2. **Perluasan Oracle Hitung Tangan (+10 Kasus Tepi):**
   - Tambahkan sekitar 10 kasus uji baru yang menyasar batas tepi aturan: tepat di ambang Rp500.000.000, selisih Rp1 (`499.999.999` vs `500.000.001`), plafon Lock Cap tepat 100%, serta batas bunga harian tepat 0,10%.
3. **Verifikasi Sumber Primer Regulasi & Bukti Klaim Waktu:**
   - Verifikasi aturan PMK 37 ke sumber primer resmi (`docs/sources/pmk_37_2025.txt` dan `docs/sources/peng_46_2026.txt`) sebelum digunakan pada demo non-dummy, serta pertahankan penandaan `[DUMMY]` / `[UNVERIFIED]` selama sumber primer belum terikat per baris.
   - Buktikan klaim percepatan waktu audit (*"10 sampai 14 hari menjadi hitungan jam/menit"*) dengan pengukuran waktu nyata (*stopwatch* / log benchmark) dan lakukan *usability testing* ke pengguna target.

### 2.3 Referensi Teknis yang Disarankan Mentor

- IBM — Apa itu alur kerja agentik? (`https://www.ibm.com/id-id/think/topics/agentic-workflows`)
- IBM — Apa itu agen AI? (`https://www.ibm.com/id-id/think/topics/ai-agents`)
- IBM — Apa itu Langflow? (`https://www.ibm.com/id-id/think/topics/langflow`)

---

## 3. Pemetaan Rencana Tindak Lanjut (Development Roadmap)

| Fase | Fokus Pekerjaan | Target Output Terverifikasi |
|:---|:---|:---|
| **Fase 1 (P0 Technical Fix)** | Perbaiki deteksi `LOCK_CAP` (100%) vs `RATE_CAP` (0,10%) di `tools/ceiling_verify.py` dan `flows/seith_warden_flow.json`; pasang `NumericConsistencyValidator` di flow Seller Guard; perbaiki batas 4000 karakter CSV dan pembacaan Global Variables Langflow (`self.variables`); sinkronkan `README.md` dengan isi flow JSON aktual. | Unit test `"Lock Cap 100%"` hijau, validator aktif di flow Seller, 66 baris CSV terproses utuh tanpa terpotong. |
| **Fase 2 (Enterprise Value-Add)** | Implementasi **Side-by-Side Clause Diff** (pasal lama vs rekomendasi revisi + status persetujuan tim legal), **Single-Clause Sandbox Preview** (uji 1 klausul + bukti redaksi PII lokal), dan input profil seller dinamis (menghapus hardcode di verifier). | Modul diff & sandbox teruji, siap didemonstrasikan ke calon pengguna korporat. |
| **Fase 3 (Integration & Benchmark)** | Tambah +10 kasus *edge-case* oracle (tepat ambang, selisih Rp1, Lock Cap 100%) dan jalankan harness evaluasi `S01`–`S13` sebanyak 3x run (dengan vs tanpa agent) beserta pengukuran durasi nyata. | Laporan variansi LLM 3x run dan matrix *edge-case* hijau. |
| **Fase 4 (Primary Source Grounding)** | Pengisian teks resmi di `docs/sources/` dan sitasi baris di `data/kb/pmk37_rules.json` sebelum melepas label `[DUMMY]`/`[UNVERIFIED]`. | Transisi `UNVERIFIED` → `PRIMARY` sesuai aturan Tier-0. |
