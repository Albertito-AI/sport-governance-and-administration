"""Compare equal outputs on the supplied synthetic cash-change exercise."""
from copy import deepcopy
import json
from pathlib import Path
import platform
from statistics import median
from time import perf_counter

from cash_frontier import compile_frontier
from reference_agent import read_records, reconcile


def full(packet, deltas):
    # The existing method produces a full brief as well as the requested answer.
    snapshot = deepcopy(packet)
    row = next(r for r in snapshot["cash"] if r["ref"] == "F02")
    initial = int(row["gbp"])
    answers = []
    for delta in deltas:
        row["gbp"] = str(initial + delta)
        result = reconcile(snapshot)
        answers.append((sum(x["eligible_for_human_review"] for x in result["plans"]),
                        tuple(result["lowest_worst_cost_eligible_plans"])))
    return answers


def indexed(packet, deltas):
    model = compile_frontier(packet)
    return [model.outcome(delta) for delta in deltas]


def scan(packet, deltas):
    # A cheaper comparator also caches the fixed packet. Each query scans its limits.
    model = compile_frontier(packet)
    answers = []
    for delta in deltas:
        count = sum(m >= delta for m in model.margins)
        answers.append((count, model.cheapest if count else ()))
    return answers


def many_offers(records, count=1000):
    """Generate distinct synthetic quotations for the same two scenarios."""
    packet = deepcopy(records)
    for key in ("plans", "offers", "signoffs"):
        packet[key] = []
    for i in range(count):
        for key in ("plans", "offers", "signoffs"):
            for original in records[key]:
                if original["plan"] == "B":
                    item = dict(original, plan=f"bid-{i}", ref=f"{original['ref']}-{i}")
                    if key == "plans":
                        item.update(label=f"Bid {i}", base_gbp=str(2500+i))
                    packet[key].append(item)
    return packet


def compare(packet, deltas, rounds=5, stress=False):
    methods = [scan, indexed] if stress else [full, scan, indexed]
    timings = {f.__name__: [] for f in methods}
    if stress:
        # Independent fixture arithmetic. The only eligible minimum costs 2500 + 700.
        # All bids have the same time, access and signature evidence as B.
        expected = [(max(0, min(len(packet["plans"]), 701 - d)), ("bid-0",) if d <= 700 else ())
                    for d in deltas]
        probe = [-1700, -299, 0, 699, 700, 701, 8300]
        if full(packet, probe) != indexed(packet, probe):
            raise AssertionError("Stress packet disagrees with the full comparison")
    else:
        expected = full(packet, deltas)
    for run in range(rounds):
        offset = run % len(methods)
        for method in methods[offset:] + methods[:offset]:
            start = perf_counter()
            actual = method(packet, deltas)
            timings[method.__name__].append(perf_counter() - start)
            if actual != expected:
                raise AssertionError(f"{method.__name__} disagrees with the existing decision rule")
    return {"python": platform.python_version(), "plans": len(packet["plans"]), "queries": len(deltas), "rounds": rounds,
            "median_ms": {k: round(1000 * median(v), 3) for k, v in timings.items()},
            "disagreements": 0}


if __name__ == "__main__":
    records = read_records(Path(__file__).parent / "fixtures")
    deltas = range(-1700, 8301)
    print(json.dumps([compare(records, [100]), compare(records, deltas),
                      compare(many_offers(records), deltas, stress=True)], indent=2))
