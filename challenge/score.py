"""Useful Burn / Dispatch 01. Offline scoring of data only. Python 3.10+."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

TASKS, WORKERS, SCENARIOS = 60, 24, 64
MAX_CALLS, MAX_MINUTES = 48, 90


def noise(*values):
    raw = "/".join(map(str, values)).encode()
    return int.from_bytes(sha256(raw).digest()[:4], "big") % 100


def minutes(i, j):
    return 1 + (3 * i + 5 * j + i * j) % 4


def candidate(i, j, s):
    skill = 50 if j < 0 else 35 + 5 * (j % 5) + 29 * (j % 4 == i % 4)
    family = -1 if j < 0 else j // 6
    difficulty = 20 + noise("task", i) * 3 // 5
    gap = (
        skill
        - difficulty
        + noise("shared", i, family, s)
        - 50
        + noise("individual", i, j, s) // 2
        - 25
    )
    return gap + noise("noise", i, j, s) - 50, -j, int(gap >= 0)


@lru_cache(None)
def trials(i, j):
    return tuple(candidate(i, j, s) for s in range(SCENARIOS))


@lru_cache(None)
def mask(i, workers):
    columns = [trials(i, j) for j in (-1,) + workers]
    return sum(max(c)[2] << s for s, c in enumerate(zip(*columns)))


def check(plan):
    if not isinstance(plan, list) or len(plan) > MAX_CALLS:
        raise ValueError("expected at most 48 pairs")
    if not all(
        type(p) in (list, tuple)
        and len(p) == 2
        and all(type(k) == int for k in p)
        and 0 <= p[0] < TASKS
        and 0 <= p[1] < WORKERS
        for p in plan
    ):
        raise ValueError("invalid [task,agent] pair")
    if len(set(map(tuple, plan))) != len(plan):
        raise ValueError("duplicate assignment")
    if max(Counter(i for i, j in plan).values(), default=0) > 2:
        raise ValueError("over two calls on a task")
    if max(Counter(j for i, j in plan).values(), default=0) > 3:
        raise ValueError("over three calls per worker")
    if sum(minutes(*p) for p in plan) > MAX_MINUTES:
        raise ValueError("over 90 minutes")


def score(plan):
    check(plan)
    v = dict(
        calls=len(plan),
        review_minutes=sum(minutes(*p) for p in plan),
        stop=0,
        rescued=0,
        lost=0,
    )
    for i in range(TASKS):
        old = mask(i, ())
        new = mask(i, tuple(sorted(j for task, j in plan if task == i)))
        v["stop"] += old.bit_count()
        v["rescued"] += (new & ~old).bit_count()
        v["lost"] += (old & ~new).bit_count()
    v["total"] = v["stop"] + v["rescued"] - v["lost"]
    return v


def greedy():
    """One step at a time, by net extra completions per minute."""
    plan = []
    while len(plan) < MAX_CALLS:
        jobs = Counter(j for i, j in plan)
        left = MAX_MINUTES - sum(minutes(*p) for p in plan)
        best = None
        for i in range(TASKS):
            cur = tuple(j for k, j in plan if k == i)
            if len(cur) == 2:
                continue
            for j in range(WORKERS):
                m = minutes(i, j)
                if j in cur or jobs[j] >= 3 or m > left:
                    continue
                gain = (
                    mask(i, tuple(sorted(cur + (j,)))).bit_count()
                    - mask(i, cur).bit_count()
                )
                if gain > 0:
                    key = Fraction(gain, m), gain, -i, -j
                    if best is None or key > best:
                        best = key
        if best is None:
            break
        plan.append((-best[2], -best[3]))
    return sorted(plan)


def baseline():
    """Improve the greedy dispatch by the best feasible one-slot change."""
    plan = greedy()
    while True:
        current = score(plan)["total"]
        best = current
        next_plan = None
        for removed in [None] + plan:
            rest = [p for p in plan if p != removed]
            counts = Counter(j for i, j in rest)
            left = MAX_MINUTES - sum(minutes(*p) for p in rest)
            base = score(rest)["total"]
            if base > best:
                best, next_plan = base, rest
            if len(rest) >= MAX_CALLS:
                continue
            for i in range(TASKS):
                cur = tuple(j for k, j in rest if k == i)
                if len(cur) == 2:
                    continue
                old = mask(i, cur).bit_count()
                for j in range(WORKERS):
                    if j in cur or counts[j] >= 3 or minutes(i, j) > left:
                        continue
                    val = base + mask(i, tuple(sorted(cur + (j,)))).bit_count() - old
                    if val > best:
                        best, next_plan = val, sorted(rest + [(i, j)])
        if next_plan is None:
            return plan
        plan = next_plan


def read(path):
    with path.open("rb") as f:
        data = f.read(16385)
    if len(data) > 16384:
        raise ValueError("file too large")
    return json.loads(data)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("plan", nargs="?", type=Path)
    ap.add_argument("--emit-baseline", action="store_true")
    a = ap.parse_args()
    try:
        if a.emit_baseline:
            print(json.dumps(baseline()))
        else:
            print(json.dumps(score(read(a.plan) if a.plan else baseline()), indent=2))
    except (OSError, ValueError, RecursionError) as err:
        ap.error(str(err))
