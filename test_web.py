import datetime as dt
from unittest import TestCase
from unittest.mock import patch
import human, ub, board


class Loop(TestCase):
    def setUp(self):
        fields = [
            "audit",
            "复核",
            "100 题，80 有回答",
            "准确率 90%",
            "给出完整分母",
            "分母\n公式",
            "5",
            "15",
            "- [x] 我有权分享",
        ]
        self.root = dict(
            id=10,
            title="核算",
            body="\n\n".join(
                "### " + label + "\n\n" + val
                for label, val in zip(human.LABELS, fields)
            ),
            created_at="2026-12-25T10:00:00Z",
            user={"login": "o"},
            state="open",
            labels=[],
        )
        self.now = ub.ts("2026-12-25T10:15:00Z")
        self.comments = []
        self.bot = None

    def send(self, who, body):
        when = "2026-12-25T10:%02d:00Z" % (len(self.comments) + 1)
        self.comments.append(
            dict(
                id=100 + len(self.comments),
                body=body,
                user={"login": who},
                created_at=when,
                updated_at=when,
            )
        )
        return self.run_at()

    def run_at(self):
        with patch(
            "ub.fetch",
            side_effect=[self.root, self.comments + ([self.bot] if self.bot else [])],
        ):
            t, _, b = ub.online("user/repo", 1, True)
        key, msg = board.status(t, b, self.now)
        self.bot = dict(body=msg, user={"login": "github-actions[bot]"})
        self.last = ub.replay(t, self.now)
        return key

    def happy(self):
        self.assertEqual(self.run_at(), "open")
        self.assertEqual(self.send("a", "/claim"), "claimed")
        self.assertEqual(self.send("b", "/claim"), "claimed")
        self.assertEqual(
            self.send(
                "a", "/submit 0 100 manual\n两个口径\n80 和 100\n72/80 和 72/100"
            ),
            "submitted",
        )
        self.assertEqual(self.send("a", "/pass 60\n一\n二"), "submitted")
        self.assertEqual(self.send("c", "/pass 60\n分母确认\n72% 和 90%"), "reviewed")
        self.assertEqual(self.send("o", "/accept 15 可以复核"), "accepted")

    def test_no_bounty(self):
        content = self.root["body"]
        for val in ["不设置", "_No response_", "", "0"]:
            self.root["body"] = content.replace(
                "（分钟）\n\n15\n", "（分钟）\n\n" + val + "\n"
            )
            self.assertEqual(
                ub.root_payload(self.root)["bounty"]["return_review_minutes"], 0
            )
        self.root["body"] = content.replace("### 我愿意回评（分钟）\n\n15\n\n", "")
        self.assertEqual(
            ub.root_payload(self.root)["bounty"]["return_review_minutes"], 0
        )

    def test_explicit_multi_agent_budget(self):
        text = self.root["body"]
        self.assertEqual(ub.root_payload(self.root)["limits"]["max_calls"], 1)
        for count in (1, 2, 3, 4, 5):
            self.root["body"] = text.replace(
                "### 我愿意", f"### 最多模型请求（次）\n\n{count}\n\n### 我愿意"
            )
            if count <= 4:
                self.assertEqual(
                    ub.root_payload(self.root)["limits"]["max_calls"], count
                )
            else:
                with self.assertRaises(ValueError):
                    ub.root_payload(self.root)

    def test_exchange(self):
        self.happy()
        self.send("b", "/redeem 不允许抢回评")
        self.assertEqual(self.last["exchange"], "offered")
        self.send("a", "/redeem 帮我复算")
        self.send("o", "/fulfill 核过")
        self.send("a", "/confirm")
        self.assertEqual(self.last["exchange"], "confirmed")
        self.send("c", "/credit")
        self.assertEqual(self.last["listing_requests"], ["c"])
        self.send("c", "/unlist")
        self.assertFalse(self.last["listing_requests"])

    def test_deleted(self):
        self.happy()
        self.comments.pop(0)
        self.assertEqual(self.run_at(), "hold")

    def test_freeze(self):
        self.root["labels"] = [{"name": "ub-freeze"}]
        self.assertEqual(self.run_at(), "hold")
        self.root["labels"] = []
        self.assertEqual(self.send("a", "/claim"), "hold")

    def test_change(self):
        self.run_at()
        self.root["title"] = "另一道题"
        self.assertEqual(self.run_at(), "hold")

    def test_wrong_arguments(self):
        self.send("a", "/claim")
        self.assertEqual(self.send("a", "/submit 2 10 GPT\nwork\n一\n二"), "claimed")
        self.assertEqual(self.send("a", "/release 时间不够"), "open")

    def test_no_user_text_in_card(self):
        self.root["title"] = "@all"
        self.run_at()
        self.assertNotIn("@all", self.bot["body"])

    def test_expired(self):
        self.send("a", "/claim")
        self.now += dt.timedelta(hours=2)
        self.assertEqual(self.run_at(), "open")
