#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///
"""Acceptance test: the vendored aggregate_benchmark.py reports real run counts.

Runs the script in docs/knowledge as a skill author would. Fails when the
vendored copy lacks the local run-count fix, e.g. after a re-fetch from
upstream that skipped the patch scripts.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL_CREATOR = Path(__file__).resolve().parent.parent / "docs/knowledge/anthropic-skill-creator"
AGGREGATE_SCRIPT = SKILL_CREATOR / "scripts/aggregate_benchmark.py"
REVIEW_SCRIPT = SKILL_CREATOR / "eval-viewer/generate_review.py"
VIEWER_TEMPLATE = SKILL_CREATOR / "eval-viewer/viewer.html"


def write_run(workspace, eval_id, config, run_number, graded=True):
    run_dir = workspace / f"eval-{eval_id}" / config / f"run-{run_number}"
    (run_dir / "outputs").mkdir(parents=True)
    (run_dir / "outputs" / "result.md").write_text("output\n")
    if graded:
        (run_dir / "grading.json").write_text(json.dumps({
            "summary": {"pass_rate": 1.0, "passed": 1, "failed": 0, "total": 1},
            "expectations": [{"text": "x", "passed": True, "evidence": "y"}],
        }))


def write_workspace(workspace, runs):
    """runs: {eval_id: {config: number of graded runs}}"""
    for eval_id, configs in runs.items():
        for config, count in configs.items():
            for run_number in range(1, count + 1):
                write_run(workspace, eval_id, config, run_number)


def aggregate(workspace):
    out = subprocess.run(
        [sys.executable, str(AGGREGATE_SCRIPT), str(workspace)],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr
    benchmark = json.loads((workspace / "benchmark.json").read_text())
    markdown = (workspace / "benchmark.md").read_text()
    return benchmark["metadata"]["runs_per_configuration"], markdown, out.stdout


def warnings(stdout):
    return [line for line in stdout.splitlines() if line.startswith("Warning:")]


def test_equal_counts_are_a_number(tmp_path):
    write_workspace(tmp_path, {
        1: {"with_skill": 2, "without_skill": 2},
        2: {"with_skill": 2, "without_skill": 2},
    })
    runs, markdown, _ = aggregate(tmp_path)
    assert runs == 2
    assert "(2 runs each per configuration)" in markdown


def test_configurations_with_different_counts_name_each_count(tmp_path):
    """The eval process allows fewer baseline runs than with-skill runs."""
    write_workspace(tmp_path, {
        1: {"with_skill": 3, "without_skill": 1},
        2: {"with_skill": 3, "without_skill": 1},
    })
    runs, markdown, _ = aggregate(tmp_path)
    assert runs == "3 with_skill / 1 without_skill"
    assert "(3 with_skill / 1 without_skill runs each per configuration)" in markdown


def test_ungraded_runs_do_not_count(tmp_path):
    write_workspace(tmp_path, {1: {"with_skill": 2, "without_skill": 2}})
    write_run(tmp_path, 1, "with_skill", 3, graded=False)
    runs, _, _ = aggregate(tmp_path)
    assert runs == 2


def test_no_graded_runs_report_zero(tmp_path):
    write_run(tmp_path, 1, "with_skill", 1, graded=False)
    write_run(tmp_path, 1, "without_skill", 1, graded=False)
    runs, _, stdout = aggregate(tmp_path)
    assert runs == 0
    assert warnings(stdout) == [
        f"Warning: grading.json not found in {tmp_path}/eval-1/{config}/run-1"
        for config in ("with_skill", "without_skill")
    ]


def test_uneven_run_counts_across_evals_report_smallest_and_warn(tmp_path):
    write_workspace(tmp_path, {
        1: {"with_skill": 3, "without_skill": 2},
        2: {"with_skill": 2, "without_skill": 2},
    })
    runs, _, stdout = aggregate(tmp_path)
    assert runs == 2
    assert warnings(stdout) == ["Warning: with_skill has fewer runs in eval 2 (2) than in other evals (3)"]


def test_eval_without_runs_in_a_configuration_counts_as_zero(tmp_path):
    write_workspace(tmp_path, {
        1: {"with_skill": 2, "without_skill": 2},
        2: {"with_skill": 2},
    })
    runs, _, stdout = aggregate(tmp_path)
    assert runs == "2 with_skill / 0 without_skill"
    assert warnings(stdout) == ["Warning: without_skill has fewer runs in eval 2 (0) than in other evals (2)"]


def test_viewer_shows_the_run_counts(tmp_path):
    workspace = tmp_path / "workspace"
    write_workspace(workspace, {1: {"with_skill": 3, "without_skill": 1}})
    aggregate(workspace)
    html_path = tmp_path / "review.html"
    out = subprocess.run(
        [sys.executable, str(REVIEW_SCRIPT), str(workspace),
         "--benchmark", str(workspace / "benchmark.json"), "--static", str(html_path)],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr
    embedded = re.search(r"const EMBEDDED_DATA = (\{.*\});", html_path.read_text())
    metadata = json.loads(embedded.group(1))["benchmark"]["metadata"]
    assert metadata["runs_per_configuration"] == "3 with_skill / 1 without_skill"
    # The viewer prints the value as is, so a string needs no viewer patch
    assert 'html += (metadata.runs_per_configuration || "?") + " runs per configuration";' in (
        VIEWER_TEMPLATE.read_text()
    )


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
