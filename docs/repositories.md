# Repositories and upstream contribution

Changes flow upstream through pull requests, one fork at a time.

## Chain

| Repository | Branch | Local remote | Role |
| --- | --- | --- | --- |
| `lexler/skill-factory` | `main` | — | Original project |
| `wonderbird/skill-factory` | `fork` (default) | `upstream` | Personal fork; proposes changes to lexler |
| `stefanboos/sboos-igus-skills` | `igus-fork` (default) | `origin` | igus fork; this repository |

The local branch `fork` mirrors `upstream/fork` and is pushed unchanged to `origin/fork`.

Each fork tracks its own beads issues. IDs from this repository (`sboos-igus-skills-*`) mean nothing upstream.

## Carry a change upstream

Do this after the change is merged into `igus-fork`, in a separate worktree so the user's `igus-fork` checkout stays untouched.

1. Create a branch from `fork`. Name it without a beads ID, e.g. `fix/benchmark-token-usage`.
2. Cherry-pick the change's commits in their original order, without squashing, so a reviewer can follow them commit by commit.
3. Leave out:
   - `Refs: sboos-igus-skills-*` trailers.
   - `.beads/`, `.skills.json` and `CLAUDE.md`.
   - `AGENTS.md` changes other than the changed paragraph; the upstream file differs.
4. Run the tests on every commit of the branch.
5. Push the branch to `origin` and open the pull request against `wonderbird/skill-factory`, branch `fork`. In the description, refer to the pull request already reviewed in this repository.

## After the upstream merge

1. Fast-forward `fork` from `upstream` and push it to `origin`.
2. Delete the merged head branches locally and on `origin`; GitHub does not delete them automatically.
3. Check with `git merge-tree --write-tree igus-fork fork` that the merge has no conflicts, then merge `fork` into `igus-fork`. The cherry-picks are already there, so the merge usually changes no file; it records that `igus-fork` contains the current `fork`.
