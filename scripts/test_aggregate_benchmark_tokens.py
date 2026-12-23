#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///
"""Acceptance test: the vendored aggregate_benchmark.py reports token usage.

Runs the script in docs/knowledge as a skill author would. Fails when the
vendored copy lacks the local token fix, e.g. after a re-fetch from upstream
without re-running ./update-docs.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

AGGREGATE_SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "docs/knowledge/anthropic-skill-creator/scripts/aggregate_benchmark.py"
)

WITH_SKILL = {"total_tokens": 84852, "output_chars": 1111}
WITHOUT_SKILL = {"total_tokens": 40000, "output_chars": 2222}

GRADING_SECONDS = 23.3
TIMING_FILE_SECONDS = 99.9


def write_run(workspace, config, tokens, grading_has_timing):
    run_dir = workspace / "eval-1" / config / "run-1"
    run_dir.mkdir(parents=True)
    grading = {
        "summary": {"pass_rate": 1.0, "passed": 1, "failed": 0, "total": 1},
        "execution_metrics": {
            "total_tool_calls": 3,
            "output_chars": tokens["output_chars"],
            "errors_encountered": 0,
        },
        "expectations": [{"text": "x", "passed": True, "evidence": "y"}],
    }
    if grading_has_timing:
        grading["timing"] = {
            "executor_duration_seconds": 20.0,
            "grader_duration_seconds": 3.3,
            "total_duration_seconds": GRADING_SECONDS,
        }
    (run_dir / "grading.json").write_text(json.dumps(grading))
    (run_dir / "timing.json").write_text(json.dumps({
        "total_tokens": tokens["total_tokens"],
        "duration_ms": int(TIMING_FILE_SECONDS * 1000),
        "total_duration_seconds": TIMING_FILE_SECONDS,
    }))


def aggregate(tmp_path, grading_has_timing):
    workspace = tmp_path / "workspace"
    write_run(workspace, "with_skill", WITH_SKILL, grading_has_timing)
    write_run(workspace, "without_skill", WITHOUT_SKILL, grading_has_timing)
    out = subprocess.run(
        [sys.executable, str(AGGREGATE_SCRIPT), str(workspace)],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr
    benchmark = json.loads((workspace / "benchmark.json").read_text())
    markdown = (workspace / "benchmark.md").read_text()
    return benchmark, markdown


def run_tokens(benchmark):
    return {run["configuration"]: run["result"]["tokens"] for run in benchmark["runs"]}


def assert_reports_total_tokens(benchmark, markdown):
    expected_tokens_with_skill = WITH_SKILL["total_tokens"]
    expected_tokens_without_skill = WITHOUT_SKILL["total_tokens"]
    expected_delta = f"{expected_tokens_with_skill - expected_tokens_without_skill:+d}"
    assert run_tokens(benchmark) == {
        "with_skill": expected_tokens_with_skill,
        "without_skill": expected_tokens_without_skill,
    }
    summary = benchmark["run_summary"]
    assert summary["with_skill"]["tokens"]["mean"] == expected_tokens_with_skill
    assert summary["without_skill"]["tokens"]["mean"] == expected_tokens_without_skill
    assert summary["delta"]["tokens"] == expected_delta
    assert (
        f"| Tokens | {expected_tokens_with_skill} ± 0 | {expected_tokens_without_skill} ± 0 | "
        f"{expected_delta} |"
    ) in markdown


def test_tokens_come_from_timing_json_when_grading_has_timing(tmp_path):
    """The normal eval flow: the grader copies timing.json into grading.json.

    Upstream reads total_tokens from timing.json only when grading.json has
    no timing block. Otherwise it silently reports execution_metrics.output_chars
    as tokens, so the benchmark compares output size, not token usage.
    """
    benchmark, markdown = aggregate(tmp_path, grading_has_timing=True)
    assert_reports_total_tokens(benchmark, markdown)


def test_tokens_come_from_timing_json_when_grading_lacks_timing(tmp_path):
    benchmark, markdown = aggregate(tmp_path, grading_has_timing=False)
    assert_reports_total_tokens(benchmark, markdown)


def test_time_still_prefers_grading_timing(tmp_path):
    benchmark, _ = aggregate(tmp_path, grading_has_timing=True)
    times = {run["configuration"]: run["result"]["time_seconds"] for run in benchmark["runs"]}
    assert times == {"with_skill": GRADING_SECONDS, "without_skill": GRADING_SECONDS}


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
