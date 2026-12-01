# README Trial MVP specification and plan

Approved scope: a Python 3.11 standard-library CLI and a portable agent skill that
rehearse explicitly declared onboarding commands in a copy of a source directory.
The caller reviews and trusts both the commands and the copied code. This is not
a security sandbox: commands inherit host environment, credentials and network.
README prose is never parsed into executable commands.

Contract version 1 contains ordered steps: name, argv, cwd (default `.`),
timeout_seconds (default 30), expected_exit (default 0), expected_files (default
empty). `{python}` as the executable selects the runner's Python interpreter.
Paths are relative to the copied source root; expected files are checked after
each step. Stop on first mismatch, launch error, or timeout. Return 0 for pass,
1 for failed trial, 2 for invalid input. Preserve actual command exit in evidence.

Create an explicitly selected, previously nonexistent output directory outside
source. Copy source (excluding .git directories) into output/workspace; refuse
source symlinks/junctions. Retain workspace, per-step stdout/stderr, original
contract, JSON summary and Markdown summary on success and trial failure.
No repository edits, installs, Git operations or publication are automatic.
Timeout terminates the process tree best-effort; detached processes are outside
this guarantee. Report failures plainly, without claiming README-wide coverage.

Implementation plan (inline execution; no further agent delegation):
1. Add subprocess integration tests in tests/test_trial.py; run and observe
   failure before the CLI exists. Verify fail/pass missing-report cases, spaces,
   original-file preservation, retained evidence, expected nonzero exit, timeout,
   missing artifact, trust refusal, invalid paths/contracts and output overlap.
2. Implement one self-contained scripts/readme_trial.py in the skill; rerun
   `python -m unittest discover -s tests -v` until all behavioral tests pass.
3. Add reproducible missing-reports sample and corrected contract; bilingual
   README, contract reference, MIT license, contribution/security/code-of-conduct
   notes, and Windows/Linux CI. Use the skill folder as the portable source CLI
   package; no package manager or installation is required.
4. Run the sample fail and pass into external evidence, test a detached skill
   copy, validate skill metadata, inspect diff, initialize main and locally
   commit. Request independent root review before any publication.

Acceptance is local Python 3.11 evidence, not proof of CI execution on Linux or
GitHub publication. External generated evidence is never committed.
