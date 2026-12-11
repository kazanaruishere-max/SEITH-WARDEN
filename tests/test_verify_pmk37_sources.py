import json
import tempfile
import unittest
from pathlib import Path

from tools.verify_pmk37_sources import verify_pmk37_sources

ROOT = Path(__file__).resolve().parent.parent


class TestVerifyPmk37Sources(unittest.TestCase):
    def test_current_repo_is_primary_verified(self):
        res = verify_pmk37_sources(ROOT)
        self.assertEqual(res["status"], "PRIMARY_VERIFIED")
        self.assertTrue(res["can_promote_to_primary"])
        self.assertEqual(res["missing_sources"], [])
        self.assertIn("docs/sources/pmk_37_2025.txt", res["source_hashes"])
        self.assertIn("docs/sources/peng_46_2026.txt", res["source_hashes"])

    def _setup_temp_repo(self, tmp: Path, cfg_status: str, rules: list[dict], create_sources: bool):
        (tmp / "data" / "kb").mkdir(parents=True)
        (tmp / "data" / "kb" / "pmk37_config.json").write_text(
            json.dumps({"status": cfg_status}), encoding="utf-8"
        )
        (tmp / "data" / "kb" / "pmk37_rules.json").write_text(
            json.dumps(rules), encoding="utf-8"
        )
        if create_sources:
            (tmp / "docs" / "sources").mkdir(parents=True)
            pad = "Padding resmi tambahan agar ukuran dokumen memenuhi batas minimum verifikasi."
            pmk_txt = "\n".join(
                [
                    "PERATURAN MENTERI KEUANGAN REPUBLIK INDONESIA NOMOR 37 TAHUN 2025",
                    "Pasal 4 Ayat (1): Tarif pemungutan PPh Pasal 22 sebesar 0,5% bruto.",
                    "Pasal 5 Ayat (1): Orang pribadi omzet sampai Rp500.000.000 bebas.",
                    pad,
                ]
            )
            peng_txt = "\n".join(
                [
                    "PENGUMUMAN DIREKTORAT JENDERAL PAJAK NOMOR PENG-46/PJ.09/2026",
                    "Butir 2: Pemungutan pada masa suspensi wajib dikembalikan kepada pedagang.",
                    pad,
                ]
            )
            (tmp / "docs" / "sources" / "pmk_37_2025.txt").write_text(pmk_txt, encoding="utf-8")
            (tmp / "docs" / "sources" / "peng_46_2026.txt").write_text(peng_txt, encoding="utf-8")

    def test_primary_without_sources_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._setup_temp_repo(tmp, "PRIMARY", [], create_sources=False)
            res = verify_pmk37_sources(tmp)
            self.assertEqual(res["status"], "FAILED")
            self.assertFalse(res["can_promote_to_primary"])

    def test_primary_with_bad_quote_or_unverified_pasal_fails(self):
        bad_rules = [
            {
                "rule_id": "R-RATE-CAP",
                "pasal": "BELUM_DIVERIFIKASI",
                "confidence": "SECONDARY",
                "source_file": "docs/sources/pmk_37_2025.txt",
                "source_line": 2,
                "quote": "teks palsu tidak ada",
            }
        ]
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._setup_temp_repo(tmp, "PRIMARY", bad_rules, create_sources=True)
            res = verify_pmk37_sources(tmp)
            self.assertEqual(res["status"], "FAILED")
            self.assertFalse(res["can_promote_to_primary"])
            self.assertTrue(len(res["errors"]) >= 1)

    def test_primary_with_valid_sources_and_quotes_passes(self):
        good_rules = [
            {
                "rule_id": "R-RATE-CAP",
                "pasal": "Pasal 4 Ayat (1)",
                "confidence": "PRIMARY",
                "source_file": "docs/sources/pmk_37_2025.txt",
                "source_line": 2,
                "quote": "Tarif pemungutan PPh Pasal 22 sebesar 0,5%",
            },
            {
                "rule_id": "R-SUSPENSION-REFUND",
                "pasal": "Butir 2",
                "confidence": "PRIMARY",
                "source_file": "docs/sources/peng_46_2026.txt",
                "source_line": 2,
                "quote": "Pemungutan pada masa suspensi wajib dikembalikan",
            },
        ]
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._setup_temp_repo(tmp, "PRIMARY", good_rules, create_sources=True)
            res = verify_pmk37_sources(tmp)
            self.assertEqual(res["status"], "PRIMARY_VERIFIED")
            self.assertTrue(res["can_promote_to_primary"])
            self.assertIn("docs/sources/pmk_37_2025.txt", res["source_hashes"])


if __name__ == "__main__":
    unittest.main()
