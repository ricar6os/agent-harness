# Linear

Tools: the Linear MCP server (`https://mcp.linear.app/mcp`). Discover its tool names from the connected server instead of assuming them. When the session exposes no Linear tools, stop and say so.

Fetch an issue and its comments before editing it, and cite issues by their id (`ABC-123`).

## Mapping

| OpenSpec | Linear | Local reference |
| --- | --- | --- |
| Change | One dedicated project; its description holds the plan's Goal and a link to the change | `x-linear-project` in `.openspec.yaml` |
| `### Phase N: <slice>` | One issue in that project: the phase's description, repos and contracts, a link to `plan.md`, and its `**Touches:**` line and its tasks as a checklist when the phase has no group headings | `[ABC-123]` at the end of the heading |
| `#### <group>` of a phase | One sub-issue of the phase's issue, titled `<group>: <slice>`: that group's tasks as a checklist, its `**Touches:**` line and the phase's `**Repos:**` line | `[ABC-124]` at the end of the heading |
| `**Depends on:** Phase K` | A "blocked by" relation from the phase's issue to the issue of Phase K | none |
| `**Depends on:** Phase K (contract)` | A "related to" relation between the two issues, never "blocked by" | none |
| `x-product` (when the change has one) | Exactly one project label in the group `Product`, matching the slug | none |

```yaml
x-linear-project:
  id: <Linear project UUID>
  url: <Linear project URL>
```

## Specifics

- **Creating the project**: on the user's yes and once the team is known, named after the plan
  title. A project's status stays as the user set it.
- **Product label**: only when the change has `x-product`. Ensure the `Product` group and the
  matching label exist and that the project carries that one label. If it carries a different
  Product label, ask before changing it. Keep labels outside the group.
- **Creating an issue**: in the project and team, without a status, so the team default applies.
- **Not started**: status type backlog or unstarted (Backlog, Todo). **Started**: status type
  started. **Finished**: status type completed (Done).
- **Taking an issue**: move it to the team's In Progress status and assign it to the
  authenticated user, in one write. "Whoever runs apply" is that user.
- **Commits and PR titles**: the id of the issue the commit names (the skill's State section
  says which) is the first word of the description, in every commit and in the PR title:
  `feat(login): ABC-124 add magic-link sign-in`. The other issues a pull request names go in
  its body, one per line after a closing keyword: `Closes ABC-125`.
