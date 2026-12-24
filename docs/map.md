# Skill Factory Structure

```
skill-factory/
├── CLAUDE.md                           # Agent instructions for this project
├── update-docs                         # Bash wrapper to update documentation
├── playground/                         # Throw-away exploratory code (gitignored)
├── scripts/                            # Automation scripts
│   ├── sources.txt                     # URLs to fetch docs from
│   ├── fetch_anthropic_skill_docs.py   # Fetch latest Anthropic docs
│   ├── fetch_skill_creator.py          # Fetch latest skill-creator from GitHub
│   ├── fetch_writing_for_agents.py   # Fetch Matt Pocock's writing-for-agents skill (MIT)
│   ├── next_iteration.py               # Mint fresh iteration-N dir in an eval workspace
│   ├── test_next_iteration.py          # Tests for next_iteration.py
│   ├── patch_eval_viewer.py            # Re-apply local viewer fix (inline text for extensionless outputs) after update-docs
│   ├── patch_aggregate_benchmark.py    # Re-apply local benchmark fixes (tokens from timing.json, real run counts, models) after update-docs
│   ├── patch_benchmark_viewer.py       # Re-apply local viewer fix (models in the Benchmark tab) after update-docs
│   ├── vendored_patch.py               # Shared logic of the patch_*.py scripts
│   ├── test_vendored_patch.py          # Tests for vendored_patch.py and the patch_*.py scripts
│   ├── test_aggregate_benchmark_tokens.py # Acceptance test: vendored aggregate_benchmark.py reports token usage
│   ├── test_aggregate_benchmark_run_counts.py # Acceptance test: vendored aggregate_benchmark.py reports real run counts
│   ├── test_aggregate_benchmark_models.py # Acceptance test: benchmark and viewer name the executor and analyzer model
│   ├── render_benchmark_tab.js         # Render the viewer's Benchmark tab with node, for tests
│   └── export-refactoring-attempt      # Export a refactoring attempt for review
├── docs/                               # All knowledge about creating skills
│   ├── knowledge/
│   │   ├── anthropic-skill-docs/       # Official Anthropic skill documentation
│   │   │   ├── overview.md             # What skills are, why they exist, core concepts
│   │   │   ├── skills.md               # Implementation syntax, structure, usage patterns
│   │   │   ├── best-practices.md       # Proven patterns, common pitfalls, guidelines
│   │   │   ├── sub-agents.md           # Subagent configuration (context: fork)
│   │   │   └── hooks-guide.md          # Hooks and skill integration
│   │   ├── writing-for-agents/       # Matt Pocock's authoring theory (vendored, MIT — see ATTRIBUTION.md)
│   │   │   ├── SKILL.md                # Context pointers, information hierarchy, leading words, pruning
│   │   │   └── SKILL-MECHANICS.md      # Frontmatter, invocation choice, router skills
│   │   └── anthropic-skill-creator/     # Anthropic's skill-creator (eval infrastructure)
│   │       ├── SKILL.md                # Main skill-creator instructions
│   │       ├── agents/                 # Grader, comparator, analyzer agents
│   │       ├── scripts/                # Eval runner, benchmarks, description optimizer
│   │       ├── eval-viewer/            # HTML eval viewer and report generator
│   │       ├── references/             # JSON schemas for evals, grading, benchmarks
│   │       └── assets/                 # HTML templates for trigger eval review
│   ├── create_new_skill-process.md     # Instructions for creating skills
│   ├── create_evals-process.md        # Instructions for evaluating skills
│   ├── install-with-skill-manager.md   # Install skills per project with sm
│   ├── map.md                          # This file - repository structure
│   ├── project.md                      # Project-specific information
│   ├── repositories.md                 # Fork chain, upstream contribution, syncing fork
│   └── vendored-patches.md             # Fix files under docs/knowledge/ with patch scripts
└── output_skills/                      # Created skills organized by category
    ├── testing/
    │   ├── tdd/
    │   ├── nullables/
    │   ├── approval-tests/
    │   └── bdd-with-approvals/
    ├── design/
    │   ├── align/
    │   ├── c4-diagrams/
    │   ├── collaborative-design/
    │   ├── event-modeling/
    │   └── hexagonal-architecture/
    ├── learning/
    │   └── socratic-learning/
    ├── practices/
    │   ├── growing-outside-in-systems/
    │   ├── refactoring/
    │   ├── refinement-loop/
    │   └── small-steps/                # draft, no SKILL.md yet
    ├── ai/
    │   ├── ai-patterns/
    │   ├── creating-process-files/
    │   └── claude-code/                # subfolder for Claude Code-specific skills
    │       ├── creating-hooks/
    │       ├── launching-agent-teams/
    │       ├── refactoring-team/
    │       └── writing-statuslines/
    └── developer-tools/
        ├── git-worktrees/
        ├── playwright-cli/
        ├── using-uv/
        ├── using-yaks/                 # draft, no SKILL.md yet
        └── writing-bash-scripts/
```

Eval workspaces are created as siblings to skill directories, named `{skill-name}-workspace/` (e.g., `c4-diagrams-workspace/`). They are gitignored and not tracked.

## Purpose

- **docs/**: All instructional material and fetched dependencies for creating and evaluating skills
- **output_skills/**: Completed skills, each in a category subfolder. Installed per project with skill-manager; see `docs/install-with-skill-manager.md`
- **CLAUDE.md**: Project instructions — overrides the Anthropic skill-creator plugin
