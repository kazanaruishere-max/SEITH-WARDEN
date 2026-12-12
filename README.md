# SEITH-WARDEN v1.2 — Dual Compliance Engine for OJK & Marketplace Tax

**ID:** Mesin kepatuhan ganda untuk fintech di Indonesia — (1) **PADK Migration & Rate-Cap Radar** untuk audit SOP lending (SEOJK→PADK, bunga 0,1%/hari, Lock Cap 100%) dan (2) **Seller Payout & PPh 22 Guard** untuk rekonsiliasi pungutan marketplace (PMK 37/2025, 0,5%, ambang Rp500jt). Deterministik `Decimal`, jejak audit `SHA-256/HMAC`, dua flow Langflow terpisah.

**EN:** Dual compliance engine for Indonesian fintech — (1) **PADK Migration & Rate-Cap Radar** for lending SOP audit (SEOJK→PADK, 0.10%/day, 100% Lock Cap) and (2) **Seller Payout & PPh 22 Guard** for marketplace withholding reconciliation (PMK 37/2025, 0.5%, Rp500M threshold). Deterministic `Decimal`, auditable `SHA-256/HMAC`, two isolated Langflow flows.

> **Rilis v1.2:** Penyelarasan ambang `> Rp500.000.000` (`melebihi`, bukan `>=`) sesuai `PMK 37/2025 Pasal 6 ayat (6)`, **Compliance Officer Workbench UI** lokal 3 tab (`http://127.0.0.1:8765`), serta laporan benchmark empiris Deterministik (`13/13` dalam `0,632 ms`) vs LLM 3x run (`docs/benchmark_report.md`).
> **Rilis v1.1:** Perbaikan `LOCK_CAP 100%` (`Pasal 12 Ayat 3`) vs `RATE_CAP 0,10%` (`Pasal 12 Ayat 1`), pemasangan `NumericConsistencyValidator` di flow Seller Guard (`10v14e`), fitur *Side-by-Side Clause Diff* (`tools/clause_diff.py`) & *Single-Clause Sandbox Preview* (`tools/sandbox_preview.py`), +10 *edge-case* oracle, serta verifikasi sumber primer resmi PMK 37/2025 & PENG-46/PJ.09/2026 (`PRIMARY_VERIFIED`).

> **Stack 100% Free Tier:** Langflow `:7860` (`LanguageModelComponent-global` via Model Provider, `temp 0.1`) + Python stdlib (`re`, `Decimal`, `hmac`, `hashlib`, `urllib`) + Google Sheets API. Tanpa vendor lock untuk MVP.
> **Free Stack EN:** Same — Langflow `:7860` + deterministic Python stdlib + Google Sheets API, zero paid infra for MVP.
> **Integrasi / Integration:** Langflow MCP `streamablehttp :7860` + IBM Bob (formalitas, protocol identik dengan opencode). Lihat `docs/assets/bob-integration.md` (PDF Hal 21, 30).

![Build](https://img.shields.io/badge/build-verify.ps1%20GREEN-brightgreen) ![Tests](https://img.shields.io/badge/tests-59%20PASS-brightgreen) ![Graph](https://img.shields.io/badge/graph-10v13e%20%7C%2010v14e%20OK-blue) ![Oracle](https://img.shields.io/badge/oracle-533jt%20106.60%25%20%7C%2070k-blue) ![License](https://img.shields.io/badge/license-Apache%202.0-blue)

---

## Daftar Isi | Table of Contents

1. [Ringkasan Eksekutif](#ringkasan-eksekutif--executive-summary) · 2. [Nilai B2B & Perbandingan](#keunggulan-unik--nilai-bisnis-b2b--why-seith-warden--b2b-value) · 3. [Masalah](#masalah--problem) · 4. [Solusi & Modul](#solusi--solution) · 5. [Arsitektur](#arsitektur--architecture) · 6. [Tumpukan Teknologi](#tumpukan-teknologi--tech-stack) · 7. [Struktur Repositori](#struktur-repositori--repository-structure) · 8. [Flow](#flow) · 9. [Data & Oracle](#data--oracle) · 10. [Keamanan](#keamanan--security) · 11. [Mulai Cepat](#mulai-cepat--quick-start) · 12. [Verifikasi](#verifikasi--verification) · 13. [Dokumentasi](#dokumentasi--docs) · 14. [Tata Kelola](#tata-kelola--governance) · 15. [Peta Jalan](#peta-jalan--roadmap) · 16. [Pengumpulan](#pengumpulan--submission)

---

## Ringkasan Eksekutif | Executive Summary

**ID:** SEITH-WARDEN mengotomatiskan pra-audit kepatuhan SOP dan rekonsiliasi pajak seller secara deterministik (benchmark baseline deterministik S01–S13: `13/13` lulus dalam `0,579 ms`). Modul SOP memetakan rujukan regulasi, memverifikasi plafon numerik `0,10%/hari` dan `Lock Cap 100%`, serta menghasilkan perbandingan berdampingan (*Side-by-Side Diff*) siap persetujuan tim hukum dan mode simulasi 1 klausul (*Sandbox Preview*). Modul Seller Guard menghitung posisi ambang UMKM, mendeteksi lebih-pungut dan refund tertahan, serta memvalidasi narasi LLM melalui `NumericConsistencyValidator` dengan jejak audit 11 kolom dan `Bar ASCII capped`. Semua angka dihitung kode `Decimal`, bukan LLM; setiap file di-fingerprint `SHA-256`.

**EN:** SEITH-WARDEN automates deterministic SOP pre-audit and seller tax reconciliation (deterministic S01–S13 benchmark: `13/13` passed in `0.579 ms`). The SOP module maps regulatory citations, verifies `0.10%/day` and `100% Lock Cap` ceilings, and provides *Side-by-Side Clause Diff* for legal approval plus *Single-Clause Sandbox Preview*. The Seller Guard computes UMKM threshold position, detects over-withholding and pending refunds, and validates LLM narratives via `NumericConsistencyValidator` with an 11-column audit trail and `capped ASCII Bar`. All numbers are computed by `Decimal` code, not LLM; every input is fingerprinted with `SHA-256`.

**Hipotesis monetisasi (belum divalidasi) / Monetization hypothesis (unvalidated):**
**ID:** B2B SaaS untuk tim compliance tanpa retainer konsultan. Belum diuji willingness-to-pay; harga ditetapkan setelah pilot.
**EN:** B2B SaaS for compliance teams without consultant retainers. Willingness-to-pay not yet tested; pricing after pilot.

---

## Keunggulan Unik & Nilai Bisnis B2B | Why SEITH-WARDEN & B2B Value

### Apa yang Membuat SEITH-WARDEN Berbeda? | Why SEITH-WARDEN Stands Out

1. **Kalkulasi Hukum di Kode `Decimal`, Bukan Tebakan LLM / Deterministic `Decimal` Math, Not LLM Guesses:**
   - **ID:** Mayoritas alat AI generik menyerahkan pembacaan angka dan batas aturan ke LLM, yang rawan berubah-ubah (*drift*) antar eksekusi. Pada benchmark internal (`docs/benchmark_report.md`), mesin deterministik SEITH-WARDEN lulus `13/13` dalam `0,632 ms` tanpa variansi, sedangkan LLM mengalami ketidakkonsistenan pada `S06` dan kesalahan klasifikasi pada `S04`. AI hanya dipakai untuk narasi dan draf revisi, diawasi oleh `NumericConsistencyValidator`.
   - **EN:** Generic AI tools rely on LLMs for numbers and rule thresholds, causing run-to-run drift. In our internal benchmark (`docs/benchmark_report.md`), SEITH-WARDEN's deterministic engine scored `13/13` in `0.632 ms` with zero variance, while the LLM drifted on `S06` and misclassified `S04`. LLMs are strictly scoped to narrative synthesis and draft revisions, guarded by `NumericConsistencyValidator`.
2. **Terikat Langsung ke Regulasi Indonesia (`PRIMARY_VERIFIED`) / Grounded in Official Indonesian Regulations:**
   - **ID:** Aturan OJK (`PADK 2026` bunga `0,10%/hari` & `Lock Cap 100%`) dan pajak marketplace (`PMK 37/2025` & `PENG-46/PJ.09/2026`) terikat hingga nomor pasal dan baris sumber resmi di `docs/sources/`.
   - **EN:** OJK rules (`PADK 2026` `0.10%/day` & `100% Lock Cap`) and marketplace tax rules (`PMK 37/2025` & `PENG-46/PJ.09/2026`) are cited verbatim by article and line number in `docs/sources/`.
3. **Privasi Lokal Sebelum Keluar (*Zero-Trust Sandbox*) / Local Privacy Before Any External Call:**
   - **ID:** Perusahaan dapat menguji sistem dengan 1 pasal saja (*Single-Clause Sandbox*) sementara NIK, nomor rekening, NPWP, email, dan nomor HP disamarkan secara lokal sebelum diproses lebih lanjut.
   - **EN:** Enterprises can trial the engine on a single clause (*Single-Clause Sandbox*) while NIK, bank accounts, NPWP, emails, and phone numbers are locally redacted prior to analysis.

### Keuntungan Nyata bagi Bisnis (B2B) | Concrete B2B Value

- **Menekan Risiko Sanksi & Pembekuan Izin OJK / Mitigate Regulatory Sanctions:** Deteksi dini rujukan pasal usang (`SEOJK` → `PADK`) dan pelanggaran batas bunga/denda sebelum audit resmi (*early detection before official OJK audits*).
- **Melindungi Arus Kas / Protect Cashflow:** Menemukan pemotongan PPh 22 yang seharusnya bebas (`OVER_WITHHELD`), dana masa penundaan yang belum dikembalikan (`REFUND_PENDING`), serta peringatan dini sebelum omzet lintas-kanal melewati batas `Rp500 juta` (*early warning before crossing Rp500M*).
- **Mempercepat Persetujuan Legal / Faster Legal Sign-Off:** Perbandingan berdampingan (*Side-by-Side Diff*), tombol persetujuan HITL, dan ekspor langsung ke **Word (`.DOC`), Teks Rapi (`.TXT`), Excel (`.CSV`), dan `PDF`**.
- **Siap Diperiksa Auditor / Audit-Ready Trail:** Sidik jari file `SHA-256`, pseudonim `HMAC`, dan tanpa putusan hukum otomatis sepihak (*Preliminary Advisory*).

### Perbandingan dengan Alternatif Lain | Comparison Matrix

| Aspek / Aspect | Audit Manual / Spreadsheet | Chatbot AI Generik (Plain LLM) | Software GRC / Konsultan Umum | **SEITH-WARDEN v1.2** |
|:---|:---|:---|:---|:---|
| **Akurasi Angka / Numeric Precision** | Rentan salah rumus (*formula error*) | Rawan halusinasi & *drift* | Akurat, proses lambat | **100% `Decimal` deterministik (`13/13`, `<1 ms`)** |
| **Aturan Lokal ID (`PADK` & `PMK 37`)** | Baca & update manual | Sering mencampur aturan lama/baru | Umumnya generik | **Terikat pasal & baris resmi (`PRIMARY_VERIFIED`)** |
| **Privasi Data / Data Privacy** | Aman di lokal, lambat | Risiko dokumen & PII keluar | Bervariasi per vendor | **Redaksi PII lokal + Sandbox 1 pasal** |
| **Output Siap Kerja / Work-Ready Output** | Susun laporan manual | Teks bebas, format acak | Siklus mingguan | **Side-by-Side Diff + Ekspor `.DOC`/`.TXT`/`.CSV`/`PDF`** |
| **Kendali Manusia / HITL Control** | Penuh di manusia | Tanpa jejak audit formal | Review manual berulang | **HITL Approve/Reject + Log + `SHA-256`** |

### Dampak bagi Karyawan & Tim Internal | Impact on Employees & Teams

- **Tim Kepatuhan (*Compliance Officer*):** Mengurangi penyisiran manual ratusan halaman SOP dan puluhan ribu baris transaksi (*eliminates repetitive manual scanning*).
- **Tim Hukum (*Legal Counsel*):** Menerima draf perbandingan berdampingan lengkap dengan dasar hukumnya untuk persetujuan cepat (*ready-to-review redlines*).
- **Tim Keuangan & Pajak (*Finance / Tax*):** Mendapat daftar selisih pajak beserta saran tindakan penagihan/pelaporan ke marketplace (*actionable claim & filing list*).
- **Tim Operasional & Pemilik Usaha:** Mencegah keterlambatan lapor omzet lintas toko dengan satu sumber laporan yang konsisten (*unified cross-channel visibility*).

---

## Masalah | Problem

**ID:**
- Transisi regulasi OJK Q1 2026: seluruh SEOJK menjadi PADK. SOP 150–400 halaman tersebar; rujukan usang luput.
- Plafon bunga konsumtif 0,1%/hari + Lock Cap 100% — deviasi 0,15% = pelanggaran HIGH, sanksi pembekuan/denda.
- PMK 37/2025: marketplace memungut PPh 22 0,5%; UMKM OP ≤Rp500jt bebas dengan surat pernyataan; ambang lintas-channel, efektif `M+1`, jendela suspensi, dan retur memerlukan verifikasi manual.

**EN:**
- OJK Q1 2026 transition: all SEOJK → PADK. 150–400 page SOPs scattered; deprecated references missed.
- Consumer rate cap 0.10%/day + 100% Lock Cap — 0.15% deviation = HIGH violation, freezing/fine risk.
- PMK 37/2025: marketplace withholds 0.5% PPh 22; OP UMKM ≤Rp500M exempt with declaration; cross-channel threshold, `M+1` effective, suspension window, returns need manual review.

---

## Solusi | Solution

### Modul 1 — PADK Migration & Rate-Cap Radar (SOP)

**ID:** `tools/pii_sanitizer.py` (NIK→rek→email) → `DeterministicVerifier` (auto-detect `RATE_CAP 0,10%` Pasal 12 Ayat 1 & `LOCK_CAP 100%` Pasal 12 Ayat 3) → `RefMapper` + `RuleAuditor` + `RiskSynthesizer` (via `LanguageModelComponent-global` `temp 0.1`) → `tools/clause_diff.py` (*Side-by-Side Diff*) & `tools/sandbox_preview.py` → Sheets + Webhook HIGH-only → `Preliminary Advisory`.

**EN:** Same pipeline — `DeterministicVerifier` checks `0.10%/day` & `100% Lock Cap`, 3 chained agents (`RefMapper`, `RuleAuditor`, `RiskSynthesizer`) synthesize citations and risk (`HIGH`/`MEDIUM`/`LOW`/`PERLU_VERIFIKASI_MANUAL`), plus Side-by-Side Diff and Single-Clause Sandbox Preview.

### Modul 2 — Seller Payout & PPh 22 Guard

**ID:** CSV `order_id,gross_invoice_value,...` (66 baris DUMMY, `as_of 2026-10-01`) → `ReportNormalizer` (BOM strip, `,`/`;` case-insensitive, header strict) → `ThresholdGuard` (kumulatif + `other_channel`, `pct`, `crossed_date`, `notify_deadline`, `Bar capped 20 blok + overflow`) → `WithholdingAuditor` (`suspension > effective`, `HMAC SellerRef`, `Decimal 0,5%`) → `findings.json` → `Sheets 11 kolom + SHA-256`.

**EN:** Same — strict CSV header validation, threshold tracking, withholding audit with `HMAC SellerRef`, 11-column Sheets with `SHA-256` integrity.

**Pemisahan / Isolation:** Dua flow terpisah — `seith_warden_flow.json` (SOP, `10v13e`) dan `seith_warden_seller_guard.json` (Seller, `10v14e`, `HMAC/BOM/Bar/NumericConsistencyValidator`). Import sebagai **dua flow berbeda**, jangan menimpa. Oracle 66 baris: `tests/fixtures/ORACLE_manual_2026-11-01.md`.

---

## Arsitektur | Architecture

```
                ┌─────────────────────────────────────────────┐
                │        Langflow :7860  (dua flow terpisah)  │
  SOP txt ──────┤  seith_warden_flow.json (SOP 10v13e)        ├──► Chat Output SOP
  Seller CSV ───┤  seith_warden_seller_guard.json (10v14e)    ├──► Chat Output Seller Guard
                │  MCP streamablehttp a760286c.../streamable  │
                │  Global Variables: SELLER_REF_KEY (HMAC)    │
                └──────────────┬──────────────────────────────┘
                               │ Sheets 9/11 cols + LIVE/SKIPPED
                               ▼
                         Google Sheets (dua sheet terpisah)
```

**ID:** Kedua flow JSON berjalan di Langflow `:7860` menggunakan node deterministik Python + 3 agent LLM berantai (`LanguageModelComponent-global`). Catatan arsitektur: `chroma-local` / `GraphLookup` belum dipasang sebagai node di dalam flow JSON saat ini (tersedia sebagai modul Python `tools/ceiling_verify.py` + `data/kb/padk_graph.json`). Seller Guard menghubungkan `CustomComponent-verifier` langsung ke `CustomComponent-sheets_webhook` untuk validasi `NumericConsistencyValidator`. Keduanya membaca `SELLER_REF_KEY` / `SELLER_GUARD_SHEETS_*` dari Global Variables (`self.variables`) atau env.

**EN:** Both JSON flows run on Langflow `:7860` with deterministic Python nodes + 3 chained LLM agents (`LanguageModelComponent-global`). Architecture note: `chroma-local` / `GraphLookup` are not embedded as separate nodes inside the exported JSON flows (grounding rules live in `tools/ceiling_verify.py` + `data/kb/padk_graph.json`). Seller Guard wires `CustomComponent-verifier` directly to `CustomComponent-sheets_webhook` for `NumericConsistencyValidator` checks. `pmk37_config.json` & `pmk37_rules.json` are `PRIMARY_VERIFIED` against `docs/sources/pmk_37_2025.txt` & `peng_46_2026.txt`; `[DUMMY DATASET]` banner remains active for `sales_export_dummy.csv`.

Detail: `docs/arsitektur.md` §1–§9, `docs/setup_seller_guard_sheets.md`, `docs/assets/bob-integration.md`.

---

## Tumpukan Teknologi | Tech Stack

| Lapisan / Layer | Teknologi | Keterangan / Notes |
|---|---|---|
| Orchestrator | Langflow + MCP `streamablehttp` | `:7860`, `Action+Input`, `project a760286c...` |
| LLM | Langflow `LanguageModelComponent-global` | `temp 0.1` di JSON flow, provider dikonfigurasi via Langflow Settings |
| Knowledge Base | `data/kb/padk_2026_curated.md` + `padk_graph.json` | Kurasi statis + graf plafon `0.10`/`100` (tanpa node Chroma di JSON) |
| Sanitizer | Python `re` + `hmac` + `hashlib` | stdlib only, HMAC SellerRef |
| Transport | `urllib.request` | stdlib, `allow_redirects`, `SKIPPED` honest |
| Sheets | Google Apps Script `doPost(e)` | `?token=SEITH_WARDEN_...`, 9/11 cols |
| Python | `uv` | `uv sync`, `uv run ...` |

Env matrix: `docs/arsitektur.md` §7. **ID:** `.env` tidak pernah di-commit (`check-ignore` OK). **EN:** `.env` never committed.

---

## Struktur Repositori | Repository Structure

**7 Zones Lock — AGENTS.md §3c**

```
flows/                          Flow Langflow (jangan taruh Python di sini)
  seith_warden_flow.json         SOP flow (10v13e, SHA 4DCB, restore 8F1C)
  seith_warden_seller_guard.json Seller flow (10v13e, SHA 4621, HMAC/BOM/Bar)
  README.md
tools/                          Python uv (fn <50, file 200-400)
  pii_sanitizer.py               re NIK→rek→email
  ceiling_verify.py              re + Graph reVerify (RATE_CAP 0,10% + LOCK_CAP 100%)
  clause_diff.py                 Side-by-Side Diff + READY_FOR_LEGAL_APPROVAL
  sandbox_preview.py             Single-Clause Sandbox + PII redaction proof
  verify_pmk37_sources.py        Fail-closed gate sumber primer PMK 37 & PENG-46
  workbench_api.py               API handler Workbench 3 tab (Sandbox, Batch, Seller)
  workbench_server.py            Server HTTP lokal 127.0.0.1:8765
  workbench_ui.html              Antarmuka web Compliance Officer (3 tab, zero bloat)
  seller_guard_engine.py         Decimal + SHA-256 + Threshold/Withholding + HMAC
  seller_guard_validator.py      NumericConsistency + EvidenceTable
  sheets_seller_dispatcher.py    urllib SKIPPED/LIVE
data/kb/                        KB SSOT grounding
  padk_2026_curated.md           PADK curriculum
  padk_graph.json                ceiling 0.10/100
  pmk37_config.json              PRIMARY (terverifikasi ke docs/sources/)
  pmk37_rules.json               PRIMARY (kutip pasal & baris sumber resmi)
docs/sources/                   Teks resmi pemerintah (PMK 37/2025 & PENG-46/2026)
data/sop_dummy/
  sop_bunga_dummy.md             10 klausul SOP (HIGH3/MED3/LOW2/COMP2)
  sales_export_dummy.csv         66 rows DUMMY as_of 2026-10-01 SHA 4deb
  seller_profile_dummy.json      OP UNDER_500 other 125jt
tests/
  test_scenarios.json            10+3 oracle SOP (S01-S13)
  expected_seller_guard.json     7 cases T01-T07 + dataset_66_rows
  fixtures/config_test.json      scenario_a/b ASSUMPTION_FOR_TEST
  fixtures/config_demo.json      effective 2026-11-01 suspend 08-01..05 ASSUMPTION
  fixtures/ORACLE_manual_2026-11-01.md  533jt 106.60% hand calc
  test_seller_guard.py           8 tests
  test_e2e_seller_guard.py       13 tests S1-S12
  test_ceiling_verify.py         9 tests (RATE_CAP + LOCK_CAP 100% + multi-param)
  test_seller_guard_flow_runtime.py  3 tests (CSV 66 rows, profil dinamis, validator)
  test_clause_diff_sandbox.py    5 tests (Side-by-Side Diff + Sandbox PII)
  test_edge_cases.py             10 tests (+10 edge-case oracle)
  test_verify_pmk37_sources.py   4 tests (fail-closed primary source gate)
  test_workbench_server.py       5 tests (HTTP integration Workbench UI)
docs/ + docs/decisions/          Knowledge SSOT (prd/arsitektur/security/CONTEXT/setup/adr/feedback/checklist)
.handoff/phase-NN-topic/          Governance (1 fase=1 folder, 00-overview + 01-*.md)
scripts/ + .opencode/ + .github/  Ops, benchmark_s01_s13.py, & harness
```

**ID:** Cross-zona import liar dilarang — `tools/` tidak import `flows/`; `data/` tidak berisi kode.
**EN:** Cross-zone imports forbidden.

---

## Flow

| Flow | File | Nodes | SHA | Deskripsi |
|---|---|---|---|---|
| SOP | `flows/seith_warden_flow.json` | 10v13e | `PII → Verifier (RATE_CAP 0,10% + LOCK_CAP 100%) → RefMapper → RuleAuditor → RiskSynthesizer → Sheets + Webhook HIGH` |
| Seller Guard | `flows/seith_warden_seller_guard.json` | 10v14e | `Seller PII (CSV <=100k char) → Verifier (HMAC, profil dinamis, Bar capped) → Agent Chain → Sheets + NumericConsistencyValidator` |

**ID:** Kedua flow `Graph.from_payload` valid (`10v13e` SOP, `10v14e` Seller Guard). Import **jangan menimpa**; set Global Variable `SELLER_REF_KEY` (fail-closed `ValueError` jika kosong).
**EN:** Both `Graph.from_payload` pass (`10v13e` SOP, `10v14e` Seller Guard). Import as two separate flows; set `SELLER_REF_KEY` Global Variable.

---

## Data & Oracle

### SOP Dummy
- `data/sop_dummy/sop_bunga_dummy.md` — 10 klausul: `HIGH` 3 (`0,25%`, `0,30%+compound`, `Lock 120%`), `MEDIUM` 3 (SEOJK tanpa pelanggaran), `LOW` 2 (typo), `COMPLIANT` 2 (`0,08%`, `0,10%`).
- Oracle: `tests/test_scenarios.json` S01-S13 + S11 `PROMPT_INJECTION_DEFENSE` + S12 `SECRET_LEAK` + S13 `PAYLOAD_FLOODING 4000`.

### Seller Guard Dummy (DUMMY)
- `data/sop_dummy/sales_export_dummy.csv` — **66 rows** (`67` dengan header) `SHA 4deb` — komposisi: `42×6jt +13×8jt =356jt` baseline + `2×4jt` suspend (074/075) + `3×2jt` over (071-073) + `35jt` crossing 056 + `2` manual (076/077) + `2` DQ + `3jt` injection 080. Semua tanggal `≤2026-10-01` (`as_of 2026-10-01`), label `[DUMMY]` di laporan.
- `seller_profile_dummy.json` — `OP UNDER_500 2026-09-15 skb false other 125jt NIK 3201...`.
- `ORACLE_manual_2026-11-01.md` — hitungan teks tangan:
  `125jt →133jt (074/075) →489jt (baseline) →495jt (071-073) →530jt (056 crossing 2026-10-01 notify 2026-10-31) →533jt (080)` = **106,60% TERLAMPAUI**, `Bar [████████████████████ +6,60%] 106,60%` (20 blok penuh `min(pct,100)/100*20`), `observed 70.000 (40k suspend+30k over)`, `expected 0`, `potential_claim 70.000 (total delta OVER+REFUND)`, `10 temuan (2 DQ +1 crossed +3 over +2 refund +2 manual)`. `total_orders 64` (excl 2 DQ), `total_gross COMPLETED 408jt` (`533−125`), `total_observed 70k`, `total_expected 0`.
- `config_demo.json` — `ASSUMPTION_FOR_TEST` `effective 2026-11-01 suspend 2026-08-01..05` terpisah dari `data/kb/pmk37_config.json` (`UNVERIFIED null`, hapus banner hanya jika `docs/sources/` terisi → `PRIMARY` kutip baris).

**ID:** `potential_claim = Σ delta_idr` `OVER_WITHHELD+REFUND_PENDING`. Formula diverifikasi ke `findings.json`, bukan `0,5%×kumulatif`.
**EN:** `potential_claim = Σ delta_idr` — sum of findings, not `0.5%×cumulative`.

---

## Keamanan | Security

| Prinsip | Implementasi | Status |
|---|---|---|
| Fingerprint integritas | `SHA-256(raw_bytes)` input file + `HMAC-SHA256(SELLER_REF_KEY, NIK)[:12]` | `seller_ref` pseudonim, `input_sha256` di Sheets |
| Presisi finansial | `Decimal(str(v))` + `ROUND_HALF_UP`, toleransi `Rp1`, `RATE_CAP 0,5%` | 100% code, bukan LLM |
| Strict input | `4000 chars + 5000 rows [TRUNCATED]`, `BOM \ufeff` strip, `,/`; case-insensitive header `order_id,gross_invoice_value` atau `ERROR` jelas | `DATA_QUALITY` tidak silent-drop |
| Anti-halusinasi | `NumericConsistencyValidator` — angka di luar `findings.json` → `EXPLANATION_FALLBACK` | `tools/seller_guard_validator.py` |
| Anti-injection | Delimiter `### FINDINGS ###`, `HACKED` diabaikan (080), `P2B` injection `S11` | 13 tests E2E |
| Etika | Menolak saran `memecah omzet/menghindari pajak` → `Preliminary Advisory` + `human_review_required true` | S11 guardrail |
| Banner jujur | `[PERINGATAN UNVERIFIED]` + `[DUMMY]` + `SKIPPED/LIVE` (bukan klaim sukses tanpa bukti) | `config_status UNVERIFIED` |
| Fail-closed | `SELLER_REF_KEY` hanya Global Variable Langflow, `.env` gitignore, `ValueError` jika kosong | `tools/seller_guard_engine.py:414` |

Detail: `docs/security.md`, `docs/arsitektur.md` §6.

---

## Mulai Cepat | Quick Start

```bash
cp .env.example .env  # isi GOOGLE_API_KEY & LANGFLOW_API_KEY (+ SELLER_GUARD_* jika butuh Seller)
uv sync
uv run ruff check .
uv run python tools/pii_sanitizer.py  # → ok
uv run python tools/ceiling_verify.py  # → ok
uv run python -m json.tool tests/test_scenarios.json
uv run langflow run --host 127.0.0.1 --port 7860
# MCP: Invoke-WebRequest http://localhost:7860/api/v1/flows -Headers @{"x-api-key"="$env:LANGFLOW_API_KEY"}  → 200
```

**Seller Guard:**
```bash
uv run python -m json.tool tests/fixtures/config_demo.json  # ASSUMPTION_FOR_TEST
uv run python tests/test_seller_guard.py  # 8 tests
uv run python tests/test_e2e_seller_guard.py  # 13 tests S1-S12
powershell -ExecutionPolicy Bypass -File scripts/verify_seller_guard.ps1  # 5 gates GREEN
```

**Compliance Officer Workbench UI (Lokal, Non-Teknis):**
```bash
uv run python tools/workbench_server.py  # → buka http://127.0.0.1:8765
```

**Import Flow:** Langflow → Import **dua file terpisah** (`seith_warden_flow.json` + `seith_warden_seller_guard.json`) → set Global Variable `SELLER_REF_KEY` (generate aman) + `SELLER_GUARD_SHEETS_URL` + `SELLER_GUARD_TOKEN`. Ikuti `docs/setup.md` §4 dan `docs/setup_seller_guard_sheets.md` (Apps Script `doPost(e)` + `?token=SEITH_WARDEN...` auto-append).

---

## Tangkapan Layar & Panduan Uji Coba (Step-by-Step) | Screenshots & Try-It Guide

### A. Uji Coba via Compliance Officer Workbench (`http://127.0.0.1:8765`)

**Langkah 1 — Jalankan Workbench / Start Workbench:**
```powershell
$env:SELLER_REF_KEY = "demo-secret-key-2026"
uv run python tools/workbench_server.py
```
Buka browser ke `http://127.0.0.1:8765` (*Open your browser to `http://127.0.0.1:8765`*).

**Langkah 2 — Tab 1: Uji 1 Pasal SOP / Single-Clause Sandbox & HITL**
- **ID:** Pilih contoh cepat atau tempel 1 pasal → klik **Periksa Pasal Ini** → periksa bukti redaksi PII lokal dan tabel perbandingan → klik **Setujui Saran Perbaikan** / **Tolak Saran**.
- **EN:** Pick a preset or paste 1 clause → click **Periksa Pasal Ini** → inspect local PII redaction proof and *Side-by-Side Diff* → click **Approve / Reject** to log the legal decision.

![Single-Clause Sandbox & HITL](docs/assets/demo-workbench-sandbox.png)

**Langkah 3 — Tab 2: Periksa Dokumen SOP / Batch SOP Audit & Export**
- **ID:** Klik **Coba Contoh SOP (10 Pasal)** atau unggah `.txt`/`.md` → klik **Periksa Semua Pasal** → unduh hasil ke **Word (`.DOC`)**, **Teks (`.TXT`)**, **Excel (`.CSV`)**, atau **Cetak PDF**.
- **EN:** Click **Coba Contoh SOP** or upload `.txt`/`.md` → click **Periksa Semua Pasal** → export results as **Word (`.DOC`)**, **Plain Text (`.TXT`)**, **Excel (`.CSV`)**, or **Print PDF**.

![Batch SOP Audit & Side-by-Side Diff](docs/assets/demo-workbench-batch.png)

**Langkah 4 — Tab 3: Cek Potongan Pajak Marketplace / Seller PPh 22 Guard**
- **ID:** Klik **Coba Data Contoh (66 Transaksi)** atau unggah `.csv` → atur profil usaha & omzet kanal lain (`Rp`) → klik **Hitung & Periksa Pajak** untuk melihat `Rp533.000.000` (`106,60%`), `10` temuan, dan `Rp70.000` dana bisa diklaim.
- **EN:** Load the 66-row sample or upload `.csv` → configure seller profile & other-channel revenue → click **Hitung & Periksa Pajak** to inspect `Rp533M` (`106.60%`), `10` findings, and `Rp70,000` claimable refund.

![Seller PPh 22 Guard Workbench](docs/assets/demo-workbench-seller.png)

### B. Uji Coba via Langflow Desktop Playground (`http://127.0.0.1:7860`)

- **ID:** Pastikan `GOOGLE_API_KEY` dan Global Variables (`SELLER_REF_KEY`, `SELLER_GUARD_SHEETS_URL`, `SELLER_GUARD_TOKEN`) aktif → buka **`SEITH-WARDEN Seller Guard (4621)`** → **Playground** → tempel CSV 66 baris (`Get-Content data/sop_dummy/sales_export_dummy.csv -Raw | Set-Clipboard`) untuk melihat output verifier `Decimal`, `NumericConsistencyValidator`, dan `[SHEETS: LIVE HTTP 200]`.
- **EN:** Ensure `GOOGLE_API_KEY` and Global Variables are set → open **`SEITH-WARDEN Seller Guard (4621)`** → **Playground** → paste the 66-row CSV to observe deterministic `Decimal` verification, `NumericConsistencyValidator`, and live Google Sheets logging.

![Langflow Desktop Playground Seller Guard Live](docs/assets/demo-langflow-playground.png)

---

## Verifikasi | Verification

```bash
uvx ruff check .
uv run python tools/pii_sanitizer.py        # NIK→rek→email ok
uv run python tools/ceiling_verify.py       # RATE_CAP 0,1% + LOCK_CAP 100% ok
uv run python tools/verify_pmk37_sources.py # → PRIMARY_VERIFIED
uv run python -m unittest tests/test_ceiling_verify.py tests/test_seller_guard_flow_runtime.py tests/test_clause_diff_sandbox.py tests/test_edge_cases.py tests/test_verify_pmk37_sources.py
uv run python tests/test_seller_guard.py  # 8 tests OK
uv run python tests/test_e2e_seller_guard.py # 13 tests OK
uv run python -m unittest discover -s tests -p "test_*.py" # total 57 tests PASS
uv run python scripts/benchmark_s01_s13.py --mode deterministic # 13/13 passed in <1 ms
uv run python -m json.tool flows/seith_warden_flow.json
uv run python -m json.tool flows/seith_warden_seller_guard.json
```

- SOP: `Graph.from_payload` `10v13e OK` + `verify.ps1` `GATE GREEN`.
- Seller: `threshold 533jt 106,60% + bar [████ +6,60%] + claim 70k` cocok `expected vs engine` (bukan sebaliknya), `Graph.from_payload` `10v14e OK`.
- Sheets LIVE: POST nyata `HTTP 200 Row #N` (Row #3 verified), `SKIPPED` jika URL kosong (bukan error).
- Tidak ada fabrikasi angka — `BELUM_DIVERIFIKASI` jika sumber belum ada.

---

## Dokumentasi | Docs

| Dokumen | Isi / Contents |
|---|---|
| `AGENTS.md` | Kontrak 10§ agent + Tier-0 + DoD |
| `docs/arsitektur.md` | Arsitektur dual-flow + MCP + dual-vector (§8 kontrak pisah) |
| `docs/security.md` | Responsible AI, HMAC/PII, HITL, fallback |
| `docs/CONTEXT.md` | Leksikon SEOJK/PADK/Lock Cap/PMK 37 |
| `docs/setup.md` | Setup lengkap 2 flow (`uv sync → :7860 → 8+13 tests`) |
| `docs/setup_seller_guard_sheets.md` | Sheets 11 kolom Seller + Apps Script `SEITH_SELLER_2026` |
| `docs/prd.md` | Requirement + acceptance (§3.7) + monetisasi hipotesis |
| `docs/hacktiv8_hackathon_national.md` | Checklist submission 4 Okt 2026 |
| `docs/AGENTS.local.md` | Keputusan lokal + Decision Log P0 |
| `data/kb/pmk37_*` | KB PMK 37 & PENG-46 (`PRIMARY_VERIFIED` terikat ke `docs/sources/`) |
| `docs/feedback_mentor.md` | Rangkuman kritik & masukan mentor + roadmap Phase 04 |
| `docs/benchmark_report.md` | Hasil benchmark S01–S13: Deterministik vs LLM 3x run |
| `docs/validation_checklist.md` | Checklist riset kompetitor, 5 wawancara, & *usability testing* |
| `tests/fixtures/ORACLE_manual...md` | Hand calc 533jt 106,60% |
| `docs/assets/bob-integration.md` | Bob MCP client — protocol identik opencode |

Skill: `.opencode/skills/seith-warden-compliance/SKILL.md` — SSOT loader.

---

## Tata Kelola | Governance

Branch `main` protected. `handoff/NN-topic` dari `main` + worktree `../warden-wt/`. Lifecycle: `git worktree add → TDD → ruff+tests+Graph → dual-review → squash-merge → hapus worktree`. Skill `git-worktree-manager`.

- **Awal sesi:** `Read docs/AGENTS.local.md + .handoff/phase-NN/00-overview.md` + `skill://seith-warden-compliance`
- **Akhir sesi:** `skill://handoff` + `todowrite` + `Accountability ✅/⚠️/🔻/♻️`
- **Fase Aktif:** Phase 00–04 **done**, Phase 05 Task `01–02` **done (`PRIMARY_VERIFIED`)**, Phase 06 **done (`v1.2`)** (`> Rp500jt`, Workbench UI `127.0.0.1:8765`, benchmark 3x LLM); Phase 05 Task `03` pending validasi lapangan.
- **Tracer:** `.handoff/README.md` SSOT.

---

## Peta Jalan | Roadmap

**Rilis v1.2 (kini):** Dual flow terpisah (`10v13e` SOP & `10v14e` Seller Guard), **Compliance Officer Workbench UI** (`127.0.0.1:8765`), operator ambang `> Rp500.000.000` sesuai `PMK 37/2025 Pasal 6 ayat (6)`, benchmark deterministik (`13/13` dalam `0,632 ms`) vs LLM 3x run (`docs/benchmark_report.md`), dan grounding sumber primer resmi (`PRIMARY_VERIFIED`).

**Tahap Berikutnya (Validasi Perusahaan):** Riset kompetitor mendalam, wawancara minimal 5 profesional keuangan, dan *usability testing* ke tim kepatuhan/legal nyata (`docs/validation_checklist.md`).

---

## Pengumpulan | Submission

**ID:** Tim solo + sertifikat IBM SkillsBuild. Public link `bit.ly/submit-hackathon` Anyone with link + absensi `bit.ly/absensi-hackathon` tiap camp. Revoke H-1 **2026-10-03**: `sk-...` → `${env}` di `.opencode/opencode.json`, `SELLER_REF_KEY` hanya Global Variable (tidak di repo). Deck 10 slide + 5 screenshot HQ 2 flow + video 3–5m dual mode. `commit 1a95d46 + 9133ca7` pushed `7295395` ke `origin/main`. Freeze saat submit (no commit setelah freeze kecuali rotate key via support).

**EN:** Solo team + certificate. Same public link + attendance. Same H-1 revoke. Same deck/video/screenshot. Freeze on submit.

**Responsible AI 15%:** `re + hmac` PII + `HITL Preliminary Advisory` + `PERLU_VERIFIKASI_MANUAL` + grounding `padk_2026_curated.md` + banner `[DUMMY][UNVERIFIED]` — lihat `docs/security.md` Hal 81-85.

---

## Referensi Cepat | Quick Links

`AGENTS.md` · `docs/arsitektur.md` · `docs/security.md` · `docs/CONTEXT.md` · `docs/setup.md` · `docs/setup_seller_guard_sheets.md` · `docs/prd.md` · `docs/AGENTS.local.md` · `flows/seith_warden_flow.json` (4DCB) · `flows/seith_warden_seller_guard.json` (4621) · `data/sop_dummy/sales_export_dummy.csv` (66, 4deb) · `tests/fixtures/ORACLE_manual_2026-11-01.md`

---

## Lisensi | License

Dilisensikan di bawah **Apache License 2.0** — lihat [LICENSE](LICENSE) dan [NOTICE](NOTICE).
