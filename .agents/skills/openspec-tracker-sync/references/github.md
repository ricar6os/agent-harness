# GitHub

Tools: the `gh` CLI, authenticated (`gh auth status`). Issues live in the repository that holds
`openspec/`, even when a phase touches other repos; get its name with
`gh repo view --json nameWithOwner -q .nameWithOwner` from the folder that holds `openspec/`.
`<repo>` below stands for that `owner/name`.

## Mapping

| OpenSpec | GitHub | Local reference |
| --- | --- | --- |
| Change | One parent issue titled after the plan; its body holds the plan's Goal and a link to the change | `x-github-issue` in `.openspec.yaml` |
| `### Phase N: <slice>` | One sub-issue of the parent, titled `Phase N: <slice>`: the phase's description, repos and contracts, a link to `plan.md`, and its `**Touches:**` line and its tasks as a checklist when the phase has no group headings | `[#13]` at the end of the heading |
| `#### <group>` of a phase | One sub-issue of the phase's issue, titled `Phase N, <group>: <slice>`: that group's tasks as a checklist, its `**Touches:**` line and the phase's `**Repos:**` line | `[#14]` at the end of the heading |
| `**Depends on:** Phase K` | A "blocked by" relation from the phase's issue to the issue of Phase K | none |
| `**Depends on:** Phase K (contract)` | A line `Builds against the contracts of: #<number>` in the body of the phase's issue, and no "blocked by" relation | none |
| `x-product` (when the change has one) | A label `product:<slug>` on the parent and every sub-issue | none |

```yaml
x-github-issue:
  repo: <owner/name>
  number: <parent issue number>
  url: <parent issue URL>
```

## Commands

Write bodies to a file from `mktemp -d` and pass them with `--body-file`.

- Find by identity: `gh issue list --repo <repo> --state all --search '"OpenSpec source: <change>/phase/<N>" in:body' --json number,url,state`
- Parent: `gh issue create --repo <repo> --title "<plan title>" --body-file <file>`
- Phase: `gh issue create --repo <repo> --parent <parent number> --title "Phase <N>: <slice>" --body-file <file>`.
  When `gh issue create --help` lists no `--parent`, create the issue, then link it:
  `gh api -X POST repos/<repo>/issues/<parent>/sub_issues -F sub_issue_id=$(gh api repos/<repo>/issues/<number> --jq .id)`
- Group of a phase: the same command with `--parent <phase issue number>` and the title `Phase <N>, <group>: <slice>`.
- List the phases, or the groups of a phase with its issue as `<parent>`: `gh api repos/<repo>/issues/<parent>/sub_issues --jq '.[] | [.number, .state, .title] | @tsv'`
- Dependencies of a phase: read them with `gh api repos/<repo>/issues/<number>/dependencies/blocked_by --jq '.[].number'`;
  change them with `gh issue edit <number> --repo <repo> --add-blocked-by <numbers>` and `--remove-blocked-by <numbers>`.
  When `gh issue edit --help` lists neither flag, write a line `Blocked by: #<number>, #<number>` in the issue's body instead.
- Update: `gh issue edit <number> --repo <repo> --title ... --body-file <file>`
- Label: create `product:<slug>` with `gh label create` only when it is missing.

## Specifics

- **Not started**: the issue is open and has no assignee. **Started**: it is open and has one;
  GitHub has no other sign, so an assigned issue is a started one. **Finished**: it is closed.
  Read it with `gh issue view <number> --repo <repo> --json state,assignees`; "whoever runs
  apply" is the login of `gh api user --jq .login`.
- **Taking an issue**: `gh issue edit <number> --repo <repo> --add-assignee @me`. The phase's
  issue is left unassigned when the run takes a group's issue.
- **Never close an issue by hand**: merging the PR that names it closes it, because the PR says
  `Closes <repo>#14`. Each group's PR closes that group's issue, and the PR of the repo that
  holds the change closes the phase's issue when its run completed the phase (the skill's
  State section says which issue each PR names).
- **PR titles** carry no id. The body links the issue in "Why" with `Closes <repo>#14`, the
  closing keyword that links the PR in the issue's Development panel (`Part of` would only
  mention it).
