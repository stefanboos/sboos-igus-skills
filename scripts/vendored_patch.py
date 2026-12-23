"""Re-apply a local fix to a vendored upstream file after ./update-docs.

A patch replaces one or more upstream blocks with patched blocks. Applying
it again is a no-op. If the file contains neither the upstream nor the
patched version of a block, or an upstream block more than once, upstream
changed: the patch fails loudly and writes nothing, so a human can check
whether the fix is still needed.
"""

import sys
from pathlib import Path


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
                "and update the patch script."
            )
        occurrences = content.count(upstream_block)
        if occurrences > 1:
            raise PatchTargetChanged(
                f"{path} has the upstream block starting with {first_line!r} "
                f"{occurrences} times. Upstream changed — make the block "
                "unique in the patch script."
            )
        content = content.replace(upstream_block, patched_block)
    if content == original:
        return "already patched"
    path.write_text(content)
    return "patched"


def main(
    argv: list[str],
    label: str,
    default_path: Path,
    blocks: list[tuple[str, str]],
) -> int:
    path = Path(argv[1]) if len(argv) > 1 else default_path
    try:
        result = apply_patch(path, blocks)
    except PatchTargetChanged as e:
        print(f"ERROR: {e} Script: {Path(argv[0]).name}", file=sys.stderr)
        return 1
    print(f"{label}: {result}")
    return 0
