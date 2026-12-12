import json
import os
import threading
import unittest
import urllib.request
from pathlib import Path

from tools.workbench_server import create_workbench_server

ROOT = Path(__file__).resolve().parent.parent


def _post_json(url: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


class TestWorkbenchServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["SELLER_REF_KEY"] = "workbench-test-hmac-key"
        cls.server = create_workbench_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_get_index_and_health(self):
        with urllib.request.urlopen(f"{self.base}/", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn("SEITH-WARDEN", html)
            self.assertIn("Single-Clause Sandbox", html)
        with urllib.request.urlopen(f"{self.base}/health", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read().decode("utf-8"))["status"], "ok")

    def test_api_sandbox_redacts_pii_and_returns_diff(self):
        code, data = _post_json(
            f"{self.base}/api/sandbox",
            {"clause_text": "Pasal 1: NIK 3201011234560001 bunga 0,25%/hari."},
        )
        self.assertEqual(code, 200)
        self.assertEqual(data["status"], "VIOLATION")
        self.assertEqual(data["privacy_proof"]["pii_redacted_count"], 1)
        self.assertEqual(data["clause_diff"]["approval_status"], "READY_FOR_LEGAL_APPROVAL")

    def test_api_hitl_records_decision(self):
        code, data = _post_json(
            f"{self.base}/api/hitl",
            {"clause_id": "Pasal 1", "decision": "APPROVED", "note": "Sesuai PADK 2026"},
        )
        self.assertEqual(code, 200)
        self.assertEqual(data["status"], "RECORDED")
        self.assertEqual(data["decision"], "APPROVED")

    def test_api_sop_batch_returns_findings_and_exports(self):
        sop = (
            "Pasal 1: Bunga 0,25%/hari merujuk SEOJK 10.\n"
            "Pasal 2: Lock Cap 100% dari pokok."
        )
        code, data = _post_json(f"{self.base}/api/sop-batch", {"sop_text": sop})
        self.assertEqual(code, 200)
        self.assertEqual(data["total_clauses"], 2)
        self.assertEqual(data["high_count"], 1)
        self.assertIn("LAPORAN PRA-AUDIT SOP", data["export_txt"])
        self.assertIn("<table>", data["export_doc_html"])
        self.assertIn("Pasal,Status Risiko", data["export_csv"])

    def test_api_seller_audit_66_rows_matches_oracle(self):
        csv_path = ROOT / "data" / "sop_dummy" / "sales_export_dummy.csv"
        csv_txt = csv_path.read_text(encoding="utf-8")
        code, data = _post_json(
            f"{self.base}/api/seller-audit",
            {"csv_text": csv_txt, "use_demo_config": True},
        )
        self.assertEqual(code, 200)
        self.assertEqual(data["summary"]["potential_claim_idr"], "70000")
        self.assertEqual(data["summary"]["threshold"]["pct"], "106.60")
        self.assertIn("+6.60% OVERFLOW", data["bar_ascii"])
        self.assertIn("LAPORAN REKONSILIASI PPH 22", data["export_txt"])
        self.assertIn("<table>", data["export_doc_html"])

    def test_seller_audit_accepts_formatted_idr_and_float_profile(self):
        csv_path = ROOT / "data" / "sop_dummy" / "sales_export_dummy.csv"
        csv_txt = csv_path.read_text(encoding="utf-8")
        code, data = _post_json(
            f"{self.base}/api/seller-audit",
            {
                "csv_text": csv_txt,
                "use_demo_config": True,
                "profile": {
                    "taxpayer_type": "OP",
                    "statement_status": "UNDER_500",
                    "statement_date": "2026-09-15",
                    "skb_valid": False,
                    "other_channel_ytd_gross": "Rp 125.000.000,50",
                    "nik": "3201011234560001",
                },
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(data["summary"]["threshold"]["cumulative_gross_idr"], "533000000.50")

    def test_get_samples_and_hitl_history(self):
        with urllib.request.urlopen(f"{self.base}/api/samples?kind=sop", timeout=5) as resp:
            d = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(d["status"], "OK")
            self.assertIn("Pasal 1", d["content"])
        with urllib.request.urlopen(f"{self.base}/api/samples?kind=seller", timeout=5) as resp:
            d = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(d["status"], "OK")
            self.assertIn("ORD-2026-080", d["content"])
        _post_json(
            f"{self.base}/api/hitl",
            {"clause_id": "Pasal 3", "decision": "REJECTED", "note": "Perlu revisi"},
        )
        with urllib.request.urlopen(f"{self.base}/api/hitl", timeout=5) as resp:
            d = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(d["status"], "OK")
            self.assertTrue(len(d["items"]) >= 1)


if __name__ == "__main__":
    unittest.main()
