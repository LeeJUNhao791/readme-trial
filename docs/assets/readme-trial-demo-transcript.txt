# readme-trial — Offline CLI Execution Transcript
# Provenance: Executed locally via `python -B skills/readme-trial/scripts/readme_trial.py` (Python 3.11.4 stdlib) on bundled fixtures under examples/.
# Boundary: Synthetic offline replay only (not a security sandbox; host Python/OS reused).
# Redactions: Host-specific paths replaced with <OUT_DIR>, <REPO_ROOT>, <PYTHON>, <PYTHON_DIR>, <USER_HOME>; created_utc replaced with <UTC_TIMESTAMP>.

=== 1/3 Failing contract on examples/missing-reports ===
$ python -B skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/failing.json --output <OUT_DIR>/fail --trust-commands
failed: <OUT_DIR>\fail\report.json
[exit_code=1]

--- <OUT_DIR>/fail/report.json ---
{
  "version": 1,
  "status": "failed",
  "source": "<REPO_ROOT>\\examples\\missing-reports",
  "created_utc": "<UTC_TIMESTAMP>",
  "workspace": "workspace",
  "total_steps": 1,
  "steps": [
    {
      "name": "Generate report",
      "argv": [
        "{python}",
        "generate.py"
      ],
      "expected_files": [
        "reports/result.txt"
      ],
      "cwd": ".",
      "timeout_seconds": 30,
      "expected_exit": 0,
      "resolved_argv": [
        "<PYTHON>",
        "generate.py"
      ],
      "actual_exit": 1,
      "status": "failed",
      "missing_files": [
        "reports/result.txt"
      ],
      "stdout": "step-001.stdout.txt",
      "stderr": "step-001.stderr.txt",
      "duration_seconds": 0.109
    }
  ]
}

--- <OUT_DIR>/fail/step-001.stderr.txt ---
Traceback (most recent call last):
  File "<OUT_DIR>\fail\workspace\generate.py", line 3, in <module>
    Path("reports/result.txt").write_text("Onboarding complete\n", encoding="utf-8")
  File "<PYTHON_DIR>\Lib\pathlib.py", line 1078, in write_text
    with self.open(mode='w', encoding=encoding, errors=errors, newline=newline) as f:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<PYTHON_DIR>\Lib\pathlib.py", line 1044, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'reports\\result.txt'

=== 2/3 Corrected contract on examples/missing-reports ===
$ python -B skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/corrected.json --output <OUT_DIR>/pass --trust-commands
passed: <OUT_DIR>\pass\report.json
[exit_code=0]

--- <OUT_DIR>/pass/report.json ---
{
  "version": 1,
  "status": "passed",
  "source": "<REPO_ROOT>\\examples\\missing-reports",
  "created_utc": "<UTC_TIMESTAMP>",
  "workspace": "workspace",
  "total_steps": 2,
  "steps": [
    {
      "name": "Create reports directory",
      "argv": [
        "{python}",
        "-c",
        "from pathlib import Path; Path('reports').mkdir()"
      ],
      "cwd": ".",
      "timeout_seconds": 30,
      "expected_exit": 0,
      "expected_files": [],
      "resolved_argv": [
        "<PYTHON>",
        "-c",
        "from pathlib import Path; Path('reports').mkdir()"
      ],
      "actual_exit": 0,
      "status": "passed",
      "missing_files": [],
      "stdout": "step-001.stdout.txt",
      "stderr": "step-001.stderr.txt",
      "duration_seconds": 0.109
    },
    {
      "name": "Generate report",
      "argv": [
        "{python}",
        "generate.py"
      ],
      "expected_files": [
        "reports/result.txt"
      ],
      "cwd": ".",
      "timeout_seconds": 30,
      "expected_exit": 0,
      "resolved_argv": [
        "<PYTHON>",
        "generate.py"
      ],
      "actual_exit": 0,
      "status": "passed",
      "missing_files": [],
      "stdout": "step-002.stdout.txt",
      "stderr": "step-002.stderr.txt",
      "duration_seconds": 0.11
    }
  ]
}

=== 3/3 Trust guard: missing --trust-commands ===
$ python -B skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/corrected.json --output <OUT_DIR>/no-trust
[stderr]
usage: readme_trial.py [-h] --source SOURCE --contract CONTRACT --output
                       OUTPUT [--trust-commands]
readme_trial.py: error: review the contract and source, then explicitly pass --trust-commands
[exit_code=2]
output_dir_created: false
