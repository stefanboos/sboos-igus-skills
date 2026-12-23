"""Re-apply a local fix to a vendored upstream file after ./update-docs.

A patch replaces one upstream block with a patched block. Applying it again
is a no-op. If the file contains neither block, upstream changed: the patch
fails loudly and writes nothing, so a human can check whether the fix is
still needed.
"""

import sys
from pathlib import Path


class PatchTargetChanged(Exception):
    """The vendored file no longer matches what the patch expects."""


def apply_patch(path: Path, upstream_block: str, patched_block: str) -> str:
    content = path.read_text()
    if patched_block in content:
        return "already patched"
    if upstream_block not in content:
        raise PatchTargetChanged(
            f"{path} has neither the upstream nor the patched block. "
            "Upstream changed — review whether the fix is still needed "
            "and update the patch script."
        )
    path.write_text(content.replace(upstream_block, patched_block))
    return "patched"


def main(
    argv: list[str],
    label: str,
    default_path: Path,
    upstream_block: str,
    patched_block: str,
) -> int:
    path = Path(argv[1]) if len(argv) > 1 else default_path
    try:
        result = apply_patch(path, upstream_block, patched_block)
    except PatchTargetChanged as e:
        print(f"ERROR: {e} Script: {Path(argv[0]).name}", file=sys.stderr)
        return 1
    print(f"{label}: {result}")
    return 0
