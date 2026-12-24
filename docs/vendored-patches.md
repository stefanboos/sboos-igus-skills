# Fixing vendored upstream files

`./update-docs` overwrites everything under `docs/knowledge/` with the latest upstream version. Fix a vendored file with a patch in `scripts/patches/` instead; `./update-docs` re-applies every patch after each fetch.

## Refresh first

Before adding or changing a patch, refresh the vendored files in a pull request of its own: branch from the default branch, run `./update-docs` as described in "Run update-docs" below, run all tests, and merge. Then branch the patch work from the updated default branch and check that upstream still has the defect. A patch written against stale files may fix what upstream has fixed already, or fail to apply to the current upstream.

## Add a patch

1. Write an acceptance test `scripts/patches/test_<topic>.py` that runs the vendored file as a user would. It must fail before the fix. Example: `scripts/patches/test_aggregate_benchmark_tokens.py`.
2. Add the blocks to the patch of the vendored file, `scripts/patches/<file>.py`. If the file has no patch yet, create one, named after the file. Its docstring explains what upstream does wrong and when the patch can go. It defines `TARGET`, the file's path relative to `docs/knowledge/`, and `BLOCKS`, a list of `(upstream, patched)` block pairs. Example: `scripts/patches/aggregate_benchmark.py`.
3. List new files in `docs/map.md`.
4. Run `uv run scripts/patches/apply.py`, then all tests. Commit the patched vendored file together with the scripts.

`scripts/patches/apply.py` finds every patch in its folder and replaces each upstream block with its patched block. It fails loudly and leaves a file unchanged if the file contains neither the upstream nor the patched version of a block, or an upstream block more than once: then upstream changed, and a human decides whether the fix is still needed. Keep blocks small so unrelated upstream edits leave them intact, but large enough to be unique in the file.

## Change a patch

After changing the patched text of a block, run `./update-docs`, not `apply.py` alone, then run all tests. `./update-docs` restores the upstream file first. `apply.py` alone does not recognise an older patched version: a replacing block then fails as "upstream changed". An inserting block, whose patched text contains its upstream anchor, is inserted next to the old version, and `apply.py` still reports `patched`.

## Run update-docs

`./update-docs` refreshes all vendored sources at once. In a change that only adds or updates a patch, discard unrelated upstream changes with `git restore`. Refreshing the vendored docs is separate work.

A second run must leave `docs/knowledge/` unchanged. `apply.py` then reports `patched` for every patched file again, because the fetch restores the upstream files first.
