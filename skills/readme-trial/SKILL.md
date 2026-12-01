---
name: readme-trial
description: Rehearse explicitly declared README onboarding commands in a retained copy and report command exits, logs, and expected files. Use when checking a trusted local getting-started workflow.
---

# README Trial

Convert the user's selected README workflow into a small explicit JSON contract,
then run it with the bundled Python 3.11+ standard-library CLI. Do not automatically
execute code blocks from a README. Read [the contract reference](references/contract.md)
when preparing or reviewing a contract.

1. Identify the source directory and exact workflow the user wants checked. Read
   the relevant README, scripts and proposed commands. Explain assumptions such
   as missing prerequisites; do not silently install tools or change the workflow.
2. Write or inspect the contract. Confirm its argv arrays, cwd, expected exits,
   expected files and timeout reflect that workflow. Use `{python}` for portable
   Python examples. Ask before execution only if command effects exceed existing
   user authorization (for example account access, deployment or destructive work).
3. Execute only trusted commands and source code. A copy protects ordinary relative
   writes, but commands retain host, network, credentials and environment access.
   This tool is **not a security sandbox**. `--trust-commands` acknowledges that
   boundary; it does not grant permission the user has not given.
4. From this skill directory, run:
   ```text
   python scripts/readme_trial.py --source /path/to/source --contract /path/to/trial.json --output /path/to/new-evidence --trust-commands
   ```
   Quote paths with spaces in your shell. Output must be new and outside source.
5. Read report.json and the failing step's logs. Report the actual command result,
   missing files, timeout and retained evidence location. A pass covers only the
   declared assertions. Do not claim complete README correctness, isolation, fresh
   machine setup or cross-platform compatibility from a single local run.

Keep the failed evidence if proposing a fix. Run the correction into a different
output directory. Never publish evidence automatically: logs and the retained copy
can contain secrets. Copying this entire skill folder is sufficient; there is no
repository-relative dependency or package installation.
