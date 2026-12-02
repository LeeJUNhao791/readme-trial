# Source preview v0.1.0-preview.1

Requires Python 3.11+. Download the source ZIP or the skill ZIP plus SHA256SUMS
from this repository's v0.1.0-preview.1 prerelease. These are source distributions;
no package manager installation is required. Keep the complete extracted folder.
The skill ZIP includes its own SKILL.md, references, helper and license.

## Verify and extract (PowerShell)

Run `Get-FileHash -Algorithm SHA256 ./readme-trial-source.zip` (or readme-trial-skill.zip) and
compare the result with the corresponding SHA256SUMS entry before extraction.
Use `Expand-Archive ./readme-trial-source.zip ./source-preview` or
`Expand-Archive ./readme-trial-skill.zip ./skill-preview`, choosing a fresh destination.
Source files are under `source-preview/readme-trial/`; the standalone skill is under
`skill-preview/readme-trial/`. Do not install globally to try the helpers.

## Build the same distributions

From a Git checkout, use an output directory outside the repository:

```console
git archive --format=zip --prefix=readme-trial/ --output=../readme-trial-source.zip v0.1.0-preview.1
git archive --format=zip --prefix=readme-trial/ --output=../readme-trial-skill.zip v0.1.0-preview.1:skills/readme-trial
```

The release manifest records the full commit, both archive hashes, file names and
per-file SHA-256 values. Checksums identify bytes; they do not establish origin.
Existing worktree changes, ignored files and local evidence are excluded because
archives are made from the committed Git objects.

## Scope

Only documented commands and assertions are covered. Real-device acceptance is
not part of this preview. Review commands before executing trusted code.

## Reproduce the EdgeEval onboarding trial

Obtain the [EdgeEval source preview](https://github.com/LeeJUNhao791/edgeeval-bench/releases/tag/v0.1.0-preview.3), verify its supplied hashes and unpack into a new directory. From this source preview's root run:

```console
python skills/readme-trial/scripts/readme_trial.py --source ../edgeeval-bench --contract examples/edgeeval-quickstart.json --output ../edgeeval-trial --trust-commands
```

Adjust only the source/output locations to your extracted directories. Expect
exit 0, three passed steps and comparison/gate JSON and HTML in the retained
workspace. For the standalone skill, use `scripts/readme_trial.py` and obtain
the explicit contract from this source distribution. The example data remain
synthetic. The full EdgeEval suite needs the complete source tree and the Git
executable for temporary packaging-test fixtures, and is deliberately excluded
from this three-step contract; the retained workspace need not be a Git checkout.

For a deliberate failure/correction example, the source README's existing
`examples/failing.json` and `examples/corrected.json` use separate output paths.

## Recorded real-project trial

On 2026-12-02, the target was EdgeEval-Bench commit
`f0f06f701925ddde666ca02483791f985c3851d3` (v0.1.0-preview.3).
Its documented synthetic baseline/candidate were used; no model/device ran.
The validate, compare and gate commands exited 0. A separate test run at the Git
checkout passed 54 tests. The source trial and test run are distinct evidence.
Local and previously public-downloaded source ZIPs matched SHA-256
`e3edc4a72cd7050dc85b94fdb1e21e3b528bafdc4e382c6d1840edd20f33fe2d`.
These historical results do not automatically validate your next run.
