#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///
"""Acceptance test: the benchmark records the executor and analyzer model.

Runs the vendored aggregate_benchmark.py in docs/knowledge as a skill author
would and checks the vendored eval viewer. Fails when the vendored copies
lack the local model fix, e.g. after a re-fetch from upstream that skipped
the patches.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SKILL_CREATOR = Path(__file__).resolve().parents[2] / "docs/knowledge/anthropic-skill-creator"
AGGREGATE_SCRIPT = SKILL_CREATOR / "scripts/aggregate_benchmark.py"
VIEWER_TEMPLATE = SKILL_CREATOR / "eval-viewer/viewer.html"

EXECUTOR_MODEL = "claude-haiku-4-5"
ANALYZER_MODEL = "claude-opus-4-1"


def write_workspace(workspace):
    for config in ("with_skill", "without_skill"):
        run_dir = workspace / "eval-1" / config / "run-1"
        run_dir.mkdir(parents=True)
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


def test_viewer_shows_both_models():
    """The viewer renders the metadata keys that the aggregator writes.

    The embedding of benchmark.json into the page is covered by
    test_viewer_shows_the_run_counts.
    """
    viewer = VIEWER_TEMPLATE.read_text()
    assert "metadata.executor_model" in viewer
    assert "metadata.analyzer_model" in viewer
    # The patched lines call escapeHtml, which lies outside the patch's
    # context lines, so an upstream rename would not stop the patch applying
    assert "function escapeHtml(" in viewer


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
