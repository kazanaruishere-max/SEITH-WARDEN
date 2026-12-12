import json
import os
import unittest
from pathlib import Path

from tools.ceiling_verify import verify_all_ceilings, verify_ceiling
from tools.seller_guard_engine import audit_seller_payout
from tools.seller_guard_validator import NumericConsistencyValidator

ROOT = Path(__file__).resolve().parent.parent


def _build_csv(rows: list[tuple[str, str, int, int]]) -> str:
    header = (
        "order_id,marketplace,order_date,payment_received_date,"
        "gross_invoice_value,pph22_withheld,pph22_refunded,status,"
        "product_name,buyer_name,buyer_phone,shipping_address"
    )
    lines = [header]
    for oid, pdate, gross, withheld in rows:
        lines.append(
            f"{oid},Marketplace A,{pdate},{pdate},{gross},{withheld},0,COMPLETED,"
            "Produk,Pembeli,081234567890,Jl. Test"
        )
    return "\n".join(lines)


class TestEdgeCasesOracle(unittest.TestCase):
    def setUp(self):
        os.environ["SELLER_REF_KEY"] = "edge-case-oracle-key"
        cfg_path = ROOT / "tests" / "fixtures" / "config_demo.json"
        self.cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        self.base_profile = {
            "taxpayer_type": "OP",
            "statement_status": "UNDER_500",
            "statement_date": "2026-09-15",
            "skb_valid": False,
            "other_channel_ytd_gross": "0",
            "nik": "3201011234560001",
        }

    # --- Seller Guard Edge Cases (5 kasus tepi) ---
    def test_sg_exact_threshold_500m_no_overflow(self):
        csv = _build_csv([("ORD-E1", "2026-10-01", 500_000_000, 0)])
        res = audit_seller_payout(csv, self.base_profile, self.cfg)
        self.assertEqual(res["summary"]["threshold"]["cumulative_gross_idr"], "500000000")
        self.assertEqual(res["summary"]["threshold"]["pct"], "100.00")
        self.assertEqual(res["summary"]["threshold"]["remaining_idr"], "0")
        self.assertEqual(res["summary"]["threshold"]["status"], "MENDEKATI")
        self.assertIsNone(res["summary"]["threshold"]["crossed_date"])
        types = [f["type"] for f in res["findings"]]
        self.assertNotIn("THRESHOLD_CROSSED_NOTIFY_REQUIRED", types)

    def test_sg_1_rupiah_below_threshold_499_999_999(self):
        csv = _build_csv([("ORD-E2", "2026-10-01", 499_999_999, 0)])
        res = audit_seller_payout(csv, self.base_profile, self.cfg)
        self.assertEqual(res["summary"]["threshold"]["cumulative_gross_idr"], "499999999")
        self.assertIsNone(res["summary"]["threshold"]["crossed_date"])

    def test_sg_1_rupiah_above_threshold_500_000_001_triggers_notify(self):
        csv = _build_csv([("ORD-E3", "2026-10-01", 500_000_001, 0)])
        res = audit_seller_payout(csv, self.base_profile, self.cfg)
        self.assertEqual(res["summary"]["threshold"]["status"], "TERLAMPAUI")
        self.assertIsNotNone(res["summary"]["threshold"]["crossed_date"])
        types = [f["type"] for f in res["findings"]]
        self.assertIn("THRESHOLD_CROSSED_NOTIFY_REQUIRED", types)

    def test_sg_effective_date_boundary_before_vs_on(self):
        prof = {**self.base_profile, "statement_status": "ABOVE_500"}
        csv_before = _build_csv([("ORD-E4A", "2026-10-31", 10_000_000, 0)])
        res_before = audit_seller_payout(csv_before, prof, self.cfg)
        self.assertEqual(res_before["summary"]["total_expected_idr"], "0")

        csv_on = _build_csv([("ORD-E4B", "2026-11-01", 10_000_000, 0)])
        res_on = audit_seller_payout(csv_on, prof, self.cfg)
        self.assertEqual(res_on["summary"]["total_expected_idr"], "50000")

    def test_sg_numeric_validator_catches_hallucinated_number_vs_valid(self):
        findings = [
            {"finding_id": "F1", "observed_idr": "10000", "expected_idr": "0", "delta_idr": "10000"}
        ]
        val = NumericConsistencyValidator(findings)
        ok_txt = val.validate_and_sanitize("F1", "Selisih adalah 10000.", "Fallback")
        bad_txt = val.validate_and_sanitize("F1", "Selisih adalah 99999.", "Fallback")
        self.assertEqual(ok_txt, "Selisih adalah 10000.")
        self.assertIn("EXPLANATION_FALLBACK", bad_txt)

    # --- SOP PADK Edge Cases (6 kasus tepi & variasi format) ---
    def test_sop_exact_daily_rate_010_compliant_vs_0101_violation(self):
        self.assertEqual(verify_ceiling("Bunga 0,10%/hari")["status"], "COMPLIANT")
        self.assertEqual(verify_ceiling("Bunga 0,101%/hari")["status"], "VIOLATION")

    def test_sop_exact_lock_cap_100_compliant_vs_100_5_violation(self):
        self.assertEqual(verify_ceiling("Lock Cap 100%")["status"], "COMPLIANT")
        self.assertEqual(verify_ceiling("Lock Cap 100,5%")["status"], "VIOLATION")

    def test_sop_format_variations_dot_comma_and_spaces(self):
        res_dot = verify_ceiling("Suku bunga harian: 0.10 % per hari.")
        self.assertEqual(res_dot["status"], "COMPLIANT")
        self.assertEqual(verify_ceiling("- Bunga harian: 0,25 %/hari")["status"], "VIOLATION")

    def test_sop_multi_param_one_compliant_one_breach(self):
        res = verify_all_ceilings("Bunga harian 0,08%/hari dan Lock Cap 105% dari pokok.")
        self.assertEqual(res["status"], "VIOLATION")
        self.assertTrue(res["violation"])

    def test_sop_ambiguous_no_number_returns_manual(self):
        res = verify_ceiling("Bunga mengikuti suku bunga pasar yang berlaku.")
        self.assertEqual(res["status"], "PERLU_VERIFIKASI_MANUAL")


if __name__ == "__main__":
    unittest.main()
