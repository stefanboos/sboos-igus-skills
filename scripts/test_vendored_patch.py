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
import patch_eval_viewer
from vendored_patch import PatchTargetChanged, apply_patch

UPSTREAM_BLOCK = "    upstream_code()\n"
PATCHED_BLOCK = "    patched_code()\n"
CHANGED_UPSTREAM = "    something_new_from_upstream()\n"

PATCH_SCRIPTS = [patch_eval_viewer, patch_aggregate_benchmark]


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
    assert apply_patch(path, UPSTREAM_BLOCK, PATCHED_BLOCK) == "patched"
    content = path.read_text()
    assert PATCHED_BLOCK in content
    assert UPSTREAM_BLOCK not in content


def test_second_run_is_a_no_op(tmp_path):
    path = vendored_file(tmp_path, UPSTREAM_BLOCK)
    apply_patch(path, UPSTREAM_BLOCK, PATCHED_BLOCK)
    before = path.read_text()
    assert apply_patch(path, UPSTREAM_BLOCK, PATCHED_BLOCK) == "already patched"
    assert path.read_text() == before


def test_unrecognized_content_raises_and_writes_nothing(tmp_path):
    path = vendored_file(tmp_path, CHANGED_UPSTREAM)
    before = path.read_text()
    with pytest.raises(PatchTargetChanged):
        apply_patch(path, UPSTREAM_BLOCK, PATCHED_BLOCK)
    assert path.read_text() == before


@pytest.mark.parametrize("script_module", PATCH_SCRIPTS, ids=lambda m: m.__name__)
def test_cli_patches_and_reports(tmp_path, script_module):
    path = vendored_file(tmp_path, script_module.UPSTREAM_BLOCK)
    out = run_cli(script_module, path)
    assert out.returncode == 0, out.stderr
    assert "patched" in out.stdout
    assert script_module.PATCHED_BLOCK in path.read_text()


@pytest.mark.parametrize("script_module", PATCH_SCRIPTS, ids=lambda m: m.__name__)
def test_cli_fails_loudly_on_changed_upstream(tmp_path, script_module):
    path = vendored_file(tmp_path, CHANGED_UPSTREAM)
    out = run_cli(script_module, path)
    assert out.returncode != 0
    assert "upstream" in out.stderr.lower()
    assert f"{script_module.__name__}.py" in out.stderr


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
