"""Side-by-side regulatory clause diff builder for legal approval workflows."""

import difflib
import re
from typing import Any

_DISCLAIMER = "Preliminary Advisory — Persetujuan final tetap di tangan Tim Hukum/Kepatuhan (HITL)."
_TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)?\s*%|\b(?:SEOJK|PADK|POJK)\b")


def _extract_changed_tokens(original: str, revised: str) -> list[dict[str, str]]:
    """Identify numeric rate or regulatory code changes between original and revised text."""
    orig_tokens = _TOKEN_RE.findall(original)
    rev_tokens = _TOKEN_RE.findall(revised)
    matcher = difflib.SequenceMatcher(None, orig_tokens, rev_tokens)
    changes: list[dict[str, str]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("replace", "delete", "insert"):
            changes.append(
                {
                    "from": " ".join(orig_tokens[i1:i2]) or "-",
                    "to": " ".join(rev_tokens[j1:j2]) or "-",
                }
            )
    return changes


def build_clause_diff(
    original_clause: str,
    revised_clause: str,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a structured side-by-side clause diff ready for legal review."""
    meta = metadata or {}
    risk = str(meta.get("risk_level", "HIGH")).upper()
    is_manual = risk == "PERLU_VERIFIKASI_MANUAL" or "PERLU_VERIFIKASI_MANUAL" in revised_clause
    return {
        "original_clause": original_clause.strip(),
        "revised_clause": revised_clause.strip(),
        "changed_tokens": _extract_changed_tokens(original_clause, revised_clause),
        "legal_basis": str(meta.get("legal_basis", "PADK OJK No. 12/PADK.05/2026")),
        "risk_level": risk,
        "approval_status": "MANUAL_REVIEW_REQUIRED" if is_manual else "READY_FOR_LEGAL_APPROVAL",
        "disclaimer": _DISCLAIMER,
    }


def format_side_by_side_markdown(diff: dict[str, Any]) -> str:
    """Render a side-by-side Markdown comparison table for legal sign-off."""
    orig = diff["original_clause"].replace("\n", " ").replace("|", "\\|")
    rev = diff["revised_clause"].replace("\n", " ").replace("|", "\\|")
    return (
        "| Klausul Lama | Rekomendasi Revisi | Dasar Hukum | Status Persetujuan |\n"
        "|:---|:---|:---|:---|\n"
        f"| {orig} | {rev} | {diff['legal_basis']} | {diff['approval_status']} |\n\n"
        f"*{diff['disclaimer']}*"
    )
