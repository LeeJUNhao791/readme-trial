#!/usr/bin/env python3
"""Rehearse an explicitly trusted onboarding contract in a retained copy."""
import argparse
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path, PureWindowsPath
import shutil
import signal
import stat
import subprocess
import sys
import time


__version__ = "0.1.0"


def relative_path(value):
    if not isinstance(value, str) or not value or "\\" in value or "\0" in value:
        raise ValueError("paths must be nonempty relative paths using forward slashes")
    path = Path(value)
    if path.is_absolute() or PureWindowsPath(value).drive or PureWindowsPath(value).root or ".." in path.parts:
        raise ValueError(f"path must stay inside the workspace: {value}")
    return value


def load_contract(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or set(data) != {"version", "steps"}:
        raise ValueError("contract must contain exactly version and steps")
    if type(data["version"]) is not int or data["version"] != 1:
        raise ValueError("contract version must be 1")
    if not isinstance(data["steps"], list) or not data["steps"]:
        raise ValueError("steps must be a nonempty list")
    allowed = {"name", "argv", "cwd", "timeout_seconds", "expected_exit", "expected_files"}
    for step in data["steps"]:
        if not isinstance(step, dict) or set(step) - allowed:
            raise ValueError("step contains unknown keys or is not an object")
        if not isinstance(step.get("name"), str) or not step["name"].strip():
            raise ValueError("step needs a nonempty name")
        argv = step.get("argv")
        if not isinstance(argv, list) or not argv or not all(isinstance(a, str) and "\0" not in a for a in argv) or not argv[0]:
            raise ValueError("argv must be a nonempty string array with an executable")
        relative_path(step.setdefault("cwd", "."))
        timeout = step.setdefault("timeout_seconds", 30)
        if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout_seconds must be a finite positive number")
        if type(step.setdefault("expected_exit", 0)) is not int:
            raise ValueError("expected_exit must be an integer")
        files = step.setdefault("expected_files", [])
        if not isinstance(files, list):
            raise ValueError("expected_files must be a list")
        for item in files:
            relative_path(item)
    return data


def linked(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def check_source(source):
    if not source.is_dir() or linked(source):
        raise ValueError("source must be a real directory, not a link")
    for root, dirs, files in os.walk(source):
        dirs[:] = [name for name in dirs if name != ".git"]
        for name in dirs + files:
            path = Path(root) / name
            if linked(path) or not (path.is_dir() or path.is_file()):
                raise ValueError(f"source contains a link or special file: {path}")


def inside(workspace, name):
    path = (workspace / name).resolve()
    if not path.is_relative_to(workspace):
        raise ValueError(f"resolved path escapes the workspace: {name}")
    return path


def stop_process(process):
    """Best effort for ordinary descendants; detached children are not contained."""
    if os.name == "nt":
        try:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass
        if process.poll() is None:
            process.kill()
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def execute(step, index, workspace, output):
    argv = list(step["argv"])
    if argv[0] == "{python}":
        argv[0] = sys.executable
    result = {**step, "resolved_argv": argv, "actual_exit": None,
              "status": "failed", "missing_files": [],
              "stdout": f"step-{index:03d}.stdout.txt",
              "stderr": f"step-{index:03d}.stderr.txt"}
    start = time.monotonic()
    with (output / result["stdout"]).open("wb") as stdout, (output / result["stderr"]).open("wb") as stderr:
        try:
            cwd = inside(workspace, step["cwd"])
            process = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL,
                                       stdout=stdout, stderr=stderr, shell=False,
                                       start_new_session=os.name != "nt")
            try:
                result["actual_exit"] = process.wait(timeout=step["timeout_seconds"])
            except subprocess.TimeoutExpired:
                stop_process(process)
                result["actual_exit"] = process.returncode
                result["status"] = "timeout"
        except (OSError, ValueError) as exc:
            result["status"] = "launch_error"
            result["error"] = str(exc)
    if result["status"] == "failed":
        for name in step["expected_files"]:
            try:
                exists = inside(workspace, name).is_file()
            except ValueError:
                exists = False
            if not exists:
                result["missing_files"].append(name)
        if result["actual_exit"] == step["expected_exit"] and not result["missing_files"]:
            result["status"] = "passed"
    result["duration_seconds"] = round(time.monotonic() - start, 3)
    return result


def write_report(output, report):
    (output / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# README Trial", "", f"Status: **{report['status']}**", "",
             "Only the declared steps were checked. This is not a security sandbox.", "",
             f"Executed {len(report['steps'])} of {report['total_steps']} steps.", "",
             "See report.json for exact arguments, expected files and timing.", ""]
    for index, step in enumerate(report["steps"], 1):
        lines.extend([f"- Step {index}: {step['status']}; exit {step['actual_exit']} (expected {step['expected_exit']}).",
                      f"  [stdout]({step['stdout']}) / [stderr]({step['stderr']})"])
    if "error" in report:
        lines.extend(["", "Setup failed; see the error in report.json."])
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"readme-trial {__version__}")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new evidence directory outside source; retained after execution")
    parser.add_argument("--trust-commands", action="store_true", help="acknowledge commands and source code can access this host")
    args = parser.parse_args(argv)
    try:
        if not args.trust_commands:
            raise ValueError("review the contract and source, then explicitly pass --trust-commands")
        check_source(args.source.absolute())
        source, output = args.source.resolve(), args.output.resolve()
        if output.is_relative_to(source) or source.is_relative_to(output):
            raise ValueError("source and output must not overlap")
        if output.exists():
            raise ValueError("output already exists; choose a new directory")
        contract = load_contract(args.contract)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    report = {"version": 1, "status": "failed", "source": str(source),
              "created_utc": datetime.now(timezone.utc).isoformat(),
              "workspace": "workspace", "total_steps": len(contract["steps"]), "steps": []}
    try:
        output.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        parser.error(str(exc))
    try:
        shutil.copyfile(args.contract, output / "contract.json")
        workspace = output / "workspace"
        shutil.copytree(source, workspace, ignore=shutil.ignore_patterns(".git"))
        for index, step in enumerate(contract["steps"], 1):
            result = execute(step, index, workspace, output)
            report["steps"].append(result)
            write_report(output, report)
            if result["status"] != "passed":
                break
        else:
            report["status"] = "passed"
    except (OSError, ValueError) as exc:
        report["error"] = str(exc)
    write_report(output, report)
    print(f"{report['status']}: {output / 'report.json'}")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
