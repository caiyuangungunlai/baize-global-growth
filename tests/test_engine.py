import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from baize_engine import build_pack, commission, market_research, score_buyers

PRODUCT = json.loads((Path(__file__).parent.parent / "examples" / "product.json")
                     .read_text(encoding="utf-8"))


class TestEngine(unittest.TestCase):
    def test_market_ranking_and_queries(self):
        r = market_research(PRODUCT)
        self.assertEqual(r["recommendation"], "UAE")
        self.assertTrue(all(m["verify_queries"] for m in r["ranked"]))

    def test_unverified_buyer_blocked(self):
        buyers = [
            {"company": "Real Co", "verified": "yes", "source_url": "https://x.example",
             "business_summary": "valve pipeline industrial fittings"},
            {"company": "Fake Co", "verified": "no", "source_url": "",
             "business_summary": "valve pipeline industrial fittings"},
        ]
        scored = score_buyers(PRODUCT, buyers)
        by_name = {b["company"]: b for b in scored}
        self.assertTrue(by_name["Real Co"]["outreach_ready"])
        self.assertFalse(by_name["Fake Co"]["outreach_ready"])

    def test_pack_complete(self):
        pack = build_pack(PRODUCT, [])
        for name in ("report.md", "buyers-template.csv", "outreach.md",
                     "crm.csv", "commission.json", "product.json"):
            self.assertIn(name, pack)
            self.assertTrue(pack[name].strip())
        self.assertIn("unsubscribe", pack["outreach.md"])
        self.assertIn("禁止编造", pack["buyers-template.csv"])

    def test_commission_math(self):
        c = commission(1_000_000, 0.02, 4999, 3)
        self.assertEqual(c["commission"], 20000)
        self.assertEqual(c["total_to_baize"], 20000 + 14997)


if __name__ == "__main__":
    unittest.main()
