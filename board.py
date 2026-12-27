"""Render one trusted status comment. No submitted strings are evaluated or echoed."""

import datetime as dt
import json, os, re, subprocess
import ub

STATES = {
    "open": ("可以认领", "评论 `/claim`。请等这张卡显示你的账号后再开始。"),
    "claimed": ("有人在做", "交付用 `/submit`，来不及可用 `/release 原因`。"),
    "submitted": (
        "等独立复核",
        "欢迎第三个人复算。评论 `/pass 秒数` 或 `/fail 秒数`，再逐行给出依据。",
    ),
    "reviewed": (
        "等发单人决定",
        "请发单人评论 `/accept 秒数 理由` 或 `/decline 秒数 理由`。",
    ),
    "accepted": ("已签收", "可在这里保留贡献凭据。"),
    "declined": ("未签收", "如有异议请联系维护者，修正后可另开关联单。"),
    "paused": ("暂停", "请先联系维护者，暂停接单与交付。"),
    "expired": ("交付期已过", "请勿继续投入，需重开时另发一单。"),
    "cancelled": ("已撤回", "该任务不再需要帮助。"),
    "invalid": (
        "格式需调整",
        "请用「我需要帮忙」表单。检查标题不超过 120 字、材料不超过 400 字、每条标准不超过 300 字。",
    ),
    "hold": (
        "版本变化，已暂停",
        "原题或已生效记录发生改变。请暂停并请维护者核对，必要时另开关联单。",
    ),
}
EXCHANGE = {
    "offered": "可由交付者评论 `/redeem 公开需求` 申请回评。",
    "requested": "待发单人用 `/fulfill 回评依据` 兑现。",
    "returned": "待交付人用 `/confirm` 确认履约。",
    "confirmed": "双方已确认完成回评。",
}


def account(name):
    return name if re.fullmatch(r"[a-z0-9-]+(?:\[bot\])?", name) else "unknown"


def status(thread, previous, now, manual_hold=False):
    old = {}
    if previous:
        line = previous["body"].splitlines()[0]
        old = json.loads(line.removeprefix("<!-- useful-burn ").removesuffix(" -->"))
    try:
        st = ub.replay(thread, now)
        key = st["status"]
        prior = old.get("n", 0)
        if old.get("sha") and (
            st["request_sha256"] != old["sha"]
            or ub.digest(st["valid"][:prior]) != old["prefix"]
        ):
            key = "hold"
        pin = dict(
            sha=st["request_sha256"], n=len(st["valid"]), prefix=ub.digest(st["valid"])
        )
    except (TypeError, ValueError, KeyError, RecursionError):
        st = {}
        pin = {}
        key = "hold" if old.get("sha") else "invalid"
    if manual_hold or old.get("hold") or key == "paused":
        key = "hold"
    if key == "hold":
        pin = dict(old, hold=True)
    desc, next_step = STATES[key]
    lines = [
        "<!-- useful-burn " + ub.encode(pin) + " -->",
        "### Useful Burn　·　" + desc,
        next_step,
    ]
    if key not in ("invalid", "hold"):
        r = st["request"]
        if key == "reviewed" and st["review"]["verdict"] == "fail":
            lines[2] = (
                "复核未通过。请发单人核对；可用 `/decline 秒数 理由` 或说明异议。"
            )
        minutes = r["bounty"]["return_review_minutes"]
        thanks = f"回评 {minutes} 分钟" if minutes else "志愿互助 · 无额外悬赏"
        lines += [
            "",
            f"**预算**　{r['limits']['max_minutes']} 分钟以内 · 最多 {r['limits']['max_calls']} 次调用 · 零额外付费 · {thanks}",
            f"**截止**　{r['deadline']}（UTC）　·　{len(r['acceptance'])} 条验收条件",
        ]
        if "worker" in st:
            lines.append(
                "**接单人**　`"
                + account(st["worker"])
                + "`"
                + ("　·　保留至 " + st["expires"] if key == "claimed" else "")
            )
        if "reviewer" in st:
            lines.append("**复核人**　`" + account(st["reviewer"]) + "`")
        if "exchange" in st:
            lines.append(
                "**回评**　"
                + EXCHANGE[st["exchange"]]
                + ("　·　约定 " + st["due"] if st.get("due") else "")
            )
        if st["ignored"]:
            lines.append(
                "未生效的指令（冲突、超时、格式或权限等）　"
                + "、".join(
                    "[%d](#issuecomment-%d)" % (c["id"], c["id"])
                    for c in st["ignored"][-5:]
                )
            )
        lines += ["", "请求版本　`" + pin["sha"] + "`"]
    lines += [
        "",
        "[操作示例](https://github.com/Adkid-Zephyr/useful-burn/blob/main/GUIDE.md) · [贡献与回评](https://github.com/Adkid-Zephyr/useful-burn/blob/main/CREDIT.md) · [隐私](https://github.com/Adkid-Zephyr/useful-burn/blob/main/PRIVACY.md)",
        "仅校验流程，不担保内容。不要运行陌生脚本。卡片随事件刷新，超时后可评论 `/refresh`。",
    ]
    return key, "\n\n".join(x for x in lines if x)


def api(method, path, data=None):
    args = ["gh", "api", "--method", method, path, "--silent"]
    if data is not None:
        args += ["--input", "-"]
    subprocess.run(
        args,
        check=True,
        timeout=30,
        input=None if data is None else json.dumps(data).encode(),
    )


def sync():
    repo = os.environ["GITHUB_REPOSITORY"]
    num = int(os.environ["ISSUE_NUMBER"])
    thread, issue, bot = ub.online(repo, num, True)
    names = {i["name"] for i in issue["labels"]}
    if not bot and not (issue.get("body") or "").strip().startswith(
        ("UB/1", "### 任务类型")
    ):
        return
    key, body = status(
        thread, bot, dt.datetime.now(dt.timezone.utc), "ub-freeze" in names
    )
    base = f"repos/{repo}/issues"
    if not bot:
        api("POST", f"{base}/{num}/comments", {"body": body})
    elif body != bot["body"]:
        api("PATCH", base + "/comments/" + str(int(bot["id"])), {"body": body})
    # Only change the board's own labels. Never interpolate untrusted text into commands.
    label = "ub-" + key
    labels = {i["name"] for i in ub.fetch(f"repos/{repo}/labels?per_page=100")}
    if label not in labels:
        api(
            "POST",
            f"repos/{repo}/labels",
            dict(
                name=label,
                color="FF773D" if key == "open" else "C8DCCD",
                description=STATES[key][0],
            ),
        )
    if label not in names:
        api("POST", f"{base}/{num}/labels", {"labels": [label]})
    for prev in (names & {"ub-" + k for k in STATES}) - {label}:
        api("DELETE", f"{base}/{num}/labels/{prev}")


if __name__ == "__main__":
    sync()
