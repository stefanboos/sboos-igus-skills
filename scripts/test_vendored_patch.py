#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))
import patch_aggregate_benchmark
import patch_benchmark_viewer
import patch_eval_viewer
from vendored_patch import PatchTargetChanged, apply_patch

UPSTREAM_BLOCK = "    upstream_code()\n"
PATCHED_BLOCK = "    patched_code()\n"
OTHER_UPSTREAM_BLOCK = "    other_upstream_code()\n"
OTHER_PATCHED_BLOCK = "    other_patched_code()\n"
CHANGED_UPSTREAM = "    something_new_from_upstream()\n"

ONE_BLOCK = [(UPSTREAM_BLOCK, PATCHED_BLOCK)]
TWO_BLOCKS = [(UPSTREAM_BLOCK, PATCHED_BLOCK), (OTHER_UPSTREAM_BLOCK, OTHER_PATCHED_BLOCK)]

PATCH_SCRIPTS = [patch_eval_viewer, patch_aggregate_benchmark, patch_benchmark_viewer]


def vendored_file(tmp_path, body):
    path = tmp_path / "vendored.py"
    path.write_text(f"def vendored():\n{body}")
    return path


def run_cli(script_module, path):
    script = SCRIPTS_DIR / f"{script_module.__name__}.py"
    return subprocess.run(
        [sys.executable, str(script), str(path)],
        capture_output=True,
        text=True,
    )


def test_patches_upstream_content(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK)
    assert apply_patch(path, ONE_BLOCK) == "patched"
    content = path.read_text()
    assert PATCHED_BLOCK in content
    assert UPSTREAM_BLOCK not in content


def test_second_run_is_a_no_op(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK)
    apply_patch(path, ONE_BLOCK)
    before = path.read_text()
    assert apply_patch(path, ONE_BLOCK) == "already patched"
    assert path.read_text() == before


def test_unrecognized_content_raises_and_writes_nothing(tmp_path):
    path = vendored_file(tmp_path, CHANGED_UPSTREAM)
    before = path.read_text()
    with pytest.raises(PatchTargetChanged):
        apply_patch(path, ONE_BLOCK)
    assert path.read_text() == before


def test_patches_every_block(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK + OTHER_UPSTREAM_BLOCK)
    assert apply_patch(path, TWO_BLOCKS) == "patched"
    assert path.read_text() == f"def vendored():\n{PATCHED_BLOCK}{OTHER_PATCHED_BLOCK}"


def test_patches_blocks_added_after_an_earlier_patch(tmp_path):
    """A patch script gained a block; the vendored file has only the old one patched."""
    path = vendored_file(tmp_path, PATCHED_BLOCK + OTHER_UPSTREAM_BLOCK)
    assert apply_patch(path, TWO_BLOCKS) == "patched"
    assert path.read_text() == f"def vendored():\n{PATCHED_BLOCK}{OTHER_PATCHED_BLOCK}"


def test_second_run_with_several_blocks_is_a_no_op(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK + OTHER_UPSTREAM_BLOCK)
    apply_patch(path, TWO_BLOCKS)
    before = path.read_text()
    assert apply_patch(path, TWO_BLOCKS) == "already patched"
    assert path.read_text() == before


def test_one_changed_block_writes_nothing(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK + CHANGED_UPSTREAM)
    before = path.read_text()
    with pytest.raises(PatchTargetChanged, match="other_upstream_code"):
        apply_patch(path, TWO_BLOCKS)
    assert path.read_text() == before


def test_ambiguous_upstream_block_writes_nothing(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK + UPSTREAM_BLOCK)
    before = path.read_text()
    with pytest.raises(PatchTargetChanged, match="2 times"):
        apply_patch(path, ONE_BLOCK)
    assert path.read_text() == before


def all_upstream_blocks(script_module):
    return "".join(upstream for upstream, _ in script_module.BLOCKS)


@pytest.mark.parametrize("script_module", PATCH_SCRIPTS, ids=lambda m: m.__name__)
def test_cli_patches_and_reports(tmp_path, script_module):
    path = vendored_file(tmp_path, all_upstream_blocks(script_module))
    out = run_cli(script_module, path)
    assert out.returncode == 0, out.stderr
    assert "patched" in out.stdout
    content = path.read_text()
    for _, patched in script_module.BLOCKS:
        assert patched in content


@pytest.mark.parametrize("script_module", PATCH_SCRIPTS, ids=lambda m: m.__name__)
def test_cli_fails_loudly_on_changed_upstream(tmp_path, script_module):
    path = vendored_file(tmp_path, CHANGED_UPSTREAM)
    out = run_cli(script_module, path)
    assert out.returncode != 0
    assert "upstream" in out.stderr.lower()
    assert f"{script_module.__name__}.py" in out.stderr


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
