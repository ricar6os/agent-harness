---
name: openspec-tracker-sync
description: Sync an OpenSpec change to the issue tracker set by x-tracker in openspec/config.yaml (Linear or GitHub), one issue per phase of plan.md, one per group of a phase split into groups, and the dependencies between phases; the only status write is taking an issue when apply starts its work. Use after plan.md is created or edited, when apply starts work, or before archiving. Does nothing when x-tracker is none.
---

# openspec-tracker-sync

`plan.md` is the source of truth. One change is one container in the tracker and each phase of
`plan.md` is one issue in it. A phase split into groups has one `####` heading per group: a
repo of the phase, or a part of its one repo. Each group also has one issue, under the phase's
issue, so one person can take each group. Tasks stay checkboxes in the phase; specs stay in the
change.

## 1. Pick the tracker

Read `x-tracker` at the top of `openspec/config.yaml`:

| Value | Container per change | Issue per phase | Issue per group of a phase | Read |
| --- | --- | --- | --- | --- |
| `linear` | A Linear project | An issue in that project | A sub-issue of the phase's issue | [references/linear.md](references/linear.md) |
| `github` | A parent issue in the repo that holds `openspec/` | A sub-issue of it | A sub-issue of the phase's issue | [references/github.md](references/github.md) |
| `none`, or no `x-tracker` line | nothing | nothing | nothing | stop: `plan.md` checkboxes are the only tracking |

Read only the reference of the configured tracker. If its tools are not available in this
session (MCP server not connected, `gh` not authenticated), name what is missing, stop, and leave
the local files for a later sync. Never fall back to the other tracker.

## 2. Rules for every tracker

- **Identity.** Every issue carries a line `OpenSpec source: <change>` (container),
  `OpenSpec source: <change>/phase/<N>` (phase) or `OpenSpec source: <change>/phase/<N>/<group>`
  (group of a phase), written in the call that creates it, so an interrupted run can find it again.
- **Local references.** The container is recorded in `.openspec.yaml` with the real values the
  tracker returned. An issue reference goes at the end of its heading:
  `### Phase 1: Durable order ids [ABC-123]` for a phase, `#### api [ABC-124]` for a group of it.
  Write each one as soon as the tracker returns it.
- **Resolve the container.** Use the user's choice or the recorded one; if they conflict, ask.
  With neither, ask whether to use an existing one or create it, and create it only on the
  user's yes. A container belongs to one change: when another change, archived ones included,
  already records it, ask for a different one.
- **Sync phases.** For a phase with a reference, fetch the issue and update only the managed
  fields that changed (title, description). For a phase without one, search the container,
  closed issues included, for its `OpenSpec source:` line: reuse a single match, ask about
  several, otherwise create it. Renumbered phases keep their issues; update the source line.
  An unchanged sync writes nothing.
- **Sync groups.** Do the same for each `####` heading of a phase except `#### Verification`,
  under the phase's issue. The phase's issue holds the phase's description, repos and
  contracts; a group's issue holds that group's tasks as a checklist, its `**Touches:**` line
  and the phase's `**Repos:**` line, which is the order to merge and deploy in. Write no
  relation between the groups of a phase: they are built at the same time against the phase's
  contracts. `#### Verification` is not a group and has no issue.
- **Sync dependencies.** For each phase in a `**Depends on:**` line, the issue of the phase
  that has the line is blocked by the issue of the phase it names. A phase marked `(contract)`
  there blocks nothing, because the two are built at the same time: relate the two issues as
  the tracker's reference says. Add the relations that are missing, replace the ones whose
  kind changed and remove the ones between issues of this container that `plan.md` no longer
  has. Leave every other relation as it is.
- **Report.** Read back what you wrote. Report the container link, the issues created, updated
  and unchanged, the relations added and removed, the issues whose state in the tracker
  disagrees with the checkboxes (left as they are), and orphans: issues of the container whose
  phase or group heading no longer exists. Leave orphans as they are; deleting or closing an
  issue is the user's call.

## 3. State

The agent writes one thing about progress, at one moment: when apply starts work, before it
writes code. The issue it takes is the group's, for each group the run implements in a phase with
group headings, and the phase's in a phase without them. Fetch the issue first:

| The issue is | Do |
| --- | --- |
| Not started, and unassigned or assigned to whoever runs apply | Take it: mark it started and assign it to them, as the tracker's reference says. |
| Started and assigned to whoever runs apply, and this checkout holds that work or the user named it for this run | Nothing: the run continues their work. |
| Started and assigned to whoever runs apply, in any other case | Do not write. Another session of theirs has it, so that work is taken: tell apply, which picks other work or stops. |
| Assigned to someone else, or started and unassigned | Do not write. That work is taken: tell apply, which picks other work or stops, and name who has it. |
| Finished or cancelled while its tasks are unchecked | Do not write. Stop and report the disagreement. |

The tracker records who has an issue, not which session. One person can run several sessions
at once, each in its own checkout, and each would read a started issue as its own. A checkout
holds the work of an issue when the repo that work is built in is on the branch made for it,
or when `plan.md` there has tasks of it checked that the default branch has not. When the user
names work that another checkout holds (`phase 2`, `phase 2 api`), continue on the branch that
already has it.

After taking a group's issue, mark the phase's issue started when it is not, without assigning
it. Never move an issue backwards, never write state during a sync or an archive, and never
mark local checkboxes from the tracker. When the user asks to close an issue or mark it done,
point them to the tracker.

Which issues a pull request names: the issue of every group it implements, or the phase's in
a phase without group headings, and the phase's issue too when its run checked the phase's
verification task. Where one of them goes in the title and the commits, it is the first
group's; the body names the others, each after a closing keyword. A pull request that carries
only the change's files, in the repo that holds the change, names the phase's issue when the
run checked the verification task, otherwise the issue of the first group the run
implemented. So the phase's issue closes with the run that completes the phase, after its
groups.

Before archiving, run a sync and report every phase or group issue that is not finished; the
user decides whether to archive anyway.
