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

AGGREGATE_PATH = (
    Path(__file__).resolve().parent.parent
    / "docs/knowledge/anthropic-skill-creator/scripts/aggregate_benchmark.py"
)

UPSTREAM_BLOCK = '''                if result["time_seconds"] == 0.0 and timing_file.exists():
                    try:
                        with open(timing_file) as tf:
                            timing_data = json.load(tf)
                        result["time_seconds"] = timing_data.get("total_duration_seconds", 0.0)
                        result["tokens"] = timing_data.get("total_tokens", 0)
'''

PATCHED_BLOCK = '''                # Tokens exist only in timing.json, so read it even when
                # grading.json already carries the timing
                if timing_file.exists():
                    try:
                        with open(timing_file) as tf:
                            timing_data = json.load(tf)
                        if result["time_seconds"] == 0.0:
                            result["time_seconds"] = timing_data.get("total_duration_seconds", 0.0)
                        result["tokens"] = timing_data.get("total_tokens", 0)
'''


class PatchTargetChanged(Exception):
    """Upstream's timing block no longer matches what this patch expects."""


def apply_token_patch(aggregate_path: Path) -> str:
    content = aggregate_path.read_text()
    if PATCHED_BLOCK in content:
        return "already patched"
    if UPSTREAM_BLOCK not in content:
        raise PatchTargetChanged(
            f"{aggregate_path} has neither the upstream nor the patched timing block. "
            "Upstream changed — review whether the token fix is still needed "
            "and update patch_aggregate_benchmark.py."
        )
    aggregate_path.write_text(content.replace(UPSTREAM_BLOCK, PATCHED_BLOCK))
    return "patched"


def main(argv: list[str]) -> int:
    aggregate_path = Path(argv[1]) if len(argv) > 1 else AGGREGATE_PATH
    try:
        result = apply_token_patch(aggregate_path)
    except PatchTargetChanged as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"aggregate_benchmark token fix: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
