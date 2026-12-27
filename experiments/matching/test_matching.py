import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
if __package__:
    from . import matching as m
else:
    import matching as m


class ReplayTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.d = Path(folder.name) / "pilot"
        m.prepare(self.d, 4101)

    def fill(self, stage):
        for w in m.ROLES:
            p = self.d / f"{stage}-{w}.json"
            r = m.read(p)
            cases = m.tasks(4101, stage)
            r.update(stack=w, calls=1)
            for k in cases:
                r["answers"][k] = cases[k][1] if ((k[-1] == "L") == (w == "X")) else 999999
            p.write_text(json.dumps(r))

    def run_fixture(self):
        self.fill("cal")
        with contextlib.redirect_stdout(io.StringIO()):
            m.lock(self.d)
        self.fill("test")

    def test_controls(self):
        self.assertEqual(m.shifts([(0, 1, 8), (1, 3, 7), (0, 3, 9)]), (15, 9))
        self.assertEqual(m.ledger([("k", "A", 3), ("k", "B", 4)]), (0, 3))
        self.assertFalse((self.d / "heldout.txt").exists())

    def test_pair_contrasts(self):
        self.run_fixture()
        r = m.score(self.d)
        self.assertEqual(r["route"]["match"], "YX")
        self.assertEqual(r["summary"]["match"]["correct"], 12)
        self.assertEqual(r["match_minus"]["swap"]["net"], 12)
        self.assertEqual(r["match_minus"]["hard"]["pair_diffs"], [2]*6)

    def test_mutation(self):
        self.run_fixture()
        p = self.d / "cal-X.json"
        p.write_text(p.read_text() + " ")
        with self.assertRaises(ValueError):
            m.score(self.d)

    def test_missing(self):
        self.run_fixture()
        p = self.d / "test-X.json"
        row = m.read(p)
        row["answers"]["T1L"] = None
        p.write_text(json.dumps(row))
        result = m.score(self.d)
        self.assertEqual(result["tasks"], 12)
        self.assertEqual(result["summary"]["match"]["missing"], 1)
        self.assertEqual(result["by_task"]["T1L"]["match"], result["by_task"]["T1L"]["stop"])

    def test_reject_bool(self):
        self.run_fixture()
        p = self.d / "test-X.json"
        row = m.read(p)
        row["answers"]["T1L"] = True
        p.write_text(json.dumps(row))
        with self.assertRaises(ValueError):
            m.score(self.d)


if __name__ == "__main__":
    unittest.main()
