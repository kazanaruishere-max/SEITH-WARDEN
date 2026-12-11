"""Fail-closed verifier for PMK 37/2025 & PENG-46/2026 primary source grounding."""

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

_REQUIRED_SOURCES = (
    "docs/sources/pmk_37_2025.txt",
    "docs/sources/peng_46_2026.txt",
)
_MIN_SOURCE_BYTES = 200


def _check_sources(root: Path) -> tuple[list[str], dict[str, str], dict[str, list[str]]]:
    """Validate presence, minimum size, and SHA-256 of official source files."""
    missing: list[str] = []
    hashes: dict[str, str] = {}
    lines_map: dict[str, list[str]] = {}
    for rel in _REQUIRED_SOURCES:
        p = root / rel
        if not p.exists() or p.stat().st_size < _MIN_SOURCE_BYTES:
            missing.append(rel)
            continue
        raw = p.read_bytes()
        hashes[rel] = hashlib.sha256(raw).hexdigest()
        lines_map[rel] = p.read_text(encoding="utf-8").splitlines()
    return missing, hashes, lines_map


def _validate_rule_citation(rule: dict[str, Any], lines_map: dict[str, list[str]]) -> str | None:
    """Validate a single rule's pasal, source_file, source_line, and verbatim quote."""
    rid = rule.get("rule_id", "UNKNOWN")
    pasal = str(rule.get("pasal", "")).strip()
    if not pasal or pasal == "BELUM_DIVERIFIKASI":
        return f"{rid}: pasal belum diverifikasi"
    if rule.get("confidence") != "PRIMARY":
        return f"{rid}: confidence bukan PRIMARY"
    src = str(rule.get("source_file", "")).strip()
    if src not in lines_map:
        return f"{rid}: source_file '{src}' tidak valid atau belum dimuat"
    line_no = rule.get("source_line")
    if not isinstance(line_no, int) or line_no < 1 or line_no > len(lines_map[src]):
        return f"{rid}: source_line {line_no!r} di luar rentang file {src}"
    quote = str(rule.get("quote", "")).strip()
    if not quote:
        return f"{rid}: quote kosong"
    window = "\n".join(lines_map[src][max(0, line_no - 2) : line_no + 1])
    if quote not in window:
        return f"{rid}: quote tidak ditemukan di sekitar baris {line_no} pada {src}"
    return None


def verify_pmk37_sources(root: Path | None = None) -> dict[str, Any]:
    """Enforce Tier-0 fail-closed gate before promoting pmk37_config.json to PRIMARY."""
    base = (root or Path(__file__).resolve().parent.parent).resolve()
    cfg = json.loads((base / "data" / "kb" / "pmk37_config.json").read_text(encoding="utf-8"))
    rules = json.loads((base / "data" / "kb" / "pmk37_rules.json").read_text(encoding="utf-8"))
    cfg_status = str(cfg.get("status", "UNVERIFIED")).upper()

    missing, hashes, lines_map = _check_sources(base)
    errors: list[str] = []
    if missing:
        errors.extend(f"Missing/empty source: {m}" for m in missing)
    else:
        for rule in rules:
            err = _validate_rule_citation(rule, lines_map)
            if err:
                errors.append(err)

    if cfg_status != "PRIMARY":
        can_promote = not errors and bool(rules)
        return {
            "status": "LOCKED_UNVERIFIED",
            "config_status": cfg_status,
            "can_promote_to_primary": can_promote,
            "missing_sources": missing,
            "source_hashes": hashes,
            "errors": errors,
        }

    if errors or not rules:
        if not rules:
            errors.append("pmk37_rules.json kosong")
        return {
            "status": "FAILED",
            "config_status": cfg_status,
            "can_promote_to_primary": False,
            "missing_sources": missing,
            "source_hashes": hashes,
            "errors": errors,
        }

    return {
        "status": "PRIMARY_VERIFIED",
        "config_status": cfg_status,
        "can_promote_to_primary": True,
        "missing_sources": [],
        "source_hashes": hashes,
        "errors": [],
    }


if __name__ == "__main__":
    result = verify_pmk37_sources()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(1 if result["status"] == "FAILED" else 0)
