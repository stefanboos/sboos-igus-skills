# Fixing vendored upstream files

`./update-docs` overwrites everything under `docs/knowledge/` with the latest upstream version. Fix a vendored file with a patch in `scripts/patches/` instead; `./update-docs` re-applies every patch with `git apply` after each fetch.

A patch is a `git diff` from the upstream file to the fixed file, one patch per vendored file, named after it, e.g. `viewer_html.patch`. The text before its first `diff --git` line explains what upstream does wrong and when the patch can go; `git apply` ignores it.

## Refresh first

Before adding or changing a patch, refresh the vendored files in a pull request of its own: branch from the default branch, run `./update-docs` as described in "Run update-docs" below, run all tests, and merge. Then branch the patch work from the updated default branch and check that upstream still has the defect. A patch written against stale files may fix what upstream has fixed already, or fail to apply to the current upstream.

## Add or change a patch

1. Write an acceptance test `scripts/patches/test_<topic>.py` that runs the vendored file as a user would. It must fail before the fix. Example: `scripts/patches/test_aggregate_benchmark_tokens.py`.
2. Fix the vendored file in place and stage it with `git add <file>`.
3. For a new patch, create `scripts/patches/<name>.patch` with only the explanation.
4. Put the upstream version back in the working tree with the fetch script of its source, e.g. `uv run scripts/fetch/skill_creator.py`. Then write the patch and restore the fixed file:

   ```bash
   file=docs/knowledge/anthropic-skill-creator/eval-viewer/viewer.html
   patch=scripts/patches/viewer_html.patch
   { sed '/^diff --git/,$d' "$patch"; git diff -R --src-prefix=b/ --dst-prefix=a/ -- "$file"; } > "$patch.new"
   mv "$patch.new" "$patch"
   git checkout -- docs/knowledge
   ```

   `sed` keeps the explanation. `git diff -R` compares the upstream file in the working tree with the staged fix; the swapped prefixes keep `a/` for upstream and `b/` for the fix. `git checkout` restores the staged fix and drops the other fetched files.

5. List new files in `docs/map.md`, run `./update-docs` as described below, then all tests. Commit the patched vendored file together with the patch and the test.

## When a patch no longer applies

`./update-docs` reports every patch that no longer applies and exits with an error; `git apply` changes nothing in that file. Upstream changed: decide whether the fix is still needed. If it is, fix the new upstream file and write the patch again as described above.

## Run update-docs

`./update-docs` refreshes all vendored sources at once. In a change that only adds or updates a patch, discard unrelated upstream changes with `git restore`. Refreshing the vendored docs is separate work.

A second run must leave `docs/knowledge/` unchanged, and every patch reports `applied` again, because the fetch restores the upstream files first.

`scripts/patches/test_patches.py` checks that the committed vendored files contain every patch.
