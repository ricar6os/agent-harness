---
name: "<!-- change name -->"
description: "<!-- one sentence -->"
created_at: "<!-- YYYY-MM-DDTHH:MM:SSZ -->"

created_by:
  tool: "<!-- e.g. Claude Code, Codex -->"
  model: "<!-- exact model id, e.g. claude-opus-5-5 -->"
  reasoning_effort: "<!-- e.g. medium, high, xhigh -->"
---

# <!-- Plan title -->

## Goal

<!-- 1-3 sentences: what gets built and why it matters -->

## Decisions

- <!-- choice or assumption (instead of <discarded alternative>, when not obvious) -->
- Out of scope: <!-- what this change does not do -->

## Phases

### Phase 1: <!-- vertical slice -->

<!-- What this phase delivers -->

**Depends on:** <!-- none, or the earlier phases this one needs: Phase 1, Phase 2 (contract) -->

**Repos:** <!-- api → web (multi-repo workspaces only) -->

**Touches:** <!-- only in a phase without group headings: `path/`, `path/to/file`, `path/to/route-table` (shared) -->

**Contracts**

| Contract | Provided by | What it does |
| --- | --- | --- |
| `<!-- endpoint, event, error code or export, by name -->` | <!-- repo or group (only when it crosses them) --> | <!-- what it does or carries, in words --> |

**Tests**

- `<!-- test suite -->`: <!-- behaviours it covers -->

#### <!-- group (only when the phase is split: a repo of the Repos line, or a part of the one repo) -->

**Touches:** <!-- from the root of the group's repo: `path/`, `path/to/file`, `path/to/route-table` (shared) -->

- [ ] <!-- task -->

#### Verification

- [ ] Run the verification command of every repo this phase touched, then exercise in the running app each behaviour the phase's Tests list. Fix what fails.
