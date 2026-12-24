#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Re-apply our local fixes to vendored upstream files after ./update-docs.

Every other module in this folder, except tests, is one patch: its docstring
explains what upstream does wrong, TARGET names the vendored file relative to
docs/knowledge, and BLOCKS lists (upstream, patched) block pairs.

A patch replaces each upstream block with its patched block. Applying it
again is a no-op. If the file contains neither the upstream nor the patched
version of a block, or an upstream block more than once, upstream changed:
the patch fails loudly and writes nothing, so a human can check whether the
fix is still needed.

Usage: apply.py [knowledge-dir]   (default: docs/knowledge)
"""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

PATCHES_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = PATCHES_DIR.parent.parent / "docs/knowledge"


class PatchTargetChanged(Exception):
    """The vendored file no longer matches what the patch expects."""


def apply_patch(path: Path, blocks: list[tuple[str, str]]) -> str:
    original = path.read_text()
    content = original
    for upstream_block, patched_block in blocks:
        if patched_block in content:
            continue
        first_line = upstream_block.strip().splitlines()[0]
        if upstream_block not in content:
            raise PatchTargetChanged(
                f"{path} has neither the upstream nor the patched version of "
                f"the block whose upstream text starts with {first_line!r}. "
                "Upstream changed — review whether the fix is still needed "
                "and update the patch."
            )
        occurrences = content.count(upstream_block)
        if occurrences > 1:
            raise PatchTargetChanged(
                f"{path} has the upstream block starting with {first_line!r} "
                f"{occurrences} times. Upstream changed — make the block "
                "unique in the patch."
            )
        content = content.replace(upstream_block, patched_block)
    if content == original:
        return "already patched"
    path.write_text(content)
    return "patched"


def patches() -> list[ModuleType]:
    """The patch modules in this folder, sorted by name."""
    modules = []
    for path in sorted(PATCHES_DIR.glob("*.py")):
        if path.name == Path(__file__).name or path.name.startswith("test_"):
            continue
        # A package-style name keeps a patch from shadowing the module it
        # patches, e.g. aggregate_benchmark
        spec = importlib.util.spec_from_file_location(f"patches.{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        modules.append(module)
    return modules


def main(argv: list[str]) -> int:
    knowledge_dir = Path(argv[1]) if len(argv) > 1 else KNOWLEDGE_DIR
    failed = False
    for patch in patches():
        try:
            result = apply_patch(knowledge_dir / patch.TARGET, patch.BLOCKS)
        except PatchTargetChanged as e:
            print(f"ERROR: {e} Patch: {Path(patch.__file__).name}", file=sys.stderr)
            failed = True
            continue
        print(f"{patch.TARGET}: {result}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
