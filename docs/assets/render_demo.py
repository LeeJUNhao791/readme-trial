#!/usr/bin/env python3
"""Render a 15-second offline terminal demo GIF and sanitized transcript for readme-trial.

Runs the real `skills/readme-trial/scripts/readme_trial.py` CLI against the bundled
synthetic fixture `examples/missing-reports`:
  1. `examples/failing.json` with `--trust-commands` -> exit 1 (`status: "failed"`,
     stops at step 1 with `FileNotFoundError`, retains workspace/report; source untouched).
  2. `examples/corrected.json` with `--trust-commands` -> exit 0 (`status: "passed"`,
     step 1 creates `reports/`, step 2 writes `reports/result.txt`).
  3. Missing `--trust-commands` guard -> exit 2 (refused; no output directory created).

Usage (from repository root, requires Pillow locally for GIF rendering):
    python -B docs/assets/render_demo.py
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from typing import Any

ASSETS_DIR = Path(__file__).resolve().parent
REPO_ROOT = ASSETS_DIR.parents[1]
CLI_REL = "skills/readme-trial/scripts/readme_trial.py"
CLI_PATH = REPO_ROOT / CLI_REL
SOURCE_REL = "examples/missing-reports"
FAIL_CONTRACT_REL = "examples/failing.json"
PASS_CONTRACT_REL = "examples/corrected.json"

_HOME_USER = Path.home().name
_FORBIDDEN_PARTS = [
    r"(?<![A-Za-z])[A-Za-z]:[\\/]+",
    r"/(?:Users|home)/",
    r"AppData",
    r"/(?:Volumes|mnt|media)/",
    r"(?:sk-|ghp_|github_pat_|AKIA|AIza|xoxb-)[A-Za-z0-9_\-]+",
]
if len(_HOME_USER) >= 3:
    _FORBIDDEN_PARTS.insert(0, re.escape(_HOME_USER))
FORBIDDEN_RE = re.compile("|".join(_FORBIDDEN_PARTS), re.IGNORECASE)


def _path_variants(path_obj: Path) -> set[str]:
    raw_forms = {str(path_obj)}
    try:
        raw_forms.add(str(path_obj.resolve()))
    except OSError:
        pass
    variants: set[str] = set()
    for form in raw_forms:
        variants.add(form)
        variants.add(form.replace("\\", "/"))
        variants.add(form.replace("/", "\\"))
        variants.add(form.replace("\\", "\\\\"))
    return variants


def _sanitize_text(text: str, extra_replacements: list[tuple[Path, str]]) -> str:
    """Redact host-specific paths, temp dirs, Python prefixes, usernames, and secrets."""
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")

    replacements: list[tuple[Path, str]] = [
        *extra_replacements,
        (Path(sys.executable), "<PYTHON>"),
        (Path(sys.executable).parent, "<PYTHON_DIR>"),
        (Path(sys.prefix), "<PYTHON_DIR>"),
        (Path(sys.base_prefix), "<PYTHON_DIR>"),
        (REPO_ROOT, "<REPO_ROOT>"),
        (Path.home(), "<USER_HOME>"),
    ]
    pairs: list[tuple[str, str]] = []
    for path_obj, token in replacements:
        for variant in _path_variants(path_obj):
            if variant:
                pairs.append((variant, token))
    for raw, token in sorted(pairs, key=lambda item: len(item[0]), reverse=True):
        cleaned = cleaned.replace(raw, token)

    # Normalize timestamps inside report.json only for deterministic readability
    cleaned = re.sub(
        r'"created_utc":\s*"[^"]+"',
        '"created_utc": "<UTC_TIMESTAMP>"',
        cleaned,
    )
    cleaned = re.sub(
        r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"']+",
        "<USER_HOME>",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"/(?:Users|home)/[^/\s\"']+", "<USER_HOME>", cleaned)
    cleaned = re.sub(
        r"(?:sk-|ghp_|github_pat_|AKIA|AIza|xoxb-)[A-Za-z0-9_\-]+",
        "<REDACTED_SECRET>",
        cleaned,
    )
    _assert_sanitized(cleaned, "transcript")
    return cleaned


def _assert_sanitized(text: str, label: str) -> None:
    match = FORBIDDEN_RE.search(text)
    if match:
        raise RuntimeError(f"Sanitization check failed in {label}: {match.group(0)!r}")


def _run_cli(*args: str) -> tuple[subprocess.CompletedProcess[str], float]:
    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, "-B", str(CLI_PATH), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return proc, (time.perf_counter() - t0) * 1000.0


def _load_font(paths: list[str], size: int) -> Any:
    from PIL import ImageFont

    for fp in paths:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def _truncate(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _write_demo_gif(
    gif_path: Path,
    fail_rep: dict[str, Any],
    pass_rep: dict[str, Any],
    fail_ms: float,
    pass_ms: float,
    fail_exit: int,
    pass_exit: int,
    guard_exit: int,
    fail_err_line: str,
    guard_err_line: str,
) -> None:
    """Render a crisp 15-second terminal demo GIF (1040x500, 12 frames = 15,000 ms)."""
    from PIL import Image, ImageDraw

    width, height = 1040, 500
    font_candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "DejaVuSansMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]
    bold_candidates = [
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "DejaVuSansMono-Bold.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]

    font = _load_font(font_candidates, 14)
    font_bold = _load_font(bold_candidates, 14)
    font_title = _load_font(bold_candidates, 14)
    font_small = _load_font(font_candidates, 13)

    c_bg = "#0b1020"
    c_chrome = "#111933"
    c_border = "#253252"
    c_text = "#e2e8f0"
    c_muted = "#94a3b8"
    c_cyan = "#38bdf8"
    c_green = "#34d399"
    c_red = "#f87171"
    c_amber = "#fbbf24"

    f_step = fail_rep["steps"][0]
    p_step1 = pass_rep["steps"][0]
    p_step2 = pass_rep["steps"][1]

    s1_cmd: list[tuple[str, bool, str]] = [
        (c_cyan, True, f"$ python {CLI_REL} --source {SOURCE_REL} \\"),
        (c_cyan, True, f"    --contract {FAIL_CONTRACT_REL} --output <OUT_DIR>/fail --trust-commands"),
    ]
    s1_body: list[tuple[str, bool, str]] = [
        (
            c_red,
            True,
            f"[FAIL] exit={fail_exit} | status=\"{fail_rep['status']}\" | total_steps={fail_rep['total_steps']} | {fail_ms:.0f} ms offline",
        ),
        (c_muted, False, "  stdout: failed: <OUT_DIR>/fail/report.json"),
        (
            c_red,
            False,
            f"  - step 1 \"{f_step['name']}\": actual_exit={f_step['actual_exit']}, status=\"{f_step['status']}\"",
        ),
        (c_amber, False, f"  - missing_files: {json.dumps(f_step['missing_files'])}"),
        (c_amber, False, f"  ! step-001.stderr.txt: {_truncate(fail_err_line, 86)}"),
        (c_text, False, "  - workspace/ retained for debugging; examples/missing-reports untouched"),
        (c_red, True, f"$ echo $?  -> {fail_exit}  (stops at first failed step; child exit preserved in report.json)"),
    ]

    s2_cmd: list[tuple[str, bool, str]] = [
        (c_cyan, True, f"$ python {CLI_REL} --source {SOURCE_REL} \\"),
        (c_cyan, True, f"    --contract {PASS_CONTRACT_REL} --output <OUT_DIR>/pass --trust-commands"),
    ]
    s2_body: list[tuple[str, bool, str]] = [
        (
            c_green,
            True,
            f"[PASS] exit={pass_exit} | status=\"{pass_rep['status']}\" | total_steps={pass_rep['total_steps']} | {pass_ms:.0f} ms offline",
        ),
        (c_muted, False, "  stdout: passed: <OUT_DIR>/pass/report.json"),
        (
            c_green,
            False,
            f"  - step 1 \"{p_step1['name']}\": actual_exit={p_step1['actual_exit']}, status=\"{p_step1['status']}\"",
        ),
        (
            c_green,
            False,
            f"  - step 2 \"{p_step2['name']}\": actual_exit={p_step2['actual_exit']}, missing_files={json.dumps(p_step2['missing_files'])}",
        ),
        (c_cyan, False, "  [EVIDENCE] contract.json, report.json, report.md, step logs & workspace/"),
        (c_green, True, f"$ echo $?  -> {pass_exit}  (workspace/reports/result.txt created; source untouched)"),
    ]

    s3_all: list[tuple[str, bool, str]] = [
        *s2_cmd,
        s2_body[0],
        s2_body[2],
        s2_body[3],
        s2_body[5],
        (c_muted, False, ""),
        (c_cyan, True, f"$ python {CLI_REL} --source {SOURCE_REL} \\"),
        (c_cyan, True, f"    --contract {PASS_CONTRACT_REL} --output <OUT_DIR>/no-trust"),
        (c_amber, True, f"[GUARD] exit={guard_exit} | refused without --trust-commands (no output created)"),
        (c_amber, False, f"  [stderr] {_truncate(guard_err_line, 96)}"),
        (c_muted, False, ""),
        (c_cyan, False, "Synthetic fixture replay | Python 3.11+ stdlib | Not a security sandbox | Exit 0 / 1 / 2"),
    ]

    # 12 frames totaling exactly 15,000 ms
    frame_specs: list[tuple[str, list[tuple[str, bool, str]], int, float, str]] = [
        ("1/3 Failing Contract (exit 1)", s1_cmd, 700, 0.08, c_red),
        ("1/3 Failing Contract (exit 1)", s1_cmd + s1_body[:2], 1000, 0.16, c_red),
        ("1/3 Failing Contract (exit 1)", s1_cmd + s1_body[:4], 1100, 0.25, c_red),
        ("1/3 Failing Contract (exit 1)", s1_cmd + s1_body[:5], 1200, 0.34, c_red),
        ("1/3 Failing Contract (exit 1)", s1_cmd + s1_body, 2200, 0.42, c_red),
        ("2/3 Corrected Contract (exit 0)", s2_cmd, 700, 0.50, c_green),
        ("2/3 Corrected Contract (exit 0)", s2_cmd + s2_body[:3], 1000, 0.60, c_green),
        ("2/3 Corrected Contract (exit 0)", s2_cmd + s2_body[:5], 1100, 0.69, c_green),
        ("2/3 Corrected Contract (exit 0)", s2_cmd + s2_body, 1900, 0.76, c_green),
        ("3/3 Trust Guard (exit 2)", s3_all[:9], 900, 0.84, c_amber),
        ("3/3 Trust Guard (exit 2)", s3_all[:11], 1200, 0.92, c_amber),
        ("3/3 Trust Guard (exit 2)", s3_all, 2000, 1.00, c_amber),
    ]

    total_ms = sum(spec[2] for spec in frame_specs)
    assert total_ms == 15000, f"Expected 15000 ms total duration, got {total_ms}"

    frames: list[Image.Image] = []
    durations: list[int] = []
    max_text_right = 0.0

    for stage_label, lines, duration_ms, progress, bar_color in frame_specs:
        img = Image.new("RGB", (width, height), c_bg)
        draw = ImageDraw.Draw(img)

        draw.rounded_rectangle([(8, 8), (width - 9, height - 9)], radius=14, fill=c_bg, outline=c_border, width=2)
        draw.rounded_rectangle([(10, 10), (width - 11, 48)], radius=12, fill=c_chrome)
        draw.rectangle([(10, 34), (width - 11, 48)], fill=c_chrome)
        draw.line([(10, 48), (width - 11, 48)], fill=c_border, width=1)

        draw.ellipse([(26, 23), (38, 35)], fill="#ef4444")
        draw.ellipse([(46, 23), (58, 35)], fill="#f59e0b")
        draw.ellipse([(66, 23), (78, 35)], fill="#10b981")

        draw.text((96, 21), "readme-trial — Onboarding Contract Trial Runner", fill=c_text, font=font_title)
        pill_w = 278
        draw.rounded_rectangle([(width - pill_w - 22, 17), (width - 22, 41)], radius=10, fill="#1e293b", outline="#334155")
        pill_text_w = draw.textlength(stage_label, font=font_small)
        pill_x = width - pill_w - 22 + (pill_w - pill_text_w) / 2
        draw.text((pill_x, 22), stage_label, fill=c_cyan, font=font_small)

        y = 66
        line_h = 28 if len(lines) <= 13 else 26
        for color, is_bold, text in lines:
            _assert_sanitized(text, f"GIF frame ({stage_label})")
            fnt = font_bold if is_bold else font
            if text:
                tw = draw.textlength(text, font=fnt)
                max_text_right = max(max_text_right, 28 + tw)
                draw.text((28, y), text, fill=color, font=fnt)
            y += line_h

        assert y <= height - 34, f"Vertical overflow: y={y} exceeds bar margin in stage {stage_label!r}"

        bar_y = height - 28
        draw.rounded_rectangle([(28, bar_y), (width - 28, bar_y + 8)], radius=4, fill="#1e293b")
        fill_w = max(12, int((width - 56) * progress))
        draw.rounded_rectangle([(28, bar_y), (28 + fill_w, bar_y + 8)], radius=4, fill=bar_color)

        frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64))
        durations.append(duration_ms)

    assert max_text_right <= width - 26, f"Horizontal overflow: max_text_right={max_text_right:.1f} > {width - 26}"

    gif_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="readme_trial_demo_") as tmp:
        out_dir = Path(tmp)
        fail_out = out_dir / "fail"
        pass_out = out_dir / "pass"
        guard_out = out_dir / "no-trust"

        # 1. Failing contract -> exit 1
        fail_proc, fail_ms = _run_cli(
            "--source", SOURCE_REL,
            "--contract", FAIL_CONTRACT_REL,
            "--output", str(fail_out),
            "--trust-commands",
        )
        assert fail_proc.returncode == 1, f"Expected exit 1, got {fail_proc.returncode}: {fail_proc.stderr}"
        fail_rep = json.loads((fail_out / "report.json").read_text(encoding="utf-8"))
        assert fail_rep["status"] == "failed"
        fail_stderr_txt = (fail_out / "step-001.stderr.txt").read_text(encoding="utf-8")
        fail_err_line = next(
            (ln.strip() for ln in reversed(fail_stderr_txt.splitlines()) if ln.strip()),
            "",
        )

        # 2. Corrected contract -> exit 0
        pass_proc, pass_ms = _run_cli(
            "--source", SOURCE_REL,
            "--contract", PASS_CONTRACT_REL,
            "--output", str(pass_out),
            "--trust-commands",
        )
        assert pass_proc.returncode == 0, f"Expected exit 0, got {pass_proc.returncode}: {pass_proc.stderr}"
        pass_rep = json.loads((pass_out / "report.json").read_text(encoding="utf-8"))
        assert pass_rep["status"] == "passed"
        assert (pass_out / "workspace/reports/result.txt").is_file()

        # 3. Missing --trust-commands guard -> exit 2
        guard_proc, _guard_ms = _run_cli(
            "--source", SOURCE_REL,
            "--contract", PASS_CONTRACT_REL,
            "--output", str(guard_out),
        )
        assert guard_proc.returncode == 2, f"Expected exit 2, got {guard_proc.returncode}"
        assert not guard_out.exists(), "Output directory must not be created when --trust-commands is omitted"
        guard_err_line = next(
            (ln.strip() for ln in reversed(guard_proc.stderr.splitlines()) if ln.strip()),
            "",
        )

        fail_rep_raw = (fail_out / "report.json").read_text(encoding="utf-8").rstrip("\n")
        pass_rep_raw = (pass_out / "report.json").read_text(encoding="utf-8").rstrip("\n")

        transcript_raw = "\n".join(
            [
                "# readme-trial — Offline CLI Execution Transcript",
                f"# Provenance: Executed locally via `python -B {CLI_REL}` (Python {sys.version.split()[0]} stdlib) on bundled fixtures under examples/.",
                "# Boundary: Synthetic offline replay only (not a security sandbox; host Python/OS reused).",
                "# Redactions: Host-specific paths replaced with <OUT_DIR>, <REPO_ROOT>, <PYTHON>, <PYTHON_DIR>, <USER_HOME>; created_utc replaced with <UTC_TIMESTAMP>.",
                "",
                "=== 1/3 Failing contract on examples/missing-reports ===",
                f"$ python -B {CLI_REL} --source {SOURCE_REL} --contract {FAIL_CONTRACT_REL} --output <OUT_DIR>/fail --trust-commands",
                fail_proc.stdout.rstrip("\n"),
                f"[exit_code={fail_proc.returncode}]",
                "",
                "--- <OUT_DIR>/fail/report.json ---",
                fail_rep_raw,
                "",
                "--- <OUT_DIR>/fail/step-001.stderr.txt ---",
                fail_stderr_txt.rstrip("\n"),
                "",
                "=== 2/3 Corrected contract on examples/missing-reports ===",
                f"$ python -B {CLI_REL} --source {SOURCE_REL} --contract {PASS_CONTRACT_REL} --output <OUT_DIR>/pass --trust-commands",
                pass_proc.stdout.rstrip("\n"),
                f"[exit_code={pass_proc.returncode}]",
                "",
                "--- <OUT_DIR>/pass/report.json ---",
                pass_rep_raw,
                "",
                "=== 3/3 Trust guard: missing --trust-commands ===",
                f"$ python -B {CLI_REL} --source {SOURCE_REL} --contract {PASS_CONTRACT_REL} --output <OUT_DIR>/no-trust",
                "[stderr]",
                guard_proc.stderr.rstrip("\n"),
                f"[exit_code={guard_proc.returncode}]",
                "output_dir_created: false",
                "",
            ]
        )

        transcript_clean = _sanitize_text(transcript_raw, [(out_dir, "<OUT_DIR>")])
        fail_err_clean = _sanitize_text(fail_err_line, [(out_dir, "<OUT_DIR>")]).replace("reports\\\\result.txt", "reports/result.txt").replace("reports\\result.txt", "reports/result.txt")
        guard_err_clean = _sanitize_text(guard_err_line, [(out_dir, "<OUT_DIR>")])

        transcript_path = ASSETS_DIR / "readme-trial-demo-transcript.txt"
        transcript_path.write_text(transcript_clean, encoding="utf-8", newline="\n")

        gif_path = ASSETS_DIR / "readme-trial-demo.gif"
        _write_demo_gif(
            gif_path,
            fail_rep,
            pass_rep,
            fail_ms,
            pass_ms,
            fail_proc.returncode,
            pass_proc.returncode,
            guard_proc.returncode,
            fail_err_clean,
            guard_err_clean,
        )

    print(f"Wrote {transcript_path} ({transcript_path.stat().st_size} bytes)")
    print(f"Wrote {gif_path} ({gif_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
