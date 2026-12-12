# Handoff Governance — SEITH-WARDEN

**Aturan (AGENTS.md §8b + seith-warden-pm gate):** 1 fase = 1 folder `.handoff/phase-NN-topic/` → `00-overview.md` (Goal,WBS,Dependency,Arsitektur,PromptLock,DoD,Peran,Output,Referensi + dual-agent Bob vs opencode jika MCP) + `01-*.md` per task slice (Goal, I/O JSON, Verify, Accountability `✅/⚠️/🔻/♻️` + `♻️ Refactor:`).

**Lifecycle:**
- Awal sesi: `Read docs/AGENTS.local.md + .handoff/phase-NN-topic/00-overview.md` + `skill://seith-warden-compliance` (SSOT 10 docs)
- Akhir sesi/topik: `skill://handoff → .handoff/phase-NN-topic/*.md` + `todowrite` trace + Accountability Block wajib
- Branch: `handoff/NN-topic` flat dari `main` + worktree `../warden-wt/handoff-NN-*` — file handoff tetap di `.handoff/phase-NN-topic/` ter-commit, worktree `/.wt/` gitignore
- Commit: `type: desc` (feat/fix/test/chore/docs) — no force push ke `main`/`handoff/*`
- PM seith-warden-pm: orkestrasi + gate + veto merge ke `main` jika satu gate merah

**Fase Aktif:**
- Phase 00 — `.handoff/phase-00-agents-sync/` — **done** — AGENTS 10§ anti-slop + 7 Zones + skill SSOT + Bob real `.bob/mcp.json` → `01-agents-rewrite.md` `02-zones-skill-scaffolding.md`
- Phase 01 — `.handoff/phase-01-langflow-chain/` — **done** — 3-agent chain + MCP real + Sheets/Webhook + Graph+Code deterministic+HITL (v0.2.0 14 nodes) → `01-refmapper.md` `02-ruleauditor.md` `03-risksynthesizer.md` `04-mcp-server.md` `05-sheets-webhook.md` `06-ceiling-graph.md` `07-deterministic-verify.md` `08-hitl-loop.md`
- Phase 02 — `.handoff/phase-02-security-hardening/` — **done** — Data quality audit trail fix (Pasal & found_value) + Prompt Injection Defense-in-depth + Token Unification `SEITH_WARDEN_2026` + Input Length Capping (4.000 chars) + B2B Formal Compliance Report → `00-overview.md` `01-data-quality-fix.md` `02-prompt-hardening.md` `03-input-validation.md` `04-sheets-hardening.md` `05-secrets-transport.md` `06-e2e-verify.md`
- Phase 03 — `.handoff/phase-03-seller-guard/` — **done** — Seller Payout & PPh 22 Guard (PMK 37/2025) + Decimal arithmetic + SHA-256 tamper-proof hashing + PII strip + NumericConsistencyValidator + Google Sheets 11-column audit trail + E2E S1-S12 matrix + dual-flow split (`4DCB`/`4621`) → `00-overview.md` `01-tahap0-regulatory-verification.md` `02-tahap1-deterministic-engine.md` `03-tahap2-data-fixtures-oracle.md` `04-tahap3-langflow-canvas.md` `05-tahap4-agent-numeric-validator.md` `06-tahap5-sheets-dispatcher.md` `07-tahap6-e2e-security-verification.md`
- Phase 04 — `.handoff/phase-04-mentor-feedback/` — **done** — Implementasi kritik & feedback mentor (`docs/feedback_mentor.md` / `SEITH - Azka.pdf`): fix Lock Cap 100% (`ceiling_verify.py` + `seith_warden_flow.json`), pasang `NumericConsistencyValidator` di flow Seller + fix CSV 4000 char & `self.variables`, fitur Side-by-Side Diff (`tools/clause_diff.py`) + Single-Clause Sandbox (`tools/sandbox_preview.py`), +10 edge-case oracle (`test_edge_cases.py`) + benchmark S01–S13 (`13/13` deterministik `0.579 ms`), serta sinkronisasi `README.md` → `00-overview.md` `01-fix-lockcap-and-ceiling-verify.md` `02-wire-validator-and-seller-flow.md` `03-clause-diff-and-sandbox-preview.md` `04-edge-cases-and-llm-benchmark.md` `05-docs-sync-and-readme-truth.md`
- Phase 05 — `.handoff/phase-05-field-validation/` — **in progress (01 & 02 done, 03 pending founder)** — Gate verifier sumber primer (`01` done), grounding resmi PMK 37 (`02` `PRIMARY_VERIFIED` via `docs/sources/`), serta riset kompetitor + 5 wawancara + *usability testing* (`03` pending founder, template `docs/validation_checklist.md`) → `00-overview.md` `01-pmk37-source-verifier-gate.md` `02-pmk37-primary-grounding.md` `03-competitor-interview-and-usability.md`
- Phase 06 — `.handoff/phase-06-enterprise-polish/` — **done (v1.2)** — Selaraskan ambang `> Rp500jt` (`01`), Compliance Officer Workbench UI 3 tab (`02`), benchmark S01–S13 3x run LLM (`03` → `docs/benchmark_report.md`), & rilis docs v1.2 (`04`) → `00-overview.md` `01-fix-exact-500m-threshold.md` `02-compliance-workbench-ui.md` `03-llm-3x-benchmark-report.md` `04-enterprise-docs-and-release-v1-2.md`
- Template — `.handoff/phase-template/00-overview.md` — SSOT Phase NN+1 (DoD 8 gate + PM veto + dual-agent + 7 Zones)

**Gate WAJIB sebelum claim done (AGENTS §7 + PM veto):**
```
uv run ruff check .                → 0 (refactor-cleaner fn<50 pass)
uv run python tools/pii_sanitizer.py → ok (NIK→rek→email)
python -m json.tool flows/seith_warden_flow.json → valid + 3 prompt terkunci (jika Phase01+)
python -m json.tool tests/test_scenarios.json    → valid 10 oracle HIGH3 MED3 LOW2 COMP2
python -m json.tool .opencode/opencode.json + .bob/mcp.json → valid, ${LANGFLOW_API_KEY} only
tree /F                            → 7 Zones rapih (no file liar)
code-reviewer + security-reviewer  → paralel pass (MANDATORY sebelum freeze)
no-ai-slop                         → prose/deck pass (warn→hard fail H-1)
todowrite exactly-one in_progress + Accountability ✅/⚠️/🔻/♻️
Bob real: 3 tools Action+Input + Invoke-WebRequest :7860 200 (jika sentuh MCP)
```
Klaim tanpa output nyata = Tier-0.9 pelanggaran + PM veto.

**Skill Wajib Aktifkan per Kebutuhan (AGENTS §8/§10):**
- Selalu: `seith-warden-compliance` — Tiap fase: `verification-loop` + `refactor-cleaner` WAJIB — Sebelum freeze: `security-reviewer`
- Sesuai slice: `tdd-guide` (matrix edge PERLU_VERIFIKASI_MANUAL) | `code-reviewer` (Python/flow) | `doc-updater` (sync docs) | `build-error-resolver` (langflow fail) | `explorer` | `e2e-runner` H-1 | `git-worktree-manager`
- PM: `.opencode/agents/seith-warden-pm/agent.json + SKILL.md` — autonomous gate

**Referensi:** `AGENTS.md §8b/§8c/§8d/§10` + `docs/AGENTS.local.md §6` tracer + `.opencode/skills/seith-warden-compliance/SKILL.md` + `.opencode/agents/seith-warden-pm/SKILL.md` + `docs/assets/bob-integration.md` real + `scripts/verify.ps1`
