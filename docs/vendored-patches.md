# Fixing vendored upstream files

`./update-docs` overwrites everything under `docs/knowledge/` with the latest upstream version. Fix a vendored file with a patch script instead; `./update-docs` re-applies it after every fetch.

## Refresh first

Before adding or changing a patch, refresh the vendored files in a pull request of its own: branch from `origin/igus-fork`, run `./update-docs` as described in "Run update-docs" below, run all tests, and merge. Then branch the patch work from the updated `origin/igus-fork` and check that upstream still has the defect. A patch written against stale files may fix what upstream has fixed already, or fail to apply to the current upstream.

## Add a patch

1. Write an acceptance test `scripts/test_<topic>.py` that runs the vendored file as a user would. It must fail before the fix. Example: `scripts/test_aggregate_benchmark_tokens.py`.
2. Add `scripts/patch_<topic>.py`. Its docstring explains what upstream does wrong and when the patch can go. It defines the target path and `BLOCKS`, a list of `(upstream, patched)` block pairs, and calls `vendored_patch.main(...)`. Example: `scripts/patch_aggregate_benchmark.py`. To fix more in a file that already has a patch script, add blocks to that script.
3. Import the script module in `scripts/test_vendored_patch.py` and add it to `PATCH_SCRIPTS`.
4. Add `uv run scripts/patch_<topic>.py` to `update-docs` and list the new scripts in `docs/map.md`.
5. Run the patch script, then all tests. Commit the patched vendored file together with the scripts.

`vendored_patch.py` replaces each upstream block with its patched block. It fails loudly and writes nothing if the file contains neither the upstream nor the patched version of a block, or an upstream block more than once: then upstream changed, and a human decides whether the fix is still needed. Keep blocks small so unrelated upstream edits leave them intact, but large enough to be unique in the file.

## Change a patch

After changing the patched text of a block, run `./update-docs`, not the patch script alone, then run all tests. `./update-docs` restores the upstream file first. The patch script alone does not recognise an older patched version: a replacing block then fails as "upstream changed". An inserting block, whose patched text contains its upstream anchor, is inserted next to the old version, and the script still reports `patched`.

## Run update-docs

`./update-docs` refreshes all vendored sources at once. In a change that only adds or updates a patch, discard unrelated upstream changes with `git restore`. Refreshing the vendored docs is separate work.

A second run must leave `docs/knowledge/` unchanged. Every patch script then reports `patched` again, because the fetch restores the upstream files first.
