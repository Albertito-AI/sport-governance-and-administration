"""Test changes in general commitments on a fixed, synthetic venue packet."""
import argparse
from bisect import bisect_left
import csv
from dataclasses import dataclass
import json
from pathlib import Path

from reference_agent import EvidenceError, read_records, reconcile


@dataclass(frozen=True)
class Frontier:
    """The smallest allowable margin determines when the last option disappears."""
    margins: tuple
    cheapest: tuple
    committed: int
    evidence: tuple
    held: tuple
    thresholds: tuple

    def outcome(self, extra):
        """Count all feasible plans and name every minimax tie."""
        if type(extra) is not int or extra < -self.committed:
            raise EvidenceError("Use whole pounds and keep total commitments non-negative")
        count = len(self.margins) - bisect_left(self.margins, extra)
        return count, self.cheapest if count else ()

    def describe(self, extra):
        count, best = self.outcome(extra)
        last = self.margins[-1] if self.margins else None
        return {
            "extra_commitment_gbp": extra,
            "eligible_for_review": count,
            "lowest_worst_cost_eligible_plans": list(best),
            "headroom_over_reserve_gbp": last - extra if count else None,
            "cash_gap_to_cheapest_gbp": max(0, extra - last) if last is not None else None,
            "first_further_whole_pound_increase_losing_all_options":
                max(0, last - extra + 1) if last is not None else None,
            "cash_and_policy_refs": list(self.evidence),
            "excluded_regardless_of_cash": list(self.held),
            "maximum_extra_commitment_by_plan": list(self.thresholds),
            "authorisation": "For consultation only. No spending or participant decision is authorised.",
        }


def compile_frontier(records):
    """Reconcile once. Only the total already committed may subsequently vary."""
    report = reconcile(records)
    policy = report["policy"]
    margins, held, thresholds = [], [], []
    for plan in report["plans"]:
        blockers = []
        for role, gate in plan["gates"].items():
            if gate["status"] != "signed":
                blockers.append({"reason": role + " " + gate["status"], "ref": gate["ref"]})
        for item in plan["scenarios"]:
            for field, rule in (("usable_hours", "minimum_block_hours"),
                                ("accessible_seats", "minimum_accessible_seats")):
                if item[field] < policy[rule]:
                    blockers.append({"reason": field, "scenario": item["scenario"],
                                     "shortfall": policy[rule] - item[field],
                                     "policy_ref": report["policy_evidence"][rule],
                                     "refs": item["evidence"]})
        if blockers:
            held.append({"plan": plan["plan"], "blockers": blockers})
        else:
            margin = report["spendable_general_gbp"] - plan["worst_cost_gbp"]
            margins.append((margin, plan["plan"]))
            thresholds.append({
                "plan": plan["plan"], "ceiling_gbp": margin,
                "reachable_by_releasing_commitments": margin >= -report["cash_gbp"]["general_committed"],
                "cost_limit_refs": [item["evidence"] for item in plan["scenarios"]
                                    if item["total_gbp"] == plan["worst_cost_gbp"]],
                "signed_refs": [gate["ref"] for gate in plan["gates"].values()],
            })
    margins.sort()
    cheapest = tuple(p for margin, p in margins if margin == margins[-1][0])
    frontier = Frontier(tuple(m for m, _ in margins), cheapest,
                        report["cash_gbp"]["general_committed"],
                        tuple(sorted(report["cash_and_policy_evidence"])), tuple(held), tuple(thresholds))
    # Prevent a future rule change from silently contradicting the opening result.
    expected = (sum(p["eligible_for_human_review"] for p in report["plans"]),
                tuple(report["lowest_worst_cost_eligible_plans"]))
    if frontier.outcome(0) != expected:
        raise EvidenceError("The cash model disagrees with the current decision rules")
    return frontier


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=Path(__file__).parent / "fixtures")
    parser.add_argument("--extra", type=int, default=0, metavar="GBP",
                        help="whole pounds of new commitments, or a negative change for a release")
    args = parser.parse_args()
    try:
        frontier = compile_frontier(read_records(args.fixtures))
        result = frontier.describe(args.extra)
        output = json.dumps(result, indent=2)
    except (ValueError, OSError, csv.Error) as exc:
        print(json.dumps({"status": "escalate: evidence incomplete", "detail": str(exc)}))
        return 2
    print(output)
    return 0 if result["eligible_for_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
