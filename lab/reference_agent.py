"""Reconcile a synthetic event file and draft an advisory brief. No network or writes."""
import argparse
import csv
import json
from pathlib import Path

HEADERS = {
    "cash": ("ref", "kind", "gbp"),
    "policy": ("ref", "rule", "value"),
    "plans": ("ref", "plan", "label", "base_gbp"),
    "scenarios": ("ref", "scenario", "label"),
    "offers": ("ref", "plan", "scenario", "surcharge_gbp", "usable_hours", "accessible_seats"),
    "signoffs": ("ref", "plan", "role", "status"),
}
CASH_KINDS = {"general_cleared", "general_committed", "restricted_cleared", "general_receivable"}
RULES = {"minimum_general_reserve_gbp", "minimum_block_hours", "minimum_accessible_seats"}
REQUIRED_ROLES = ("medical", "technical", "access")


class EvidenceError(ValueError):
    """The records cannot support a comparable result."""


def read_records(directory):
    records = {}
    for table, columns in HEADERS.items():
        with (directory / (table + ".csv")).open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if tuple(reader.fieldnames or ()) != columns:
                raise EvidenceError(f"{table}: unexpected columns")
            records[table] = list(reader)
    return records


def index(rows, *fields):
    result = {}
    for row in rows:
        key = tuple(row[field] for field in fields)
        if key in result:
            raise EvidenceError(f"Duplicate {', '.join(fields)}: {', '.join(key)}")
        result[key] = row
    return result


def number(row, key):
    value = row[key]
    if not value.isascii() or not value.isdigit():
        raise EvidenceError(f"{row['ref']}: {key} must be a non-negative whole number")
    try:
        return int(value)
    except ValueError as error:
        raise EvidenceError(f"{row['ref']}: {key} exceeds the supported integer range") from error


def reconcile(records):
    """A fixed policy compares complete packets and never grants approval."""
    refs = set()
    for table, columns in HEADERS.items():
        for row in records[table]:
            if set(row) != set(columns) or any(not isinstance(value, str) or not value.strip() for value in row.values()):
                raise EvidenceError(f"{table}: incomplete record")
            if row["ref"] != row["ref"].strip():
                raise EvidenceError(f"{table}: evidence reference has leading or trailing whitespace")
            for field in ("plan", "scenario"):
                if field in row and row[field] != row[field].strip():
                    raise EvidenceError(f"{table}: {field} has leading or trailing whitespace")
            if row["ref"] in refs:
                raise EvidenceError(f"Duplicate evidence reference: {row['ref']}")
            refs.add(row["ref"])

    cash_totals = {kind: 0 for kind in CASH_KINDS}
    cash_rows = records["cash"]
    if {row["kind"] for row in cash_rows} != CASH_KINDS:
        raise EvidenceError("The cash snapshot requires all four categories, including explicit zeros")
    for row in cash_rows:
        cash_totals[row["kind"]] += number(row, "gbp")

    policy_rows = index(records["policy"], "rule")
    if {key[0] for key in policy_rows} != RULES:
        raise EvidenceError("The policy packet is incomplete or contains an unknown rule")
    policy = {rule: number(row, "value") for (rule,), row in policy_rows.items()}
    spendable = (cash_totals["general_cleared"] - cash_totals["general_committed"]
                 - policy["minimum_general_reserve_gbp"])

    plans = index(records["plans"], "plan")
    scenarios = index(records["scenarios"], "scenario")
    offers = index(records["offers"], "plan", "scenario")
    signoffs = index(records["signoffs"], "plan", "role")
    if not plans or not scenarios:
        raise EvidenceError("At least one plan and one disruption scenario are required")
    # index() has already established that each pair is unique. Check the
    # count and membership without allocating every possible pair.
    if len(offers) != len(plans) * len(scenarios) or any(
        (p,) not in plans or (s,) not in scenarios for p, s in offers
    ):
        raise EvidenceError("Each plan needs an offer for every specified scenario")
    if any((p,) not in plans or role not in REQUIRED_ROLES for p, role in signoffs):
        raise EvidenceError("The sign-off register contains an unrecognised plan or role")
    if any(row["status"] not in {"signed", "withheld", "pending"} for row in signoffs.values()):
        raise EvidenceError("Unrecognised sign-off status")

    results = []
    ordered_scenarios = sorted(scenarios.items())
    for (plan,), terms in sorted(plans.items()):
        gates = {}
        blockers = []
        for role in REQUIRED_ROLES:
            gate = signoffs.get((plan, role))
            status = gate["status"] if gate else "missing"
            gates[role] = {"status": status, "ref": gate["ref"] if gate else None}
            if status != "signed":
                blockers.append(f"{role} sign-off {status}")
        scenarios_for_plan = []
        base = number(terms, "base_gbp")
        for (scenario,), scenario_record in ordered_scenarios:
            offer = offers[plan, scenario]
            total = base + number(offer, "surcharge_gbp")
            available_hours = number(offer, "usable_hours")
            seats = number(offer, "accessible_seats")
            reasons = []
            if total > spendable:
                reasons.append(f"cash shortfall GBP {total - spendable}")
            if available_hours < policy["minimum_block_hours"]:
                reasons.append(f"usable block {available_hours} h")
            if seats < policy["minimum_accessible_seats"]:
                reasons.append(f"accessible seats {seats}")
            blockers.extend(f"{scenario}: {reason}" for reason in reasons)
            scenarios_for_plan.append({"scenario": scenario, "total_gbp": total,
                                       "spendable_balance_gbp": spendable - total,
                                       "usable_hours": available_hours, "accessible_seats": seats,
                                       "evidence": [scenario_record["ref"], terms["ref"], offer["ref"]],
                                       "exceptions": reasons})
        results.append({"plan": plan, "label": terms["label"], "gates": gates,
                        "scenarios": scenarios_for_plan, "exceptions": blockers,
                        "eligible_for_human_review": not blockers,
                        "worst_cost_gbp": max(entry["total_gbp"] for entry in scenarios_for_plan)})
    eligible = [row for row in results if row["eligible_for_human_review"]]
    least_cost = min((row["worst_cost_gbp"] for row in eligible), default=None)
    shortlist = [row["plan"] for row in eligible if row["worst_cost_gbp"] == least_cost]
    cash_refs = [row["ref"] for row in cash_rows + records["policy"]]
    policy_refs = {rule: row["ref"] for (rule,), row in policy_rows.items()}

    def funding(kind):
        references = sorted(row["ref"] for row in cash_rows if row["kind"] == kind)
        return f"GBP {cash_totals[kind]:,} ({', '.join(references)})"

    hours = policy["minimum_block_hours"]
    seats = policy["minimum_accessible_seats"]
    balance = (f"GBP {spendable:,} remains available" if spendable >= 0
               else f"there is a shortfall of GBP {-spendable:,} before any new commitment")
    draft = [
        f"From cleared general cash of {funding('general_cleared')}, deduct commitments of "
        f"{funding('general_committed')} and the reserve of GBP {policy['minimum_general_reserve_gbp']:,} "
        f"({policy_refs['minimum_general_reserve_gbp']}). After these deductions, {balance}.",
        f"Exclude restricted cash of {funding('restricted_cleared')} and receivables of "
        f"{funding('general_receivable')}.",
        f"Every scenario requires at least {hours} usable {'hour' if hours == 1 else 'hours'} "
        f"({policy_refs['minimum_block_hours']}) and {seats} accessible {'seat' if seats == 1 else 'seats'} "
        f"({policy_refs['minimum_accessible_seats']}).",
    ]
    for row in results:
        cited = sorted({ref for item in row["scenarios"] for ref in item["evidence"]}
                       | {gate["ref"] for gate in row["gates"].values() if gate["ref"]})
        finding = ", ".join(row["exceptions"]) or "all three sign-offs and the quoted resource constraints are satisfied"
        draft.append(f"Plan {row['plan']} ({row['label']}) has a maximum cost of GBP {row['worst_cost_gbp']:,}. "
                     f"The review records {finding} ({', '.join(cited)}).")
    if shortlist:
        candidates = ("plan " + shortlist[0] if len(shortlist) == 1
                      else "plans " + ", ".join(shortlist[:-1]) + " and " + shortlist[-1])
        draft.append(f"Refer {candidates} to the duty director for consultation and decision. "
                     f"At the highest quoted cost for each shortlisted plan, "
                     f"GBP {spendable - least_cost:,} remains above the reserve.")
    else:
        draft.append("Refer the failed conditions to the duty director for a fresh offer or postponement.")
    return {
        "status": "brief for duty director" if shortlist else "escalate: no feasible plan",
        "authorisation": "No spending, entry or participant decision has been authorised.",
        "cash_gbp": dict(sorted(cash_totals.items())), "spendable_general_gbp": spendable,
        "policy": dict(sorted(policy.items())),
        "cash_and_policy_evidence": cash_refs, "policy_evidence": dict(sorted(policy_refs.items())),
        "plans": results, "lowest_worst_cost_eligible_plans": shortlist,
        "draft_board_brief": draft,
        "next_decision": "Duty director records consultation, reasons, dissent and the review route.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=Path(__file__).parent / "fixtures")
    args = parser.parse_args()
    try:
        result = reconcile(read_records(args.fixtures))
    except (EvidenceError, OSError, csv.Error, UnicodeError) as exc:
        print(json.dumps({"status": "escalate: evidence incomplete", "detail": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["lowest_worst_cost_eligible_plans"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
