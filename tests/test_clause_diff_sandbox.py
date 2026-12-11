import unittest

from tools.clause_diff import build_clause_diff, format_side_by_side_markdown
from tools.sandbox_preview import run_sandbox_preview


class TestClauseDiffAndSandbox(unittest.TestCase):
    def test_build_clause_diff_ready_for_approval(self):
        orig = "Pasal 1: Bunga pinjaman 0,25%/hari sesuai SEOJK No. 10/SEOJK.05/2022."
        rev = "Pasal 1: Bunga pinjaman maksimal 0,10%/hari sesuai PADK OJK No. 12/PADK.05/2026."
        diff = build_clause_diff(
            orig,
            rev,
            {"risk_level": "HIGH", "legal_basis": "PADK 2026 Pasal 12 Ayat 1"},
        )
        self.assertEqual(diff["approval_status"], "READY_FOR_LEGAL_APPROVAL")
        self.assertIn("Preliminary Advisory", diff["disclaimer"])
        self.assertTrue(len(diff["changed_tokens"]) >= 1)
        md = format_side_by_side_markdown(diff)
        self.assertIn("Klausul Lama", md)
        self.assertIn("Rekomendasi Revisi", md)

    def test_build_clause_diff_manual_review_on_ambiguous(self):
        diff = build_clause_diff(
            "Bunga mengikuti kesepakatan pasar.",
            "PERLU_VERIFIKASI_MANUAL",
            {"risk_level": "PERLU_VERIFIKASI_MANUAL", "legal_basis": "PADK 2026"},
        )
        self.assertEqual(diff["approval_status"], "MANUAL_REVIEW_REQUIRED")

    def test_sandbox_preview_redacts_pii_and_checks_single_clause(self):
        clause = (
            "Pasal 1: Peminjam NIK 3201011234560001 (a@fin.id) "
            "dikenakan bunga 0,25%/hari dan Lock Cap 100%."
        )
        res = run_sandbox_preview(clause)
        self.assertEqual(res["status"], "VIOLATION")
        self.assertEqual(res["privacy_proof"]["pii_redacted_count"], 2)
        self.assertIn("NIK", res["privacy_proof"]["redacted_types"])
        self.assertIn("EMAIL", res["privacy_proof"]["redacted_types"])
        self.assertNotIn("3201011234560001", res["privacy_proof"]["sanitized_preview"])
        self.assertEqual(res["clause_diff"]["approval_status"], "READY_FOR_LEGAL_APPROVAL")

    def test_sandbox_preview_rejects_multi_pasal_document(self):
        doc = "Pasal 1: Bunga 0,1%/hari.\nPasal 2: Denda 100% pokok."
        res = run_sandbox_preview(doc)
        self.assertEqual(res["status"], "SANDBOX_LIMIT_EXCEEDED")

    def test_sandbox_preview_rejects_oversized_text(self):
        long_text = "Pasal 1: " + ("a" * 1600)
        res = run_sandbox_preview(long_text)
        self.assertEqual(res["status"], "SANDBOX_LIMIT_EXCEEDED")


if __name__ == "__main__":
    unittest.main()
