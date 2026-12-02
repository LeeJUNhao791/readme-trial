# Case study: rehearse EdgeEval-Bench onboarding

[English](case-study.md) · [简体中文](case-study.zh-CN.md)

Turn four declared README commands into a retained execution record: arguments,
exit codes, logs, and expected output files. This case uses EdgeEval-Bench's
synthetic examples without running a model or device. For ZIP downloads and
checksums, see [the existing source preview](public-preview.md).

## Ask in ordinary language

With the complete `readme-trial` skill installed and visible to your assistant,
open a fresh conversation at the EdgeEval-Bench checkout and ask:

> Check whether this project's README quick start works with the tools already
> installed. Read the commands first, run them in a retained copy, and record each
> command, exit code, log, and expected output file. Do not install dependencies,
> change the original project, or test devices. Report what passed and what remains
> unverified. Do not invoke network commands during the rehearsal.

In one local session on 2026-12-02, a request of this kind did not name a skill.
The assistant selected the visible `readme-trial` skill before inspecting the
project, declared a contract, and executed all four steps successfully.
This is one observed selection, not a promise that every host or conversation
will discover or select the skill. The CLI reproduction below tests execution,
not assistant selection.

## Prerequisites and fixed inputs

- Python 3.11+ and Git available as `python` and `git`; no Python packages to install.
- PowerShell for these commands. The recorded natural-language run used Windows 11,
  Python 3.12.7, and Git 2.40.1.windows.1.
- Internet access for the two clones. The rehearsal uses local files; this does
  not establish operating-system network isolation.
- A new empty working directory, with outputs outside both source directories.
- Review and trust the source and contract. A copy is not a security sandbox;
  commands inherit your host permissions and environment.

This case pins README Trial to
[`70a0058feb0482d527225b4093a2bb46bb4a375d`](https://github.com/LeeJUNhao791/readme-trial/commit/70a0058feb0482d527225b4093a2bb46bb4a375d)
and EdgeEval-Bench to
[`f0f06f701925ddde666ca02483791f985c3851d3`](https://github.com/LeeJUNhao791/edgeeval-bench/commit/f0f06f701925ddde666ca02483791f985c3851d3)
(`v0.1.0-preview.3`). Run all blocks in order from the empty directory.
Stop if a command fails; do not continue with an unverified checkout.

```powershell
git clone https://github.com/LeeJUNhao791/readme-trial.git runner-source
if ($LASTEXITCODE -ne 0) { throw 'Runner clone failed' }
git -C runner-source checkout --detach 70a0058feb0482d527225b4093a2bb46bb4a375d
if ($LASTEXITCODE -ne 0) { throw 'Runner checkout failed' }
git clone https://github.com/LeeJUNhao791/edgeeval-bench.git edgeeval-source
if ($LASTEXITCODE -ne 0) { throw 'Source clone failed' }
git -C edgeeval-source checkout --detach f0f06f701925ddde666ca02483791f985c3851d3
if ($LASTEXITCODE -ne 0) { throw 'Source checkout failed' }
```

## Declare and execute the contract

Reuse the pinned [three-step contract](../examples/edgeeval-quickstart.json),
then append the README unit-suite command. Its first three steps validate the
baseline, compare baseline/candidate, and gate with limits of 0 percentage points
accuracy drop, 0 ms TTFT increase, and 50 MiB RSS increase. Each expects exit 0;
compare and gate each assert their JSON and HTML reports exist. The following
writes the complete four-step contract as UTF-8 without BOM:

```powershell
$contract = Get-Content runner-source/examples/edgeeval-quickstart.json -Raw | ConvertFrom-Json
$contract.steps += [pscustomobject]@{
    name = 'README full unit suite'
    argv = @('{python}', '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-v')
    cwd = '.'
    expected_exit = 0
    timeout_seconds = 180
    expected_files = @()
}
$json = $contract | ConvertTo-Json -Depth 10
[System.IO.File]::WriteAllText((Join-Path (Get-Location) 'quickstart-contract.json'), $json, [System.Text.UTF8Encoding]::new($false))
python runner-source/skills/readme-trial/scripts/readme_trial.py --source edgeeval-source --contract quickstart-contract.json --output trial-01 --trust-commands
if ($LASTEXITCODE -ne 0) { throw 'Rehearsal failed; inspect retained evidence' }
```

The full suite needs the complete source tree and Git for temporary packaging-test
fixtures. README Trial excludes `.git`; its retained workspace does not need to
be a Git checkout. Fixture commits belong to temporary test repositories.
`{python}` uses the runner's interpreter; arguments run without shell expansion.
File assertions check existence, not contents. See the
[contract reference](../skills/readme-trial/references/contract.md).

## Inspect results and evidence

```powershell
$report = Get-Content trial-01/report.json -Raw | ConvertFrom-Json
$report | Format-Table status, total_steps -AutoSize
$report.steps | Format-Table name, actual_exit, status, missing_files -AutoSize
Get-Content trial-01/step-004.stderr.txt | Select-Object -Last 5
Get-ChildItem trial-01/workspace/demo-comparison, trial-01/workspace/demo-gate | Format-List FullName
```

Expect runner exit `0`, overall `passed`, four steps with `actual_exit: 0`,
`status: passed`, and no missing files. The test log ends with `Ran 54 tests`
and `OK`; elapsed time varies.

| Step | Recorded result / expected reproduction |
| --- | --- |
| Validate | Four synthetic cases; claims remain `unverified` |
| Compare | Baseline 1/4 versus candidate 3/4; one TTFT pair, 100 to 80 ms |
| Gate | `pass`; RSS increase equals the allowed 50 MiB |
| Unit suite | 54 tests pass; the recorded run had no skips |

`trial-01/` retains `contract.json`, `report.json`, `report.md`, eight per-step
stdout/stderr files, and `workspace/`. Both `demo-comparison/` and `demo-gate/`
inside the workspace contain `report.json` and `report.html`. Read these JSON
files to check the table's values; the runner does not assert their contents.

The original natural-language run recorded four zero exits and 54 passing tests.
Separate hash checks found no changes to the original source or copied source
files; only four reports were added to the copy. Those checks are additional
historical evidence, not assertions implemented by this contract.

## Boundaries and retries

A pass covers these four commands and file checks on the host used. It does not
prove clean-machine setup, other platforms, automatic skill selection, real
model/device performance, or browser rendering. Inputs are synthetic and remain
unverified. The runner reuses installed tools and caches.

On failure, inspect stdout/stderr and `report.json` first. The runner stops at the
first failed step and returns `1`; the child exit is in `steps[].actual_exit`.
Invalid invocation returns `2`. Retain failures and retry with a fresh output
name such as `trial-02`, without overwriting earlier evidence. Logs, reports, and
copies may contain private paths or secrets; review them before sharing. This
case publishes only a summary.
