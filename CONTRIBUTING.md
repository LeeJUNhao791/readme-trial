# Contributing

Small fixes, reproducible bug reports and clearer onboarding examples are welcome.
Open an issue before proposing a new workflow mode. Keep the runner standard-library
only and keep the skill portable; do not add automatic README command execution.

Run `python -m unittest discover -s tests -v`. Include the operating system, Python
version, minimal sanitized contract, expected behavior and observed exit code in a
bug report. Never attach credentials, private source trees or unreviewed logs.

For a change, add a regression test, explain the behavior it verifies and submit a
focused pull request. Contributions are offered under the repository's MIT license.
A local test pass is not evidence that all CI matrix jobs have run.

中文：欢迎小范围修复、最小复现和文档改进。提交前运行测试，说明系统和 Python 版本，
移除日志中的隐私内容。涉及新功能时先讨论范围，保持标准库实现和技能目录可独立复制。
