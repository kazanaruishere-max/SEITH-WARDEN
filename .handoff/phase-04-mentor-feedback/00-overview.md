# Phase 04 — Mentor Feedback Implementation — Enterprise Readiness & Technical Hardening

**Goal:** Mengimplementasikan seluruh kritik teknis dan masukan ideation dari mentor (`docs/feedback_mentor.md` / `SEITH - Azka.pdf`) agar SEITH-WARDEN bebas bug logika, tervalidasi end-to-end dengan LLM, dan siap dilirik untuk adopsi perusahaan (tanpa melanggar Tier-0).

## WBS

| Task | Slice | Input → Output | Owner | Skill | Status |
|:---|:---|:---|:---|:---|:---|
| 01 | `fix-lockcap-and-ceiling-verify` | Klausul `"Lock Cap 100%"` & multi-param → `COMPLIANT`/`VIOLATION` akurat (Pasal 12 Ayat 1 & 3) | T1 | seith-warden-compliance + tdd-guide + refactor-cleaner | pending |
| 02 | `wire-validator-and-seller-flow` | CSV 66+ baris + LLM output → `NumericConsistencyValidator` + `self.variables` + profil dinamis | T2 | seith-warden-compliance + code-reviewer + security-reviewer | pending |
| 03 | `clause-diff-and-sandbox-preview` | Klausul SOP → Side-by-Side Diff (`READY_FOR_LEGAL_APPROVAL`) + Single-Clause Sandbox PII proof | T1 | seith-warden-compliance + tdd-guide + no-ai-slop | pending |
| 04 | `edge-cases-and-llm-benchmark` | +10 edge-case oracle + S01–S13 3x run → Laporan variansi LLM (dengan vs tanpa agent) + durasi nyata | T2 | seith-warden-compliance + tdd-guide + verification-loop | pending |
| 05 | `docs-sync-and-readme-truth` | Flow JSON aktual + hasil benchmark → `README.md` & `docs/arsitektur.md` 100% sinkron | T0/T1 | seith-warden-compliance + doc-updater + no-ai-slop | pending |

- **Skill wajib L1–L4 (`AGENTS.md §8`):** L2 `code-reviewer + security-reviewer + tdd-guide`, L3 `doc-updater + handoff + verification-loop`, L4 `refactor-cleaner` WAJIB pasca tiap task + `no-ai-slop` untuk docs/README.
- **Note Sumber Primer (Phase Terpisah / Menunggu Sumber):** Verifikasi `data/kb/pmk37_config.json` (`UNVERIFIED` → `PRIMARY`) **tetap dikunci** di luar phase ini sampai teks resmi `docs/sources/pmk_37_2025.txt` dan `docs/sources/peng_46_2026.txt` tersedia.

## Dependency

- Phase 00–03 selesai + `docs/feedback_mentor.md` sudah terdokumentasi di Zone 5.
- SSOT: `AGENTS.md §4/§6/§7/§8` + `docs/AGENTS.local.md` + `docs/feedback_mentor.md` + `docs/arsitektur.md §8–§9` + `tests/fixtures/ORACLE_manual_2026-11-01.md`.
- **Urutan eksekusi wajib:** Task 01 & 02 (P0 bug & runtime wiring) boleh paralel karena beda flow (`seith_warden_flow.json` vs `seith_warden_seller_guard.json`), lalu Task 03, Task 04 (butuh flow sudah terfix), dan terakhir Task 05 (sinkronisasi docs setelah kode & benchmark selesai).

## Arsitektur Slice

```text
[SOP Flow (seith_warden_flow.json)]
  Input (Full / Single-Clause Sandbox) → PII Sanitizer (NIK/Rek/Email)
  → DeterministicVerifier (auto-detect RATE_CAP 0,10% Psl 12(1) vs LOCK_CAP 100% Psl 12(3))
  → 3-Agent Chain (RefMapper 0.0 → RuleAuditor 0.0 → RiskSynthesizer 0.1)
  → Side-by-Side Diff + Strict JSON + Preliminary Advisory + Sheets/Webhook

[Seller Guard Flow (seith_warden_seller_guard.json)]
  Input CSV (tanpa potong 4000 char untuk CSV) → SellerPIISanitizer (BOM/;/header strict)
  → SellerDeterministicVerifier (Decimal + profil dinamis + HMAC self.variables/env)
  → Agent Chain → NumericConsistencyValidator (toleransi Rp1)
  → SellerSheetsDispatcher (self.variables/env) → Chat Output + Sheets 11 cols
```

**Tier-0 Guardrails:**
- JANGAN kill/restart Langflow `:7860` maupun `9router :20128`.
- JANGAN tulis langsung ke `database.db`. Import flow hanya via UI/API/MCP.
- JANGAN commit `.env`, `SELLER_REF_KEY`, token, atau API key plaintext.
- JANGAN cantumkan harga/tier/ROI/TAM/ARR/"konsultan Rp35jt" di docs/README/deck.
- Label `[DUMMY]` dan `[PERINGATAN UNVERIFIED]` pada Seller Guard WAJIB tetap tampil.

## DoD Phase 04 — 8 Gate AGENTS §7 + PM Veto

1. `uvx ruff check .` (atau `uv run ruff check .`) → `0` error.
2. `uv run python tools/pii_sanitizer.py` → `ok` dan `uv run python tools/ceiling_verify.py` → `ok` (termasuk test `"Lock Cap 100%"` = `COMPLIANT`).
3. `uv run python tests/test_seller_guard.py` + `tests/test_e2e_seller_guard.py` + test baru (`edge-case` + `clause-diff`) → semua PASS.
4. `uv run python -m json.tool` valid untuk `flows/seith_warden_flow.json`, `flows/seith_warden_seller_guard.json`, `tests/test_scenarios.json`, `data/kb/padk_graph.json`.
5. `Graph.from_payload` pada kedua flow JSON → `PASS` tanpa error.
6. Live-check Langflow `:7860` pada flow yang telah diperbarui: SOP `"Pasal 1 bunga 0,25%/hari"` → `HIGH`, `"Lock Cap 100%"` → `COMPLIANT`, Seller CSV 66 baris → `106,60% OVERFLOW` + `NumericConsistencyValidator` pass.
7. `tree /F` 7 Zones rapih (tidak ada file liar di root), `code-reviewer + security-reviewer` paralel pass, `no-ai-slop` pass pada `README.md` & `docs/`.
8. `todowrite` trace lengkap + Blok Accountability `✅/⚠️/🔻/♻️` dengan output perintah nyata.

## Peran & Skill per Task

- **T0 Lead:** Review tiap task slice, verifikasi output perintah nyata, jaga single narrative bebas klaim berlebih.
- **T1/T2 Eksekutor:** Wajib baca `docs/AGENTS.local.md` + `docs/feedback_mentor.md` + `00-overview.md` sebelum coding; jalankan TDD red→green→refactor dan `verification-loop`.
- **Gate:** `refactor-cleaner` (`fn < 50`, `nesting <= 4`, `no dead code`) + `seith-warden-pm` veto jika ada satu gate merah.

## Referensi

- [docs/feedback_mentor.md](../../docs/feedback_mentor.md)
- [SEITH - Azka.pdf](../../SEITH%20-%20Azka.pdf)
- [AGENTS.md](../../AGENTS.md)
- [docs/AGENTS.local.md](../../docs/AGENTS.local.md)
- [docs/arsitektur.md](../../docs/arsitektur.md)
- [tests/fixtures/ORACLE_manual_2026-11-01.md](../../tests/fixtures/ORACLE_manual_2026-11-01.md)
