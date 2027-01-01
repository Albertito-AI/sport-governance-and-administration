import csv
import io
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from reference_agent import EvidenceError, main, read_records, reconcile


class DisruptedFixtureTests(unittest.TestCase):
    def setUp(self):
        self.records = read_records(Path(__file__).parent / "fixtures")

    def amend(self, table, ref, field, value):
        row = next(row for row in self.records[table] if row["ref"] == ref)
        row[field] = value

    def test_hand_calculation_and_provenance(self):
        report = reconcile(self.records)
        self.assertEqual(report["spendable_general_gbp"], 3900)
        self.assertEqual(report["lowest_worst_cost_eligible_plans"], ["B"])
        by_plan = {row["plan"]: row for row in report["plans"]}
        self.assertEqual([by_plan[k]["worst_cost_gbp"] for k in "ABC"], [2900, 3800, 3700])
        late_b = next(row for row in by_plan["B"]["scenarios"] if row["scenario"] == "late")
        self.assertEqual((late_b["total_gbp"], late_b["spendable_balance_gbp"]), (3800, 100))
        self.assertEqual(late_b["evidence"], ["S02", "Q02", "O04"])
        self.assertEqual(by_plan["A"]["exceptions"], ["late: usable block 5 h", "late: accessible seats 4"])
        self.assertEqual(by_plan["C"]["exceptions"], ["technical sign-off withheld"])

    def test_board_brief_traces_funding_and_policy_and_names_referred_plan(self):
        report = reconcile(self.records)
        brief = " ".join(report["draft_board_brief"])
        self.assertIn("Exclude restricted cash of GBP 4,200 (F03) and receivables of GBP 1,500 (F04)", brief)
        self.assertIn("6 usable hours (P02) and 8 accessible seats (P03)", brief)
        self.assertIn("Plan B (Covered arena)", brief)
        self.assertIn("GBP 100 remains above the reserve", brief)
        self.assertEqual(report["policy_evidence"]["minimum_general_reserve_gbp"], "P01")

    def test_revised_thresholds_and_multiple_receipts_follow_their_evidence(self):
        self.records["cash"].append({"ref": "F05", "kind": "general_cleared", "gbp": "20"})
        self.amend("policy", "P02", "value", "8")
        self.amend("policy", "P02", "ref", "R12")
        self.records["policy"].reverse()
        report = reconcile(self.records)
        brief = " ".join(report["draft_board_brief"])
        self.assertIn("GBP 6,120 (F01, F05)", brief)
        self.assertIn("8 usable hours (R12)", brief)
        self.assertEqual(report["policy_evidence"]["minimum_block_hours"], "R12")
        self.assertEqual(report["lowest_worst_cost_eligible_plans"], [])

    def test_shortfall_before_booking_is_distinguished_from_spendable_funds(self):
        self.amend("cash", "F02", "gbp", "5700")
        report = reconcile(self.records)
        self.assertEqual(report["spendable_general_gbp"], -100)
        brief = " ".join(report["draft_board_brief"])
        self.assertIn("shortfall of GBP 100 before any new commitment", brief)
        self.assertNotIn("remains available", brief)
        self.assertEqual(report["lowest_worst_cost_eligible_plans"], [])

    def test_restricted_cash_and_promised_money_cannot_rescue_a_shortfall(self):
        self.amend("cash", "F02", "gbp", "1801")
        self.amend("cash", "F03", "gbp", "14200")
        self.amend("cash", "F04", "gbp", "20000")
        report = reconcile(self.records)
        self.assertEqual(report["spendable_general_gbp"], 3799)
        self.assertEqual(report["lowest_worst_cost_eligible_plans"], [])

    def test_equality_at_cash_boundary(self):
        self.amend("cash", "F02", "gbp", "1800")
        self.assertEqual(reconcile(self.records)["lowest_worst_cost_eligible_plans"], ["B"])

    def test_signed_amendment_exposes_lower_cost_alternative(self):
        self.amend("signoffs", "G08", "status", "signed")
        self.assertEqual(reconcile(self.records)["lowest_worst_cost_eligible_plans"], ["C"])

    def test_tied_plans_are_referred_together(self):
        self.amend("signoffs", "G08", "status", "signed")
        self.amend("offers", "O06", "surcharge_gbp", "350")
        report = reconcile(self.records)
        self.assertEqual(report["lowest_worst_cost_eligible_plans"], ["B", "C"])
        self.assertIn("Refer plans B and C", report["draft_board_brief"][-1])
        self.assertIn("GBP 100 remains above the reserve", report["draft_board_brief"][-1])

    def test_missing_sign_off_cannot_be_treated_as_favourable(self):
        self.records["signoffs"] = [row for row in self.records["signoffs"] if row["ref"] != "G04"]
        report = reconcile(self.records)
        self.assertEqual(report["lowest_worst_cost_eligible_plans"], [])
        self.assertIn("medical sign-off missing", report["plans"][1]["exceptions"])

    def test_unpriced_scenario_stops_the_comparison(self):
        self.records["offers"].pop()
        with self.assertRaisesRegex(EvidenceError, "every specified scenario"):
            reconcile(self.records)

    def test_an_unrecognised_pair_cannot_replace_a_missing_offer(self):
        original = self.records["offers"][-1]
        for field in ("plan", "scenario"):
            with self.subTest(field=field):
                self.records["offers"][-1] = {**original, field: "unknown"}
                with self.assertRaisesRegex(EvidenceError, "every specified scenario"):
                    reconcile(self.records)

    def test_duplicate_offer_cannot_replace_a_missing_pair(self):
        self.amend("offers", "O06", "scenario", "on_time")
        with self.assertRaisesRegex(EvidenceError, "Duplicate plan, scenario"):
            reconcile(self.records)

    def test_unknown_plan_or_role_cannot_sign_off(self):
        original = self.records["signoffs"][0]
        for field in ("plan", "role"):
            with self.subTest(field=field):
                self.records["signoffs"][0] = {**original, field: "unknown"}
                with self.assertRaisesRegex(EvidenceError, "unrecognised plan or role"):
                    reconcile(self.records)

    def test_padded_references_cannot_count_the_same_receipt_twice(self):
        duplicate = self.records["cash"][0].copy()
        self.records["cash"].append(duplicate)
        for ref in (" F01", "F01 ", "\tF01", "F01\u00a0"):
            with self.subTest(ref=ref):
                duplicate["ref"] = ref
                with self.assertRaisesRegex(EvidenceError, "evidence reference"):
                    reconcile(self.records)

    def test_duplicate_source_references_stop_the_comparison(self):
        self.records["offers"][1]["ref"] = "F01"
        with self.assertRaisesRegex(EvidenceError, "Duplicate evidence"):
            reconcile(self.records)

    def test_negative_cost_is_escalated(self):
        self.amend("offers", "O03", "surcharge_gbp", "-15")
        with self.assertRaisesRegex(EvidenceError, "non-negative"):
            reconcile(self.records)

    def test_csv_extra_text_after_a_closing_quote_cannot_inflate_funds(self):
        with tempfile.TemporaryDirectory() as folder:
            fixtures = Path(folder) / "fixtures"
            shutil.copytree(Path(__file__).parent / "fixtures", fixtures)
            cash = fixtures / "cash.csv"
            text = cash.read_text(encoding="utf-8").replace("6100", '"61"00')
            cash.write_text(text, encoding="utf-8")
            with self.assertRaises(csv.Error):
                read_records(fixtures)
            self.assert_escalation(fixtures)

    def assert_escalation(self, fixtures):
        with patch("sys.argv", ["reference_agent.py", "--fixtures", str(fixtures)]), \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(main(), 2)
            self.assertEqual(json.loads(output.getvalue())["status"], "escalate: evidence incomplete")

    def test_invalid_utf8_returns_the_documented_escalation(self):
        with tempfile.TemporaryDirectory() as folder:
            fixtures = Path(folder) / "fixtures"
            shutil.copytree(Path(__file__).parent / "fixtures", fixtures)
            (fixtures / "plans.csv").write_bytes(b"\xff")
            self.assert_escalation(fixtures)

    def test_a_valid_quoted_label_with_a_comma_and_line_break_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            fixtures = Path(folder) / "fixtures"
            shutil.copytree(Path(__file__).parent / "fixtures", fixtures)
            plans = fixtures / "plans.csv"
            text = plans.read_text(encoding="utf-8").replace("Covered arena", '"Covered,\ncentral arena"')
            plans.write_text(text, encoding="utf-8")
            report = reconcile(read_records(fixtures))
            self.assertEqual(report["plans"][1]["label"], "Covered,\ncentral arena")
            self.assertEqual(report["lowest_worst_cost_eligible_plans"], ["B"])

    def test_only_text_fields_and_unpadded_plan_and_scenario_ids_are_comparable(self):
        for table, field, replacement in (("offers", "usable_hours", 8), ("plans", "plan", " A"),
                                          ("scenarios", "scenario", "late "), ("offers", "plan", "A ")):
            with self.subTest(table=table, field=field):
                with patch.dict(self.records[table][0], {field: replacement}):
                    with self.assertRaises(EvidenceError):
                        reconcile(self.records)

    def test_inputs_are_unchanged_after_run(self):
        import copy
        snapshot = copy.deepcopy(self.records)
        self.assertEqual(reconcile(self.records), reconcile(self.records))
        self.assertEqual(self.records, snapshot)


if __name__ == "__main__":
    unittest.main()
