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
counts the graded runs per eval and reports each configuration's smallest
count, so the report never overstates how many runs back the numbers. It
warns when the evals of a configuration have different run counts. If the
configurations' counts differ, the value is a string such as
"12 with_skill / 5 without_skill", which the viewer and benchmark.md print
unchanged.

Models: upstream hardcodes executor_model and analyzer_model to
"<model-name>", so the report does not say which models produced and
analyzed the numbers. This patch adds --executor-model and --analyzer-model,
writes them into the metadata and names both in benchmark.md. Without the
flags, the upstream placeholder stays.

Runs as part of ./update-docs so the fixes survive every doc refresh.
Fails loudly if upstream changed any block this script replaces — then the
patch (or the fix itself, if upstream fixed it) needs a human look.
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
    """How many graded runs back the benchmark numbers.

    Local patch (scripts/patch_aggregate_benchmark.py); upstream hardcodes 3.
    Reports each configuration's smallest per-eval run count and warns when
    its evals have different run counts.
    """
    smallest_count_by_config = {}
    for config, runs in results.items():
        run_count_by_eval = count_runs_by_eval(runs, eval_ids)
        warn_about_uneven_run_counts(config, run_count_by_eval)
        smallest_count_by_config[config] = min(run_count_by_eval.values(), default=0)
    return format_run_counts(smallest_count_by_config)


def count_runs_by_eval(runs: list, eval_ids: list) -> dict:
    """Graded runs per eval. An eval without runs counts as 0."""
    run_count_by_eval = {eval_id: 0 for eval_id in eval_ids}
    for run in runs:
        run_count_by_eval[run["eval_id"]] += 1
    return run_count_by_eval


def warn_about_uneven_run_counts(config: str, run_count_by_eval: dict) -> None:
    largest_count = max(run_count_by_eval.values(), default=0)
    evals_with_fewer = [
        f"eval {eval_id} ({count})"
        for eval_id, count in run_count_by_eval.items()
        if count < largest_count
    ]
    if evals_with_fewer:
        print(f"Warning: {config} has fewer runs in {', '.join(evals_with_fewer)} "
              f"than in other evals ({largest_count})")


def format_run_counts(smallest_count_by_config: dict) -> int | str:
    if not smallest_count_by_config:
        return 0  # no configurations found

    distinct_counts = set(smallest_count_by_config.values())
    if len(distinct_counts) == 1:
        # All configurations have the same count: keep upstream's type, a number
        return distinct_counts.pop()

    # Counts differ: name each count, e.g. "12 with_skill / 5 without_skill"
    parts = [f"{count} {config}" for config, count in smallest_count_by_config.items()]
    return " / ".join(parts)


'''

RUN_COUNTS_METADATA_UPSTREAM = '''            "runs_per_configuration": 3
'''

RUN_COUNTS_METADATA_PATCHED = '''            "runs_per_configuration": runs_per_configuration(results, eval_ids)
'''

MODELS_SIGNATURE_UPSTREAM = '''def generate_benchmark(benchmark_dir: Path, skill_name: str = "", skill_path: str = "") -> dict:
'''

MODELS_SIGNATURE_PATCHED = '''def generate_benchmark(benchmark_dir: Path, skill_name: str = "", skill_path: str = "",
                       executor_model: str = "", analyzer_model: str = "") -> dict:
'''

MODELS_METADATA_UPSTREAM = '''            "executor_model": "<model-name>",
            "analyzer_model": "<model-name>",
'''

MODELS_METADATA_PATCHED = '''            "executor_model": executor_model or "<model-name>",
            "analyzer_model": analyzer_model or "<model-name>",
'''

MODELS_MARKDOWN_UPSTREAM = '''        f"**Model**: {metadata['executor_model']}",
'''

MODELS_MARKDOWN_PATCHED = '''        f"**Executor model**: {metadata['executor_model']}",
        f"**Analyzer model**: {metadata['analyzer_model']}",
'''

MODELS_ARGUMENTS_UPSTREAM = '''    parser.add_argument(
        "--skill-path",
        default="",
        help="Path to the skill being benchmarked"
    )
'''

MODELS_ARGUMENTS_PATCHED = '''    parser.add_argument(
        "--skill-path",
        default="",
        help="Path to the skill being benchmarked"
    )
    parser.add_argument(
        "--executor-model",
        default="",
        help="Model that ran the evals"
    )
    parser.add_argument(
        "--analyzer-model",
        default="",
        help="Model that analyzes the benchmark"
    )
'''

MODELS_CALL_UPSTREAM = '''    benchmark = generate_benchmark(args.benchmark_dir, args.skill_name, args.skill_path)
'''

MODELS_CALL_PATCHED = '''    benchmark = generate_benchmark(args.benchmark_dir, args.skill_name, args.skill_path,
                                   args.executor_model, args.analyzer_model)
'''

BLOCKS = [
    (TOKENS_UPSTREAM, TOKENS_PATCHED),
    (RUN_COUNTS_HELPER_UPSTREAM, RUN_COUNTS_HELPER_PATCHED),
    (RUN_COUNTS_METADATA_UPSTREAM, RUN_COUNTS_METADATA_PATCHED),
    (MODELS_SIGNATURE_UPSTREAM, MODELS_SIGNATURE_PATCHED),
    (MODELS_METADATA_UPSTREAM, MODELS_METADATA_PATCHED),
    (MODELS_MARKDOWN_UPSTREAM, MODELS_MARKDOWN_PATCHED),
    (MODELS_ARGUMENTS_UPSTREAM, MODELS_ARGUMENTS_PATCHED),
    (MODELS_CALL_UPSTREAM, MODELS_CALL_PATCHED),
]


if __name__ == "__main__":
    raise SystemExit(
        vendored_patch.main(sys.argv, "aggregate_benchmark fixes", AGGREGATE_PATH, BLOCKS)
    )
