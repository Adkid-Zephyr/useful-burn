"""Read-only GitHub task board. No execution of contributed artifacts or prompts."""

import argparse, datetime as dt, hashlib, json, re, subprocess, sys
from pathlib import Path
import human
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
MARK = "UB/1\n"


def parse(raw):
    def unique(pairs):
        out = dict(pairs)
        if len(out) != len(pairs):
            raise ValueError("duplicate JSON keys")
        return out

    def reject(_):
        raise ValueError("invalid number")

    if len(raw) > 16000000:
        raise ValueError("oversize payload")
    return json.loads(
        raw, object_pairs_hook=unique, parse_constant=reject, parse_float=reject
    )


def read(path):
    return parse(Path(path).read_text(encoding="utf-8"))


def encode(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        allow_nan=False,
        separators=(",", ":"),
    )


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


validators = {}
for key in ["request", "event"]:
    schema = read(ROOT / "schemas" / (key + ".schema.json"))
    Draft202012Validator.check_schema(schema)
    validators[key] = Draft202012Validator(schema, format_checker=FormatChecker())


def need(condition, why):
    if not condition:
        raise ValueError(why)


def ts(s):
    need(isinstance(s, str) and s.endswith("Z"), "UTC required")
    return dt.datetime.fromisoformat(s[:-1] + "+00:00")


def validate(x):
    need(isinstance(x, dict), "object required")
    name = "request" if x.get("kind") == "request" else "event"
    errors = validators[name].iter_errors(x)
    err = next(errors, None)
    if err:
        raise ValueError("schema: " + err.json_path + " " + str(err.validator))
    if name == "request":
        ts(x["deadline"])
        need(
            x["lease_minutes"] >= x["limits"]["max_minutes"], "lease shorter than work"
        )
    return x


def envelope(text):
    need(len(text) <= 60000, "oversize payload")
    body = text.replace("\r\n", "\n").strip()
    need(body.startswith(MARK), "missing UB/1 on its own line")
    return validate(parse(body[len(MARK) :]))


def fits(request, profile):
    r, lim = request["requires"], request["limits"]
    return (
        set(r["capabilities"]) <= set(profile["capabilities"])
        and profile["vram_gib"] >= r["min_vram_gib"]
        and profile["can_spend_minutes"] >= lim["max_minutes"]
        and profile["can_call"] >= lim["max_calls"]
    )


def replay(thread, asof):
    """Thread records are server metadata plus the JSON body. First valid event wins."""
    root = thread["issue"]
    if thread.get("frozen"):
        return {
            "status": "hold",
            "request": root["body"],
            "request_sha256": digest(root["body"]),
            "valid": [],
            "ignored": [],
        }
    if thread.get("closed") and thread.get("closed_at"):
        asof = min(asof, ts(thread["closed_at"]))
    req = validate(root["body"])
    need(
        req["kind"] == "request" and not root.get("edited"),
        "new unedited issue required",
    )
    owner = root["actor"].lower()
    start, end = ts(root["at"]), ts(req["deadline"])
    need(start <= asof and start < end, "bad issue times")
    sha = digest(req)
    state = {
        "request_sha256": sha,
        "owner": owner,
        "status": "open",
        "request": req,
        "listing_requests": [],
        "valid": [],
        "ignored": [],
    }

    def advance(t):
        if state["status"] == "claimed" and t >= ts(state["expires"]):
            for k in ("claim_id", "worker", "expires"):
                state.pop(k)
            state["status"] = "open"
        if state["status"] in ("claimed", "open") and t >= end:
            state["status"] = "expired"

    seen = set()
    for c in sorted(thread["comments"], key=lambda e: (ts(e["at"]), e["id"])):
        t = ts(c["at"])
        if t > asof:
            continue
        advance(t)
        cid = c["id"]
        need(type(cid) == int and cid > 0 and cid not in seen, "invalid comment id")
        seen.add(cid)
        who = c["actor"].lower()
        try:
            need(not c.get("edited") and t >= start, "edited or malformed comment")
            raw = c["body"]
            e = validate(human.command(raw, state) if isinstance(raw, str) else raw)
            kind = e["kind"]
            need(e.get("request_sha256") == sha, "stale request")
            st = state["status"]
            if kind == "claim":
                need(st == "open" and who != owner, "unavailable or owner")
                need(fits(req, e), "capability or budget mismatch")
                expiry = min(t + dt.timedelta(minutes=req["lease_minutes"]), end)
                need(
                    (expiry - t).total_seconds() >= req["limits"]["max_minutes"] * 60,
                    "too late",
                )
                state.update(
                    status="claimed",
                    worker=who,
                    claim_id=cid,
                    expires=expiry.isoformat().replace("+00:00", "Z"),
                )
            elif kind in ("release", "result"):
                need(
                    st == "claimed"
                    and who == state["worker"]
                    and e["claim_id"] == state["claim_id"],
                    "wrong or expired claim",
                )
                if kind == "release":
                    for k in ("claim_id", "worker", "expires"):
                        state.pop(k)
                    state.update(status="open")
                else:
                    u = e["usage"]
                    need(
                        u["calls"] <= req["limits"]["max_calls"]
                        and u["seconds"] <= 60 * req["limits"]["max_minutes"],
                        "over budget",
                    )
                    need(
                        len(e["evidence"]) == len(req["acceptance"]), "missing evidence"
                    )
                    state.update(status="submitted", result_id=cid, result=e)
            elif kind == "review":
                need(
                    st == "submitted"
                    and who not in (state["worker"], owner)
                    and e["result_id"] == state["result_id"],
                    "not independent or wrong result",
                )
                need(len(e["evidence"]) == len(req["acceptance"]), "missing review")
                state.update(status="reviewed", reviewer=who, review_id=cid, review=e)
            elif kind == "decision":
                need(
                    st == "reviewed"
                    and who == owner
                    and e["review_id"] == state["review_id"]
                    and e["result_id"] == state["result_id"],
                    "wrong decision authority or id",
                )
                need(
                    e["verdict"] == "decline" or state["review"]["verdict"] == "pass",
                    "review failed",
                )
                state.update(
                    status="accepted" if e["verdict"] == "accept" else "declined",
                    decision=e,
                )
                if e["verdict"] == "accept" and req["bounty"]["return_review_minutes"]:
                    state.update(
                        exchange="offered",
                        due=(t + dt.timedelta(days=7))
                        .isoformat()
                        .replace("+00:00", "Z"),
                    )
            elif kind in ("credit", "unlist"):
                names = set(state["listing_requests"])
                if kind == "credit":
                    names.add(who)
                else:
                    names.discard(who)
                state["listing_requests"] = sorted(names)
            elif kind in ("redeem", "fulfill", "confirm"):
                prev, role, new = {
                    "redeem": ("offered", "worker", "requested"),
                    "fulfill": ("requested", "owner", "returned"),
                    "confirm": ("returned", "worker", "confirmed"),
                }[kind]
                need(
                    st == "accepted"
                    and state.get("exchange") == prev
                    and who == state[role],
                    "wrong exchange step or actor",
                )
                state.update(exchange=new)
                if kind == "redeem":
                    state["due"] = (
                        (t + dt.timedelta(days=7)).isoformat().replace("+00:00", "Z")
                    )
                else:
                    state.pop("due", None)
            elif kind == "cancel":
                need(st == "open" and who == owner, "not cancellable")
                state.update(status="cancelled", reason=e["reason"])
            else:
                raise ValueError("unexpected kind")
            state["valid"].append(
                {"id": cid, "actor": who, "at": c["at"], "sha256": digest(e)}
            )
        except (ValueError, KeyError, TypeError, RecursionError) as exc:
            state["ignored"].append({"id": cid, "reason": str(exc)[:140]})
    advance(asof)
    if thread.get("closed") and state["status"] in (
        "open",
        "claimed",
        "submitted",
        "reviewed",
    ):
        state["status"] = "paused"
    if state.get("due"):
        state["overdue"] = asof > ts(state["due"])
    if (
        state["status"] == "open"
        and (end - asof).total_seconds() < req["limits"]["max_minutes"] * 60
    ):
        state["status"] = "expired"
    state["request"] = req
    return state


def fetch(endpoint):
    data = subprocess.check_output(
        ["gh", "api", "--method", "GET", endpoint], timeout=30
    )
    return json.loads(data)


def root_payload(x):
    text = (x.get("body") or "").strip()
    return (
        validate(human.form(x)) if text.startswith("### 任务类型") else envelope(text)
    )


def online(repo, number, include_meta=False):
    need(
        re.fullmatch(r"[\w.-]+/[\w.-]+", repo) and ".." not in repo and number > 0,
        "bad repo/number",
    )
    url = f"repos/{repo}/issues/{number}"
    issue = fetch(url)
    need("pull_request" not in issue, "must be issue")

    def record(x, is_root=False):
        try:
            text = (x["body"] or "").strip()
            if is_root:
                body = root_payload(x)
            elif text.startswith("/"):
                body = text
            else:
                body = envelope(text)
        except (ValueError, TypeError, RecursionError):
            body = None
        return {
            "id": x["id"],
            "actor": (x["user"] or {}).get("login", "deleted-" + str(x["id"])),
            "at": x["created_at"],
            "body": body,
            "edited": not is_root and x["created_at"] != x["updated_at"],
        }

    comments = []
    bot = None
    for page in range(1, 12):
        items = fetch(url + f"/comments?per_page=100&page={page}")
        for item in items:
            text = (item.get("body") or "").strip().replace("\r\n", "\n")
            if (item.get("user") or {}).get(
                "login"
            ) == "github-actions[bot]" and text.startswith("<!-- useful-burn "):
                bot = item
            elif text.startswith(MARK) or (
                text.startswith("/") and text.split()[0][1:] in human.COMMANDS
            ):
                comments.append(record(item))
        if len(items) < 100:
            break
    else:
        raise ValueError("thread too long; archive and review manually")
    thread = {
        "issue": record(issue, True),
        "comments": comments,
        "closed": issue["state"] != "open",
        "closed_at": issue.get("closed_at"),
        "frozen": any(
            label["name"] in ("ub-freeze", "ub-hold")
            for label in issue.get("labels", [])
        ),
    }
    if bot:
        memo = json.loads(
            bot["body"]
            .splitlines()[0]
            .removeprefix("<!-- useful-burn ")
            .removesuffix(" -->")
        )
        if memo.get("hold"):
            thread["frozen"] = True
        if not include_meta and memo.get("sha"):
            current = replay(thread, dt.datetime.now(dt.timezone.utc))
            if (
                current["request_sha256"] != memo["sha"]
                or digest(current["valid"][: memo["n"]]) != memo["prefix"]
            ):
                thread["frozen"] = True
    return (thread, issue, bot) if include_meta else thread


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for cmd in ["validate", "body", "replay", "snapshot", "list", "draft"]:
        q = sub.add_parser(cmd)
        if cmd in ("snapshot", "list"):
            q.add_argument("repo")
            if cmd == "snapshot":
                q.add_argument("number", type=int)
        else:
            q.add_argument("file")
        if cmd == "replay":
            q.add_argument("--at")
            q.add_argument("--pin", help="trusted SHA256 of request")
        if cmd == "draft":
            q.add_argument("event", help="event JSON without request_sha256")
    a = p.parse_args()
    if a.cmd == "snapshot":
        emit(online(a.repo, a.number))
    elif a.cmd == "list":
        need(
            re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo) and ".." not in a.repo, "bad repo"
        )
        out = []
        for item in fetch(
            f"repos/{a.repo}/issues?state=open&labels=ub-open&per_page=100"
        ):
            if "pull_request" in item:
                continue
            try:
                r = root_payload(item)
            except (ValueError, RecursionError):
                continue
            if r["kind"] == "request":
                out.append(
                    {"issue": item["number"], "request_sha256": digest(r), "request": r}
                )
        emit(out)
    elif a.cmd == "replay":
        state = replay(
            read(a.file), ts(a.at) if a.at else dt.datetime.now(dt.timezone.utc)
        )
        if a.pin:
            need(a.pin == state["request_sha256"], "request changed")
        emit(state)
    elif a.cmd == "draft":
        state = read(a.file)
        event = read(a.event)
        event.update(version="ub/1", request_sha256=state["request_sha256"])
        print(MARK + encode(validate(event)))
    else:
        r = validate(read(a.file))
        if a.cmd == "body":
            print(MARK + encode(r))
        else:
            emit({"valid": True, "kind": r["kind"], "sha256": digest(r)})


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        OSError,
        TypeError,
        subprocess.SubprocessError,
        RecursionError,
    ) as exc:
        sys.exit(str(exc))
