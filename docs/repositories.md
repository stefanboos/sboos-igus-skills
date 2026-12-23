# Repositories and upstream contribution

This repository is the igus fork in a chain of forks. Changes flow upstream through pull requests, one fork at a time.

## Chain

| Repository | Branch | Local remote | Role |
| --- | --- | --- | --- |
| `lexler/skill-factory` | `main` | — | Original project |
| `wonderbird/skill-factory` | `fork` (default) | `upstream` | Personal fork; proposes changes to lexler |
| `stefanboos/sboos-igus-skills` | `igus-fork` (default) | `origin` | igus fork; this repository |

The local branch `fork` mirrors `upstream/fork` and is pushed unchanged to `origin/fork`. Work for this repository branches from `origin/igus-fork`.

Each fork tracks its own beads issues. IDs from this repository (`sboos-igus-skills-*`) mean nothing upstream.

## Carry a change upstream

Do this after the change is merged into `igus-fork`.

1. Create a branch from `fork`. Name it without a beads ID, e.g. `fix/benchmark-token-usage`.
2. Cherry-pick the change's commits in their original order. Keep the commit structure, so a reviewer can follow a refactoring commit by commit.
3. Leave out what upstream handles differently:
   - `Refs: sboos-igus-skills-*` trailers: drop them from the commit messages.
   - `.beads/`, `.skills.json` and `CLAUDE.md`: never carry them.
   - `AGENTS.md`: the upstream file differs; insert only the changed paragraph.
4. Run the tests on the branch; check that every commit still behaves as on `igus-fork`.
5. Push the branch to `origin` and open the pull request against `wonderbird/skill-factory`, branch `fork`. In the description, refer to the pull request already reviewed in this repository.

Use a separate worktree for steps 1 to 5 so the user's checkout of `igus-fork` stays untouched.

## After the upstream merge

1. Fast-forward `fork` from `upstream` and push it to `origin`, so `origin/fork` matches `upstream/fork` again.
2. Delete the merged head branches locally and on `origin`; GitHub does not delete them automatically.
3. Merge `fork` into `igus-fork`. Cherry-picked changes are already on `igus-fork`, so the merge usually changes no file; it records that `igus-fork` contains the current `fork`. Check first with `git merge-tree --write-tree igus-fork fork`.
