import unittest

from tools.ceiling_verify import infer_param, verify_all_ceilings, verify_ceiling


class TestCeilingVerify(unittest.TestCase):
    def test_infer_param_lock_cap(self):
        self.assertEqual(infer_param("Lock Cap 100% pokok"), "lock_cap_percent")
        self.assertEqual(infer_param("Plafon denda maksimal 100%"), "lock_cap_percent")
        self.assertEqual(infer_param("Sesuai PADK Pasal 12 Ayat 3 batas 100%"), "lock_cap_percent")

    def test_infer_param_daily_rate(self):
        self.assertEqual(infer_param("Bunga 0,25%/hari"), "daily_rate_percent")
        self.assertEqual(infer_param("Suku bunga harian 0.10% per hari"), "daily_rate_percent")

    def test_lock_cap_100_standalone_is_compliant(self):
        res = verify_ceiling("Lock Cap 100%")
        self.assertEqual(res["status"], "COMPLIANT")
        self.assertFalse(res["violation"])
        self.assertEqual(res["ceiling"], 100)
        self.assertEqual(res["found"], 100.0)

    def test_lock_cap_120_is_violation(self):
        res = verify_ceiling("Lock Cap 120% pokok")
        self.assertEqual(res["status"], "VIOLATION")
        self.assertTrue(res["violation"])
        self.assertEqual(res["ceiling"], 100)

    def test_daily_rate_exact_010_is_compliant(self):
        res = verify_ceiling("Bunga 0,10%/hari")
        self.assertEqual(res["status"], "COMPLIANT")
        self.assertFalse(res["violation"])
        self.assertEqual(res["ceiling"], 0.1)

    def test_daily_rate_025_is_violation(self):
        res = verify_ceiling("Pasal 1 bunga 0,25%/hari")
        self.assertEqual(res["status"], "VIOLATION")
        self.assertTrue(res["violation"])
        self.assertEqual(res["ceiling"], 0.1)

    def test_multi_param_both_compliant(self):
        res = verify_all_ceilings("Bunga 0,08%/hari dan Lock Cap 100% dari pokok.")
        self.assertEqual(res["status"], "COMPLIANT")
        self.assertFalse(res["violation"])
        self.assertEqual(len(res["checks"]), 2)

    def test_multi_param_lock_cap_breach(self):
        res = verify_all_ceilings("Bunga 0,08%/hari dan Lock Cap 120% dari pokok.")
        self.assertEqual(res["status"], "VIOLATION")
        self.assertTrue(res["violation"])
        lock_checks = [c for c in res["checks"] if c["parameter"] == "lock_cap_percent"]
        self.assertEqual(len(lock_checks), 1)
        self.assertTrue(lock_checks[0]["violation"])

    def test_ambiguous_clause_manual(self):
        res = verify_ceiling("Bunga mengikuti kesepakatan pasar.")
        self.assertEqual(res["status"], "PERLU_VERIFIKASI_MANUAL")
        self.assertIsNone(res["found"])


if __name__ == "__main__":
    unittest.main()
