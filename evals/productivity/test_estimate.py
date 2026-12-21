import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills/productivity/estimate"
sys.path.insert(0, str(SKILL / "scripts"))
import estimate


class EstimateTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((SKILL / "examples/triage.json").read_text())
        self.task = self.case["activities"][0]
        self.baseline = json.loads((SKILL / "references/model.md").read_text().split("```json")[1].split("```")[0])

    def test_productivity_package(self):
        plugin = SKILL.parents[2] / "plugins/anotherbuginthecode/skills/estimate"
        def contents(root):
            return {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(contents(SKILL), contents(plugin))
        for doc in plugin.rglob("*.md"):
            for ref in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                self.assertTrue((doc.parent / ref).is_file(), ref)
        cases = json.loads(Path(__file__).with_name("scenarios.json").read_text())
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        for case in cases:
            self.assertTrue((SKILL.parent / case["skill"] / "SKILL.md").is_file())

    def test_funnel_and_break_even(self):
        self.case["operating_days"] = 20
        out = estimate.project(self.case)
        row = out["activities"]["Triage"]
        self.assertEqual((row["volume"], row["eligible"], row["attempted"], row["successful"]),
                         (7200, 5760, 3240, 2916))
        self.assertAlmostEqual(row["effective_rate"], 0.405)
        # A success replaces ten minutes of fallback, worth EUR 1.25 in realized cash.
        threshold = row["break_even"]
        self.assertEqual(threshold["min_successes"], 2432)
        self.assertAlmostEqual(threshold["min_rate"], 2431.2 / 3240)
        self.assertEqual(threshold["per_day"], 25)
        self.assertFalse(threshold["daily_reachable"])  # only 18 attempts/day in month two
        self.assertTrue(threshold["reachable"])
        self.assertAlmostEqual(out["total"]["break_even_adoption"], 1500 / 2808)
        self.assertTrue(out["total"]["break_even_reachable"])
        self.assertAlmostEqual(out["total"]["payback_months_at_final_rate"], 1000 / 368)
        self.task["exception_rate"] = 1 - threshold["min_rate"]
        self.assertAlmostEqual(estimate.project(self.case)["total"]["net_cash"], 0)

    def test_break_even_infeasible_or_not_identifiable(self):
        self.case["finance"]["one_off"] = 50000
        report = estimate.project(self.case)
        item = report["activities"]["Triage"]
        self.assertFalse(report["total"]["break_even_reachable"])
        self.assertGreater(report["total"]["break_even_adoption"], 1)
        self.assertFalse(item["break_even"]["reachable"])
        self.task["cash_share"] = 0
        self.assertIsNone(estimate.project(self.case)["activities"]["Triage"]["break_even"])
        self.assertIsNone(estimate.project(self.case)["total"]["break_even_adoption"])

    def test_fee_savings_alone_cover_fixed_costs(self):
        self.case.update(months=1, operating_days=20, ramp=1, adoption=1,
                         finance=dict(one_off=0, monthly=30))
        self.task.update(volume=30, eligible=1, exception_rate=0, success_minutes=0, exception_minutes=10,
                         hourly_cost=25, cash_share=1, before_fee=1, after_fee=0)
        threshold = estimate.project(self.case)["activities"]["Triage"]["break_even"]
        self.assertEqual(threshold["min_successes"], 0)
        self.assertEqual(threshold["per_day"], 0)
        self.assertTrue(threshold["daily_reachable"])
        self.task["exception_rate"] = 1
        self.assertEqual(estimate.project(self.case)["total"]["net_cash"], 0)

    def test_daily_rounding_can_make_a_feasible_total_infeasible(self):
        result = estimate.success_threshold(21, 21, 40, 10, [(20, 21)])
        self.assertTrue(result["reachable"])
        self.assertEqual(result["min_successes"], 21)
        self.assertEqual(result["per_day"], 2)
        self.assertFalse(result["daily_reachable"])

    def test_quote_rounds_aggregate_only(self):
        work = [dict(name=name, days=[1, 1, 2], day_rate=200) for name in ("Test", "Deploy")]
        data = dict(work=work, currency="EUR", quote=dict(day_rate=500, reserve=0.1, increment_days=1))
        run = subprocess.run([sys.executable, SKILL / "scripts/estimate.py", "--effort"],
                             input=json.dumps(data), text=True, capture_output=True, check=True)
        result = json.loads(run.stdout)
        self.assertAlmostEqual(result["expected_days"], 14 / 6)
        self.assertAlmostEqual(result["expected_cost"], 200 * 14 / 6)
        self.assertEqual(result["quote"], dict(billed_days=3, base=1500, reserve=150, total=1650))
        self.case["quote"] = data["quote"]
        self.assertEqual(estimate.project(self.case)["total"]["net_cash"], 606)

    def test_baseline_without_forecast(self):
        self.baseline["activities"].append(dict(name="Log", volume=2400, minutes=1, eligible=0))
        result = estimate.baseline(self.baseline)
        self.assertEqual(result["baseline"], 240)
        self.assertEqual(result["upper_bound"], 200)
        self.assertAlmostEqual(result["required_per_case"], 4.8)
        self.assertAlmostEqual(result["remaining_per_case"], 7.2)
        self.assertNotIn("forecast", result)

    def test_current_cash_ceiling(self):
        self.baseline.update(currency="EUR", target=dict(unit="cash", amount=4000))
        self.baseline["activities"][0].update(hourly_cost=30, before_fee=1, eligible=0.5)
        result = estimate.baseline(self.baseline)
        self.assertEqual(result["baseline"], 7200)
        self.assertEqual(result["upper_bound"], 3600)
        self.assertTrue(result["exceeds_bound"])

    def test_example_forward_and_reverse(self):
        result = estimate.project(self.case, monthly=True)
        self.assertEqual([m["saved_hours"] for m in result["monthly"]], [0, 36, 72, 72, 72, 72])
        self.assertEqual([m["cumulative_cash"] for m in result["monthly"]], [-1000, -866, -498, -130, 238, 606])
        total, target = result["total"], result["target"]
        self.assertEqual(total["baseline_hours"], 1200)
        self.assertEqual(total["remaining_hours"], 876)
        self.assertAlmostEqual(total["average_fte_freed"], 0.36)
        self.assertEqual(total["time_value"], 9720)
        self.assertEqual(total["gross_cash_avoided"], 2430)
        self.assertEqual(total["incremental_cost"], 1824)
        self.assertEqual(total["net_cash"], 606)
        self.assertEqual(total["payback_month"], 5)
        self.assertAlmostEqual(total["roi"], 606 / 1824)
        self.assertFalse(target["met"])
        self.assertTrue(target["reachable"])
        self.assertEqual(target["shortfall"], 8)
        self.assertAlmostEqual(target["required_adoption"], 5 / 6)
        self.case["adoption"] = target["required_adoption"]
        self.assertTrue(estimate.project(self.case)["target"]["met"])

    def test_cash_target_deducts_setup_once(self):
        self.case["target"] = dict(unit="cash", period="total", amount=606)
        target = estimate.project(self.case)["target"]
        self.assertTrue(target["met"])
        self.assertAlmostEqual(target["required_adoption"], 0.75)
        self.case["target"].update(period="last_month", amount=368)
        target = estimate.project(self.case)["target"]
        self.assertEqual(target["forecast"], 368)
        self.assertAlmostEqual(target["required_adoption"], 0.75)

    def test_fixed_payroll_no_cashable_savings(self):
        self.task["cash_share"] = 0
        self.case["target"] = dict(unit="cash", period="total", fraction=0.1)
        result = estimate.project(self.case)
        self.assertEqual(result["total"]["net_cash"], -1824)
        self.assertGreater(result["total"]["time_value"], 0)
        self.assertIsNone(result["total"]["payback_month"])
        self.assertIsNone(result["target"]["required_adoption"])
        self.assertFalse(result["target"]["reachable"])

    def test_unknown_costs_do_not_become_zero(self):
        case = dict(months=2, adoption=1, ramp=1, activities=[
            dict(name="Scan", volume=[100, 200], minutes=10, eligible=1, success_minutes=4, exception_rate=0),
            dict(name="QA", volume=60, minutes=1, eligible=0, success_minutes=1, exception_rate=0)])
        total = estimate.project(case)["total"]
        self.assertEqual(total["baseline_hours"], 52)
        self.assertEqual(total["saved_hours"], 30)
        self.assertNotIn("net_cash", total)
        self.assertNotIn("time_value", total)
        case["target"] = dict(period="total", unit="cash", amount=100)
        with self.assertRaises(ValueError):
            estimate.project(case)

    def test_bad_fallback_can_increase_work(self):
        self.task["exception_rate"] = 1
        result = estimate.project(self.case)
        self.assertEqual(result["last_month"]["saved_hours"], -36)
        self.assertIsNone(result["target"]["required_adoption"])
        self.assertFalse(result["target"]["reachable"])

    def test_period_changes_reachability(self):
        self.case["target"]["period"] = "total"
        target = estimate.project(self.case)["target"]
        self.assertEqual(target["maximum"], 432)
        self.assertEqual(target["goal"], 480)
        self.assertGreater(target["required_adoption"], 1)
        self.assertFalse(target["reachable"])

    def test_nonmonotonic_cashflow(self):
        self.case["finance"] = dict(one_off=50, monthly=[0, 0, 1000, 0, 0, 0])
        result = estimate.project(self.case, monthly=True)
        self.assertGreater(result["monthly"][1]["cumulative_cash"], 0)
        self.assertLess(result["monthly"][2]["cumulative_cash"], 0)
        self.assertEqual(result["total"]["payback_month"], 4)

    def test_exact_break_even_after_monthly_spend(self):
        self.case["finance"] = dict(one_off=0, monthly=[234, 0, 0, 0, 0, 0])
        result = estimate.project(self.case, monthly=True)
        self.assertEqual(result["monthly"][1]["cumulative_cash"], 0)
        self.assertEqual(result["total"]["payback_month"], 2)

    def test_report_scenarios(self):
        for uptake, expected_hours, expected_cash, payback in [(0.60, 259.2, 184.8, 6), (0.90, 388.8, 1027.2, 4)]:
            total = estimate.project(dict(self.case, adoption=uptake))["total"]
            self.assertAlmostEqual(total["saved_hours"], expected_hours)
            self.assertAlmostEqual(total["net_cash"], expected_cash)
            self.assertEqual(total["payback_month"], payback)

    def test_zero_investment_and_unpriced_days(self):
        self.task["after_fee"] = 0
        self.case["finance"] = dict(one_off=0, monthly=0)
        self.case["work"] = [dict(name="Pilot", days=[1, 2, 9])]
        result = estimate.project(self.case)
        self.assertIsNone(result["total"]["roi"])
        self.assertIsNone(result["total"]["payback_month"])
        self.assertEqual(result["work"]["expected_days"], 3)
        self.assertIsNone(result["work"]["expected_cost"])

    def test_bad_inputs(self):
        for changes in (dict(months=0), dict(adoption=True), dict(adoption=75), dict(ramp=[0, 1]),
                        dict(fte_hours=0), dict(work=[dict(name="Pilot", days=[2, 1, 5])]),
                        dict(activities=[self.task, self.task]), dict(typo=4),
                        dict(finance=dict(one_off=0, monthly=-10))):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                estimate.project({**self.case, **changes})
        del self.task["exception_minutes"]
        with self.assertRaisesRegex(ValueError, "exception_minutes"):
            estimate.project(self.case)

    def test_cli_examples(self):
        for flag, data in [("--baseline", self.baseline), ("--monthly", self.case)]:
            out = subprocess.run([sys.executable, SKILL / "scripts/estimate.py", flag],
                                 input=json.dumps(data), text=True, capture_output=True, check=True)
            result = json.loads(out.stdout)
            if flag == "--baseline":
                self.assertEqual(result["required_per_case"], 4)
                self.assertEqual(result["remaining_per_case"], 6)
            else:
                self.assertEqual(result["work"]["expected_cost"], 1000)
                self.assertEqual(result["work"]["expected_days"], 5)
                self.assertEqual(len(result["monthly"]), 6)
