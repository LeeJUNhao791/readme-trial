# README Trial

Rehearse a declared onboarding workflow in a copy. Keep the commands, logs,
exit codes and expected-file checks together as local evidence.

**MVP: Python 3.11+, standard library only. No install required.** This is not a
security sandbox. Execute only commands and source code you trust; they retain
access to your host, environment, credentials and network. README prose is never
automatically executed. A pass covers only the selected contract.

## Try the reproducible failure

From this repository, using a new output path for each run:

```console
python skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/failing.json --output ../readme-trial-fail --trust-commands
```

Expected CLI exit: **1**. `generate.py` cannot write into the missing `reports`
directory. Open `../readme-trial-fail/report.md` or `report.json`; the stderr log
contains `FileNotFoundError`, and the copied workspace remains available.

```console
python skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/corrected.json --output ../readme-trial-pass --trust-commands
```

Expected CLI exit: **0**. The first step creates the directory; the second creates
`workspace/reports/result.txt`. The original sample remains unchanged. The runner
stops at the first failed step and returns 1; its report retains the exact child
exit code rather than returning that code directly.

## Use your workflow

Review the selected README commands and create an explicit JSON contract. See the
[contract reference](skills/readme-trial/references/contract.md) for required fields,
path rules, timeout behavior and output format. Commands use argv arrays; there is
no automatic shell expansion or dependency installation. Source `.git` entries are
excluded, and source links/reparse points/special files are rejected. Choose a new
output directory outside source. Quote paths with spaces.

The runner retains the entire copied workspace, raw stdout/stderr, original contract,
JSON report and Markdown index on pass or trial failure. Treat evidence as private
until reviewed; it may contain secrets. Remove it yourself when finished. Host tools
and caches are reused, so this is not a clean-machine or reproducible-build proof.
Timeout cleanup is best-effort and cannot contain detached background processes.

## Portable agent skill / source CLI

Copy the complete `skills/readme-trial` folder into your agent's skills directory.
It contains SKILL.md, the contract reference and the standalone CLI; it works without
this repository. Or invoke the script directly with Python. There is no PyPI package,
network dependency or global configuration change. Only the source distribution is
provided in this MVP.

## Develop

```console
python -m unittest discover -s tests -v
```

CI is configured for Ubuntu and Windows with Python 3.11 and 3.13. A configured
matrix does not mean those CI runs have already passed. See [CONTRIBUTING.md](CONTRIBUTING.md)
and [the MVP spec](docs/mvp.md). Licensed under [MIT](LICENSE).

---

## 中文说明

README Trial 在源码副本中试跑**明确声明的入门流程**，记录命令退出码、日志和
预期文件是否存在。Python 3.11 及以上即可运行，只用标准库，无须安装依赖。

它不会从 README 自动提取并执行命令。请先阅读并信任 JSON 合同和被调用的源码，
再传入 `--trust-commands`。这不是安全沙箱：命令仍能访问主机、环境变量、凭据和
网络。工作目录副本只避免常规相对路径写入原项目，无法阻止恶意代码访问原目录。

上面的第一条命令按示例 README 直接生成报告，因缺少 `reports` 目录而返回 1；
第二条命令先创建目录，成功返回 0。两次运行使用不同的新输出目录，保留失败与通过
证据。打开输出中的 `report.md` 查看简要结果，或 `report.json` 查看具体退出码、
命令参数、耗时和缺失文件。原始示例不会新增报告文件。

每步可指定 argv、相对工作目录、超时、预期退出码和预期文件。第一次不符合预期时
停止。退出码 0 表示全部声明检查通过，1 表示试跑失败，2 表示参数或合同无效。
输出目录必须在源码目录之外且尚不存在。路径含空格时请加引号。

完整复制 `skills/readme-trial` 目录即可单独安装技能，其脚本和参考文档均已自带。
输出会保留完整副本和日志，可能包含隐私内容，请自行审查和清理。通过只证明本次
声明的检查成立，不代表整个 README、其他操作系统或全新机器环境都已验证。
Windows/Linux CI 已配置；实际结果应以对应运行记录为准。

## Downloadable preview

See [source/skill ZIP instructions and the EdgeEval case study](docs/public-preview.md).
