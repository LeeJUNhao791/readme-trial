# Changelog

All notable changes to README Trial are documented in this file.
Published releases and earlier source previews are listed below; Unreleased entries describe newer repository changes.

## Unreleased

## [0.1.0] - 2026-12-29

- Promoted README Trial from `v0.1.0-preview.2` to stable `v0.1.0` with all non-sandbox and explicit `--trust-commands` boundaries preserved.
- Added CLI `--version` flag (`readme-trial 0.1.0`) to `skills/readme-trial/scripts/readme_trial.py` with regression coverage in `tests/test_trial.py`.
- Consolidated post-preview updates: 15-second offline CLI demo GIF ([docs/assets/readme-trial-demo.gif](docs/assets/readme-trial-demo.gif)), sanitized transcript ([docs/assets/readme-trial-demo-transcript.txt](docs/assets/readme-trial-demo-transcript.txt)), and dynamic host-path redaction in `docs/assets/render_demo.py`.
- Updated Release badges to `/releases/latest` (stable) in `README.md` and `README.zh-CN.md`, updated `SECURITY.md`, and updated source/skill archive instructions in [docs/public-preview.md](docs/public-preview.md) for `v0.1.0`.

## v0.1.0-preview.2 - 2026-12-04

- Added reproducible bilingual public case study at [docs/case-study.md](docs/case-study.md) and [docs/case-study.zh-CN.md](docs/case-study.zh-CN.md), linked from `README.md`, `README.zh-CN.md`, and `docs/public-preview.md`.
- Split the bilingual documentation into English [README.md](README.md) and Simplified Chinese [README.zh-CN.md](README.zh-CN.md) with a top language switcher, shields.io status badges, and preserved non-sandbox/trust warnings.
- Added high-contrast PASS vs FAIL CLI demo card at [docs/assets/readme-trial-demo.svg](docs/assets/readme-trial-demo.svg).
- Expanded `.gitignore` with `.pytest_cache/`, `.DS_Store`, `Thumbs.db`, and `_validation/`.
- Added `CHANGELOG.md` and updated `docs/public-preview.md` for `v0.1.0-preview.2`.

## v0.1.0-preview.1 - 2026-12-02

- Published source and standalone skill ZIPs with SHA256SUMS, per-file manifests and docs/public-preview.md. Public downloads were verified.

### Implemented behavior

- **Trusted onboarding trial CLI (`skills/readme-trial/scripts/readme_trial.py`)**: Python 3.11+ standard-library-only runner requiring explicit `--trust-commands`, copying `--source` (excluding `.git`, rejecting symlinks/reparse points/special files) to a new external `--output/workspace`, and retaining `contract.json`, `report.json`, `report.md`, and per-step `stdout`/`stderr` logs on both pass and trial failure.
- **Explicit JSON contract (`version: 1`)**: validates ordered steps (`name`, `argv`, `cwd`, `timeout_seconds`, `expected_exit`, `expected_files`), substitutes `{python}` only as `argv[0]`, executes with `shell=False` without shell interpolation or dependency installation, stops on first failure/timeout/launch error, and reports exits `0` (passed), `1` (trial/setup failure), and `2` (invalid invocation/contract).
- **Reproducible examples & portable skill**: added `examples/missing-reports/` with `examples/failing.json` and `examples/corrected.json`, plus self-contained `skills/readme-trial/` (`SKILL.md`, `references/contract.md`, `scripts/readme_trial.py`, `LICENSE`).
- **Tests & CI configuration**: 16 behavioral tests in `tests/test_trial.py` and `.github/workflows/tests.yml` configured for Ubuntu/Windows on Python 3.11 and 3.13.

### Honest limits

- **Not a security sandbox**: executed commands inherit host environment, credentials, and network; never run untrusted projects or contracts.
- **Best-effort timeout cleanup**: `taskkill /T /F` on Windows and `os.killpg` on POSIX cannot contain detached background processes (and `taskkill` can fail inside restricted Windows sandbox tokens).
- A passing trial covers only the declared contract on the current host and caches — not full README correctness, clean-machine behavior, or completed remote CI runs.
