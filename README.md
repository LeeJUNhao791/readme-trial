[English](README.md) · [简体中文](README.zh-CN.md)

# README Trial

[![CI](https://img.shields.io/github/actions/workflow/status/LeeJUNhao791/readme-trial/tests.yml?branch=main&label=CI)](https://github.com/LeeJUNhao791/readme-trial/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/LeeJUNhao791/readme-trial?include_prereleases&label=Release)](https://github.com/LeeJUNhao791/readme-trial/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Rehearse an explicitly declared onboarding workflow in a copy of a source directory, keeping commands, exit codes, raw stdout/stderr logs, and expected-file checks together as local evidence.

**MVP: Python 3.11+, standard library only. No install required.**

> [!WARNING]
> **This is not a security sandbox.**
> Execute only commands and source code you trust; commands inherit your host permissions, environment variables, credentials, and network access. Copying to `output/workspace` prevents ordinary relative writes from mutating the original source, not malicious access. README prose is never automatically parsed or executed (`--trust-commands` is required), and a pass covers only the declared contract.

![README Trial PASS vs FAIL CLI demo](docs/assets/readme-trial-demo.svg)

![15-second offline CLI replay of readme-trial running a failing contract (exit 1), corrected contract (exit 0), and missing --trust-commands guard (exit 2) on examples/missing-reports](docs/assets/readme-trial-demo.gif)

*15-second edited replay of actual CLI output on synthetic fixtures (`examples/missing-reports`, `examples/failing.json`, `examples/corrected.json`; not a sandboxed or clean-machine run). See the [sanitized transcript](docs/assets/readme-trial-demo-transcript.txt) and [renderer script](docs/assets/render_demo.py).*

## Try the reproducible failure and fix

From this repository root, using a new output directory outside the source for each run:

```console
python skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/failing.json --output ../readme-trial-fail --trust-commands
```

- **Expected FAIL (`exit 1`)**: `generate.py` cannot write into the missing `reports` directory. Open `../readme-trial-fail/report.md` or `report.json`; `step-001.stderr.txt` records `FileNotFoundError`, and the copied `workspace/` remains available while `examples/missing-reports` stays untouched.

```console
python skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/corrected.json --output ../readme-trial-pass --trust-commands
```

- **Expected PASS (`exit 0`)**: step 1 creates `reports/`, and step 2 creates `workspace/reports/result.txt`. The original sample directory remains unchanged. The runner stops at the first failed step and returns `1`; `report.json` preserves the exact child exit code (`steps[].actual_exit`) rather than returning that code directly.

## Contract & behavior

| Aspect | Rule / behavior |
| --- | --- |
| Invocation | `--source`, `--contract`, new `--output` outside `--source`, and explicit `--trust-commands` (quote paths with spaces) |
| Contract schema (`v1`) | JSON with exact top-level keys `version` (`1`) and nonempty `steps`; each step requires `name` and `argv`, with optional `cwd`, `timeout_seconds`, `expected_exit`, and `expected_files` |
| Command execution | Direct `argv` arrays (`shell=False`), no automatic shell expansion or dependency installation; `{python}` as `argv[0]` selects the runner's Python interpreter |
| Source safety guards | `.git` entries are excluded when copying; symlinks, Windows reparse points, and special files in `--source` are refused |
| Retained evidence | `contract.json`, `report.json`, `report.md`, `step-NNN.stdout.txt`, `step-NNN.stderr.txt`, and `workspace/` kept on pass or trial failure |

See [skills/readme-trial/references/contract.md](skills/readme-trial/references/contract.md) for required fields, relative path rules, timeout handling, and JSON report schema.

| Exit code | Meaning |
| --- | --- |
| `0` | All declared steps passed (`status: "passed"`) |
| `1` | Trial or copy/setup failure (`status: "failed"`, `timeout`, or `launch_error`); report written |
| `2` | Invalid arguments, missing `--trust-commands`, refused source/output path, or invalid contract (no output created) |

## Evidence handling & limits

- **Private evidence cleanup**: the runner retains the entire copied workspace, raw stdout/stderr, original contract, JSON report, and Markdown index on both pass and trial failure. Treat evidence as private until reviewed (it may contain secrets) and remove it yourself when finished.
- **Not a clean-machine proof**: host tools, `PATH`, and caches are reused, so a local pass does not prove clean-machine setup, reproducible builds, full README coverage, or cross-platform compatibility.
- **Best-effort timeout termination**: ordinary child process trees are terminated best-effort on timeout (`taskkill /T /F` on Windows, `os.killpg` on POSIX), which cannot contain detached background processes or processes spawned when OS process-tree tooling is restricted. Use a disposable VM or container if isolation is needed.

## Portable agent skill / source CLI

Copy the complete [`skills/readme-trial`](skills/readme-trial) folder into your agent's skills directory. It contains `SKILL.md`, `references/contract.md`, `scripts/readme_trial.py`, and `LICENSE`, and runs without this repository — or invoke `readme_trial.py` directly with Python. There is no PyPI package, network dependency, or global configuration change; only the source distribution is provided in this MVP.

## Develop

```console
python -m unittest discover -s tests -v
```

[CI](.github/workflows/tests.yml) is configured for `ubuntu-latest` and `windows-latest` with Python 3.11 and 3.13. **A configured matrix does not mean those CI runs have already passed.**

- MVP specification: [docs/mvp.md](docs/mvp.md)
- Release history: [CHANGELOG.md](CHANGELOG.md)
- Community & policy: [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [LICENSE](LICENSE)

## Downloadable preview

[Source/skill ZIP instructions and EdgeEval case study](docs/public-preview.md).

[Four-step onboarding case study: natural-language request, pinned source, and retained evidence](docs/case-study.md).
