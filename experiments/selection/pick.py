"""Offline selection exercise. Python 3.10+, standard library, no model calls."""

import argparse
import hashlib
import json
import random
from pathlib import Path

VERSION = "selection-v1"
CONDITIONS = ("plain", "reverse", "evidence", "evidence_reverse")


def digest(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def schedule(jobs, wrong=False):
    """Replay nonpreemptive, deterministic list scheduling with two workers."""
    clock, completed, running, trace = 0, set(), {}, []
    while len(completed) < len(jobs):
        for worker, (task, finish) in list(running.items()):
            if finish == clock:
                completed.add(task)
                del running[worker]
        for worker in (0, 1):
            if worker in running:
                continue
            occupied = {task for task, _ in running.values()}
            ready = [
                i
                for i, (_, _, deps) in enumerate(jobs)
                if i not in completed | occupied and set(deps) <= completed
            ]
            if ready:
                task = max(ready) if wrong else min(ready)
                finish = clock + jobs[task][worker]
                running[worker] = (task, finish)
                trace.append(
                    f"{clock} 时 {('甲', '乙')[worker]} 接 J{task:02}，{finish} 时完成"
                )
        if running:
            clock = min(end for _, end in running.values())
        elif len(completed) < len(jobs):
            raise ValueError("cyclic dependencies")
    return clock, trace


def build(seed):
    if type(seed) is not int or not 1 <= seed <= 10**8:
        raise ValueError("invalid seed")
    rng = random.Random(f"{VERSION}:{seed}")
    for _ in range(2000):
        jobs = [
            (
                rng.randint(2, 12),
                rng.randint(2, 12),
                sorted(rng.sample(range(i), min(i, rng.choice([0, 1, 1, 2, 3])))),
            )
            for i in range(18)
        ]
        gold, trace = schedule(jobs)
        foil, _ = schedule(jobs, True)
        if 1 <= abs(gold - foil) <= 4:
            break
    else:
        raise ValueError("no suitable pair")
    candidates = [gold, foil]
    random.Random(f"order:{seed}").shuffle(candidates)
    cases = []
    for name in CONDITIONS:
        rev = name in ("reverse", "evidence_reverse")
        values = candidates[::-1] if rev else candidates[:]
        prompt = [
            "两名执行者甲、乙从时刻 0 开始处理任务，各自一次只能做一件，不可中断。",
            "到每次完工时先同时结清所有刚完成的任务。起始时及每次结清后，按甲、乙顺序给空闲者派活。",
            "只考虑尚未领取且前置条件全部完成的任务，始终取编号最小的一项，立即开工。无任务可领就等到下一次完工。",
            "表格每行依次是任务、甲用时、乙用时、依赖（- 表示无）。时间单位为分钟。",
        ]
        for i, (a, b, deps) in enumerate(jobs):
            parents = ",".join(f"J{x:02}" for x in deps) or "-"
            prompt.append(f"J{i:02} {a} {b} {parents}")
        if name.startswith("evidence"):
            prompt.extend(["核对过的前六次派单如下。"] + trace[:6])
        prompt.extend(
            [
                "所有任务完成时是第几分钟？两份匿名答案中恰有一份正确。",
                f"A = {values[0]} 分钟，B = {values[1]} 分钟。",
                "不要使用工具或外部资料。只提交 A 或 B。",
            ]
        )
        cases.append((name, values, "\n".join(prompt) + "\n"))
    rng.shuffle(cases)
    return gold, candidates, {f"p{i}": c for i, c in enumerate(cases, 1)}


def write(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def prepare(seed, folder):
    _, _, cases = build(seed)
    folder.mkdir(parents=True, exist_ok=False)
    rows = {}
    for name, (_, _, text) in cases.items():
        (folder / (name + ".txt")).write_text(text, encoding="utf-8")
        rows[name] = {
            "choice": "",
            "seconds": None,
            "input_tokens": None,
            "output_tokens": None,
        }
    write(
        folder / "responses.json",
        {
            "version": VERSION,
            "seed": seed,
            "receiver": "",
            "setup_seconds": None,
            "review_seconds": None,
            "rows": rows,
        },
    )


def read(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("duplicate key")
        return dict(pairs)

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def verified(folder):
    data = read(folder / "responses.json")
    if set(data) != {
        "version",
        "seed",
        "receiver",
        "setup_seconds",
        "review_seconds",
        "rows",
    }:
        raise ValueError("unexpected fields")
    if (
        data["version"] != VERSION
        or not isinstance(data["receiver"], str)
        or not data["receiver"].strip()
    ):
        raise ValueError("specify receiver and correct version")
    gold, direct, cases = build(data["seed"])
    if not isinstance(data["rows"], dict) or data["rows"].keys() != cases.keys():
        raise ValueError("all four conditions required")
    resources = [data["setup_seconds"], data["review_seconds"]]
    for name, row in data["rows"].items():
        if set(row) != {"choice", "seconds", "input_tokens", "output_tokens"} or row[
            "choice"
        ] not in ("A", "B", "invalid", "timeout", "skipped"):
            raise ValueError(f"invalid or missing response: {name}")
        resources.extend(row[k] for k in row if k != "choice")
        if (folder / (name + ".txt")).read_text(encoding="utf-8") != cases[name][2]:
            raise ValueError("changed prompt")
    if any(x is not None and (type(x) is not int or x < 0) for x in resources):
        raise ValueError("resource fields require nonnegative integer or null")
    receipt = {
        "data_sha256": digest(data),
        "prompts_sha256": digest({k: v[2] for k, v in cases.items()}),
    }
    return data, gold, direct, cases, receipt


def lock(folder):
    receipt = verified(folder)[-1]
    write(folder / "lock.json", receipt)
    return receipt


def score(folder):
    receipt = read(folder / "lock.json")
    data, gold, direct, cases, expected = verified(folder)
    if receipt != expected:
        raise ValueError("changed after lock")
    baseline = int(direct[0] == gold)
    rows = {}
    for name, (condition, values, prompt) in cases.items():
        row = data["rows"][name]
        valid = row["choice"] in ("A", "B")
        selected = values["AB".index(row["choice"])] if valid else direct[0]
        correct = int(selected == gold)
        rows[condition] = dict(
            slot=name,
            **row,
            selected=selected,
            valid=valid,
            prompt_bytes=len(prompt.encode()),
            correct=correct,
            rescued=max(0, correct - baseline),
            lost=max(0, baseline - correct),
            net=correct - baseline,
        )

    def flip(left, right):
        a, b = rows[left], rows[right]
        return (a["selected"] != b["selected"]) if a["valid"] and b["valid"] else None

    return {
        "version": VERSION,
        "case": data["seed"],
        "cases": 1,
        "receiver": data["receiver"],
        "receipt": receipt,
        "direct": direct[0],
        "direct_correct": baseline,
        "other_correct": 1 - baseline,
        "reference": gold,
        "setup_seconds": data["setup_seconds"],
        "review_seconds": data["review_seconds"],
        "attempted": sum(row["choice"] != "skipped" for row in rows.values()),
        "rows": rows,
        "flip_plain": flip("plain", "reverse"),
        "flip_evidence": flip("evidence", "evidence_reverse"),
        "evidence_delta": (
            rows["evidence"]["correct"]
            + rows["evidence_reverse"]["correct"]
            - rows["plain"]["correct"]
            - rows["reverse"]["correct"]
        )
        / 2,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ["prepare", "lock", "score"]:
        sub = commands.add_parser(cmd)
        if cmd == "prepare":
            sub.add_argument("seed", type=int)
        sub.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.seed, args.folder)
        else:
            print(
                json.dumps(
                    lock(args.folder) if args.command == "lock" else score(args.folder),
                    indent=2,
                    ensure_ascii=False,
                )
            )
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
