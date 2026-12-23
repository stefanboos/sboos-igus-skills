#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Re-apply our local fix to Anthropic's aggregate_benchmark.py after ./update-docs.

Upstream reads total_tokens from the run's timing.json only when grading.json
has no timing block. The grader copies timing.json into grading.json, so in
the normal eval flow the tokens column silently falls back to
execution_metrics.output_chars: the benchmark compares output size, not
token usage. This patch always reads tokens from timing.json and keeps
upstream's time source (grading.json first, then timing.json).

Runs as part of ./update-docs so the fix survives every doc refresh.
Fails loudly if upstream's timing block changed shape — then the patch (or
the fix itself, if upstream fixed it) needs a human look.
"""

import sys
from pathlib import Path

import vendored_patch

AGGREGATE_PATH = (
    Path(__file__).resolve().parent.parent
    / "docs/knowledge/anthropic-skill-creator/scripts/aggregate_benchmark.py"
)

TOKENS_UPSTREAM = '''                if result["time_seconds"] == 0.0 and timing_file.exists():
                    try:
                        with open(timing_file) as tf:
                            timing_data = json.load(tf)
                        result["time_seconds"] = timing_data.get("total_duration_seconds", 0.0)
                        result["tokens"] = timing_data.get("total_tokens", 0)
'''

TOKENS_PATCHED = '''                # Tokens exist only in timing.json, so read it even when
                # grading.json already carries the timing
                if timing_file.exists():
                    try:
                        with open(timing_file) as tf:
                            timing_data = json.load(tf)
                        if result["time_seconds"] == 0.0:
                            result["time_seconds"] = timing_data.get("total_duration_seconds", 0.0)
                        result["tokens"] = timing_data.get("total_tokens", 0)
'''

BLOCKS = [(TOKENS_UPSTREAM, TOKENS_PATCHED)]


if __name__ == "__main__":
    raise SystemExit(
        vendored_patch.main(sys.argv, "aggregate_benchmark token fix", AGGREGATE_PATH, BLOCKS)
    )
