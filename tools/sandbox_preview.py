"""Single-clause sandbox preview with local PII redaction proof."""

import re
from typing import Any

from tools.ceiling_verify import verify_all_ceilings
from tools.clause_diff import build_clause_diff
from tools.pii_sanitizer import sanitize_sop_text

_MAX_SANDBOX_CHARS = 1500
_PASAL_HEADER_RE = re.compile(r"\bPasal\s+\d+\b", re.IGNORECASE)
_REDACT_LABELS = {
    "[REDACTED_NIK]": "NIK",
    "[REDACTED_ACCOUNT_NO]": "ACCOUNT_NO",
    "[REDACTED_EMAIL]": "EMAIL",
}


def _collect_privacy_proof(raw_text: str) -> dict[str, Any]:
    """Run local PII redaction and count redacted entity types."""
    sanitized = sanitize_sop_text(raw_text)
    redacted_types: list[str] = []
    total = 0
    for marker, label in _REDACT_LABELS.items():
        cnt = sanitized.count(marker)
        if cnt > 0:
            redacted_types.append(label)
            total += cnt
    return {
        "pii_redacted_count": total,
        "redacted_types": redacted_types,
        "sanitized_preview": sanitized,
    }


def _draft_remediation(sanitized: str, checks: list[dict[str, Any]]) -> tuple[str, str]:
    """Generate a deterministic draft revision suggestion for violating clauses."""
    revised = sanitized
    legal_basis = "PADK OJK No. 12/PADK.05/2026"
    for chk in checks:
        if not chk.get("violation"):
            continue
        param = chk.get("parameter")
        if param == "daily_rate_percent":
            revised = re.sub(r"\d+(?:[.,]\d+)?\s*%(?=\s*/\s*hari|\s*per\s*hari)", "0,10%", revised)
            legal_basis = "PADK 2026 Pasal 12 Ayat 1 (maks 0,10%/hari)"
        elif param == "lock_cap_percent":
            pat = r"(lock\s*cap[^0-9%]{0,15})\d+(?:[.,]\d+)?\s*%"
            revised = re.sub(pat, r"\g<1>100%", revised, flags=re.I)
            legal_basis = "PADK 2026 Pasal 12 Ayat 3 (maks 100% pokok)"
    revised = re.sub(r"\bSEOJK\b", "PADK OJK", revised)
    return revised, legal_basis


def run_sandbox_preview(clause_text: str) -> dict[str, Any]:
    """Audit a single clause locally with PII proof before full document upload."""
    text = clause_text.strip()
    pasal_hits = _PASAL_HEADER_RE.findall(text)
    if len(text) > _MAX_SANDBOX_CHARS or len(pasal_hits) > 1:
        return {
            "status": "SANDBOX_LIMIT_EXCEEDED",
            "reason": (
                "Mode sandbox dibatasi maksimal 1 klausul (<=1500 karakter). "
                "Gunakan audit penuh untuk dokumen utuh."
            ),
        }

    privacy_proof = _collect_privacy_proof(text)
    sanitized = privacy_proof["sanitized_preview"]
    eval_res = verify_all_ceilings(sanitized)
    status = eval_res["status"]

    revised, basis = _draft_remediation(sanitized, eval_res.get("checks", []))
    if status == "PERLU_VERIFIKASI_MANUAL":
        revised = "PERLU_VERIFIKASI_MANUAL"
    diff = build_clause_diff(
        sanitized,
        revised,
        {"risk_level": "HIGH" if status == "VIOLATION" else status, "legal_basis": basis},
    )
    return {
        "status": status,
        "privacy_proof": privacy_proof,
        "evaluation": eval_res,
        "clause_diff": diff,
    }
