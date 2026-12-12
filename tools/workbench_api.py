"""Backend handlers for SEITH-WARDEN Compliance Officer Workbench UI."""

import csv
import io
import json
import os
import re
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from tools.ceiling_verify import verify_all_ceilings
from tools.clause_diff import build_clause_diff, format_side_by_side_markdown
from tools.pii_sanitizer import sanitize_sop_text
from tools.sandbox_preview import _draft_remediation, run_sandbox_preview
from tools.seller_guard_engine import audit_seller_payout

ROOT = Path(__file__).resolve().parent.parent
_SEOJK_RE = re.compile(r"\bSEOJK\b", re.IGNORECASE)
_PASAL_SPLIT_RE = re.compile(r"(?=(?:^|\n)\s*(?:\d+\.\s+\*\*?)?Pasal\s+\d+)", re.IGNORECASE)
_HITL_LOG: list[dict[str, Any]] = []

_DEFAULT_SELLER_PROFILE = {
    "taxpayer_type": "OP",
    "statement_status": "UNDER_500",
    "statement_date": "2026-09-15",
    "skb_valid": False,
    "other_channel_ytd_gross": "125000000",
    "nik": "3201011234560001",
}


def handle_sandbox(payload: dict[str, Any]) -> dict[str, Any]:
    """Run Single-Clause Sandbox Preview with local PII redaction proof."""
    clause_text = str(payload.get("clause_text", "")).strip()
    if not clause_text:
        return {"status": "ERROR", "reason": "Teks klausul tidak boleh kosong."}
    return run_sandbox_preview(clause_text)


def handle_hitl_decision(payload: dict[str, Any]) -> dict[str, Any]:
    """Record a Human-in-the-Loop legal approval or rejection decision."""
    clause_id = str(payload.get("clause_id", "")).strip() or "UNKNOWN"
    decision = str(payload.get("decision", "")).strip().upper()
    if decision not in ("APPROVED", "REJECTED"):
        return {"status": "ERROR", "reason": "Decision harus APPROVED atau REJECTED."}
    entry = {
        "status": "RECORDED",
        "clause_id": clause_id,
        "decision": decision,
        "note": str(payload.get("note", "")).strip(),
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
    _HITL_LOG.append(entry)
    return entry


def handle_hitl_list() -> dict[str, Any]:
    """Return recorded HITL approval/rejection audit trail."""
    return {"status": "OK", "items": list(reversed(_HITL_LOG))}


def handle_sample_data(kind: str) -> dict[str, Any]:
    """Load built-in dummy SOP or Seller CSV sample for 1-click Workbench demo."""
    if kind == "sop":
        txt = (ROOT / "data" / "sop_dummy" / "sop_bunga_dummy.md").read_text(encoding="utf-8")
        return {"status": "OK", "kind": "sop", "content": txt}
    if kind == "seller":
        txt = (ROOT / "data" / "sop_dummy" / "sales_export_dummy.csv").read_text(encoding="utf-8")
        return {"status": "OK", "kind": "seller", "content": txt}
    return {"status": "ERROR", "reason": "Sample kind harus 'sop' atau 'seller'."}


def _split_clauses(sop_text: str) -> list[str]:
    chunks = [c.strip() for c in _PASAL_SPLIT_RE.split(sop_text.strip()) if c.strip()]
    if len(chunks) <= 1 and "\n" in sop_text.strip():
        return [ln.strip() for ln in sop_text.splitlines() if ln.strip()]
    return chunks


def _build_batch_exports(rows: list[dict[str, Any]]) -> tuple[str, str]:
    md_parts = ["# Laporan Pra-Audit SOP SEITH-WARDEN\n"]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["clause_id", "risk_level", "legal_basis", "approval_status", "revised"])
    for r in rows:
        md_parts.append(f"### {r['clause_id']} ({r['risk_level']})\n")
        md_parts.append(format_side_by_side_markdown(r["diff"]) + "\n")
        writer.writerow(
            [
                r["clause_id"],
                r["risk_level"],
                r["diff"]["legal_basis"],
                r["diff"]["approval_status"],
                r["diff"]["revised_clause"],
            ]
        )
    return "\n".join(md_parts), buf.getvalue()


def handle_sop_batch(payload: dict[str, Any]) -> dict[str, Any]:
    """Audit multi-clause SOP text and generate Markdown and CSV legal exports."""
    raw_text = str(payload.get("sop_text", "")).strip()
    if not raw_text:
        return {"status": "ERROR", "reason": "Dokumen SOP tidak boleh kosong."}

    clauses = _split_clauses(raw_text)
    items: list[dict[str, Any]] = []
    for idx, chunk in enumerate(clauses, start=1):
        sanitized = sanitize_sop_text(chunk)
        ev = verify_all_ceilings(sanitized)
        has_seojk = bool(_SEOJK_RE.search(sanitized))
        if ev["violation"]:
            risk = "HIGH"
        elif has_seojk:
            risk = "MEDIUM"
        elif ev["status"] == "PERLU_VERIFIKASI_MANUAL":
            risk = "PERLU_VERIFIKASI_MANUAL"
        else:
            risk = "COMPLIANT"

        revised, basis = _draft_remediation(sanitized, ev.get("checks", []))
        if risk == "PERLU_VERIFIKASI_MANUAL":
            revised = "PERLU_VERIFIKASI_MANUAL"
        diff = build_clause_diff(sanitized, revised, {"risk_level": risk, "legal_basis": basis})
        m_id = re.search(r"Pasal\s+\d+", sanitized, re.IGNORECASE)
        cid = m_id.group(0) if m_id else f"Klausul-{idx}"
        items.append({"clause_id": cid, "risk_level": risk, "diff": diff})

    exp_md, exp_csv = _build_batch_exports(items)
    return {
        "status": "OK",
        "total_clauses": len(items),
        "high_count": sum(1 for i in items if i["risk_level"] == "HIGH"),
        "medium_count": sum(1 for i in items if i["risk_level"] == "MEDIUM"),
        "items": items,
        "export_markdown": exp_md,
        "export_csv": exp_csv,
    }


def _build_bar_ascii(pct_str: str) -> str:
    pct = Decimal(pct_str)
    cap_pct = min(pct, Decimal("100"))
    filled = int(
        (cap_pct / Decimal("100") * Decimal("20")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )
    bar = "█" * filled + "░" * (20 - filled)
    if pct > Decimal("100"):
        bar += f" +{(pct - Decimal('100')):.2f}% OVERFLOW"
    return f"[{bar}] {pct}%"


def handle_seller_audit(payload: dict[str, Any]) -> dict[str, Any]:
    """Run deterministic Seller PPh 22 audit for the Workbench UI."""
    csv_text = str(payload.get("csv_text", "")).strip()
    if not csv_text:
        return {"status": "ERROR", "reason": "Input CSV transaksi tidak boleh kosong."}
    if not os.environ.get("SELLER_REF_KEY"):
        return {
            "status": "ERROR",
            "reason": "SELLER_REF_KEY belum disetel pada environment (fail-closed).",
        }

    use_demo = bool(payload.get("use_demo_config", False)) or "ORD-2026-074" in csv_text
    cfg_rel = "tests/fixtures/config_demo.json" if use_demo else "data/kb/pmk37_config.json"
    cfg = json.loads((ROOT / cfg_rel).read_text(encoding="utf-8"))
    prof = payload.get("profile") or dict(_DEFAULT_SELLER_PROFILE)

    res = audit_seller_payout(csv_text, prof, cfg)
    res["bar_ascii"] = _build_bar_ascii(str(res["summary"]["threshold"]["pct"]))
    banners = []
    if use_demo:
        banners.append("[DUMMY DATASET]")
    res["banners"] = banners
    th = res["summary"]["threshold"]
    lines = [
        "# Laporan Rekonsiliasi PPh 22 Seller — SEITH-WARDEN",
        f"- **Status Aturan:** {cfg.get('status', 'PRIMARY')}",
        f"- **Bar Threshold:** `{res['bar_ascii']}` ({th.get('status')})",
        f"- **Kumulatif Omzet:** Rp{th.get('cumulative_gross_idr', '0')}",
        f"- **Potential Claim:** Rp{res['summary'].get('potential_claim_idr', '0')}",
        f"- **Input SHA-256:** `{res.get('input_sha256', '')}`",
        "",
        "| Finding ID | Tipe | Marketplace | Observed | Expected | Delta |",
        "|:---|:---|:---|---:|---:|---:|",
    ]
    for f in res.get("findings", []):
        lines.append(
            f"| {f.get('finding_id')} | {f.get('type')} | {f.get('marketplace', '-')} | "
            f"{f.get('observed_idr', '0')} | {f.get('expected_idr', '0')} | "
            f"{f.get('delta_idr', '0')} |"
        )
    res["export_markdown"] = "\n".join(lines)
    return res
