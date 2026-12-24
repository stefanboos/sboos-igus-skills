#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///
"""Acceptance test: the benchmark records the executor and analyzer model.

Runs the vendored aggregate_benchmark.py and eval viewer in docs/knowledge as
a skill author would. Fails when the vendored copies lack the local model
fix, e.g. after a re-fetch from upstream that skipped the patch scripts.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_CREATOR = SCRIPTS_DIR.parent / "docs/knowledge/anthropic-skill-creator"
AGGREGATE_SCRIPT = SKILL_CREATOR / "scripts/aggregate_benchmark.py"
REVIEW_SCRIPT = SKILL_CREATOR / "eval-viewer/generate_review.py"
RENDER_SCRIPT = SCRIPTS_DIR / "render_benchmark_tab.js"

EXECUTOR_MODEL = "claude-haiku-4-5"
ANALYZER_MODEL = "claude-opus-4-1"


def write_workspace(workspace):
    for config in ("with_skill", "without_skill"):
        run_dir = workspace / "eval-1" / config / "run-1"
        (run_dir / "outputs").mkdir(parents=True)
        (run_dir / "outputs" / "result.md").write_text("output\n")
        (run_dir / "grading.json").write_text(json.dumps({
            "summary": {"pass_rate": 1.0, "passed": 1, "failed": 0, "total": 1},
            "expectations": [{"text": "x", "passed": True, "evidence": "y"}],
        }))


def aggregate(workspace, *model_args):
    write_workspace(workspace)
    out = subprocess.run(
        [sys.executable, str(AGGREGATE_SCRIPT), str(workspace), *model_args],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr
    benchmark = json.loads((workspace / "benchmark.json").read_text())
    markdown = (workspace / "benchmark.md").read_text()
    return benchmark["metadata"], markdown


def aggregate_with_models(workspace):
    return aggregate(
        workspace, "--executor-model", EXECUTOR_MODEL, "--analyzer-model", ANALYZER_MODEL
    )


def test_metadata_records_both_models(tmp_path):
    metadata, _ = aggregate_with_models(tmp_path)
    assert metadata["executor_model"] == EXECUTOR_MODEL
    assert metadata["analyzer_model"] == ANALYZER_MODEL


def test_markdown_names_both_models(tmp_path):
    _, markdown = aggregate_with_models(tmp_path)
    assert f"**Executor model**: {EXECUTOR_MODEL}\n" in markdown
    assert f"**Analyzer model**: {ANALYZER_MODEL}\n" in markdown


def test_without_flags_the_upstream_placeholder_stays(tmp_path):
    metadata, _ = aggregate(tmp_path)
    assert metadata["executor_model"] == "<model-name>"
    assert metadata["analyzer_model"] == "<model-name>"


@pytest.mark.skipif(shutil.which("node") is None, reason="node renders the viewer")
def test_viewer_shows_both_models(tmp_path):
    workspace = tmp_path / "workspace"
    aggregate_with_models(workspace)
    html_path = tmp_path / "review.html"
    out = subprocess.run(
        [sys.executable, str(REVIEW_SCRIPT), str(workspace),
         "--benchmark", str(workspace / "benchmark.json"), "--static", str(html_path)],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr
    rendered = subprocess.run(
        ["node", str(RENDER_SCRIPT), str(html_path)],
        capture_output=True,
        text=True,
    )
    assert rendered.returncode == 0, rendered.stderr
    header = rendered.stdout.split("</p>")[0]
    assert f"Executor model: {EXECUTOR_MODEL}" in header
    assert f"Analyzer model: {ANALYZER_MODEL}" in header


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
