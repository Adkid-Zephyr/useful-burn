import unittest
from challenge import score as s


class DispatchTest(unittest.TestCase):
    def test_reference(self):
        submitted = s.read(s.Path(s.__file__).parent / "baseline.json")
        self.assertEqual(submitted, list(map(list, s.baseline())))
        self.assertEqual(
            s.score(submitted),
            dict(
                calls=48,
                review_minutes=70,
                stop=1930,
                rescued=1181,
                lost=35,
                total=3076,
            ),
        )
        self.assertEqual(s.score(s.greedy())["total"], 3065)

    def test_budget(self):
        for case in (
            [[0, 1], [0, 1]],
            [[2, 0], [2, 1], [2, 2]],
            [[i, 1] for i in range(4)],
            [[0, True]],
            [[60, 1]],
            [[1, 24]],
            [[i, i % 24] for i in range(49)],
        ):
            with self.assertRaises(ValueError):
                s.score(case)
        with self.assertRaisesRegex(ValueError, "90 minutes"):
            s.score([[i, (i + 1) % 24] for i in range(48)])

    def test_direct(self):
        plan = [[0, 3], [0, 8], [5, 3]]
        direct = 0
        for i in range(60):
            for j in range(64):
                opts = [-1] + [w for k, w in plan if k == i]
                direct += max(s.candidate(i, w, j) for w in opts)[2]
        self.assertEqual(s.score(plan)["total"], direct)
        self.assertEqual(s.score(plan), s.score(plan[::-1]))
        self.assertEqual(s.score([])["total"], 1930)
