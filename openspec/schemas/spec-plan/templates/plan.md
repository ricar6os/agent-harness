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

**Depends on:** <!-- none, or the earlier phases this one needs: Phase 1, Phase 2 -->

**Repos:** <!-- api → web (multi-repo workspaces only) -->

**Contracts**

| Contract | Provided by | What it does |
| --- | --- | --- |
| `<!-- endpoint, event, error code or export, by name -->` | <!-- repo (multi-repo workspaces only) --> | <!-- what it does or carries, in words --> |

**Tests**

- `<!-- test suite -->`: <!-- behaviours it covers -->

#### <!-- repo (only in a phase with more than one repo: one heading per repo, over its tasks) -->

- [ ] <!-- task -->

#### Verification

- [ ] Run the verification command of every repo this phase touched and check the phase's behaviour in the running app. Fix issues if any.
