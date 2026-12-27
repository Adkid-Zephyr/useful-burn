"""Keep the public research catalog distinct from opt-in research records."""
import unittest
import board
import ub

class CatalogTest(unittest.TestCase):
    def test_catalog(self):
        lines = ub.read(ub.ROOT / "problems/index.json")
        self.assertEqual(lines["sponsors"], [])
        self.assertIsNone(lines["default_reward"])
        doc = (ub.ROOT / "problems/README.md").read_text()
        seen = set()
        for p in lines["problems"]:
            self.assertNotIn(p["slug"], seen)
            seen.add(p["slug"])
            self.assertIn(p["first_issue"], doc)
            self.assertIn(p["ref"], doc)
            self.assertIn('name="' + p["slug"] + '"', doc)
    def test_bounty_message(self):
        r = ub.read(ub.ROOT / "examples/thread.json")
        r["comments"] = []
        r["issue"]["body"]["bounty"]["return_review_minutes"] = 0
        state, text = board.status(r, None, ub.ts("2026-12-25T14:11:00Z"))
        self.assertEqual(state, "open")
        self.assertIn("志愿互助", text)
        self.assertNotIn("回评 0 分钟", text)
