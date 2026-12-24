#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///

import subprocess
import sys
from pathlib import Path

import pytest

PATCHES_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PATCHES_DIR))
from apply import KNOWLEDGE_DIR, PatchTargetChanged, apply_patch, patches

UPSTREAM_BLOCK = "    upstream_code()\n"
PATCHED_BLOCK = "    patched_code()\n"
OTHER_UPSTREAM_BLOCK = "    other_upstream_code()\n"
OTHER_PATCHED_BLOCK = "    other_patched_code()\n"
CHANGED_UPSTREAM = "    something_new_from_upstream()\n"

ONE_BLOCK = [(UPSTREAM_BLOCK, PATCHED_BLOCK)]
TWO_BLOCKS = [(UPSTREAM_BLOCK, PATCHED_BLOCK), (OTHER_UPSTREAM_BLOCK, OTHER_PATCHED_BLOCK)]

PATCHES = patches()


def vendored_file(tmp_path, body):
    path = tmp_path / "vendored.py"
    path.write_text(f"def vendored():\n{body}")
    return path


def all_upstream_blocks(patch):
    return "".join(upstream for upstream, _ in patch.BLOCKS)


def knowledge_dir_with_upstream_files(tmp_path):
    """A docs/knowledge stand-in where every patch target is unpatched."""
    for patch in PATCHES:
        target = tmp_path / patch.TARGET
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(all_upstream_blocks(patch))
    return tmp_path


def run_cli(knowledge_dir):
    return subprocess.run(
        [sys.executable, str(PATCHES_DIR / "apply.py"), str(knowledge_dir)],
        capture_output=True,
        text=True,
    )


def patch_name(patch):
    return Path(patch.__file__).stem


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
    """A patch gained a block; the vendored file has only the old one patched."""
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


def test_every_patch_targets_an_existing_vendored_file():
    assert PATCHES, "apply.py found no patches"
    for patch in PATCHES:
        assert (KNOWLEDGE_DIR / patch.TARGET).is_file(), patch_name(patch)


def test_cli_applies_every_patch_and_reports(tmp_path):
    knowledge_dir = knowledge_dir_with_upstream_files(tmp_path)
    out = run_cli(knowledge_dir)
    assert out.returncode == 0, out.stderr
    for patch in PATCHES:
        assert f"{patch.TARGET}: patched" in out.stdout
        content = (knowledge_dir / patch.TARGET).read_text()
        for _, patched in patch.BLOCKS:
            assert patched in content


@pytest.mark.parametrize("changed_patch", PATCHES, ids=patch_name)
def test_cli_fails_loudly_on_changed_upstream(tmp_path, changed_patch):
    knowledge_dir = knowledge_dir_with_upstream_files(tmp_path)
    changed_target = knowledge_dir / changed_patch.TARGET
    changed_target.write_text(CHANGED_UPSTREAM)
    out = run_cli(knowledge_dir)
    assert out.returncode != 0
    assert "upstream" in out.stderr.lower()
    assert f"Patch: {patch_name(changed_patch)}.py" in out.stderr
    assert changed_target.read_text() == CHANGED_UPSTREAM
    # The other patches still apply, so one run reports every changed target
    for patch in PATCHES:
        if patch is not changed_patch:
            assert f"{patch.TARGET}: patched" in out.stdout


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
