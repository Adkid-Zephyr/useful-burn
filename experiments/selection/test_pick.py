import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pick


class Selection(unittest.TestCase):
    def test_order(self):
        self.assertEqual(pick.schedule([(2, 9, []), (8, 2, []), (7, 1, [0, 1])])[0], 9)
        for seed in (101, 102, 100000):
            correct, direct, trials = pick.build(seed)
            self.assertEqual(direct.count(correct), 1)
            self.assertEqual(len(trials), 4)
            self.assertEqual({t[0] for t in trials.values()}, set(pick.CONDITIONS))
            for name, order, text in trials.values():
                self.assertEqual(order, direct[::-1] if "reverse" in name else direct)
                self.assertEqual("前六次" in text, name.startswith("evidence"))
                self.assertEqual(
                    text.count("时完成"), 6 if name.startswith("evidence") else 0
                )

    def test_score_and_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "run"
            pick.prepare(102, folder)
            with self.assertRaises(FileNotFoundError):
                pick.score(folder)
            with self.assertRaises(ValueError):
                pick.lock(folder)
            f = folder / "responses.json"
            data = pick.read(f)
            data["receiver"] = "fixture"
            for row in data["rows"].values():
                row["choice"] = "A"
            f.write_text(json.dumps(data))
            pick.lock(folder)
            s = pick.score(folder)
            self.assertEqual(s["cases"], 1)
            self.assertTrue(s["flip_plain"])
            self.assertEqual(s["evidence_delta"], 0)
            self.assertEqual(sum(t["correct"] for t in s["rows"].values()), 2)
            data["rows"]["p1"]["choice"] = "B"
            f.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                pick.score(folder)
            with self.assertRaises(FileExistsError):
                pick.lock(folder)

    def test_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            for seed in (101, 102):
                d = Path(temp) / str(seed)
                pick.prepare(seed, d)
                data = pick.read(d / "responses.json")
                data["receiver"] = "fixture"
                for row in data["rows"].values():
                    row["choice"] = "timeout"
                (d / "responses.json").write_text(json.dumps(data))
                pick.lock(d)
                s = pick.score(d)
                self.assertIsNone(s["flip_plain"])
                self.assertTrue(
                    all(r["net"] == 0 and not r["valid"] for r in s["rows"].values())
                )
                (d / "p1.txt").write_text("changed")
                with self.assertRaises(ValueError):
                    pick.score(d)


if __name__ == "__main__":
    unittest.main()
