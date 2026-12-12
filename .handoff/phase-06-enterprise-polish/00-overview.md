# Phase 06 — Enterprise Polish (v1.2) — Legal Precision, Workbench UI, & LLM Benchmark

**Goal:** Memoles SEITH-WARDEN v1.1 agar siap didemokan dan diadopsi oleh perusahaan (Compliance Officer / Legal Counsel / CTO Fintech) melalui keselarasan hukum `> Rp500jt`, antarmuka kerja non-teknis (*Compliance Officer Workbench UI*), dan bukti empiris benchmark LLM 3x run.

## WBS

| Task | Slice | Input → Output | Owner | Skill | Status |
|:---|:---|:---|:---|:---|:---|
| 01 | `fix-exact-500m-threshold` | `seller_guard_engine.py` `>=` → `>` (`melebihi Rp500jt` per Pasal 6 ayat 6) + 52+ tests pass | T1 | seith-warden-compliance + tdd-guide + code-reviewer | done |
| 02 | `compliance-workbench-ui` | Web UI lokal 3 tab (Sandbox PII, Batch SOP + Side-by-Side Diff + Export, Seller Guard) | T2 | seith-warden-compliance + impeccable + security-reviewer | done |
| 03 | `llm-3x-benchmark-report` | S01–S13 3x run (deterministik vs LLM) → `docs/benchmark_report.md` | T1 | seith-warden-compliance + verification-loop | done |
| 04 | `enterprise-docs-and-release-v1-2` | `README.md` v1.2 + checklist usability test via Workbench UI + full gate | T0/T2 | seith-warden-compliance + doc-updater + no-ai-slop | done |

## Dependency

- Phase 04 (`done`) dan Phase 05 Task `01–02` (`PRIMARY_VERIFIED`) sudah selesai di `origin/main` (`ce06e65`).
- Urutan eksekusi: Task 01 (`fix-exact-500m-threshold`) wajib selesai sebelum Task 02 (agar Workbench UI memakai logika hukum yang sudah 100% akurat), diikuti Task 02 & Task 03 (boleh paralel), lalu Task 04.

## Arsitektur Slice

```text
[Browser: Compliance Officer Workbench UI (127.0.0.1:8765)]
  ├── Tab 1: Single-Clause Sandbox  ──► tools/sandbox_preview.py (PII Proof + Diff + HITL Log)
  ├── Tab 2: Batch SOP Audit        ──► tools/pii_sanitizer.py + ceiling_verify.py + clause_diff.py + Export (.md/.csv)
  └── Tab 3: Seller PPh 22 Guard    ──► tools/seller_guard_engine.py + validator + Bar ASCII + Sheets Dispatch
```

**Tier-0 Guardrails:**
- JANGAN kill/restart Langflow `:7860` maupun `9router :20128`.
- JANGAN tulis langsung ke `database.db`.
- JANGAN commit `.env`, `SELLER_REF_KEY`, atau API key plaintext.
- JANGAN cantumkan harga/tier/ROI/TAM/ARR/"konsultan Rp35jt" di UI/docs/README.
- Label `[DUMMY DATASET]` tetap tampil untuk data dummy.

## DoD Phase 06 — 8 Gate AGENTS §7 + PM Veto

1. `uvx ruff check .` → `0` error.
2. `uv run python tools/verify_pmk37_sources.py` → `PRIMARY_VERIFIED`.
3. Seluruh unit & E2E test (`test_seller_guard`, `test_e2e_seller_guard`, `test_ceiling_verify`, `test_clause_diff_sandbox`, `test_edge_cases`, `test_verify_pmk37_sources`, plus test UI endpoints) → PASS.
4. `test_sg_exact_threshold_500m_no_overflow` memverifikasi tepat `Rp500.000.000` (`pct=100.00%`) **tidak** memicu `crossed_date`, sedangkan `Rp500.000.001` memicu `TERLAMPAUI` + `THRESHOLD_CROSSED_NOTIFY_REQUIRED`.
5. Workbench UI berjalan lokal (`127.0.0.1:8765`), lolos uji 3 tab, tanpa bocor secret, dan tetap menerapkan sanitasi PII sebelum keluar.
6. `docs/benchmark_report.md` memuat data nyata 3x run S01–S13 (deterministik vs LLM) tanpa fabrikasi.
7. `README.md` (v1.2) lolos `no-ai-slop` dan sinkron 100% dengan kode.
8. `todowrite` trace + Blok Accountability `✅/⚠️/🔻/♻️` lengkap.
