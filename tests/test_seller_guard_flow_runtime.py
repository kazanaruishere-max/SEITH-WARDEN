import json
import os
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLOW_PATH = ROOT / "flows" / "seith_warden_seller_guard.json"


def _load_node_code(node_id: str) -> str:
    data = json.loads(FLOW_PATH.read_text(encoding="utf-8"))
    for n in data["data"]["nodes"]:
        if n["id"] == node_id:
            return n["data"]["node"]["template"]["code"]["value"]
    raise KeyError(f"Node {node_id} not found")


def _exec_component(node_id: str):
    """Compile a Langflow CustomComponent class in isolation with lightweight lfx stubs."""
    import sys

    class _Message:
        def __init__(self, text=""):
            self.text = text

    class _Component:
        status = None
        variables = {}

    class _Input:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    class _Output:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    lfx_mod = types.ModuleType("lfx")
    lfx_custom = types.ModuleType("lfx.custom")
    lfx_custom.Component = _Component
    lfx_io = types.ModuleType("lfx.io")
    lfx_io.MessageTextInput = _Input
    lfx_io.SecretStrInput = _Input
    lfx_io.Output = _Output
    lfx_schema = types.ModuleType("lfx.schema")
    lfx_msg = types.ModuleType("lfx.schema.message")
    lfx_msg.Message = _Message

    mod_names = ("lfx", "lfx.custom", "lfx.io", "lfx.schema", "lfx.schema.message")
    saved = {k: sys.modules.get(k) for k in mod_names}
    sys.modules.update(
        {
            "lfx": lfx_mod,
            "lfx.custom": lfx_custom,
            "lfx.io": lfx_io,
            "lfx.schema": lfx_schema,
            "lfx.schema.message": lfx_msg,
        }
    )
    try:
        ns = {}
        exec(_load_node_code(node_id), ns)
        for v in ns.values():
            if isinstance(v, type) and issubclass(v, _Component) and v is not _Component:
                return v()
        raise RuntimeError(f"No Component subclass in {node_id}")
    finally:
        for k, prev in saved.items():
            if prev is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = prev


class TestSellerGuardFlowRuntime(unittest.TestCase):
    def test_pii_node_does_not_truncate_66_row_csv(self):
        comp = _exec_component("CustomComponent-pii")
        csv_path = ROOT / "data" / "sop_dummy" / "sales_export_dummy.csv"
        csv_text = csv_path.read_text(encoding="utf-8")
        comp.input_text = csv_text
        out = comp.sanitize().text
        self.assertIn("ORD-2026-080", out)
        self.assertNotIn("TRUNCATED_AT_4000", out)

    def test_verifier_node_supports_dynamic_seller_profile(self):
        comp = _exec_component("CustomComponent-verifier")
        csv_path = ROOT / "data" / "sop_dummy" / "sales_export_dummy.csv"
        csv_text = csv_path.read_text(encoding="utf-8")
        os.environ["SELLER_REF_KEY"] = "test-runtime-key"
        comp.clause_text = csv_text
        comp.seller_profile_json = json.dumps(
            {
                "taxpayer_type": "OP",
                "statement_status": "UNDER_500",
                "statement_date": "2026-09-15",
                "skb_valid": False,
                "other_channel_ytd_gross": "200000000",
                "nik": "3201011234560001",
            }
        )
        res = json.loads(comp.verify().text)
        self.assertEqual(res.get("profile_source"), "INPUT_JSON")
        self.assertEqual(res["summary"]["threshold"]["cumulative_gross_idr"], "608000000")

    def test_sheets_node_wires_numeric_validator_and_variables(self):
        comp = _exec_component("CustomComponent-sheets_webhook")
        det = {
            "config_status": "ASSUMED",
            "seller_ref": "abc123def456",
            "input_sha256": "4deb5e21",
            "_bar_ascii": "[████████████████████ +6.60% OVERFLOW] 106.60%",
            "_banners": ["[DUMMY DATASET]"],
            "summary": {"potential_claim_idr": "70000"},
            "findings": [
                {
                    "finding_id": "F-001",
                    "type": "OVER_WITHHELD",
                    "order_ids": ["ORD-2026-071"],
                    "observed_idr": "10000",
                    "expected_idr": "0",
                    "delta_idr": "10000",
                }
            ],
        }
        comp.deterministic_json = json.dumps(det)
        comp.audit_report = "Potensi klaim adalah Rp 999999 berdasarkan estimasi."
        comp.sheets_endpoint_url = ""
        comp.variables = {"SELLER_GUARD_SHEETS_URL": "", "SELLER_GUARD_TOKEN": "TEST_TOK"}
        out = comp.dispatch().text
        self.assertIn("Potential Claim: Rp70000", out)
        self.assertIn("EXPLANATION_FALLBACK", out)
        self.assertIn("+6.60% OVERFLOW] 106.60%", out)


if __name__ == "__main__":
    unittest.main()
