# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Purpose

This repository creates Claude Code skills. Read `docs/project.md` for goals and workflow.

## Collaboration with the User

- **Language**: English throughout.
- **One question at a time**: when asking the user a question, ask one
  question at a time so they can focus.
- **Avoid ambiguity**: if instructions are unclear, contradictory, or
  conflict with rules or earlier instructions, describe the situation and
  ask clarifying questions before proceeding.
- **Issue IDs carry their goal**: never mention a beads issue ID without its
  goal. If the surrounding text does not already make the goal clear, add it
  in a few words in parentheses right after the ID, e.g.
  `<id> (retry on rate-limited download)`. This
  applies to chat, summaries, status reports, and every list of issues. A bare
  ID forces the reader to look it up before they can follow the text.
- **Label evidence in reports**: in a status report, review, or handoff, mark
  every factual claim about code, tool behaviour, or system state as VERIFIED
  (you ran it and read the output) or INFERRED (reasoned, predicted, or
  reported by another agent). Never present another agent's assurance as
  evidence. Re-verify a claim on the exact branch or state where it will be
  used. An unlabelled claim makes the reader trust a guess as much as a test
  result.
- **Hidden files**: the LS tool does not show hidden files; use
  `ls -la <path>` via Bash to check for hidden files or directories.
- **Open vim buffers**: the user edits files in vim while you work. Before
  editing or committing a file, run `vim -r` in its directory; if the
  file's entry shows `modified: YES`, stop and ask the user.

## Mandatory skill invocations

Skills whose invocation is mandatory, and the rule that makes it so. The agent
runtime injects the full skill catalog (names + descriptions) each session;
only the mandatory bindings are restated here.

| Skill | Invoke when |
| --- | --- |
| `commit` | before creating any commit |
| `fix-problem` | before fixing any unexpected obstacle |
| `format-markdown` | at task close, after all Markdown finalized |
| `task-tracking-bd` | before the first `bd` command of a session, and when work is planned, started, discovered, or finished, or a session ends |

Skills are managed with skill-manager and listed in `.skills.json`. The
repository owner authors, reviews and publishes them; sharing them across
repositories is intended. Change a skill at its source,
`output_skills/<skill>/` on branch `fork` of wonderbird/skill-factory,
through a pull request, not in the installed copy under `~/.skill-manager/`.
Adopting a skill from another author changes the trust boundary and is a
decision to take deliberately.

## Documentation

**No version history in documents**: never add version or author history
to documents, e.g. revision tables, "last updated" dates, or change logs
of a document's edits. Git is the trusted source of this information.

**Short pull request descriptions**: keep pull request descriptions short
and succinct. State the problem, the fix and how it was verified; leave out
what the diff already makes obvious, such as file lists or trivial changes.

**Default branch in upstream docs**: docs carried upstream say "the default
branch", not `igus-fork`.

## Testing

**One reason to fail**: a fast, isolated test, such as a unit test, fails
for exactly one reason. A test that is costly to run, e.g. because it starts
a process, a server, a database or a browser, may check several reasons if
that saves runs. This covers integration and end-to-end tests. Give each
assertion a message that names its reason. Delete a test only if it cannot
fail unless another test fails for the same reason; confirm by breaking the
guarded code.

## Common Commands

```bash
./update-docs    # Fetch latest Anthropic skill documentation
```

Never edit files under `docs/knowledge/` by hand: `./update-docs` overwrites
them. Fix them with a patch as described in `docs/vendored-patches.md`.

## Repository Structure

See `docs/map.md` for complete structure and file descriptions.

## Branches and commits

- **Upstream**: before carrying a change upstream or syncing `fork`, follow
  `docs/repositories.md`.
- **Branch from `origin/igus-fork`**: fetch, then branch from
  `origin/igus-fork`, not from the local `igus-fork`; it may hold unpushed
  commits that would end up in the pull request. Before creating the pull
  request, list its commits with `git log origin/igus-fork..HEAD` and check
  that each belongs to the change.
- **Branch names**: `<type>/<short-id>-<slug>`. `<type>` is the commit
  prefix of the main change, `<short-id>` the beads ID without the
  `sboos-igus-skills-` prefix, e.g. `fix/e04.1-benchmark-token-usage`.
- **Beads commit last**: commit `.beads/issues.jsonl` once, as the last
  commit of the change, e.g. `chore(beads): close benchmark token usage fix`.
- **Beads-only commits go to `igus-fork` directly**: a commit that changes
  only `.beads/issues.jsonl` needs no branch or pull request. Commit it on
  an up-to-date `igus-fork` and push, e.g. after a merged pull request
  lacked its final beads commit.

## Creating skills

When the user asks to create a new skill, follow instructions in `docs/create_new_skill-process.md`. Do not invoke the skill-creator skill — this project has its own process that supersedes it.
