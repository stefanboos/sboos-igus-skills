#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Re-apply our local fixes to Anthropic's aggregate_benchmark.py after ./update-docs.

Tokens: upstream reads total_tokens from the run's timing.json only when
grading.json has no timing block. The grader copies timing.json into
grading.json, so in the normal eval flow the tokens column silently falls
back to execution_metrics.output_chars: the benchmark compares output size,
not token usage. This patch always reads tokens from timing.json and keeps
upstream's time source (grading.json first, then timing.json).

Run counts: upstream hardcodes runs_per_configuration to 3. This patch
counts the graded runs per eval for each configuration and reports the
smallest count, so the report never overstates how many runs back the
numbers. It warns when the evals of a configuration differ. If the
configurations differ, the value is a string such as
"12 with_skill / 5 without_skill", which the viewer and benchmark.md print
as they are.

Runs as part of ./update-docs so the fixes survive every doc refresh.
Fails loudly if any patched block changed shape upstream — then the patch
(or the fix itself, if upstream fixed it) needs a human look.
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

RUN_COUNTS_HELPER_UPSTREAM = '''    return run_summary


'''

RUN_COUNTS_HELPER_PATCHED = '''    return run_summary


def runs_per_configuration(results: dict, eval_ids: list) -> int | str:
    """Smallest number of graded runs per eval, for each configuration.

    A number when all configurations agree, otherwise e.g.
    "12 with_skill / 5 without_skill". The smallest count never overstates
    how many runs back the numbers.
    """
    counts = {}
    for config, config_results in results.items():
        per_eval = {eval_id: 0 for eval_id in eval_ids}
        for r in config_results:
            per_eval[r["eval_id"]] += 1
        most = max(per_eval.values())
        fewer = [f"eval {eval_id} ({n})" for eval_id, n in per_eval.items() if n < most]
        if fewer:
            print(f"Warning: {config} has fewer runs in {', '.join(fewer)} than in other evals ({most})")
        counts[config] = min(per_eval.values())
    if len(set(counts.values())) <= 1:
        return next(iter(counts.values()), 0)
    return " / ".join(f"{n} {config}" for config, n in counts.items())


'''

RUN_COUNTS_METADATA_UPSTREAM = '''            "runs_per_configuration": 3
'''

RUN_COUNTS_METADATA_PATCHED = '''            "runs_per_configuration": runs_per_configuration(results, eval_ids)
'''

BLOCKS = [
    (TOKENS_UPSTREAM, TOKENS_PATCHED),
    (RUN_COUNTS_HELPER_UPSTREAM, RUN_COUNTS_HELPER_PATCHED),
    (RUN_COUNTS_METADATA_UPSTREAM, RUN_COUNTS_METADATA_PATCHED),
]


if __name__ == "__main__":
    raise SystemExit(
        vendored_patch.main(sys.argv, "aggregate_benchmark fixes", AGGREGATE_PATH, BLOCKS)
    )
