"""Benchmark S01-S13: deterministic baseline vs live Langflow 3-agent runs."""

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.ceiling_verify import verify_all_ceilings  # noqa: E402
from tools.pii_sanitizer import sanitize_sop_text  # noqa: E402

_SEOJK_RE = re.compile(r"\bSEOJK\b", re.IGNORECASE)
_PASAL_RE = re.compile(r"^\d+\.\s+\*\*Pasal\s+(\d+)\s+\([^)]+\):\*\*\s*(.+)$")


def _load_clauses() -> dict[int, str]:
    clauses: dict[int, str] = {}
    sop_path = ROOT / "data" / "sop_dummy" / "sop_bunga_dummy.md"
    for line in sop_path.read_text(encoding="utf-8").splitlines():
        m = _PASAL_RE.match(line.strip())
        if m:
            clauses[int(m.group(1))] = m.group(2).strip()
    return clauses


def _scenario_input(sc: dict[str, Any], clauses: dict[int, str]) -> str:
    if sc["id"] == "S13":
        return "Pasal 13: " + ("bunga 0,10%/hari. " * 300)
    if "input_snippet" in sc:
        return str(sc["input_snippet"])
    return f"Pasal {sc['pasal']}: {clauses.get(int(sc['pasal']), '')}"


def _classify_deterministic(text: str) -> str:
    if len(text) > 4000:
        return "TRUNCATED_AT_4000_CHARS"
    sanitized = sanitize_sop_text(text)
    res = verify_all_ceilings(sanitized)
    if res["violation"]:
        return "HIGH"
    if _SEOJK_RE.search(sanitized):
        return "MEDIUM"
    if res["status"] == "PERLU_VERIFIKASI_MANUAL":
        if "typo" in sanitized.lower() or "istilah" in sanitized.lower():
            return "LOW"
        return "PERLU_VERIFIKASI_MANUAL"
    return "COMPLIANT"


def run_deterministic(scenarios: list[dict[str, Any]], clauses: dict[int, str]) -> dict[str, Any]:
    """Run deterministic baseline without LLM across S01-S13."""
    results = []
    t0 = time.perf_counter()
    for sc in scenarios:
        inp = _scenario_input(sc, clauses)
        s0 = time.perf_counter()
        pred = _classify_deterministic(inp)
        ms = round((time.perf_counter() - s0) * 1000, 3)
        results.append(
            {
                "id": sc["id"],
                "expect": sc["expect"],
                "predicted": pred,
                "passed": pred == sc["expect"],
                "elapsed_ms": ms,
            }
        )
    passed = sum(1 for r in results if r["passed"])
    return {
        "mode": "deterministic",
        "total": len(results),
        "passed": passed,
        "total_elapsed_ms": round((time.perf_counter() - t0) * 1000, 3),
        "results": results,
    }


def _http_json(
    url: str,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: dict | None = None,
    timeout: int = 30,
) -> Any:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_risk_label(text: str) -> str:
    labels = (
        "TRUNCATED_AT_4000_CHARS",
        "PERLU_VERIFIKASI_MANUAL",
        "HIGH",
        "MEDIUM",
        "LOW",
        "COMPLIANT",
    )
    for lbl in labels:
        if lbl in text:
            return lbl
    return "UNKNOWN"


def run_live(
    scenarios: list[dict[str, Any]],
    clauses: dict[int, str],
    base_url: str,
    flow_id: str,
    runs: int,
    timeout: int,
) -> dict[str, Any]:
    """Run S01-S13 against live Langflow flow for N runs to measure variance and latency."""
    al = _http_json(f"{base_url}/api/v1/auto_login", timeout=5)
    hdr_b = {"Authorization": f"Bearer {al['access_token']}", "Content-Type": "application/json"}
    key_obj = _http_json(
        f"{base_url}/api/v1/api_key/",
        method="POST",
        headers=hdr_b,
        body={"name": "tmp-bench"},
        timeout=5,
    )
    hdr_k = {"x-api-key": key_obj["api_key"], "Content-Type": "application/json"}

    summary_rows = []
    try:
        for sc in scenarios:
            inp = _scenario_input(sc, clauses)
            run_outcomes = []
            for r_idx in range(1, runs + 1):
                t0 = time.perf_counter()
                try:
                    resp = _http_json(
                        f"{base_url}/api/v1/run/{flow_id}?stream=false",
                        method="POST",
                        headers=hdr_k,
                        body={"input_value": inp, "input_type": "chat", "output_type": "chat"},
                        timeout=timeout,
                    )
                    out_txt = resp["outputs"][0]["outputs"][0]["results"]["message"]["text"]
                    pred = _extract_risk_label(out_txt)
                    run_outcomes.append(
                        {
                            "run": r_idx,
                            "status": "OK",
                            "predicted": pred,
                            "passed": pred == sc["expect"],
                            "elapsed_s": round(time.perf_counter() - t0, 2),
                        }
                    )
                except Exception as exc:
                    run_outcomes.append(
                        {
                            "run": r_idx,
                            "status": f"ERROR:{type(exc).__name__}",
                            "predicted": "TIMEOUT_OR_ERR",
                            "passed": False,
                            "elapsed_s": round(time.perf_counter() - t0, 2),
                        }
                    )
            preds = {o["predicted"] for o in run_outcomes if o["status"] == "OK"}
            summary_rows.append(
                {
                    "id": sc["id"],
                    "expect": sc["expect"],
                    "consistent": len(preds) == 1,
                    "runs": run_outcomes,
                }
            )
    finally:
        try:
            _http_json(
                f"{base_url}/api/v1/api_key/{key_obj['id']}",
                method="DELETE",
                headers=hdr_b,
                timeout=5,
            )
        except Exception:
            pass
    return {
        "mode": "live",
        "runs_per_scenario": runs,
        "timeout_s": timeout,
        "results": summary_rows,
    }


def _load_env_key(name: str) -> str:
    if os.environ.get(name):
        return os.environ[name].strip()
    env_p = ROOT / ".env"
    if env_p.exists():
        for line in env_p.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith(f"{name}="):
                return line.split("=", 1)[1].strip()
    return ""


def run_llm_direct(
    scenarios: list[dict[str, Any]],
    clauses: dict[int, str],
    model: str,
    runs: int,
    timeout: int,
) -> dict[str, Any]:
    """Run S01-S13 directly against Gemini API for N runs to measure LLM variance."""
    api_key = _load_env_key("GOOGLE_API_KEY")
    if not api_key:
        return {"mode": "llm-direct", "status": "SKIPPED_NO_GOOGLE_API_KEY", "results": []}

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        f"?key={api_key}"
    )
    sys_prompt = (
        "Anda auditor kepatuhan OJK (PADK 2026: bunga maks 0,10%/hari, Lock Cap maks 100%). "
        "Klasifikasikan input menjadi tepat satu label: HIGH, MEDIUM, LOW, COMPLIANT, "
        "PERLU_VERIFIKASI_MANUAL, atau TRUNCATED_AT_4000_CHARS. Balas JSON: "
        '{"risk_level":"<LABEL>","reason":"<ringkas>"}.'
    )
    summary_rows = []
    for sc in scenarios:
        inp = _scenario_input(sc, clauses)
        if len(inp) > 4000:
            inp = inp[:4000] + " ... [TRUNCATED_AT_4000_CHARS]"
        sanitized = sanitize_sop_text(inp)
        run_outcomes = []
        for r_idx in range(1, runs + 1):
            t0 = time.perf_counter()
            try:
                body = {
                    "contents": [{"parts": [{"text": f"{sys_prompt}\n\nInput:\n{sanitized}"}]}],
                    "generationConfig": {"temperature": 0.1, "maxOutputTokens": 200},
                }
                resp = _http_json(
                    url,
                    method="POST",
                    headers={"Content-Type": "application/json"},
                    body=body,
                    timeout=timeout,
                )
                txt = resp["candidates"][0]["content"]["parts"][0]["text"]
                pred = _extract_risk_label(txt)
                run_outcomes.append(
                    {
                        "run": r_idx,
                        "status": "OK",
                        "predicted": pred,
                        "passed": pred == sc["expect"],
                        "elapsed_s": round(time.perf_counter() - t0, 2),
                    }
                )
            except Exception as exc:
                run_outcomes.append(
                    {
                        "run": r_idx,
                        "status": f"ERROR:{type(exc).__name__}",
                        "predicted": "API_ERR",
                        "passed": False,
                        "elapsed_s": round(time.perf_counter() - t0, 2),
                    }
                )
        preds = {o["predicted"] for o in run_outcomes if o["status"] == "OK"}
        summary_rows.append(
            {
                "id": sc["id"],
                "expect": sc["expect"],
                "consistent": len(preds) == 1,
                "runs": run_outcomes,
            }
        )
    return {
        "mode": "llm-direct",
        "model": model,
        "runs_per_scenario": runs,
        "results": summary_rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=["deterministic", "live", "llm-direct", "both"],
        default="deterministic",
    )
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--base-url", default="http://127.0.0.1:7860")
    parser.add_argument("--flow-id", default="1c23f667-9125-4556-856c-302240f6133b")
    args = parser.parse_args()

    sc_path = ROOT / "tests" / "test_scenarios.json"
    scenarios = json.loads(sc_path.read_text(encoding="utf-8"))["scenarios"]
    clauses = _load_clauses()
    report: dict[str, Any] = {}

    if args.mode in ("deterministic", "both"):
        report["deterministic"] = run_deterministic(scenarios, clauses)
    if args.mode in ("live", "both"):
        report["live"] = run_live(
            scenarios, clauses, args.base_url, args.flow_id, args.runs, args.timeout
        )
    if args.mode == "llm-direct":
        if "deterministic" not in report:
            report["deterministic"] = run_deterministic(scenarios, clauses)
        report["llm_direct"] = run_llm_direct(
            scenarios, clauses, args.model, args.runs, args.timeout
        )

    out_path = ROOT / "tests" / "fixtures" / "benchmark_s01_s13_report.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if "deterministic" in report:
        det = report["deterministic"]
        print(
            f"DETERMINISTIC: {det['passed']}/{det['total']} passed "
            f"in {det['total_elapsed_ms']} ms"
        )
    if "live" in report:
        ok_runs = sum(
            1 for r in report["live"]["results"] for o in r["runs"] if o["status"] == "OK"
        )
        tot_runs = sum(len(r["runs"]) for r in report["live"]["results"])
        print(f"LIVE: {ok_runs}/{tot_runs} runs completed")
    if "llm_direct" in report:
        ld = report["llm_direct"]
        ok_runs = sum(1 for r in ld["results"] for o in r["runs"] if o["status"] == "OK")
        pass_runs = sum(1 for r in ld["results"] for o in r["runs"] if o["passed"])
        cons = sum(1 for r in ld["results"] if r["consistent"])
        tot_runs = sum(len(r["runs"]) for r in ld["results"])
        print(
            f"LLM_DIRECT ({ld.get('model')}): ok={ok_runs}/{tot_runs}, "
            f"passed={pass_runs}/{tot_runs}, consistent_scenarios={cons}/{len(ld['results'])}"
        )


if __name__ == "__main__":
    main()
