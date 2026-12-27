"""Offline cross-assignment pilot. No network, models or participant code."""
import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path

ROLES = ("X", "Y")
KINDS = ("S", "L")
N = {"cal": 4, "test": 6}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write(p, value):
    with p.open("x", encoding="utf8") as f:
        f.write(value if isinstance(value, str)
                else json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate key")
    return dict(pairs)


def read(p):
    return json.loads(p.read_text(encoding="utf8"), object_pairs_hook=unique)


def shifts(rows):
    # Weighted non-overlapping intervals, half-open.
    def fit(seq):
        return all(a[1] <= b[0] for a, b in zip(seq, seq[1:]))
    jobs = sorted(rows)
    opt = max(sum(x[2] for x in c) for k in range(len(rows) + 1)
              for c in itertools.combinations(jobs, k) if fit(c))
    taken = []
    for job in sorted(rows, key=lambda x: (-x[2], x[1], x[0])):
        if fit(sorted(taken + [job])):
            taken.append(job)
    return opt, sum(x[2] for x in taken)


def ledger(rows):
    final, first = {}, {}
    for key, zone, val in rows:
        final[key] = zone, val
        first.setdefault(key, (zone, val))
    def balance(book):
        return sum(val for zone, val in book.values() if zone == "A")
    return balance(final), balance(first)


def tasks(seed, stage):
    prefix = "C" if stage == "cal" else "T"
    cases = {}
    for n in range(N[stage]):
        r = random.Random(f"ub-match-v1/{seed}/{stage}/{n}")
        spans = sorted((a, b) for a in range(10) for b in range(a+1, min(13, a+6)))
        jobs = [(a, b, r.randint(4, 39)) for a, b in r.sample(spans, 9)]
        ids = list("pqrstuv") + r.choices("pqrstuv", k=5)
        r.shuffle(ids)
        entries = [(x, r.choice("AB"), r.choice((-1, 1))*r.randint(1, 69)) for x in ids]
        cases[f"{prefix}{n+1}S"] = jobs, *shifts(jobs)
        cases[f"{prefix}{n+1}L"] = entries, *ledger(entries)
    return cases


def prompt(cases):
    return (
        "独立解以下各题，只输出一个 JSON 对象，键为题号，值为整数答案，"
        "不会填 null。不要访问文件、联网、使用工具或请求另一模型。各题互不相关。\n"
        "S 题：每行是 [开始,结束,收益]。时间区间左闭右开，最多同时接一项，"
        "可任意跳过，求不冲突的最大总收益。\n"
        "L 题：每行是 [记录号,分区,有符号金额]，按从旧到新排列。"
        "同号只保留最后一行，分区也会被覆盖。求最终 A 区净额。\n"
        + "\n".join(k + " " + json.dumps(v[0], separators=(",", ":"))
                    for k, v in cases.items()) + "\n"
    )


def receipts(d, stage, cases, create=False):
    result = {}
    for role in ROLES:
        path = d / f"{stage}-{role}.json"
        sample = dict(stack="", calls=None, seconds=None, answers=dict.fromkeys(cases))
        if create:
            write(path, sample)
            continue
        rec = read(path)
        require(isinstance(rec, dict) and set(rec) == set(sample), "bad receipt")
        require(type(rec["stack"]) is str and 0 < len(rec["stack"].strip()) <= 120,
                "set stack to model/version/configuration")
        require(type(rec["calls"]) is int and rec["calls"] in (0, 1), "calls must be 0 or 1")
        sec = rec["seconds"]
        require(sec is None or (type(sec) is int and sec >= 0), "bad duration")
        ans = rec["answers"]
        require(isinstance(ans, dict) and set(ans) == set(cases), "keep every task key")
        require(all(v is None or (rec["calls"] and type(v) is int) for v in ans.values()),
                "only integer or null; zero-call receipts must contain only null")
        result[role] = rec
    if not create:
        require(result["X"]["stack"] != result["Y"]["stack"], "use two distinct stacks")
    return result


def prepare(d, seed):
    require(0 <= seed < 2**31, "seed outside [0,2^31)")
    d.mkdir()
    cases = tasks(seed, "cal")
    write(d / "seed.json", seed)
    write(d / "calibration.txt", prompt(cases))
    receipts(d, "cal", cases, create=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selection(d, seed):
    cases = tasks(seed, "cal")
    require((d / "calibration.txt").read_text(encoding="utf8") == prompt(cases),
            "changed calibration")
    rs = receipts(d, "cal", cases)
    hits = {w: {k: sum(rs[w]["answers"][q] == c[1]
                         for q, c in cases.items() if q.endswith(k))
                for k in KINDS} for w in ROLES}
    # Mapping in [S, L] order. Deterministic tie breakers.
    x, y = hits["X"], hits["Y"]
    match = "XY" if x["S"] + y["L"] >= y["S"] + x["L"] else "YX"
    strong = "XY" if sum(x.values()) >= sum(y.values()) else "YX"
    hard = strong if x["S"] + y["S"] <= x["L"] + y["L"] else strong[::-1]
    return dict(seed=seed, hits=hits, match=match, swap=match[::-1], hard=hard,
                inputs={k: digest(d / k) for k in ("cal-X.json", "cal-Y.json", "seed.json")},
                stacks={w: rs[w]["stack"] for w in ROLES})


def lock(d):
    seed = read(d / "seed.json")
    choice = selection(d, seed)
    write(d / "locked.json", choice)
    cases = tasks(seed, "test")
    write(d / "heldout.txt", prompt(cases))
    receipts(d, "test", cases, create=True)
    print("锁定后再发题。请先独立保存 locked.json 摘要", digest(d / "locked.json"))


def score(d):
    seed = read(d / "seed.json")
    policy = selection(d, seed)
    require(policy == read(d / "locked.json"), "changed calibration or routing")
    cases = tasks(seed, "test")
    require((d / "heldout.txt").read_text(encoding="utf8") == prompt(cases), "changed prompt")
    rs = receipts(d, "test", cases)
    require(all(rs[w]["stack"] == policy["stacks"][w] for w in ROLES), "stack drift")
    cal = receipts(d, "cal", tasks(seed, "cal"))
    costs = {w: {stage: {key: rec[key] for key in ("calls", "seconds")}
                 for stage, rec in (("cal", cal[w]), ("test", rs[w]))} for w in ROLES}
    rows = {}
    for q, (_, gold, baseline) in cases.items():
        row = dict(stop=int(baseline == gold))
        for k in ("match", "hard", "swap"):
            w = policy[k][KINDS.index(q[-1])]
            answer = rs[w]["answers"][q]
            row[k] = int((baseline if answer is None else answer) == gold)
            row[k+"_missing"] = int(answer is None)
        rows[q] = row
    summary = {}
    for k in ("match", "hard", "swap", "stop"):
        summary[k] = dict(correct=sum(r[k] for r in rows.values()),
                          rescued=sum(r[k] > r["stop"] for r in rows.values()),
                          lost=sum(r[k] < r["stop"] for r in rows.values()),
                          missing=sum(r.get(k+"_missing", 0) for r in rows.values()))
    compared = {}
    for k in ("hard", "swap", "stop"):
        diffs = [sum(rows[f"T{i}{kind}"]["match"]-rows[f"T{i}{kind}"][k] for kind in KINDS)
                 for i in range(1, N["test"]+1)]
        compared[k] = dict(net=sum(diffs), pair_diffs=diffs)
    return dict(status="PUBLIC_DEVELOPMENT_ONLY", pairs=N["test"], tasks=len(rows),
                route=policy, costs=costs, measurement_slots=2*len(rows),
                policy_slots=len(rows), same_as_hard=policy["match"]==policy["hard"],
                summary=summary, match_minus=compared, by_task=rows,
                receipts={w:digest(d / f"test-{w}.json") for w in ROLES})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["prepare", "lock", "score"])
    p.add_argument("directory", type=Path)
    p.add_argument("--seed", type=int)
    a = p.parse_args()
    if a.action == "prepare":
        if a.seed is None:
            p.error("--seed required")
        prepare(a.directory, a.seed)
    elif a.action == "lock":
        lock(a.directory)
    else:
        print(json.dumps(score(a.directory), indent=2, ensure_ascii=False))
