# Contract version 1

```json
{
  "version": 1,
  "steps": [
    {
      "name": "Generate report",
      "argv": ["{python}", "generate.py"],
      "cwd": ".",
      "timeout_seconds": 30,
      "expected_exit": 0,
      "expected_files": ["reports/result.txt"]
    }
  ]
}
```

Only `version` and nonempty `steps` are accepted at the top level. Each step needs
a nonempty `name` and an `argv` string array. Unknown keys are rejected. Optional
fields default to the values above (except `expected_files`, which defaults to
`[]`). Timeout must be finite and positive. Expected exit must be an integer.

`cwd` and expected file paths are relative to the copied **source root**, even
when cwd is a subdirectory. Use forward slashes; absolute paths, drive-qualified
paths and parent traversal are rejected. Expected files must be regular files;
existence alone is checked, not content or whether the step created them.

`{python}` is substituted only when it is the first argv item. Arguments are
passed directly, without shell expansion, interpolation, pipes or redirection.
Choose trusted native executables or Python scripts. If you explicitly launch a
shell/interpreter, its code is your responsibility. On Windows, OS behavior for
batch files may involve a shell even though the runner sets shell=False.

The source is copied except `.git` entries; symlinks, Windows reparse points and
special files in the copied tree are refused. There is no automatic dependency
installation. Host environment, PATH, installed tools and network are inherited;
stdin is closed. Copies are retained at OUTPUT/workspace and require manual cleanup.
Ordinary child process trees are killed best-effort on timeout (taskkill on Windows,
process groups on POSIX). Detached children or successful commands that leave
background jobs running are not contained. Use a disposable VM/container if needed.

Exit status: 0 all steps passed, 1 trial/setup failure, 2 invalid invocation or
contract. The exact command exit is in `steps[].actual_exit`; timeout and launch
error have separate statuses. A trial stops on the first failed step. Later steps
are counted in total_steps but absent from the executed steps list.

Output contains original `contract.json`, `report.json`, `report.md`, raw per-step
stdout/stderr, and the retained workspace. Read JSON as authoritative evidence;
Markdown is a brief linked index. Reports are written after every completed step.
Forced runner interruption, disk failure or malicious commands can prevent evidence
writing. Outputs are local and may contain credentials or private source files.
