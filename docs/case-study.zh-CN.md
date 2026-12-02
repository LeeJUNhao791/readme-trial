# 案例：试跑 EdgeEval-Bench 入门流程

[English](case-study.md) · [简体中文](case-study.zh-CN.md)

将 README 中明确列出的四条命令变成可保留的执行记录：参数、退出码、日志和预期文件。
本案例使用 EdgeEval-Bench 的合成示例，不运行模型或设备。
ZIP 下载和校验流程见[现有源码预览说明](public-preview.md)。

## 用自然语言提出请求

完整安装 `readme-trial` 技能，并确认当前助手能够看到它后，
在 EdgeEval-Bench 源码目录开启新对话，可以这样请求：

> 帮我检查这个项目 README 的快速开始能否用本机已有工具跑通。
> 先阅读命令，再在保留的副本中执行，记录每条命令、退出码、日志和预期产物。
> 不安装依赖、不修改原项目、不测试设备。说明哪些通过了、哪些还没有验证。
> 试跑期间不要调用联网命令。

2026-12-02 的一次本机会话中，请求没有点名技能。助手在检查项目之前，
自行选择了可见的 `readme-trial` 技能，编写显式契约，并成功执行四个步骤。
这是一次实际选择记录，不保证所有宿主或对话都能发现或选中该技能。
下面的 CLI 复现验证命令执行，不测试助手能否自行选择技能。

## 前提与固定输入

- 已安装 Python 3.11+ 和 Git，能用 `python`、`git` 调用，无需安装 Python 包。
- 以下命令使用 PowerShell。原自然语言实测环境为 Windows 11、Python 3.12.7、
  Git 2.40.1.windows.1。
- 两次克隆需要联网；试跑使用本地文件，不代表已验证操作系统网络隔离。
- 使用新的空工作目录，输出放在两个源码目录之外。
- 执行前审阅并信任源码和契约。副本不是安全沙箱，命令仍继承主机权限和环境。

本案例固定 README Trial 为
[`70a0058feb0482d527225b4093a2bb46bb4a375d`](https://github.com/LeeJUNhao791/readme-trial/commit/70a0058feb0482d527225b4093a2bb46bb4a375d)，
EdgeEval-Bench 为
[`f0f06f701925ddde666ca02483791f985c3851d3`](https://github.com/LeeJUNhao791/edgeeval-bench/commit/f0f06f701925ddde666ca02483791f985c3851d3)
（`v0.1.0-preview.3`）。从空目录按顺序执行所有代码块。
命令失败后先停止，不要在版本未确认的源码上继续。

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

## 声明并执行契约

复用固定版本的[三步契约](../examples/edgeeval-quickstart.json)，再追加 README 的单元测试命令。
前三步依次校验基线、对比基线与候选、执行 gate，阈值分别为准确率下降 0 个百分点、
TTFT 增加 0 ms、RSS 增加 50 MiB。各步预期退出码均为 0；对比和 gate 分别断言
JSON 与 HTML 报告存在。下面将完整四步契约写为无 BOM 的 UTF-8：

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

完整测试需要完整源码，以及用于临时打包测试夹具的 Git 工具。
README Trial 复制时排除 `.git`，保留的副本本身无需是 Git 工作树。
夹具提交属于临时测试仓库。`{python}` 使用运行器当前的解释器，参数不做 shell 展开。
文件断言仅检查存在性，不检查内容。详见[契约说明](../skills/readme-trial/references/contract.md)。

## 检查结果与证据

```powershell
$report = Get-Content trial-01/report.json -Raw | ConvertFrom-Json
$report | Format-Table status, total_steps -AutoSize
$report.steps | Format-Table name, actual_exit, status, missing_files -AutoSize
Get-Content trial-01/step-004.stderr.txt | Select-Object -Last 5
Get-ChildItem trial-01/workspace/demo-comparison, trial-01/workspace/demo-gate | Format-List FullName
```

预期运行器退出码为 `0`，整体状态为 `passed`，四步均为 `actual_exit: 0`、
`status: passed`，没有缺失文件。测试日志末尾应包含 `Ran 54 tests` 和 `OK`，耗时允许不同。

| 步骤 | 原实测结果 / 预期复现结果 |
| --- | --- |
| Validate | 四个合成用例；声明仍为 `unverified` |
| Compare | 基线 1/4、候选 3/4；一个 TTFT 配对，100 → 80 ms |
| Gate | `pass`；RSS 增加量恰好等于允许的 50 MiB |
| 完整单元测试 | 54 个测试通过，原实测无跳过 |

`trial-01/` 保留 `contract.json`、`report.json`、`report.md`、八份分步骤 stdout/stderr
文件和 `workspace/`。副本的 `demo-comparison/` 与 `demo-gate/` 均包含 `report.json`
和 `report.html`。需要读取这些 JSON 核对表中数值；运行器不对内容做断言。

原自然语言实测记录了四个零退出码和 54 个通过的测试。额外哈希核对确认：
原项目及副本中的原有源文件无变更，副本仅新增四份报告。
这些核对属于额外历史证据，不是本契约已经实现的断言。

## 边界与重试

通过仅覆盖当前主机上的四条命令和文件检查，不能证明全新机器安装、其他平台、
技能自动选择、真实模型或设备性能，也不包含浏览器渲染验收。
输入为合成数据，始终未经验证；运行器复用已安装工具和缓存。

失败时先查看 stdout/stderr 和 `report.json`。运行器在首个失败处停止并返回 `1`，
子进程退出码在 `steps[].actual_exit` 中；无效调用返回 `2`。
保留失败记录，重试使用 `trial-02` 等新输出名称，不覆盖旧证据。
日志、报告和副本可能含有私有路径或敏感信息，分享前需要审查；本案例仅公开结果摘要。
