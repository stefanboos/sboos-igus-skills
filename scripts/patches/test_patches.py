#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pytest>=8"]
# requires-python = ">=3.11"
# ///
"""The committed vendored files contain every patch in this folder.

Fails when a vendored file was edited without updating its patch, or a patch
without re-applying it: the next ./update-docs would then produce different
code than the acceptance tests check.
"""

import subprocess
from pathlib import Path

import pytest

PATCHES_DIR = Path(__file__).resolve().parent
REPO_ROOT = PATCHES_DIR.parent.parent
PATCHES = sorted(PATCHES_DIR.glob("*.patch"))


def test_patches_exist():
    assert PATCHES


@pytest.mark.parametrize("patch", PATCHES, ids=lambda patch: patch.name)
def test_vendored_file_contains_the_patch(patch):
    out = subprocess.run(
        ["git", "apply", "--reverse", "--check", str(patch)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
