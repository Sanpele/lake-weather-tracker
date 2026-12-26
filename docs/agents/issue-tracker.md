# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues, tracked on the [project board](https://github.com/users/Sanpele/projects/2). Use `curl` against GitHub's API for all operations. Don't use the `gh` CLI; it isn't installed.

## Access

Two tokens live in the macOS Keychain:

- `gh-repo-token`: fine-grained, for this repo's issues and pull requests. Code is pushed over SSH instead.
- `gh-project-token`: classic with the `project` scope, for the board only.

Define this in each shell call that needs it. It keeps the token out of the process list; never print a token.

```bash
API=https://api.github.com/repos/Sanpele/lake-weather-tracker
github() {  # github <token name> <curl arguments>
  local token
  token=$(security find-generic-password -s "$1" -w) || return 1
  shift
  curl -sS --fail-with-body -H @- "$@" <<< "Authorization: Bearer $token"
}
```

If a token is missing or expired, ask the user to store a new one from their own terminal: `security add-generic-password -U -a "$USER" -s <token name> -w`.

## Conventions

Build JSON bodies with `jq -n --arg`, so quotes and newlines are escaped. Lists come in pages of up to 100: add `&page=2` and so on.

- **Create an issue**: `jq -n --arg title "..." --arg body "..." '{title: $title, body: $body}' > "$file"`, then `github gh-repo-token --data @"$file" "$API/issues"`. Then add it to the board, as below.
- **Read an issue**: `github gh-repo-token "$API/issues/<number>"`, and `"$API/issues/<number>/comments?per_page=100"` for its comments.
- **List issues**: `github gh-repo-token "$API/issues?state=open&per_page=100" | jq '[.[] | select(.pull_request | not) | {number, title, body, labels: [.labels[].name]}]'`, with `&labels=...` to filter. This endpoint returns PRs too, hence the `select`.
- **Make an issue a sub-issue of a parent**: `github gh-repo-token --data '{"sub_issue_id": <child-db-id>}' "$API/issues/<parent>/sub_issues"`. The database id is the issue's `.id`, _not_ its number or `node_id`. Without sub-issues, put `Part of #<parent>` at the top of the child body.
- **Comment on an issue**: `--data '{"body": "..."}' "$API/issues/<number>/comments"`
- **Apply / remove labels**: `--data '{"labels": ["..."]}' "$API/issues/<number>/labels"` / `-X DELETE "$API/issues/<number>/labels/<label>"`
- **Close**: comment, then `-X PATCH --data '{"state": "closed"}' "$API/issues/<number>"`

## The project board

The board is GraphQL only, at `https://api.github.com/graphql`, with `gh-project-token`. Send `{"query": "...", "variables": {...}}`.

- **Read it**: query `user(login: "Sanpele") { projectV2(number: 2) { ... } }`, for the project's `id`, its `Status` field and options (Todo, In Progress, Done), and its `items`.
- **Add an issue**: the `addProjectV2ItemById` mutation, with the project's `id` and the issue's `node_id` as `contentId`. It returns the item's id.
- **Set its status**: the `updateProjectV2ItemFieldValue` mutation, with the project, item and field ids and `value: {singleSelectOptionId: "..."}`. New issues go in Todo.

GraphQL reports failures in `errors` with a 200 status, so check for it.

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

When set to `yes`, PRs run through the same labels and states as issues. Comments, labels and closing use the issue endpoints above with the PR's number, plus:

- **Read a PR**: `github gh-repo-token "$API/pulls/<number>"`, and the same with `-H "Accept: application/vnd.github.diff"` for the diff.
- **List external PRs for triage**: `github gh-repo-token "$API/pulls?state=open&per_page=100" | jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`.

GitHub shares one number space across issues and PRs, so a bare `#42` may be either: read it as an issue, and it's a PR if it has a `pull_request` field.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Read it as in **Read an issue** above.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Notes / Decisions-so-far / Fog body. Add `labels: ["wayfinder:map"]` when creating it.
- **Child ticket**: an issue linked to the map as a GitHub sub-issue (see **Make an issue a sub-issue of a parent**). Where sub-issues aren't enabled, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Once claimed, the ticket is assigned to the driving dev.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. Add an edge with `github gh-repo-token --data '{"issue_id": <blocker-db-id>}' "$API/issues/<child>/dependencies/blocked_by"`, where `<blocker-db-id>` is the blocker's database id, as for sub-issues. GitHub reports `issue_dependencies_summary.blocked_by` (open blockers only, the live gate). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Frontier query**: list the map's open children (`"$API/issues/<map>/sub_issues?per_page=100"`, or the map's task list), drop any with an open blocker (`issue_dependencies_summary.blocked_by > 0`, or an open issue in the `Blocked by` line) or an assignee; first in map order wins.
- **Claim**: `github gh-repo-token --data '{"assignees": ["<driving dev>"]}' "$API/issues/<n>/assignees"`, the session's first write.
- **Resolve**: comment with the answer, close the issue, then append a context pointer (gist + link) to the map's Decisions-so-far.
