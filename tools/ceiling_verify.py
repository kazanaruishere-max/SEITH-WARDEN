"""Deterministic PADK 2026 rate-cap and lock-cap ceiling verification."""

import json
import re
from pathlib import Path

_LOCK_KEYWORDS = re.compile(
    r"\b(lock\s*cap|cap|plafon\s*denda|akumulasi|pokok|ayat\s*3)\b",
    re.IGNORECASE,
)
_RATE_KEYWORDS = re.compile(
    r"(\/\s*hari|\bper\s*hari\b|\bharian\b|\bsuku\s*bunga\b|\bayat\s*1\b)",
    re.IGNORECASE,
)
_PERCENT_PATTERN = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")


def _load_graph() -> dict:
    """Load PADK ceiling thresholds from data/kb/padk_graph.json."""
    p = (Path(__file__).resolve().parent.parent / "data" / "kb" / "padk_graph.json").resolve()
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"pasal12": {"ayat1": {"ceiling": 0.1}, "ayat3": {"ceiling": 100}}}


_G = _load_graph()


def extract_percent(text: str) -> float | None:
    """Extract the first percentage number from text."""
    m = _PERCENT_PATTERN.search(text)
    return float(m.group(1).replace(",", ".")) if m else None


def infer_param(text: str) -> str:
    """Infer whether clause text refers to lock_cap_percent or daily_rate_percent."""
    has_lock = bool(_LOCK_KEYWORDS.search(text))
    has_rate = bool(_RATE_KEYWORDS.search(text))
    if has_lock and not has_rate:
        return "lock_cap_percent"
    return "daily_rate_percent"


def _evaluate_value(val: float, param: str) -> dict:
    """Compare a numeric percentage against its PADK 2026 ceiling."""
    is_lock = "lock" in param
    key = "ayat3" if is_lock else "ayat1"
    default = 100 if is_lock else 0.1
    ceil = _G.get("pasal12", {}).get(key, {}).get("ceiling", default)
    citation = "PADK 2026 Pasal 12 Ayat 3" if is_lock else "PADK 2026 Pasal 12 Ayat 1"
    violation = val > ceil
    return {
        "parameter": "lock_cap_percent" if is_lock else "daily_rate_percent",
        "found": val,
        "ceiling": ceil,
        "violation": violation,
        "status": "VIOLATION" if violation else "COMPLIANT",
        "citation": citation,
    }


def verify_ceiling(text: str, param: str | None = None) -> dict:
    """Verify a single clause percentage against PADK 2026 ceilings."""
    v = extract_percent(text)
    if v is None:
        return {"found": None, "status": "PERLU_VERIFIKASI_MANUAL"}
    resolved = infer_param(text) if param is None else param
    return _evaluate_value(v, resolved)


def _closest_param(text: str, start: int, end: int) -> str:
    """Pick lock_cap_percent or daily_rate_percent by nearest keyword to the number."""
    win_start = max(0, start - 35)
    window = text[win_start : end + 20]
    rel_s, rel_e = start - win_start, end - win_start

    def _min_dist(pattern: re.Pattern[str]) -> int | None:
        dists = [
            0
            if (m.start() <= rel_e and m.end() >= rel_s)
            else min(abs(m.end() - rel_s), abs(m.start() - rel_e))
            for m in pattern.finditer(window)
        ]
        return min(dists) if dists else None

    d_lock = _min_dist(_LOCK_KEYWORDS)
    d_rate = _min_dist(_RATE_KEYWORDS)
    if d_lock is not None and (d_rate is None or d_lock < d_rate):
        return "lock_cap_percent"
    return "daily_rate_percent"


def verify_all_ceilings(text: str) -> dict:
    """Verify both daily_rate_percent and lock_cap_percent when present in one clause."""
    matches = list(_PERCENT_PATTERN.finditer(text))
    if not matches:
        return {"status": "PERLU_VERIFIKASI_MANUAL", "violation": False, "checks": []}
    if len(matches) == 1:
        single = verify_ceiling(text)
        return {"status": single["status"], "violation": single["violation"], "checks": [single]}

    checks = [
        _evaluate_value(
            float(m.group(1).replace(",", ".")),
            _closest_param(text, m.start(), m.end()),
        )
        for m in matches
    ]
    any_violation = any(c["violation"] for c in checks)
    return {
        "status": "VIOLATION" if any_violation else "COMPLIANT",
        "violation": any_violation,
        "checks": checks,
    }


if __name__ == "__main__":
    assert extract_percent("Bunga 0,25%/hari") == 0.25
    assert verify_ceiling("0,25%/hari", "daily_rate_percent")["violation"] is True
    assert verify_ceiling("0,08%/hari")["violation"] is False
    assert verify_ceiling("Lock Cap 100%")["violation"] is False
    assert verify_ceiling("bunga kompetitif")["status"] == "PERLU_VERIFIKASI_MANUAL"
    assert verify_ceiling("Lock Cap 120% pokok", "lock_cap_percent")["violation"] is True
    print("ok")
