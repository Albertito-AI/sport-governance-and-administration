from copy import deepcopy
import csv
import io
import json
from pathlib import Path
from random import Random
import unittest
from unittest.mock import patch

from cash_frontier import compile_frontier, main
from reference_agent import EvidenceError, read_records, reconcile


class CashFrontierTests(unittest.TestCase):
    def setUp(self):
        self.records = read_records(Path(__file__).parent / "fixtures")

    def test_pound_that_removes_the_last_plan(self):
        before = deepcopy(self.records)
        model = compile_frontier(self.records)
        self.assertEqual(model.outcome(100), (1, ("B",)))
        self.assertEqual(model.outcome(101), (0, ()))
        self.assertEqual(model.describe(0)["first_further_whole_pound_increase_losing_all_options"], 101)
        self.assertEqual(model.describe(100)["headroom_over_reserve_gbp"], 0)
        self.assertEqual(model.describe(101)["cash_gap_to_cheapest_gbp"], 1)
        self.assertEqual(model.thresholds[0]["cost_limit_refs"], [["S02", "Q02", "O04"]])
        self.assertEqual(model.thresholds[0]["signed_refs"], ["G04", "G05", "G06"])
        self.assertEqual(self.records, before)

    def test_unreachable_by_releasing_commitments_alone(self):
        self.records["plans"][1]["base_gbp"] = "8000"
        model = compile_frontier(self.records)
        self.assertFalse(model.thresholds[0]["reachable_by_releasing_commitments"])
        self.assertEqual(model.describe(-1700)["cash_gap_to_cheapest_gbp"], 3100)
        self.assertEqual(model.outcome(-1700), (0, ()))

    def test_more_money_cannot_cure_a_hold(self):
        model = compile_frontier(self.records)
        self.assertEqual(model.outcome(-1700), (1, ("B",)))
        holds = model.describe(0)["excluded_regardless_of_cash"]
        self.assertEqual([b["shortfall"] for b in holds[0]["blockers"]], [1, 4])
        self.assertEqual(holds[1]["blockers"], [{"reason": "technical withheld", "ref": "G08"}])
        self.records["signoffs"].remove(self.records["signoffs"][4])
        all_held = compile_frontier(self.records)
        self.assertEqual(all_held.outcome(-1700), (0, ()))
        self.assertIsNone(all_held.describe(0)["cash_gap_to_cheapest_gbp"])
        self.assertIsNone(all_held.held[1]["blockers"][0]["ref"])

    def test_ties_and_release_from_a_deficit(self):
        self.records["signoffs"][7]["status"] = "signed"
        self.records["plans"][2]["base_gbp"] = "3550"
        self.records["cash"][1]["gbp"] = "2200"
        model = compile_frontier(self.records)
        self.assertEqual(model.outcome(-400), (2, ("B", "C")))
        self.assertEqual(model.outcome(-399), (0, ()))
        self.records["plans"][2]["base_gbp"] = "3450"
        revised = compile_frontier(self.records)
        self.assertEqual(revised.outcome(-400), (2, ("C",)))
        self.assertEqual(revised.outcome(-300), (1, ("C",)))

    def test_invalid_changes_and_records(self):
        model = compile_frontier(self.records)
        for value in (-1701, True, 1.5, "100"):
            with self.assertRaises(EvidenceError):
                model.outcome(value)
        self.records["offers"].pop()
        with self.assertRaises(EvidenceError):
            compile_frontier(self.records)

    def test_zero_cost_and_zero_commitments(self):
        self.records["cash"][0]["gbp"] = "500"
        self.records["cash"][1]["gbp"] = "0"
        self.records["plans"][1]["base_gbp"] = "0"
        self.records["offers"][3]["surcharge_gbp"] = "0"
        model = compile_frontier(self.records)
        self.assertEqual(model.outcome(0), (1, ("B",)))
        self.assertEqual(model.outcome(1), (0, ()))

    def test_differential_decisions(self):
        # Recompute the whole packet on each side of every affordability boundary.
        rng = Random(3701)
        for _ in range(64):
            packet = deepcopy(self.records)
            for gate in packet["signoffs"]:
                gate["status"] = rng.choice(["signed"] * 8 + ["withheld", "pending"])
            for offer in packet["offers"]:
                offer.update(surcharge_gbp=str(rng.randrange(1501)),
                             accessible_seats=str(rng.randrange(7, 13)),
                             usable_hours=str(rng.randrange(5, 11)))
            for plan in packet["plans"]:
                plan["base_gbp"] = str(rng.randrange(5501))
            for rows in packet.values():
                rng.shuffle(rows)
            model = compile_frontier(packet)
            deltas = {-1700, -1, 0, 1, 5000}
            for plan in reconcile(packet)["plans"]:
                deltas.update(3900 - plan["worst_cost_gbp"] + step for step in (-1, 0, 1))
            for delta in sorted(d for d in deltas if d >= -1700):
                row = next(r for r in packet["cash"] if r["ref"] == "F02")
                row["gbp"] = str(1700 + delta)
                result = reconcile(packet)
                expected = (sum(r["eligible_for_human_review"] for r in result["plans"]),
                            tuple(result["lowest_worst_cost_eligible_plans"]))
                self.assertEqual(model.outcome(delta), expected)

    def test_cli_distinguishes_escalation_from_bad_inputs(self):
        for value, status in ((100, 0), (101, 1), (-1701, 2)):
            with patch("sys.argv", ["frontier", "--extra", str(value)]), patch("sys.stdout", new_callable=io.StringIO) as stdout:
                self.assertEqual(main(), status)
                self.assertIsInstance(json.loads(stdout.getvalue()), dict)
        with patch("sys.argv", ["frontier"]), patch("sys.stdout", new_callable=io.StringIO), \
                patch("cash_frontier.read_records", side_effect=csv.Error("broken")):
            self.assertEqual(main(), 2)
