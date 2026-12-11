# Working on a repo (edit → commit → PR)

Read this before you edit, commit or open a PR in `repos/<name>` or in this workspace repo. Each
`repos/<name>` is its own git repository; the meta root never versions product code. For this
workspace repo itself, branch and open the PR from the root (steps 3 and 5 without `-C repos/<name>`),
and verify with `make check` and `make test` instead of `make repo-check`. A plan names this
workspace repo by the top-level `name` of `repos.json`.

## Steps

1. Sync first: `scripts/init.sh --only <name>` (or `make sync ONLY=<name>`), to start from the
   latest default branch. To work on a subset of repos use `scripts/init.sh --only a,b` or
   `--product <slug>`; do not edit `repos.json` for that.
2. Read the repo's own instructions (`repos/<name>/AGENTS.md`, `CLAUDE.md`, `.claude/skills/`, and
   its generated `<repo>--instructions` skill) and follow them; they override anything in the
   meta repo. Prefer the repo's own skills over root-level ones when both exist. The hook denies
   an edit in the repo until you have read its `AGENTS.md` (and its `CLAUDE.md`, when it has its own
   content): read the file the block names, then repeat the edit.
3. Branch inside the repo, from its default branch as fetched; never commit to the default
   branch. In a meta worktree, repos start detached at `origin/<branch>`:
   `git -C repos/<name> checkout -b <type>/<short-slug> origin/<branch>` (for example `feat/…`,
   `fix/…`, `chore/…`). Start there also when the checkout sits on another branch, such as the
   one an earlier run left. Fetch first, because step 1 does not move a repo on a working branch.
   For a phase of an OpenSpec change the slug is `<change>-phase-<N>`, the same in every repo of
   the phase. A run that implements only some groups of a phase adds them
   (`<change>-phase-<N>-api`) wherever another run of that phase has its own branch: in this
   workspace repo, and in a repo whose parts are the groups. When the user says to build on a phase that is not merged yet, start each branch
   from that phase's branch instead: the local one when this checkout built the phase, else the
   one on `origin`.
4. Make the change and run `make repo-check REPO=<name>`. When the manifest declares no `check` for
   the repo, find its command (its `AGENTS.md`, Makefile, package.json, pyproject.toml, CI), run
   it, and propose adding it as `check` in `repos.json`. Commit inside the repo, with a message
   per "Commits & PRs" below.
   When the user corrected you on a convention, run `create-rule` in that repo, on the same
   branch, in its own commit (see [conventions.md](conventions.md)).
5. Push, then open the PR from inside the repo:
   `git -C repos/<name> push -u origin HEAD`, then use the `create-pull-request` skill (title,
   body, `gh pr create`). Pushing to a branch that already has an open PR: use the skill again.
6. A phase of an OpenSpec change: apply implements one phase of `plan.md` per run, or the groups
   of it that the user named, with one commit per repo, and stops there. It does steps 1 to 4
   and never step 5. The user reviews the run. When they ask for the pull requests, push and
   open one PR per repo of the run, in the order of the phase's `**Repos:**` line; the `create-pull-request` skill records
   each PR under the tasks it implements and links the sibling PRs. This workspace repo is one more
   repo of every run, and the last: its branch carries the change's files (`plan.md` with the
   checked tasks and the PR links), and its PR is opened after the others.
7. Do not merge PRs, force-push, rewrite history or delete branches unless the user asks.

## Several people on one change

Phases that do not wait for each other, and the groups of one phase, are built at the same
time by different people. A group is a repo of the phase, or a part of its one repo. What makes
that work:

- **Merge the change first.** A change that more than one person implements reaches this repo's
  default branch through its own PR (specs and `plan.md`, with the issue references the tracker
  sync wrote) before the first apply. Everyone then starts from the same plan.
- **Take work before starting it.** `/openspec-apply-change <change>` takes the first phase that
  is free; `phase 2` or `phase 2 api` after the name picks one. Apply takes the work in the
  tracker before it writes code and stops when someone else has it (skill
  `openspec-tracker-sync`, "State").
- **One person, several sessions.** Each session works in its own checkout; a meta worktree
  has its own checkout of every repo. With a tracker, a session leaves alone the work the same
  person started from another checkout, unless the user names it. With `x-tracker: none`
  nothing records a take, so one developer works on the change and names a different phase in
  each session (`phase 2`), because every unnamed run takes the first free phase.
- **To know what is in progress, read the tracker**, when the workspace uses one. Apply takes
  an issue before it writes code, so the tracker shows work long before anything merges. The
  checkboxes of `plan.md` on the default branch show only merged work: an unchecked task there
  may be half built on someone's branch.
- **A phase that depends on another** waits until that phase is merged: all its tasks checked
  in `plan.md` on the default branch. Tasks checked only in your checkout, on the branch of a
  phase you built and have not merged, do not count. Building on its unmerged branch is the
  user's call. Apply says when that is possible.
- **A dependency marked `(contract)` does not make a phase wait.** `**Depends on:** Phase 1
  (contract)` says the phase needs only a contract that Phase 1 lists, so both are built at the
  same time. Its PRs merge and deploy after the provider's.
- **Work without its provider** (a group whose contract another group provides, or a phase
  that depends on another by `(contract)`) is built against the Contracts and proved with the
  contract tests. The provider's own test proves that it serves every name the Contracts
  give, because the other side was built from those words and not from the provider's code.
  The phase's verification task stays unchecked until one run has every group
  of the phase and the code of the phases it depends on: after those PRs merge, run apply for
  that phase once more.
- **Work built at the same time owns different paths and shares the ones that collect entries.**
  Each phase, or each group of it, lists its paths in a `**Touches:**` line. A path marked
  `(shared)` is one the work only adds its own entries to: a route table, a registry, a
  translation file, a migrations directory, a lock file, a generated client. `make check` (rule
  `change-plan-touches`) fails when two that are built at the same time list the same path
  and either leaves the mark out. Apply adds to its own line the paths it had to change beyond
  it, so the check sees the conflict before the merge does.
- **The pull request that merges second brings the shared paths up to date**, as
  "A branch that conflicts with its default branch" says below. A shared path is no reason to
  make a phase wait, or to change how a repo is organized.
- **`plan.md` merges without conflicts** because each run edits only its own lines: the
  checkboxes of its tasks, the `Implemented by:` and `PR:` lines under them, and its own
  `**Touches:**` line. Edit nothing
  else in the plan on a phase branch; a change to the plan itself goes in its own PR.

## A branch that conflicts with its default branch

Work built at the same time adds entries to the same files, so the branch that merges second
often conflicts in them. It makes no difference whether the other branch belongs to someone
else or to another session of the same person.

1. In each repo of the work whose branch conflicts, fetch and merge the default branch into
   the branch: `git -C repos/<name> merge origin/<branch>`. Never rebase a pushed branch: that
   needs a force-push.
2. Look at where the conflicts are before resolving any. A conflict in a path that the work's
   `**Touches:**` line does not mark `(shared)` means that two pieces of work changed the same
   lines. Run `git merge --abort`, then tell the user which paths conflict and with which
   work. The user decides which side changes.
3. In a `(shared)` path, keep the entries of both sides, each where the order of the file puts
   it. Remove and rewrite none. Work outside a plan has no `**Touches:**` line: treat a file
   as shared only when both sides added entries to it and changed nothing else.
4. Never merge by hand a file that a command writes (a lock file, a generated client, a
   generated route tree). Take either side, run the command the repo's instructions give, and
   commit what it writes.
5. Run the repo's verification command (step 4 of "Steps"). It finds what git does not: two
   migrations that follow the same one, an entry added twice. Fix it as the repo's
   instructions say.
6. Commit the merge and push. When the branch has an open pull request, update its body with
   the `create-pull-request` skill.

## Commits & PRs

Applies to every commit and PR, inside `repos/<name>` and in this meta repo.

- Commit messages and PR titles follow [Conventional Commits](https://www.conventionalcommits.org/):
  `<type>(<scope>): <description>`, with `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `ci`,
  `build` or `perf`; scope optional.
- How commits and PRs name the task depends on `x-tracker` in `openspec/config.yaml`. For a
  phase of a plan, the task is the issue of the group's heading in `plan.md` when the phase has
  group headings, else the issue of the phase's heading (skill `create-pull-request`, "Title"):
  - `linear`: when the work has a task, its id is the **first word of the description**, in
    every commit and in the PR title: `chore(auth): ABC-123 rotate the signing key`. Work
    without a task has none. Nothing requires it: no hook or check can know whether a task exists.
  - `github`: no id in the title or the commits; the PR body says `Closes <owner>/<repo>#13`.
    Only a closing keyword links the PR to the issue in GitHub; `Part of` is a plain mention.
    Merging the PR closes the issue it names.
  - `none`, or no task: a plain description, `fix(api): handle empty payload`.
- The PR body is a **briefing** for a teammate who has not opened the code. Build title and body
  with the `create-pull-request` skill.
