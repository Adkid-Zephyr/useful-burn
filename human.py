"""Translate the GitHub form and short commands into the same UB/1 protocol."""

import datetime as dt
import re

LABELS = [
    "任务类型",
    "想解决什么",
    "公开材料",
    "已有答案",
    "希望收到什么",
    "验收条件",
    "最长工作时间（分钟）",
    "我愿意回评（分钟）",
    "发布确认",
]
COMMANDS = {
    "claim",
    "release",
    "submit",
    "pass",
    "fail",
    "accept",
    "decline",
    "cancel",
    "redeem",
    "fulfill",
    "confirm",
    "credit",
    "unlist",
}


def form(issue):
    pieces = re.split(r"(?m)^### +([^\n]+)\n", issue["body"].replace("\r", ""))
    calls = "1"
    if len(pieces) > 16 and pieces[15] == "最多模型请求（次）":
        calls = pieces[16].strip()
        if calls not in {"1", "2", "3", "4"}:
            raise ValueError("最多模型请求须为 1 至 4 次")
        del pieces[15:17]
    if pieces[1::2] == LABELS[:-2] + LABELS[-1:]:
        pieces[-2:-2] = [LABELS[-2], "0"]
    if pieces[0].strip() or pieces[1::2] != LABELS:
        raise ValueError("请用任务表单并保留原来的小标题")
    kind, goal, material, base, out, checks, mins, thanks, confirm = [
        s.strip() for s in pieces[2::2]
    ]
    if thanks.lower().strip("_ ") in {"", "no response", "不设置", "未填写"}:
        thanks = "0"
    checks = [line.strip() for line in checks.splitlines() if line.strip()]
    if (
        not confirm.lower().startswith("- [x]")
        or len(checks) > 3
        or mins not in ("5", "15", "30")
        or thanks not in ("0", "5", "15", "30")
    ):
        raise ValueError("请检查确认栏、时限、回评和验收条件")
    deadline = dt.datetime.fromisoformat(
        issue["created_at"].replace("Z", "+00:00")
    ) + dt.timedelta(days=7)
    return dict(
        version="ub/1",
        kind="request",
        task=kind,
        title=issue["title"],
        goal=goal,
        input=dict(
            ref=material,
            revision="issue-" + str(issue["id"]),
            baseline=base,
            rights="发布者声明有权公开分享",
        ),
        requires=dict(capabilities=["reasoning"], min_vram_gib=0),
        limits=dict(max_calls=int(calls), max_minutes=int(mins), max_extra_spend=0),
        deliverable=out,
        acceptance=checks,
        lease_minutes=60,
        deadline=deadline.isoformat().replace("+00:00", "Z"),
        bounty=dict(
            credit_line="按实际工作自选登记", return_review_minutes=int(thanks)
        ),
        research_invite=False,
    )


def command(text, state):
    lines = [x.strip() for x in text.strip().splitlines() if x.strip()]
    head, *rest = lines
    cmd, *args = head.split()
    cmd = cmd[1:]

    def need(ok, why):
        if not ok:
            raise ValueError(why)

    need(cmd in COMMANDS, "未知指令")
    req = state.get("request")

    def ev(kind, **kw):
        return dict(
            version="ub/1", kind=kind, request_sha256=state["request_sha256"], **kw
        )

    def number(s):
        need(len(s) <= 6 and s.isascii() and s.isdecimal(), "请输入非负整数")
        return int(s)

    def reason():
        msg = " ".join(args + rest)
        need(bool(msg), "请写明原因或证据")
        return msg

    if cmd in ["credit", "unlist", "claim", "confirm"]:
        need(not args and not rest, "指令需要单独一行")
    if cmd == "claim":
        need(
            req["task"] != "gpu_batch"
            and req["requires"] == dict(capabilities=["reasoning"], min_vram_gib=0),
            "特殊能力须用 JSON 认领",
        )
        return ev(
            cmd,
            capabilities=["reasoning"],
            vram_gib=0,
            can_spend_minutes=req["limits"]["max_minutes"],
            can_call=req["limits"]["max_calls"],
            accept_limits=True,
        )
    if cmd == "release":
        return ev(cmd, claim_id=state.get("claim_id", 0), reason=reason())
    if cmd == "submit":
        need(
            len(args) >= 3 and len(rest) >= 2,
            "格式 /submit 调用次数 秒数 模型，下一行成果，再按条件逐行列证据",
        )
        return ev(
            "result",
            claim_id=state.get("claim_id", 0),
            artifact=rest[0],
            evidence=rest[1:],
            model=" ".join(args[2:]),
            usage=dict(
                calls=number(args[0]),
                seconds=number(args[1]),
                input_tokens=None,
                output_tokens=None,
                gpu_seconds=None,
                extra_spend=0,
            ),
            display="no_listing",
        )
    if cmd in ["pass", "fail"]:
        need(len(args) == 1 and rest, "格式 /pass 秒数，按条件逐行写依据")
        return ev(
            "review",
            result_id=state.get("result_id", 0),
            verdict=cmd,
            seconds=number(args[0]),
            evidence=rest,
        )
    if cmd in ["accept", "decline"]:
        need(len(args) >= 2, "格式 /accept 秒数 原因")
        return ev(
            "decision",
            verdict=cmd,
            result_id=state.get("result_id", 0),
            review_id=state.get("review_id", 0),
            seconds=number(args[0]),
            reason=" ".join(args[1:] + rest),
        )
    if cmd == "cancel":
        return ev(cmd, reason=reason())
    if cmd in ["redeem", "fulfill"]:
        return ev(cmd, note=reason())
    return ev(cmd)
