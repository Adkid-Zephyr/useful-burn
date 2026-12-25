import unittest
from unittest.mock import patch
from ub import *


class BoardTest(unittest.TestCase):
    def setUp(self):
        self.thread = read(ROOT / "examples/thread.json")
        self.c = self.thread["comments"]
        self.when = ts("2026-12-25T14:31:00Z")

    def state(self):
        return replay(self.thread, self.when)

    def test_happy(self):
        self.c.reverse()
        s = self.state()
        self.assertEqual(s["status"], "accepted")
        self.assertEqual([e["id"] for e in s["ignored"]], [102])

    def test_expiry(self):
        self.c[2]["at"] = "2026-12-25T14:31:00Z"
        self.assertEqual(self.state()["status"], "open")

    def test_cannot_accept_own(self):
        self.c[3]["actor"] = "HELPER"
        self.assertEqual(self.state()["status"], "submitted")

    def test_review_fail(self):
        self.c[3]["body"]["verdict"] = "fail"
        self.assertEqual(self.state()["status"], "reviewed")
        self.c[4]["body"]["verdict"] = "decline"
        self.assertEqual(self.state()["status"], "declined")

    def test_owner_only(self):
        self.c[4]["actor"] = "peer"
        self.assertEqual(self.state()["status"], "reviewed")

    def test_over_budget(self):
        self.c[2]["body"]["usage"]["calls"] = 2
        self.assertNotIn("result_id", self.state())

    def test_change(self):
        self.thread["issue"]["body"]["goal"] = "changed"
        self.assertFalse(self.state()["valid"])

    def test_release(self):
        self.c[1]["body"] = dict(
            version="ub/1",
            kind="release",
            claim_id=101,
            reason="offline",
            request_sha256=self.c[0]["body"]["request_sha256"],
        )
        self.c[1]["actor"] = "helper"
        self.assertEqual(self.state()["status"], "open")

    def test_edited_and_caps(self):
        self.c[0]["edited"] = True
        self.c[1]["body"]["capabilities"] = ["other"]
        self.assertFalse(self.state()["valid"])

    def test_schema(self):
        with self.assertRaises(ValueError):
            parse('{"a":1,"a":2}')
        r = self.thread["issue"]["body"]
        r["shell"] = "command"
        with self.assertRaises(ValueError):
            validate(r)

    def test_gh_fixture(self):
        def gh(c):
            return dict(
                id=c["id"],
                body=MARK + encode(c["body"]),
                created_at=c["at"],
                updated_at=c["at"],
                user=dict(login=c["actor"]),
                state="open",
            )

        with patch(
            "ub.fetch", side_effect=[gh(self.thread["issue"]), list(map(gh, self.c))]
        ):
            self.assertEqual(
                replay(online("sample/ub", 1), self.when)["status"], "accepted"
            )

    def test_paused(self):
        self.c.clear()
        self.thread["closed"] = True
        self.assertEqual(self.state()["status"], "paused")


if __name__ == "__main__":
    unittest.main()
