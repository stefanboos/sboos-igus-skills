#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Re-apply our local fix to Anthropic's eval viewer page after ./update-docs.

Upstream's Benchmark tab names skill, date, evals and runs per configuration,
but not the models, so the viewer does not say which models produced and
analyzed the numbers. This patch adds the executor and analyzer model from
the benchmark metadata to the tab's header. scripts/patch_aggregate_benchmark.py
writes both models into the metadata.

Runs as part of ./update-docs so the fix survives every doc refresh.
Fails loudly if upstream changed the block this script replaces — then the
patch (or the fix itself, if upstream fixed it) needs a human look.
"""

import sys
from pathlib import Path

import vendored_patch

VIEWER_PAGE_PATH = (
    Path(__file__).resolve().parent.parent
    / "docs/knowledge/anthropic-skill-creator/eval-viewer/viewer.html"
)

MODELS_UPSTREAM = '''      html += (metadata.runs_per_configuration || "?") + " runs per configuration";
'''

MODELS_PATCHED = '''      html += (metadata.runs_per_configuration || "?") + " runs per configuration";
      if (metadata.executor_model) html += " &mdash; Executor model: " + escapeHtml(metadata.executor_model);
      if (metadata.analyzer_model) html += " &mdash; Analyzer model: " + escapeHtml(metadata.analyzer_model);
'''

BLOCKS = [(MODELS_UPSTREAM, MODELS_PATCHED)]


if __name__ == "__main__":
    raise SystemExit(
        vendored_patch.main(sys.argv, "benchmark viewer model fix", VIEWER_PAGE_PATH, BLOCKS)
    )
