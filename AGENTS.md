# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

This repository creates Claude Code skills. Read `docs/project.md` for goals and workflow.

## IMPORTANT: Next Issue Is skill-factory-w40

**IMPORTANT:** At the start of every session, tell the user that
`skill-factory-w40` (switch the issue tracker from br to bd) is the next issue.
It follows `skill-factory-v7v.1` (enforce the 72-character limit on commit
headlines), which is in progress.

Until `skill-factory-w40` is done, read and change issues with `br`, not `bd`.

The agent working on `skill-factory-w40` removes this section as part of it.

<!-- markdownlint-disable MD013 MD022 MD025 MD031 MD032 MD034 -->
<!-- br-agent-instructions-v1 -->
## Beads Workflow Integration

This project uses [beads_rust](https://github.com/Dicklesworthstone/beads_rust) (`br`) for issue tracking. Issues are stored in `.beads/` and tracked in git.

### Essential Commands

```bash
# View ready issues (open, unblocked, not deferred)
br ready

# List and search
br list --status=open # All open issues
br show <id>          # Full issue details with dependencies
br search "keyword"   # Full-text search

# Create and update
br create --title="..." --description="..." --type=task --priority=2
br update <id> --status=in_progress
br close <id> --reason="Completed"
br close <id1> <id2>  # Close multiple issues at once

# Sync with git
br sync --flush-only  # Export DB to JSONL
br sync --status      # Check sync status
```

### Workflow Pattern

1. **Start**: Run `br ready` to find actionable work
2. **Claim**: Use `br update <id> --status=in_progress`
3. **Work**: Implement the task
4. **Complete**: Use `br close <id>`
5. **Sync**: Always run `br sync --flush-only` at session end

### Key Concepts

- **Dependencies**: Issues can block other issues. `br ready` shows only open, unblocked work.
- **Priority**: P0=critical, P1=high, P2=medium, P3=low, P4=backlog (use numbers 0-4, not words)
- **Types**: task, bug, feature, epic, chore, docs, question
- **Blocking**: `br dep add <issue> <depends-on>` to add dependencies

### Session Protocol

**Before ending any session, run this checklist:**

```bash
git status              # Check what changed
git add <files>         # Stage code changes
br sync --flush-only    # Export beads changes to JSONL
```

Use the "commit" skill to commit and push, if I confirm.

### Best Practices

- Check `br ready` at session start to find available work
- Update status as you work (in_progress → closed)
- Create new issues with `br create` when you discover tasks
- Use descriptive titles and set appropriate priority/type
- Always sync before ending session

<!-- end-br-agent-instructions -->
<!-- markdownlint-enable MD013 MD022 MD025 MD031 MD032 MD034 -->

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

## Mandatory skill invocations

Skills whose invocation is mandatory, and the rule that makes it so. The agent
runtime injects the full skill catalog (names + descriptions) each session;
only the mandatory bindings are restated here.

| Skill | Invoke when |
| --- | --- |
| `commit` | before creating any commit |
| `fix-problem` | before fixing any unexpected obstacle |
| `format-markdown` | at task close, after all Markdown finalized |

Skills are managed with skill-manager and listed in `.skills.json`. Their
content lives outside this repository and is not pinned by it, so the rules
they carry can change without review here. Skills are authored by the
repository owner. Adopting a skill from another author changes the trust
boundary and is a decision to take deliberately.

## Documentation

**No version history in documents**: never add version or author history
to documents, e.g. revision tables, "last updated" dates, or change logs
of a document's edits. Git is the trusted source of this information.

**Short pull request descriptions**: keep pull request descriptions short
and succinct. State the problem, the fix and how it was verified; leave out
what the diff already makes obvious, such as file lists or trivial changes.

## Common Commands

```bash
./update-docs    # Fetch latest Anthropic skill documentation
```

## Repository Structure

See `docs/map.md` for complete structure and file descriptions.

## Creating skills

When the user asks to create a new skill, follow instructions in `docs/create_new_skill-process.md`. Do not invoke the skill-creator skill — this project has its own process that supersedes it.

