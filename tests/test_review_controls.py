"""PEL-09 through PEL-12. Exercise the same checks as the command runner."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import analyze
import check_run


class ReviewControls(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        for name in ("00-baseline", "02-connection-pool"):
            shutil.copytree(ROOT / "examples" / name / "data", root / name / "data")
        self.data = root / "02-connection-pool" / "data"
        self.base = root / "00-baseline" / "data"
        (self.data.parent / "facts.json").write_text(json.dumps(analyze.analyze(self.data)))
        self.run = check_run.init(self.data.parent)
        (self.run / "03-test-execution.md").write_text("Test validity: Valid with limitations\n")

    def test_report_preserves_lead_results(self):
        decision = ("## Results block\nTest validity: Valid with limitations\n"
                    "SLA-1: Fail\nSLA-2: Fail\nSLA-3: Pass\nGo/no-go: No-go\n")
        lead = self.run / "09-go-no-go.md"
        report = self.run / "TEST-SUMMARY.md"
        lead.write_text(decision)
        report.write_text(decision)
        check_run.results(self.run, report)
        for change in (decision.replace("No-go", "Go"), decision.replace("Fail", "Not evaluated"),
                       decision + "Go/no-go: Go\n", decision + decision):
            with self.subTest(change=change), self.assertRaises(check_run.CheckFailed):
                report.write_text(change)
                check_run.results(self.run, report)
        lead.unlink()
        report.write_text(decision)
        with self.assertRaises(check_run.CheckFailed):
            check_run.results(self.run, report)

    def test_assigned_reviews(self):
        for name in ("04-results-analysis.md", "08a-initial-review.md"):
            (self.run / name).write_text("Reviewed")
        plan = self.run / "01-analysis-plan.md"
        plan.write_text("Assigned reviews: application, database, infrastructure\n")
        for name in ("05-application-apm.md", "06-database.md", "07-infrastructure-network.md"):
            with self.assertRaises(check_run.CheckFailed):
                check_run.ready(self.run, 7)
            (self.run / name).write_text("Reviewed")
        check_run.ready(self.run, 7)
        db = self.run / "06-database.md"
        os.utime(db, (1, 1))
        with self.assertRaises(check_run.CheckFailed):
            check_run.ready(self.run, 7)
        db.write_text(" ")
        with self.assertRaises(check_run.CheckFailed):
            check_run.ready(self.run, 7)
        plan.write_text("Assigned reviews: application\n")
        check_run.ready(self.run, 7)
        for value in ("", "Assigned reviews: unknown", "Assigned reviews: none, database",
                      "Assigned reviews: none\nAssigned reviews: application"):
            plan.write_text(value)
            with self.assertRaises(check_run.CheckFailed):
                check_run.ready(self.run, 7)

    def compare(self, section, field, value):
        path = self.data / "scenario.json"
        original = path.read_text()
        scenario = json.loads(original)
        scenario[section][field] = value
        try:
            path.write_text(json.dumps(scenario))
            return analyze.analyze(self.data)["baseline"]
        finally:
            path.write_text(original)

    def test_baseline_identity(self):
        for field, value in (("data_dir", "."), ("run_id", "wrong"), ("build", "wrong")):
            with self.subTest(field=field):
                self.assertFalse(self.compare("baseline", field, value)["available"])
        self.assertFalse(self.compare("run", "run_id", "SYN-RUN-000")["available"])

    def test_settings(self):
        self.assertTrue(analyze.analyze(self.data)["baseline"]["comparable"])
        for section, key, value in (("workload_model", "think_time_s", 6),
                                    ("runtime_settings", "think_time", "fixed 6 s"),
                                    ("runtime_settings", "pacing", "fixed 40 s"),
                                    ("runtime_settings", "client_timeout_s", 12),
                                    ("runtime_settings", "abort_on_error", False)):
            with self.subTest(key=key):
                result = self.compare(section, key, value)
                self.assertFalse(result["comparable"])
                self.assertTrue(any(key in r for r in result["not_comparable_because"]))
                self.assertTrue(all(t["regression"] is None for t in result["transactions"]))
