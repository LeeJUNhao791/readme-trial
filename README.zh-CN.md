[English](README.md) · [简体中文](README.zh-CN.md)

# README Trial

[![CI](https://img.shields.io/github/actions/workflow/status/LeeJUNhao791/readme-trial/tests.yml?branch=main&label=CI)](https://github.com/LeeJUNhao791/readme-trial/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/LeeJUNhao791/readme-trial?include_prereleases&label=Release)](https://github.com/LeeJUNhao791/readme-trial/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

在源码副本中试跑**明确声明的入门流程**，将命令参数、退出码、原始 stdout/stderr 日志和预期文件存在性检查集中保存为本地证据。

**MVP：Python 3.11+，仅依赖标准库，无需安装。**

> [!WARNING]
> **这不是安全沙箱。**
> 请只执行你已审阅并信任的命令与源码；命令仍会继承主机权限、环境变量、凭据和网络访问。工作目录副本仅避免常规相对路径写入原项目，无法阻止恶意代码访问主机资源。工具不会从 README 自动提取并执行命令，必须显式传入 `--trust-commands`；试跑通过仅代表本次声明的步骤成立。

![README Trial 失败与通过对比演示](docs/assets/readme-trial-demo.svg)

![readme-trial 15 秒离线 CLI 演示：合成夹具 examples/missing-reports 上的失败合同（退出码 1）、修正后通过（退出码 0）及缺少 --trust-commands 守卫（退出码 2）](docs/assets/readme-trial-demo.gif)

*编辑后的 15 秒终端回放，渲染自合成夹具（`examples/missing-reports`、`examples/failing.json`、`examples/corrected.json`）上的真实离线 CLI 输出（非沙箱或全新环境验证）。详见[脱敏完整输出](docs/assets/readme-trial-demo-transcript.txt)与[渲染脚本](docs/assets/render_demo.py)。*

## 体验可复现的失败与修正示例

在仓库根目录执行，每次运行请使用源码目录之外的新输出目录：

```console
python skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/failing.json --output ../readme-trial-fail --trust-commands
```

- **预期失败（`exit 1`）**：`generate.py` 按示例 README 直接执行，因缺少 `reports` 目录而报 `FileNotFoundError`。打开 `../readme-trial-fail/report.md` 或 `report.json`（及 `step-001.stderr.txt`）可查看详情，副本工作区 `workspace/` 完整保留，原始 `examples/missing-reports` 不会被修改。

```console
python skills/readme-trial/scripts/readme_trial.py --source examples/missing-reports --contract examples/corrected.json --output ../readme-trial-pass --trust-commands
```

- **预期通过（`exit 0`）**：第一步先创建 `reports/` 目录，第二步成功生成 `workspace/reports/result.txt`，原始示例目录保持不变。运行器在第一个失败步骤处停止并返回退出码 `1`，并在 `report.json` 的 `steps[].actual_exit` 中保留子进程的真实退出码。

## 合同与运行机制

| 项目 | 规则与行为 |
| --- | --- |
| 命令行参数 | 必须提供 `--source`、`--contract`、位于源码目录外且尚不存在的 `--output`，以及 `--trust-commands`（路径含空格请加引号） |
| JSON 合同（`v1`） | 顶层仅允许 `version`（`1`）与非空 `steps`；每步必填 `name` 与 `argv`，可选 `cwd`、`timeout_seconds`、`expected_exit`、`expected_files` |
| 命令执行 | 直接传 `argv` 数组（`shell=False`），不做自动 shell 展开或依赖安装；`argv[0]` 为 `{python}` 时替换为当前 Python 解释器 |
| 源码安全检查 | 复制时排除 `.git` 目录；拒绝源码中的符号链接、Windows 重解析点和特殊文件 |
| 保留证据 | 无论试跑通过还是失败，均保留 `contract.json`、`report.json`、`report.md`、每步 `stdout/stderr` 与完整 `workspace/` |

完整字段、相对路径规范、超时处理与 JSON 报告结构请查阅 [skills/readme-trial/references/contract.md](skills/readme-trial/references/contract.md)。

| 退出码 | 含义 |
| --- | --- |
| `0` | 所有声明步骤均通过（`status: "passed"`） |
| `1` | 试跑失败或工作区执行异常（`status: "failed"`、`timeout` 或 `launch_error`），已写入报告 |
| `2` | 参数无效、未传 `--trust-commands`、源码/输出目录不合规或合同校验失败（不创建输出目录） |

## 证据保密与局限性

- **自行审查与清理隐私证据**：输出目录会保留完整的源码副本和原始日志，可能包含本地凭据或隐私文件；分享前请先审查，使用完毕后请自行删除。
- **不等于全新机器证明**：运行器复用主机已安装工具与本地缓存，因此本地通过不代表整份 README、其他操作系统或全新环境都已验证通过。
- **尽力而为的超时清理**：超时后会尽力终止普通子进程树（Windows 使用 `taskkill /T /F`，POSIX 使用 `os.killpg`），无法约束已脱离的后台进程，且在受限沙箱环境下系统级进程树工具可能无法终止子进程。如需强隔离请在一次性容器或虚拟机中运行。

## 作为便携 Agent 技能 / 独立 CLI 使用

完整复制 [`skills/readme-trial`](skills/readme-trial) 目录到你的 Agent 技能目录即可独立使用，内含 `SKILL.md`、`references/contract.md`、`scripts/readme_trial.py` 与 `LICENSE`，无需依赖本仓库其余文件；也可直接用 Python 运行 `readme_trial.py`。本 MVP 仅提供源码分发，无 PyPI 包、无联网依赖、也不会修改全局配置。

## 开发、CI 与社区规范

```console
python -m unittest discover -s tests -v
```

[CI 工作流](.github/workflows/tests.yml) 已配置在 Ubuntu 与 Windows 上使用 Python 3.11 和 3.13 运行测试。**矩阵已配置不代表对应远程 CI 已经跑通。**

- MVP 规范：[docs/mvp.md](docs/mvp.md)
- 变更记录：[CHANGELOG.md](CHANGELOG.md)
- 社区与安全：[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [LICENSE](LICENSE)

## 下载预发布版

[源码包、独立技能包下载说明与 EdgeEval 试用案例](docs/public-preview.md)。

[四步入门实测案例：自然语言请求、固定源码与保留证据](docs/case-study.zh-CN.md)。
