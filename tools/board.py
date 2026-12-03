#!/usr/bin/env python3
"""Read and write the work board — the GitHub project of this repository's organisation,
where work is registered (the `project-board` skill; ADR-0004).

    uv run tools/board.py list [--status Todo] [--json]     # every card by column, with its number
    uv run tools/board.py show 89                           # a card's text, column and comments
    uv run tools/board.py add "Title" [--body TEXT | --body-file F] [--status Todo] [--draft]
    uv run tools/board.py link 91 [--status Todo]           # an existing issue or pull request onto the board
    uv run tools/board.py claim 89 --branch agent/89-slug      # In Progress, a comment naming the branch, the work record
    uv run tools/board.py move 89 "In Progress"             # set the column
    uv run tools/board.py comment 89 "Text"                 # comment on the card's issue
    uv run tools/board.py comment 89 --body-file F
    uv run tools/board.py set 89 Initiative ui              # any single-select field of the board
    uv run tools/board.py option Initiative ui [--description D] [--color GRAY] [--remove]   # a value of such a field; cards keep theirs
    uv run tools/board.py readme [--body-file F]            # the board's README: print it, or write it
    uv run tools/board.py close 89 [--reason not_planned] [--keep-status]   # close the issue, move to Done
    uv run tools/board.py remove 89                         # take the card off the board (the issue stays)
    uv run tools/board.py record 89 [--branch B] [--pr N] [--preview URL]   # the card's work record
    uv run tools/board.py depend 101 --on 102 [--remove]    # 101 is blocked by 102 (GitHub's issue dependencies)
    uv run tools/board.py sub 143 160 [--remove]            # 160 is a sub-issue of 143
    uv run tools/board.py ready [--label L] [--initiative I] [--json]   # In Progress, then Todo cards whose blockers are closed

A card is an issue of this repository on the board; its column is the project's
single-select field `Status` (Todo, In Progress, Done; names match case-insensitively).
Every call goes through `gh api`, authenticated as the GitHub App by the environment — the sbx
sandbox's host, or the hosted container's refreshed token (`.claude/rules/environment/git-identity.md`);
nothing here holds or reads a credential.
The board is found by title (`--project`, default below) in the organisation that owns
`origin`. A card is named by its issue or pull request number; a draft card, which has
no number, by its exact title. The agent manages the board (ADR-0005): it keeps it in
step with the pull requests and the issues, and reports every write; it registers the
work it is sure of and asks for general directions (ADR-0009). A card's worker keeps the card's work record and reports its
progress in comments, so that the next session continues from the card alone.

A refusal `Resource not accessible by integration` (403) means the App's installation
lacks a permission for that call — GitHub names it in the `X-Accepted-Github-Permissions`
response header, which the tool prints. That is a maintainer setting, not something to
work around; `Bad credentials` (401) is the host-side token pipeline. Report either and stop.
"""


from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROJECT = "planning-graph.med"
STATUS_FIELD = "Status"
COLORS = ["GRAY", "BLUE", "GREEN", "YELLOW", "ORANGE", "RED", "PINK", "PURPLE"]  # GitHub's ProjectV2SingleSelectFieldOptionColor


class BoardError(Exception):
    pass


# --- GitHub calls ------------------------------------------------------------------------


def gh(*args: str, data: dict | None = None) -> dict | list | str:
    """Run `gh api` and return the parsed JSON; raise BoardError with GitHub's words on failure."""
    cmd = ["gh", "api", "-i", *args]
    if data is not None:
        cmd += ["--input", "-"]
    try:
        proc = subprocess.run(cmd, text=True, capture_output=True, input=json.dumps(data) if data is not None else None)
    except FileNotFoundError:
        raise BoardError("gh is not installed; the board is reached through the GitHub CLI only") from None
    headers, _, body = proc.stdout.partition("\n\n")
    if proc.returncode != 0:
        try:
            message = json.loads(body).get("message", body.strip())
        except (ValueError, AttributeError):
            message = body.strip() or proc.stderr.strip()
        hint = ""
        accepted = re.search(r"^x-accepted-github-permissions:\s*(.+)$", headers, re.I | re.M)
        if "not accessible by integration" in message:
            hint = "\n  the App's installation lacks a permission for this call"
            if accepted:
                hint += f" — GitHub accepts: {accepted.group(1).strip()}"
            hint += "\n  a maintainer grants it on the App and accepts it on the installation; report, do not work around"
        elif "Bad credentials" in message or "Requires authentication" in message:
            hint = "\n  no usable credential reached GitHub — host-side (memory environment/push-failure-triage.md); report and stop"
        raise BoardError(f"GitHub: {message}{hint}")
    try:
        return json.loads(body) if body.strip() else {}
    except ValueError:
        return body


def graphql(query: str, **variables) -> dict:
    if any(isinstance(v, (list, dict)) for v in variables.values()):  # -f and -F carry no list of objects; the body does
        result = gh("graphql", data={"query": query, "variables": variables})
    else:
        result = gh("graphql", "-f", f"query={query}", *[a for k, v in variables.items() for a in ("-F" if isinstance(v, int) else "-f", f"{k}={v}")])
    if isinstance(result, dict) and result.get("errors"):
        messages = "; ".join(e.get("message", "") for e in result["errors"])
        hint = ""
        if "not accessible by integration" in messages:
            hint = "\n  the App's installation lacks a permission for this call; report, do not work around"
        raise BoardError(f"GitHub: {messages}{hint}")
    return result["data"]


# --- the repository and the project ------------------------------------------------------


def origin() -> tuple[str, str]:
    """(owner, repo) of `origin`."""
    url = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"], text=True, capture_output=True, check=True).stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if not m:
        raise BoardError(f"origin is not a GitHub remote: {url}")
    return m.group(1), m.group(2)


class Board:
    def __init__(self, owner: str, repo: str, project: str):
        self.owner, self.repo = owner, repo
        self.title = project
        self._load(project)

    def _load(self, project: str) -> None:
        by_number = project.isdigit()
        for kind in ("organization", "user"):
            try:
                data = graphql(
                    "query($login:String!){ %s(login:$login){ projectsV2(first:50){ nodes{ id number title url "
                    "field(name:\"%s\"){ ... on ProjectV2SingleSelectField { id options { id name } } } } } } }" % (kind, STATUS_FIELD),
                    login=self.owner,
                )
            except BoardError as e:
                if "Could not resolve" in str(e) or "not accessible" in str(e):
                    continue
                raise
            nodes = (data.get(kind) or {}).get("projectsV2", {}).get("nodes", [])
            for node in nodes:
                if (by_number and str(node["number"]) == project) or node["title"] == project:
                    self.id, self.number, self.url = node["id"], node["number"], node["url"]
                    field = node.get("field") or {}
                    self.status_field = field.get("id")
                    self.statuses = {o["name"]: o["id"] for o in field.get("options", [])}
                    if not self.status_field:
                        raise BoardError(f"project {node['title']} has no single-select field {STATUS_FIELD!r}")
                    return
        raise BoardError(f"no project {project!r} readable under {self.owner}; `gh api graphql` lists projectsV2 of the owner")

    def field(self, field_name: str) -> tuple[str, dict[str, str]]:
        """(field id, {option name: option id}) of a single-select field of the board."""
        data = graphql(
            "query($id:ID!,$n:String!){ node(id:$id){ ... on ProjectV2 { field(name:$n){ ... on ProjectV2SingleSelectField { id options { id name } } } } } }",
            id=self.id, n=field_name,
        )
        f = data["node"].get("field") or {}
        if not f.get("id"):
            raise BoardError(f"no single-select field {field_name!r} on {self.title}")
        return f["id"], {o["name"]: o["id"] for o in f["options"]}

    def set_field(self, item_id: str, field_name: str, value: str) -> str:
        fid, options = self.field(field_name)
        match = [o for o in options if o.lower() == value.lower()]
        if not match:
            raise BoardError(f"no value {value!r} for {field_name}; the board has: {', '.join(options)}")
        graphql(
            "mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){ updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,"
            "value:{singleSelectOptionId:$o}}){ projectV2Item{ id } } }",
            p=self.id, i=item_id, f=fid, o=options[match[0]],
        )
        return match[0]

    def options(self, field_name: str) -> tuple[str, list[dict]]:
        """(field id, [{id, name, color, description}]) of a single-select field, in the board's order."""
        data = graphql(
            "query($id:ID!,$n:String!){ node(id:$id){ ... on ProjectV2 { field(name:$n){ ... on ProjectV2SingleSelectField { "
            "id options { id name color description } } } } } }",
            id=self.id, n=field_name,
        )
        f = data["node"].get("field") or {}
        if not f.get("id"):
            raise BoardError(f"no single-select field {field_name!r} on {self.title}")
        return f["id"], f["options"]

    def set_options(self, field_id: str, options: list[dict]) -> list[dict]:
        """Write a field's whole list of options. An option passed with its `id` stays the same
        option, so every card that holds it keeps it; one passed without is new."""
        data = graphql(
            "mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]){ updateProjectV2Field(input:{fieldId:$f,singleSelectOptions:$o}){ "
            "projectV2Field{ ... on ProjectV2SingleSelectField { options { id name color description } } } } }",
            f=field_id, o=[{k: o[k] for k in ("id", "name", "color", "description") if o.get(k) is not None} for o in options],
        )
        return data["updateProjectV2Field"]["projectV2Field"]["options"]

    def readme(self) -> str:
        return graphql("query($id:ID!){ node(id:$id){ ... on ProjectV2 { readme } } }", id=self.id)["node"].get("readme") or ""

    def set_readme(self, text: str) -> None:
        graphql("mutation($p:ID!,$r:String!){ updateProjectV2(input:{projectId:$p,readme:$r}){ projectV2{ id } } }", p=self.id, r=text)

    def status_id(self, name: str) -> str:
        for option, oid in self.statuses.items():
            if option.lower() == name.lower():
                return oid
        raise BoardError(f"no column {name!r}; the board has: {', '.join(self.statuses)}")

    def items(self) -> list[dict]:
        items, cursor = [], None
        while True:
            data = graphql(
                "query($id:ID!,$after:String){ node(id:$id){ ... on ProjectV2 { items(first:100, after:$after){ "
                "pageInfo{ hasNextPage endCursor } nodes{ id type content{ "
                "... on DraftIssue { title body } "
                "... on Issue { number title url state repository{ nameWithOwner } } "
                "... on PullRequest { number title url state repository{ nameWithOwner } } } "
                "fieldValues(first:20){ nodes{ ... on ProjectV2ItemFieldSingleSelectValue { name field{ ... on ProjectV2SingleSelectField { name } } } } } "
                "status: fieldValueByName(name:\"%s\"){ ... on ProjectV2ItemFieldSingleSelectValue { name } } } } } } }" % STATUS_FIELD,
                id=self.id, **({"after": cursor} if cursor else {}),
            )
            page = data["node"]["items"]
            for n in page["nodes"]:
                c = n.get("content") or {}
                items.append({
                    "item_id": n["id"],
                    "type": n["type"].lower(),
                    "number": c.get("number"),
                    "title": c.get("title", ""),
                    "url": c.get("url"),
                    "state": (c.get("state") or "").lower() or None,
                    "repository": (c.get("repository") or {}).get("nameWithOwner"),
                    "status": (n.get("status") or {}).get("name"),
                    "fields": {v["field"]["name"]: v["name"] for v in (n.get("fieldValues") or {}).get("nodes", []) if v.get("field")},
                })
            if not page["pageInfo"]["hasNextPage"]:
                return items
            cursor = page["pageInfo"]["endCursor"]

    def find(self, ref: str) -> dict:
        """The item named by an issue/PR number (`89`, `#89`) or, for a draft, its exact title."""
        ref = ref.lstrip("#")
        if ref.isdigit():
            hit = self.find_number(int(ref))
            if hit:
                return hit
        for attempt in range(4):  # an item just written can take a few seconds to show up in the list
            items = self.items()
            if ref.isdigit():
                hits = [i for i in items if i["number"] == int(ref)]
            else:
                hits = [i for i in items if i["type"] == "draft_issue" and i["title"] == ref]
            if hits:
                return hits[0]
            time.sleep(2 * (attempt + 1))
        raise BoardError(f"no item {ref!r} on {self.title}; `list` shows what is there")

    def find_number(self, number: int) -> dict | None:
        """The board's item for issue or pull request `number`, read from the issue itself:
        the project's item listing lags behind a write by up to minutes, the issue does not."""
        data = graphql(
            "query($o:String!,$r:String!,$n:Int!){ repository(owner:$o,name:$r){ issueOrPullRequest(number:$n){ "
            "... on Issue { number title url state projectItems(first:20){ nodes{ id project{ id } "
            "fieldValues(first:20){ nodes{ ... on ProjectV2ItemFieldSingleSelectValue { name field{ ... on ProjectV2SingleSelectField { name } } } } } } } } "
            "... on PullRequest { number title url state projectItems(first:20){ nodes{ id project{ id } "
            "fieldValues(first:20){ nodes{ ... on ProjectV2ItemFieldSingleSelectValue { name field{ ... on ProjectV2SingleSelectField { name } } } } } } } } } } }",
            o=self.owner, r=self.repo, n=number,
        )
        c = (data.get("repository") or {}).get("issueOrPullRequest") or {}
        for n in (c.get("projectItems") or {}).get("nodes", []):
            if n["project"]["id"] != self.id:
                continue
            fields = {v["field"]["name"]: v["name"] for v in n["fieldValues"]["nodes"] if v.get("field")}
            return {
                "item_id": n["id"], "type": "pull_request" if "/pull/" in c["url"] else "issue",
                "number": c["number"], "title": c["title"], "url": c["url"],
                "state": (c.get("state") or "").lower() or None,
                "repository": f"{self.owner}/{self.repo}", "status": fields.get(STATUS_FIELD), "fields": fields,
            }
        return None

    def set_status(self, item_id: str, status: str) -> str:
        graphql(
            "mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){ updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,"
            "value:{singleSelectOptionId:$o}}){ projectV2Item{ id } } }",
            p=self.id, i=item_id, f=self.status_field, o=self.status_id(status),
        )
        return next(n for n in self.statuses if n.lower() == status.lower())

    def add_content(self, node_id: str) -> str:
        data = graphql("mutation($p:ID!,$c:ID!){ addProjectV2ItemById(input:{projectId:$p,contentId:$c}){ item{ id } } }", p=self.id, c=node_id)
        return data["addProjectV2ItemById"]["item"]["id"]

    def add_draft(self, title: str, body: str) -> str:
        data = graphql(
            "mutation($p:ID!,$t:String!,$b:String!){ addProjectV2DraftIssue(input:{projectId:$p,title:$t,body:$b}){ projectItem{ id } } }",
            p=self.id, t=title, b=body,
        )
        return data["addProjectV2DraftIssue"]["projectItem"]["id"]

    def remove(self, item_id: str) -> None:
        graphql("mutation($p:ID!,$i:ID!){ deleteProjectV2Item(input:{projectId:$p,itemId:$i}){ deletedItemId } }", p=self.id, i=item_id)

    # issues in the repository
    def issue(self, number: int) -> dict:
        return gh(f"repos/{self.owner}/{self.repo}/issues/{number}")

    def blocked_by(self, number: int) -> list[dict]:
        return gh(f"repos/{self.owner}/{self.repo}/issues/{number}/dependencies/blocked_by")

    def blocking(self, number: int) -> list[dict]:
        return gh(f"repos/{self.owner}/{self.repo}/issues/{number}/dependencies/blocking")

    def sub_issues(self, number: int) -> list[dict]:
        return gh(f"repos/{self.owner}/{self.repo}/issues/{number}/sub_issues")

    def parent(self, number: int) -> dict | None:
        data = graphql(
            "query($o:String!,$r:String!,$n:Int!){ repository(owner:$o,name:$r){ issue(number:$n){ parent{ number title state } } } }",
            o=self.owner, r=self.repo, n=number,
        )
        return ((data.get("repository") or {}).get("issue") or {}).get("parent")

    def set_record(self, number: int, **values: str) -> str:
        """Write `values` (branch, pull request, preview) into the card's `## Work record` section,
        adding the section when the card has none. Returns the new body."""
        body = self.issue(number).get("body") or ""
        labels = {"branch": "Branch", "pr": "Pull request", "preview": "Preview"}
        m = re.search(r"^## Work record\n(.*?)(?=^## |\Z)", body, re.M | re.S)
        lines = {k: "—" for k in labels}
        if m:
            for k, label in labels.items():
                found = re.search(rf"^- {label}: (.*)$", m.group(1), re.M)
                if found:
                    lines[k] = found.group(1).strip()
        for k, v in values.items():
            if v:
                lines[k] = v
        section = "## Work record\n\n" + "".join(f"- {labels[k]}: {lines[k]}\n" for k in labels) + "\n"
        body = body[: m.start()] + section + body[m.end():] if m else body.rstrip() + "\n\n" + section
        gh(f"repos/{self.owner}/{self.repo}/issues/{number}", "-X", "PATCH", data={"body": body.rstrip() + "\n"})
        return body


# --- commands ----------------------------------------------------------------------------


def name(item: dict) -> str:
    """`#89 Title (closed)`, or `draft "Title"` for an item that is no issue."""
    state = f" ({item['state']})" if item["state"] and item["state"] != "open" else ""
    return f"#{item['number']} {item['title']}{state}" if item["number"] else f'draft "{item["title"]}"'


def fmt(item: dict) -> str:
    return f"{(item['status'] or '—'):<12}  {name(item)}"


def cmd_list(board: Board, args) -> None:
    items = board.items()
    if args.status:
        items = [i for i in items if (i["status"] or "").lower() == args.status.lower()]
    if args.json:
        print(json.dumps(items, indent=1, ensure_ascii=False))
        return
    print(f"{board.title} — {board.url}")
    for status in list(board.statuses) + [None]:
        group = [i for i in items if i["status"] == status]
        if args.status and status != next((s for s in board.statuses if s.lower() == args.status.lower()), None):
            continue
        if group or not args.status:
            print(f"\n{status or 'no status'} ({len(group)})")
            for i in group:
                print("  " + fmt(i))


def cmd_show(board: Board, args) -> None:
    item = board.find(args.item)
    print(fmt(item))
    for k, v in item["fields"].items():
        if k != STATUS_FIELD:
            print(f"{k}: {v}")
    if item["number"]:
        issue = board.issue(item["number"])
        print(issue["html_url"])
        rel = {
            "blocked by": board.blocked_by(item["number"]),
            "blocking": board.blocking(item["number"]),
            "sub-issues": board.sub_issues(item["number"]),
        }
        parent = board.parent(item["number"])
        if parent:
            print(f"parent: #{parent['number']} {parent['title']} ({parent['state'].lower()})")
        for label, issues in rel.items():
            if issues:
                print(f"{label}: " + ", ".join(f"#{i['number']} ({i['state']})" for i in issues))
        print()
        print(issue.get("body") or "(no text)")
        comments = gh(f"repos/{board.owner}/{board.repo}/issues/{item['number']}/comments")
        for c in comments:
            print(f"\n--- {c['user']['login']}, {c['created_at']}\n{c['body']}")


def body_of(args) -> str:
    if getattr(args, "body_file", None):
        return Path(args.body_file).read_text(encoding="utf-8")
    return getattr(args, "body", None) or getattr(args, "text", None) or ""


def cmd_add(board: Board, args) -> None:
    body = body_of(args)
    if args.draft:
        item_id = board.add_draft(args.title, body)
        ref = "draft"
    else:
        issue = gh(f"repos/{board.owner}/{board.repo}/issues", "-X", "POST", data={"title": args.title, "body": body})
        item_id = board.add_content(issue["node_id"])
        ref = f"#{issue['number']} {issue['html_url']}"
    status = board.set_status(item_id, args.status)
    print(f"added {ref} to {board.title} as {status}")


def cmd_link(board: Board, args) -> None:
    issue = board.issue(int(args.item.lstrip("#")))
    item_id = board.add_content(issue["node_id"])
    status = board.set_status(item_id, args.status)
    print(f"linked #{issue['number']} {issue['html_url']} as {status}")


def cmd_move(board: Board, args) -> None:
    item = board.find(args.item)
    status = board.set_status(item["item_id"], args.status)
    print(f"{name(item)} → {status}")


def cmd_comment(board: Board, args) -> None:
    item = board.find(args.item)
    if not item["number"]:
        raise BoardError("a draft item has no comment thread; add it as an issue (`add` without --draft) to comment")
    c = gh(f"repos/{board.owner}/{board.repo}/issues/{item['number']}/comments", "-X", "POST", data={"body": body_of(args)})
    print(c["html_url"])


def cmd_claim(board: Board, args) -> None:
    item = board.find(args.item)
    if not item["number"]:
        raise BoardError("a draft card cannot be claimed; the maintainer turns it into an issue first")
    status = board.set_status(item["item_id"], "In Progress")
    text = f"Claimed by the agent on branch `{args.branch}`."
    if args.note:
        text += f" {args.note}"
    c = gh(f"repos/{board.owner}/{board.repo}/issues/{item['number']}/comments", "-X", "POST", data={"body": text})
    board.set_record(item["number"], branch=f"`{args.branch}`")
    print(f"{name(item)} → {status}; {c['html_url']}")


def cmd_set(board: Board, args) -> None:
    item = board.find(args.item)
    value = board.set_field(item["item_id"], args.field, args.value)
    print(f"{name(item)}: {args.field} = {value}")


def cmd_option(board: Board, args) -> None:
    """Add a value to a single-select field (an initiative), change its description or colour, or
    remove it. GitHub writes a field's options as one list, so every other option goes back with its
    id, and the write is checked against what GitHub returns: no card loses its value."""
    if args.field.lower() == STATUS_FIELD.lower():
        raise BoardError("the columns are fixed (ADR-0004); `option` edits the board's other single-select fields")
    fid, options = board.options(args.field)
    hit = next((o for o in options if o["name"].lower() == args.value.lower()), None)
    if args.remove:
        if not hit:
            raise BoardError(f"no value {args.value!r} for {args.field}; the board has: {', '.join(o['name'] for o in options)}")
        holders = [i for i in board.items() if (i["fields"].get(args.field) or "").lower() == hit["name"].lower()]
        if holders:
            raise BoardError(f"{len(holders)} cards hold {args.field} = {hit['name']} ({', '.join(name(i) for i in holders[:5])}); "
                             "set them to another value first")
        wanted = [o for o in options if o is not hit]
    elif hit:
        if args.description is None and args.color is None:
            raise BoardError(f"{args.field} already has {hit['name']!r}; --description or --color changes it")
        wanted = [dict(o, **{k: v for k, v in (("description", args.description), ("color", args.color)) if v is not None})
                  if o is hit else o for o in options]
    else:
        wanted = options + [{"name": args.value, "color": args.color or "GRAY", "description": args.description or ""}]
    written = board.set_options(fid, wanted)
    kept = {o["id"] for o in written}
    lost = [o["name"] for o in wanted if o.get("id") and o["id"] not in kept]
    if lost:
        raise BoardError(f"GitHub replaced {args.field} options it was given by id ({', '.join(lost)}): "
                         "the cards that held them may have lost their value; `list --json` shows what they hold")
    verb = "removed" if args.remove else "changed" if hit else "added"
    print(f"{args.field}: {verb} {hit['name'] if hit else args.value}; the board has: {', '.join(o['name'] for o in written)}")


def cmd_readme(board: Board, args) -> None:
    """The board's README (its project page): print it, or replace it with a file."""
    if not args.body_file:
        text = board.readme()
        print(text, end="" if text.endswith("\n") else "\n")
        return
    text = Path(args.body_file).read_text(encoding="utf-8")
    board.set_readme(text)
    print(f"README of {board.title} written ({len(text)} characters)")


def cmd_close(board: Board, args) -> None:
    item = board.find(args.item)
    if not item["number"]:
        raise BoardError("a draft item is not an issue; `remove` takes it off the board")
    gh(f"repos/{board.owner}/{board.repo}/issues/{item['number']}", "-X", "PATCH", data={"state": "closed", "state_reason": args.reason})
    line = f"closed #{item['number']} ({args.reason})"
    if not args.keep_status:
        line += f", → {board.set_status(item['item_id'], 'Done')}"
    print(line)


def cmd_remove(board: Board, args) -> None:
    item = board.find(args.item)
    board.remove(item["item_id"])
    print(f"removed {name(item)} from {board.title}")


def cmd_record(board: Board, args) -> None:
    item = board.find(args.item)
    pr = f"#{args.pr.lstrip('#')}" if args.pr else None
    preview = f"[{args.preview}]({args.preview})" if args.preview else None
    branch = f"`{args.branch}`" if args.branch else None
    board.set_record(item["number"], branch=branch, pr=pr, preview=preview)
    print(f"{name(item)}: work record updated")


def cmd_depend(board: Board, args) -> None:
    blocked, blocker = int(args.item.lstrip("#")), int(args.on.lstrip("#"))
    path = f"repos/{board.owner}/{board.repo}/issues/{blocked}/dependencies/blocked_by"
    if args.remove:
        gh(f"{path}/{board.issue(blocker)['id']}", "-X", "DELETE")
        print(f"#{blocked} no longer blocked by #{blocker}")
    else:
        gh(path, "-X", "POST", data={"issue_id": board.issue(blocker)["id"]})
        print(f"#{blocked} blocked by #{blocker}")


def cmd_sub(board: Board, args) -> None:
    parent, child = int(args.parent.lstrip("#")), int(args.child.lstrip("#"))
    cid = board.issue(child)["id"]
    if args.remove:
        gh(f"repos/{board.owner}/{board.repo}/issues/{parent}/sub_issue", "-X", "DELETE", data={"sub_issue_id": cid})
        print(f"#{child} no longer a sub-issue of #{parent}")
    else:
        gh(f"repos/{board.owner}/{board.repo}/issues/{parent}/sub_issues", "-X", "POST", data={"sub_issue_id": cid})
        print(f"#{child} is a sub-issue of #{parent}")


def cmd_ready(board: Board, args) -> None:
    """What `/process-next-work-package` continues with: every card In Progress, then every
    Todo card that has a scope in its text and whose blockers are all closed."""
    items = [i for i in board.items() if i["number"] and i["state"] == "open"]
    listed = {i["number"] for i in items}
    for issue in gh(f"repos/{board.owner}/{board.repo}/issues", "-X", "GET", "-f", "state=open", "-f", "per_page=100"):
        if issue["number"] not in listed:  # the listing lags behind a card just added; read it from the issue
            hit = board.find_number(issue["number"])
            if hit:
                items.append(hit)
    out = []
    for i in items:
        if i["status"] not in ("In Progress", "Todo"):
            continue
        if args.initiative and (i["fields"].get("Initiative") or "").lower() != args.initiative.lower():
            continue
        issue = board.issue(i["number"])
        labels = [l["name"] for l in issue.get("labels", [])]
        if args.label and args.label not in labels:
            continue
        subs = board.sub_issues(i["number"])
        open_blockers = [b["number"] for b in board.blocked_by(i["number"]) if b["state"] == "open"]
        scoped = "## Scope" in (issue.get("body") or "")
        state = ("in progress" if i["status"] == "In Progress" else
                 "parent" if subs else
                 "blocked" if open_blockers else
                 "ready" if scoped else "no scope")
        out.append({"number": i["number"], "title": i["title"], "status": i["status"], "state": state,
                    "blocked_by": open_blockers, "labels": labels, "initiative": i["fields"].get("Initiative")})
    order = {"in progress": 0, "ready": 1, "blocked": 2, "no scope": 3, "parent": 4}
    out.sort(key=lambda c: (order[c["state"]], c["number"]))
    if args.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    for c in out:
        extra = f"  blocked by {', '.join('#%d' % b for b in c['blocked_by'])}" if c["blocked_by"] else ""
        print(f"{c['state']:<12} #{c['number']} {c['title']}{extra}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", default=DEFAULT_PROJECT, help=f"the project's title or number (default: {DEFAULT_PROJECT})")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("list", help="every card by column"); s.add_argument("--status"); s.add_argument("--json", action="store_true"); s.set_defaults(run=cmd_list)
    s = sub.add_parser("show", help="a card's text, column and comments"); s.add_argument("item"); s.set_defaults(run=cmd_show)
    s = sub.add_parser("add", help="a new issue on the board (or a draft with --draft)"); s.add_argument("title")
    g = s.add_mutually_exclusive_group(); g.add_argument("--body", default=""); g.add_argument("--body-file", metavar="FILE")
    s.add_argument("--status", default="Todo"); s.add_argument("--draft", action="store_true"); s.set_defaults(run=cmd_add)
    s = sub.add_parser("claim", help="move a card to In Progress and comment which branch works it"); s.add_argument("item")
    s.add_argument("--branch", required=True); s.add_argument("--note", default=""); s.set_defaults(run=cmd_claim)
    s = sub.add_parser("link", help="an existing issue or pull request onto the board"); s.add_argument("item"); s.add_argument("--status", default="Todo"); s.set_defaults(run=cmd_link)
    s = sub.add_parser("move", help="set an item's Status"); s.add_argument("item"); s.add_argument("status"); s.set_defaults(run=cmd_move)
    s = sub.add_parser("comment", help="comment on a card's issue"); s.add_argument("item"); s.add_argument("text", nargs="?", default="")
    s.add_argument("--body-file", metavar="FILE"); s.set_defaults(run=cmd_comment)
    s = sub.add_parser("set", help="set a single-select field of a card (e.g. Initiative)"); s.add_argument("item"); s.add_argument("field"); s.add_argument("value"); s.set_defaults(run=cmd_set)
    s = sub.add_parser("option", help="add, change or remove a value of a single-select field (e.g. an initiative)"); s.add_argument("field"); s.add_argument("value")
    s.add_argument("--description"); s.add_argument("--color", choices=COLORS); s.add_argument("--remove", action="store_true"); s.set_defaults(run=cmd_option)
    s = sub.add_parser("readme", help="the board's README: print it, or write it from a file"); s.add_argument("--body-file", metavar="FILE"); s.set_defaults(run=cmd_readme)
    s = sub.add_parser("close", help="close the issue and move it to Done"); s.add_argument("item")
    s.add_argument("--reason", choices=["completed", "not_planned"], default="completed"); s.add_argument("--keep-status", action="store_true"); s.set_defaults(run=cmd_close)
    s = sub.add_parser("remove", help="take an item off the board"); s.add_argument("item"); s.set_defaults(run=cmd_remove)
    s = sub.add_parser("record", help="write the card's work record: branch, pull request, preview"); s.add_argument("item")
    s.add_argument("--branch"); s.add_argument("--pr"); s.add_argument("--preview"); s.set_defaults(run=cmd_record)
    s = sub.add_parser("depend", help="mark a card blocked by another (GitHub's issue dependencies)"); s.add_argument("item")
    s.add_argument("--on", required=True); s.add_argument("--remove", action="store_true"); s.set_defaults(run=cmd_depend)
    s = sub.add_parser("sub", help="make a card a sub-issue of a parent card"); s.add_argument("parent"); s.add_argument("child")
    s.add_argument("--remove", action="store_true"); s.set_defaults(run=cmd_sub)
    s = sub.add_parser("ready", help="cards in progress, then Todo cards that are ready, blocked or without scope")
    s.add_argument("--label"); s.add_argument("--initiative"); s.add_argument("--json", action="store_true"); s.set_defaults(run=cmd_ready)
    args = p.parse_args(argv)
    try:
        owner, repo = origin()
        board = Board(owner, repo, args.project)
        args.run(board, args)
    except BoardError as e:
        print(f"board: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
