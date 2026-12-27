import json, tempfile, unittest
from pathlib import Path
import handoff as h


class Check(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r = Path(t.name) / "run"
        h.prepare(self.r, 701)

    def edit(self, name, **kw):
        p = self.r / (name + ".json")
        p.write_text(json.dumps(dict(h.read(p), **kw)))

    def test_oracle(self):
        p = h.problem(701)
        self.assertEqual(h.exact(p), 128)
        self.assertEqual(h.value(p, h.incumbent(p)), 107)
        for bad in [["G"], ["A", "E"], ["D", "D"], ["Z"]]:
            self.assertIsNone(h.value(p, bad))

    def test_no_show(self):
        self.edit("donor", status="declined", calls=0)
        h.branch(self.r)
        self.assertFalse((self.r / "solo.txt").exists())

    def test_pair(self):
        self.edit(
            "donor", status="ok", stack="x", calls=1, answer=["A"], evidence="probe"
        )
        h.branch(self.r)
        self.assertNotIn("probe", (self.r / "plan.txt").read_text())
        for k in h.ARMS:
            self.edit(k, status="timeout", calls=1, stack="y")
        h.lock(self.r)
        self.assertEqual(h.report(self.r)["values"]["evidence"], 107)
        self.edit("plan", stack="z")
        with self.assertRaises(ValueError):
            h.report(self.r)

    def test_correct_control(self):
        p = h.problem(706)
        self.assertGreaterEqual(h.value(p, h.incumbent(p)) * 100, h.exact(p) * 95)
