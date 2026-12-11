# Checks reference

What `make check` enforces and how to add a rule.

## Checks

Conventions that can be verified without judgement are enforced by `make check`
(`scripts/check.py`, Python standard library only). It needs no clone under `repos/`, runs in
seconds and prints one line per violation, saying what is wrong and what to do instead, then
the place where the convention is written. Run `python3 scripts/check.py --list` for the rules,
`--only a,b` to run some, `--root DIR` to check another workspace.

| Rule | What it enforces | Convention |
| ---- | ---------------- | ---------- |
| `manifest` | `repos.json` has only known keys, valid `products` slugs, unique names and paths, and a top-level `name` (when present) that no repo uses | [Manifest](workspace.md#manifest-reposjson) |
| `tracker` | `openspec/config.yaml` sets `x-tracker` to `linear`, `github` or `none` | [`docs/agents/issue-tracker.md`](../agents/issue-tracker.md) |
| `change-product` | when `repos.json` declares `products`, every change records one of them and its delta and main specs sit under it; without `products`, no change records one and specs sit at `<capability>/spec.md`; no Linear project or GitHub parent issue is shared between changes | [`docs/agents/openspec.md`](../agents/openspec.md), "Products and trackers" |
| `mcp-parity` | every MCP server is declared, with the same url, in `.mcp.json`, `.codex/config.toml` and `opencode.json` | [MCP servers](workspace.md#mcp-servers) |
| `skill-exposure` | each skill has valid frontmatter and is visible to Claude Code; none was written by the OpenSpec CLI; no broken links; `skills-lock.json` matches | [`docs/agents/workspace-changes.md`](../agents/workspace-changes.md), "Custom skills" |
| `tracked-secrets` | git tracks no env file, nothing under `env/` except placeholders, nothing under the clones directory | `env/README.md` |
| `change-no-code` | the `plan.md` and specs of an active change hold no fenced code block; archived changes are not checked | [`openspec/schemas/spec-plan/schema.yaml`](../../openspec/schemas/spec-plan/schema.yaml), the `plan` instruction |
| `change-phase-deps` | every `### Phase N` of an active change's `plan.md` has a `**Depends on:**` line that is `none` or a list of earlier phases, each optionally marked `(contract)` (`Phase 1, Phase 2 (contract)`); a phase depended on by `(contract)` has a `**Contracts**` block; archived changes are not checked | [`openspec/schemas/spec-plan/schema.yaml`](../../openspec/schemas/spec-plan/schema.yaml), the `plan` instruction |
| `change-plan-shape` | in an active change's `plan.md`: no phase number is used twice; every phase has a task; when `repos.json` lists several repos, every phase has a `**Repos:**` line; the line lists repo names of `repos.json`, or the top-level `name` there for the workspace repo; a phase with group headings has, when its line lists several repos, one `#### <repo>` per repo of the line, otherwise headings that are lowercase slugs (`#### backend`); each group has a task, no task sits above the headings and a `#### Verification` heading holds its task; a phase with several repos has those headings. Archived changes are not checked | [`openspec/schemas/spec-plan/schema.yaml`](../../openspec/schemas/spec-plan/schema.yaml), the `plan` instruction |
| `change-plan-touches` | in an active change's `plan.md`: every group of a phase with group headings, and every other phase, has a `**Touches:**` line that is `none` or backticked paths from the repo root, without wildcards or `..`, each optionally followed by `(shared)`; a phase with group headings has no such line of its own; two groups of one phase, or two phases where the later does not wait for the earlier, list overlapping paths in the same repo (a directory covers what is under it) only when both mark them `(shared)`. A line may list a directory and, as `(shared)`, a path inside it. Archived changes are not checked | [`openspec/schemas/spec-plan/schema.yaml`](../../openspec/schemas/spec-plan/schema.yaml), the `plan` instruction |
| `openspec-validate` | `openspec validate --all --strict` passes; a workspace without `openspec/` has nothing to validate | [`docs/agents/openspec.md`](../agents/openspec.md) |
| `agents-map` | `AGENTS.md` exists and is at most 6000 bytes; every `docs/agents/*.md` is linked from it; every relative Markdown link in `AGENTS.md`, `README.md`, `docs/agents/*.md` and `docs/reference/*.md` resolves, anchors included | [AGENTS.md is a map](#agentsmd-is-a-map) |
| `guardrails` | `scripts/guard.py` is executable; `.claude/settings.json` and `.codex/hooks.json` have a `PreToolUse` hook on `Bash` that runs it with `--agent claude` / `--agent codex`; the OpenCode plugin's code (comments stripped) runs it with `--agent opencode` in a `tool.execute.before` hook | [Guardrails](guardrails.md#guardrails) |

A rule skips, and says so, when it cannot run: the `openspec` CLI is missing, older than
`openspec/cli-version` or of another major version (`openspec-validate`), the directory is not a
git work tree, or (`mcp-parity`) Python is older than 3.11, which cannot read `.codex/config.toml`. With `--require-tools` those
cases are violations instead; CI uses it, so a skip never hides a failure there.

CI (`.github/workflows/harness-checks.yml`) runs `scripts/check.py --require-tools` and the tests on
every pull request and on pushes to `main`.

### AGENTS.md is a map

Every agent loads `AGENTS.md` at the start of every session, so it holds only the rules that must
hold in every session and a map saying which file to read for which task. It is capped at 6000
bytes (rule `agents-map`). Detail lives in `docs/agents/`, one short file per topic, and each
file is linked from `AGENTS.md` with a line saying when to read it. Relative links in these files
must resolve. A rule stated in full where it is used (the schema for what a change contains,
a skill for its task) is pointed to, not copied.

### Adding a rule

1. Report only what is certainly wrong: if a case cannot be decided exactly, skip it.
2. Make the message say what to do instead, not only what is wrong.
3. Name where the convention is written in the rule's `convention` text, and write it there if it is not.
4. Add a test that sees each kind of violation fail, and one that passes, in `tests/test_check.py`.
5. Keep the whole run in seconds and independent of `repos/`.
