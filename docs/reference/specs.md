# Specs reference

How changes are specified, planned and tracked with OpenSpec and the `spec-plan` schema.

## Three layers

The harness keeps apart what every workspace needs, where the code lives and how work is
planned, so each part can change without the others:

| Layer | What | Files |
| ----- | ---- | ----- |
| Core | Agent instructions as a map, guardrails, checks, MCP parity, secrets, PR and rule skills | `AGENTS.md`, `docs/agents/`, `scripts/`, `.agents/skills/` |
| Topology | Where the code lives: one repo, this meta with `repos.json`, or an OpenSpec store (beta, not wired yet) | `repos.json`, `scripts/init.sh`, the `context:` of `openspec/config.yaml` |
| Method | How a change is specified, planned and implemented | `openspec/schemas/spec-plan/`, driven by OpenSpec's own workflow skills |

The method touches the topology in one place: a plan names repos, and the workspace says how a
name becomes a checkout and a verification command. Here that is `repos.json` and
`make repo-check REPO=<name>`, written in the `context:` of `openspec/config.yaml`. The schema
stays the same in a single repo, in this meta, or in a store.

## Specs (OpenSpec)

Changes use our own schema, `spec-plan` (`openspec/schemas/spec-plan/`), adapted from
[CodelyTV/agent-harness](https://github.com/CodelyTV/agent-harness)'s `codely-spec-plan`. A change has
two artifacts:

- **Lean delta specs**: one behaviour per requirement, one-line scenarios.
- **One `plan.md`**: goal, decisions and phases. Each phase is a vertical slice worth having on
  its own, with the phases it depends on (`**Depends on:**`), its `**Repos:**` in deployment
  order (the workspace repo too, by the top-level `name` of `repos.json`, when the phase changes
  its files), the paths it touches (`**Touches:**`), its contracts (naming who provides each one
  that crosses repos or groups), its test strategy and its tasks. The tasks are split into
  groups, one per repo when the phase has several, or one per part of its one repo when
  different people can build the parts at the same time.
- **No code in either.** Contracts are named and described in words (an endpoint by method and
  path, an event, an error code), never written as code: apply writes the code and the pull
  request shows it, so it is reviewed once, with its context. `make check` fails on a code block
  in an active change (rule `change-no-code`).

There is no `proposal.md`, `design.md` or `tasks.md`. Apply implements one phase per run: it
works on a branch in each repo of the phase, runs each repo's check, commits once per repo and
stops. It never pushes or opens a PR; that is `create-pull-request`, after you review the phase.
Run apply again for another phase.

```text
/openspec-explore How are duplicate orders handled today? Compare ways to give orders a durable id.
/openspec-propose durable-order-identity, from what we just agreed.
/openspec-apply-change durable-order-identity        # the first free phase, then review and open the PRs
/openspec-apply-change durable-order-identity phase 3      # a phase of your choice
/openspec-apply-change durable-order-identity phase 3 api  # one group of it
/openspec-apply-change durable-order-identity phase 4, built on phase 3  # before phase 3 merges
/openspec-archive-change durable-order-identity
```

### Several people on one change

A plan is a graph, not a queue. Three things let people build at the same time:

- **Phases that do not wait for each other.** A phase is free when the phases of its
  `**Depends on:**` line are merged. A dependency marked `(contract)`, as in `Phase 1
  (contract)`, does not make it wait: the phase needs only a contract that Phase 1 lists, so
  both are built at once and the later one is proved with contract tests until the provider
  merges. The provider has its own contract test: it proves that what it serves carries the
  names the plan gives, since the other side was built from the plan and not from its code.
- **Groups of one phase.** Each group has its tasks under its own heading and can be taken by
  a different person, who builds it against the phase's contracts. A group is a repo of the
  phase (`#### api`), or a part of its one repo (`#### backend`, `#### ui`).
- **Paths that are owned or shared.** Each phase, or each group of it, lists the paths it
  changes in a `**Touches:**` line. Two that are built at the same time list the same path
  only when both mark it `(shared)`: a file or directory each only adds its own entries to,
  such as a route table, a translation file, the migrations or a generated client. Their pull
  requests then conflict at most in those entries, and the second to merge keeps both.

| Question | Answer |
| --- | --- |
| Which phase does apply pick? | The one you name, else the first free one that nobody has taken. It stops when the phase waits for another or someone else has it. |
| How does it know a phase is taken? | The tracker: its issue is started by or assigned to someone else. Apply takes the issue (assigned to you, In Progress) before it writes code. With `x-tracker: none` nothing records a take, so one developer works on the change. |
| When is a dependency done? | When it is merged: all its tasks checked in `plan.md` on the default branch. A phase you built and have not merged does not free the phases that depend on it. Apply tells you, and you either merge it or ask to build on its branch. |
| Can I run several sessions at once? | Yes, each in its own checkout (a meta worktree has its own checkout of every repo). With a tracker, an unnamed run skips the work you started from another checkout. Without one, name a different phase in each session. |
| How do I know whether something is in progress? | Look at the tracker, when you use one: an issue is taken before any code is written, long before its PR merges. `plan.md` on the default branch shows only merged work. |
| Where do people see what is free? | In the tracker: one issue per phase, blocked by the issues of the phases it waits for, and one sub-issue per group of a phase split into groups. |
| What does everyone start from? | The change merged into the default branch: open its PR (specs and `plan.md`) before the first apply. |
| Why does `plan.md` not conflict? | A run edits only its own lines: its checkboxes, the `Implemented by:` and `PR:` lines under them, and its own `**Touches:**` line. The frontmatter is written once, by propose. |
| What if my work needs a path outside my `**Touches:**` line? | Apply adds it to the line, with `(shared)` when it only added its own entries. `make check` then fails if someone building at the same time lists it too and one of the two leaves the mark out, before the pull requests conflict. |
| Two phases add to the same file. Does one have to wait? | No. Both mark the path `(shared)` and are built at the same time. Apply adds its entries where the order of the file puts them and changes no other line. The pull request that merges second merges the default branch into its branch, keeps the entries of both sides, generates a generated file again and runs the repo's check ([how](../agents/working-on-a-repo.md#a-branch-that-conflicts-with-its-default-branch)). |
| Should the plan change the repo so that no file is shared? | No. A route table, one translation file per language or a generated file kept in version control are normal, and a plan never reorganizes a repo only to keep the paths of two phases apart. Whether a repo is organized another way is that repo's own decision. |
| Who verifies a phase split into groups, or one built against a contract? | Each run verifies its own work. The phase's verification task is checked by a run that has every group of the phase and the code of the phases it depends on: run apply for that phase again once those PRs are merged. It exercises in the running app each behaviour the phase's Tests list, and leaves the task unchecked when the app cannot run there. |
| What does apply report when it stops? | What changed per repo, whether the phase still waits for its verification task, which phases are free, and what got in the way of the run: a task the plan left unclear, a contract that did not match the code, a command or credential that failed. Fix the plan or the workspace from that list. |
| Which reasoning effort do I run propose and apply at? | Set it yourself, because the default differs by model and by client. Start both at `high`. `created_by` and each `Implemented by:` line record the model and the effort of a run, so compare runs before you lower it. |

`make check` (rule `change-phase-deps`) fails when a phase of an active change has no
`**Depends on:**` line, one that names anything but earlier phases, or a `(contract)`
dependency on a phase that lists no contracts. Rule `change-plan-shape` fails when a phase
cannot be split as its `**Repos:**` line says: a repo that is not in `repos.json`, a repo
without its `#### <repo>` heading, a task above the headings, or a phase number used twice.
Rule `change-plan-touches` fails when a phase or a group has no `**Touches:**` line, or when
two that are built at the same time list overlapping paths of one repo and do not both mark
them `(shared)`.

`openspec/specs/` holds the main specs, updated when a change is archived.

### How much OpenSpec

OpenSpec appears in three places: the schema, `openspec/config.yaml` and the
`openspec-tracker-sync` skill. The workflow skills are OpenSpec's own, installed by
`openspec init` and not versioned here; the schema and the config change what they produce.
Two of their defaults do not apply with this schema: `openspec-propose` lists `proposal.md`,
`design.md` and `tasks.md` as the default artifacts, and `openspec-apply-change` says to continue
through every task. The schema's apply rule overrides the second in so many words.
`tests/test_openspec.py` runs the CLI against the schema, its templates and the config, so an
upgrade that stops handing them to the skills fails `make test`.

### Products

Products are optional. When `repos.json` gives repos `products`, every change belongs to exactly
one, recorded as `x-product: <slug>` in `.openspec.yaml`, and spec paths start with the slug
(`specs/<slug>/<capability>/spec.md`, `openspec/specs/<slug>/<capability>/`). A change can touch
that product's repos and the shared ones (without `products`), never two products. Without
`products` in the manifest, changes carry no `x-product` and spec paths start with the
capability. The agent never infers a product: it uses yours or the recorded one, else asks.

### Baseline specs for existing behaviour

A change can only modify or remove a requirement that already exists in `openspec/specs/`.
Behaviour built before the team adopted OpenSpec has no spec, so run
[`openspec-create-spec-from-code`](../../.agents/skills/openspec-create-spec-from-code/SKILL.md)
first, naming the capability (and the product, when there are products). Only you start it: it
writes main specs. It reads the code and tests of the repos, keeps only intended and verified
behaviour, asks about ambiguous cases in one round, and leaves the specs uncommitted for review.

### Issue tracker (optional)

One line at the top of `openspec/config.yaml` picks where phases are tracked:

```yaml
x-tracker: linear   # or github, or none
```

| `x-tracker` | Change | Phase | Group of a phase split into groups | PR names its issue |
| --- | --- | --- | --- | --- |
| `linear` | its own Linear project (label `Product: <slug>` when it has a product) | an issue, `[ABC-123]`, blocked by the phases it waits for | a sub-issue, `[ABC-124]` | id in the title: `feat(x): ABC-124 add y` |
| `github` | a parent issue in this workspace repo | a sub-issue, `[#13]`, blocked by the phases it waits for | a sub-issue of it, `[#14]` | `Closes <owner>/<repo>#14` in the body |
| `none` | nothing | the checkboxes of `plan.md` | nothing | nothing |

With a tracker, the [`openspec-tracker-sync` skill](../../.agents/skills/openspec-tracker-sync/SKILL.md)
runs after `plan.md` is written or edited, and before archive. It writes each issue reference at
the end of its heading (`### Phase 1: Durable order ids [ABC-123]`, `#### api [ABC-124]`) and
records the container in `.openspec.yaml` (`x-linear-project` or `x-github-issue`). When apply
starts work, the agent takes its issue (In Progress and assigned to you in Linear, assigned to
you in GitHub), unless someone else has it; that is the only progress it writes, and you move
or close issues from there. The skills read
`x-tracker` and behave the same for every tracker, so switching is that one line; `make
check` (rule `tracker`) accepts only the three values. Details per tracker are in
[`docs/agents/issue-tracker.md`](../agents/issue-tracker.md). Linear access uses the
`linear-server` MCP server (see [MCP servers](workspace.md#mcp-servers)); GitHub uses `gh`.

### Convention skills

Two skills from [CodelyTV/agent-harness](https://github.com/CodelyTV/agent-harness), pinned in
`skills-lock.json`, turn conventions into checks inside a repository instead of text an agent
may not load:

- `create-rule`: after the user corrects the agent on a convention, make it a rule (linter
  config, custom lint rule or test). When no rule can check it exactly, write a minimal doc
  with the reason it is not enforced.
- `deterministify`: enforce the conventions a repository already has, the written ones first,
  then the ones only the code shows. Claude Code never starts it on its own; every agent starts it only when the user asks. It asks before installing a dependency.

Both run inside one repository (`repos/<name>`, on a branch, reading that repo's own
instructions first); the rule, its tests and its doc are committed there and reach the default
branch through that repo's PR. A convention about this workspace that should hold in every meta
becomes a rule in the harness's `scripts/check.py` (propose it to the harness repository from a
meta; do not fork the script); one no rule can check goes to `docs/conventions/` of the meta.
`docs/agents/conventions.md` says which case is which.
