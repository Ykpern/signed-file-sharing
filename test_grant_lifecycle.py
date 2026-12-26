"""Domain-specific and integration checks for grant_lifecycle."""
import json
import unittest
from pathlib import Path
from grant_lifecycle import analyze
from grant_verification import run

SCENARIO = Path(__file__).parent / "examples" / "scenario.json"

class EngineeringAnalysisTest(unittest.TestCase):
    def setUp(self):
        self.scenario = json.loads(SCENARIO.read_text(encoding="utf-8"))

    def test_domain_behavior(self):
        report = analyze(self.scenario)
        self.assertEqual(report["remaining_active"],0); self.assertIn("invalid",[r["status"] for r in report["grants"]])

    def test_report_integration(self):
        result = run(self.scenario)
        self.assertEqual(result["engineering_analysis"], analyze(self.scenario))
        json.dumps(result, allow_nan=False)

    def test_input_not_mutated(self):
        snapshot = json.dumps(self.scenario, sort_keys=True)
        analyze(self.scenario)
        self.assertEqual(json.dumps(self.scenario, sort_keys=True), snapshot)

if __name__ == "__main__":
    unittest.main()
