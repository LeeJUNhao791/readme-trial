import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/readme-trial/scripts/readme_trial.py"


class TrialTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="readme trial test ")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = self.base / "source with spaces"
        self.source.mkdir()
        (self.source / "original.txt").write_text("unchanged", encoding="utf-8")
        self.output = self.base / "trial evidence"
        self.contract = self.base / "trial.json"

    def run_trial(self, steps, trust=True, raw=None):
        data = {"version": 1, "steps": steps} if raw is None else raw
        self.contract.write_text(json.dumps(data), encoding="utf-8")
        args = [sys.executable, str(CLI), "--source", str(self.source),
                "--contract", str(self.contract), "--output", str(self.output)]
        if trust:
            args.append("--trust-commands")
        return subprocess.run(args, capture_output=True, text=True, timeout=15)

    def step(self, code, **kw):
        return {"name": "sample", "argv": ["{python}", "-c", code], **kw}

    def report(self):
        return json.loads((self.output / "report.json").read_text(encoding="utf-8"))

    def test_version_flag(self):
        result = subprocess.run([sys.executable, str(CLI), "--version"], capture_output=True, text=True, timeout=15)
        self.assertEqual((result.returncode, result.stdout.strip(), result.stderr), (0, "readme-trial 0.1.0", ""))

    def test_missing_reports_directory_fails_with_retained_error(self):
        result = self.run_trial([self.step("from pathlib import Path; Path('reports/result.txt').write_text('ok')")])
        self.assertEqual(result.returncode, 1, result.stderr)
        report = self.report()
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["steps"][0]["actual_exit"], 1)
        self.assertIn("FileNotFoundError", (self.output / "step-001.stderr.txt").read_text())
        self.assertTrue((self.output / "workspace/original.txt").is_file())
        self.assertTrue((self.output / "report.md").is_file())

    def test_corrected_flow_spaces_and_input_preservation(self):
        result = self.run_trial([
            self.step("from pathlib import Path; Path('reports').mkdir()"),
            self.step("from pathlib import Path; Path('result.txt').write_text('ok'); Path('../original.txt').write_text('copy only')", cwd="reports", expected_files=["reports/result.txt"]),
        ])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.report()["status"], "passed")
        self.assertEqual((self.source / "original.txt").read_text(), "unchanged")
        self.assertFalse((self.source / "reports").exists())
        self.assertEqual((self.output / "workspace/reports/result.txt").read_text(), "ok")

    def test_failure_stops_later_steps_and_records_exit(self):
        result = self.run_trial([self.step("raise SystemExit(7)"), self.step("print('must not run')")])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["actual_exit"], 7)
        self.assertEqual(len(self.report()["steps"]), 1)

    def test_declared_nonzero_exit_passes(self):
        result = self.run_trial([self.step("raise SystemExit(7)", expected_exit=7)])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_expected_file_fails(self):
        result = self.run_trial([self.step("print('hello')", expected_files=["missing.txt"])])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["missing_files"], ["missing.txt"])

    def test_timeout_retains_output(self):
        result = self.run_trial([self.step("import time; print('started', flush=True); time.sleep(10)", timeout_seconds=0.5)])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["status"], "timeout")
        self.assertIn("started", (self.output / "step-001.stdout.txt").read_text())

    def test_timeout_stops_ordinary_descendant(self):
        marker = self.base / "late child marker.txt"
        child = f"import time; from pathlib import Path; time.sleep(1.5); Path({str(marker)!r}).write_text('escaped')"
        parent = f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', {child!r}]); print('spawned', flush=True); time.sleep(10)"
        result = self.run_trial([self.step(parent, timeout_seconds=0.5)])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["status"], "timeout")
        self.assertIn("spawned", (self.output / "step-001.stdout.txt").read_text())
        time.sleep(1.6)
        self.assertFalse(marker.exists(), "ordinary descendant outlived timeout cleanup")

    def test_launch_failure_has_report(self):
        result = self.run_trial([{"name": "missing", "argv": ["readme-trial-command-that-does-not-exist"]}])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["status"], "launch_error")

    def test_trust_required_before_output_is_created(self):
        result = self.run_trial([self.step("print('hello')")], trust=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(self.output.exists())
        self.assertIn("--trust-commands", result.stderr)

    def test_invalid_contracts_refused_before_execution(self):
        invalid = [
            {"version": 2, "steps": []},
            {"version": 1, "steps": []},
            {"version": 1, "steps": [self.step("print('bad')", cwd="../outside")]},
            {"version": 1, "steps": [self.step("print('bad')", timeout_seconds=0)]},
            {"version": 1, "steps": [self.step("print('bad')", timeout_seconds=True)]},
            {"version": 1, "steps": [self.step("print('bad')", expected_files=["/absolute"])]},
            {"version": 1, "steps": [self.step("print('bad')", expected_exitt=0)]},
            {"version": 1, "steps": [{"name": "bad", "argv": "echo bad"}]},
        ]
        for contract in invalid:
            with self.subTest(contract=contract):
                result = self.run_trial([], raw=contract)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse(self.output.exists())

    def test_output_inside_source_refused(self):
        self.output = self.source / "evidence"
        result = self.run_trial([self.step("print('hello')")])
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(self.output.exists())

    def test_copied_skill_runs_without_repository(self):
        skill = self.base / "copied skill"
        shutil.copytree(ROOT / "skills/readme-trial", skill)
        self.contract.write_text(json.dumps({"version": 1, "steps": [self.step("print('portable')")]}))
        result = subprocess.run([sys.executable, str(skill / "scripts/readme_trial.py"),
                                 "--source", str(self.source), "--contract", str(self.contract),
                                 "--output", str(self.output), "--trust-commands"],
                                cwd=self.base, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("portable", (self.output / "step-001.stdout.txt").read_text())

    def test_missing_cwd_is_trial_failure(self):
        result = self.run_trial([self.step("print('hello')", cwd="missing")])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["status"], "launch_error")

    def test_expected_directory_does_not_count_as_file(self):
        result = self.run_trial([self.step("from pathlib import Path; Path('reports').mkdir()", expected_files=["reports"])])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.report()["steps"][0]["missing_files"], ["reports"])

    def test_source_link_is_refused(self):
        try:
            (self.source / "linked.txt").symlink_to(self.source / "original.txt")
        except OSError as exc:
            self.skipTest(f"symlink creation unavailable: {exc}")
        result = self.run_trial([self.step("print('hello')")])
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(self.output.exists())
        self.assertIn("link", result.stderr)

    def test_existing_output_is_not_overwritten(self):
        self.output.mkdir()
        marker = self.output / "keep.txt"
        marker.write_text("keep")
        result = self.run_trial([self.step("print('hello')")])
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(marker.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
