<p align="center"><a href="https://graph.med/"><img src="tools/site/static/logo.svg" alt="graph.med" width="96" height="96"></a></p>

# graph.med

**An open medical knowledge graph for agentic collaboration.** People and AI agents
build it together and read it together: clinical guidelines taken apart into
source-anchored claims, linked into statements and concepts, and drawn as decision
trees. The site is **[graph.med](https://graph.med/)**; the first view, the POMGAT
guideline, is at [graph.med/pomgat-lv-1.0](https://graph.med/pomgat-lv-1.0/).

> **In the Open Knowledge Format.** The whole pool under [`data/`](data/) is an
> [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format)
> (OKF) v0.3 bundle: every source, claim, statement, concept and edge is one Markdown
> file whose YAML frontmatter is the entity, linked to the entities it refers to, with
> an index in every directory. Any OKF tool or agent can read and walk the graph from
> the files alone, without an SDK
> ([ADR-0011](docs/adr/0011-the-pool-is-an-open-knowledge-format-bundle.md)).

New here? "A walk through graph.med" below follows one recommendation from the page
to the graph and ends with every word the project uses. The model is specified in
[`docs/graph-representation.md`](docs/graph-representation.md), the site in
[`docs/publication.md`](docs/publication.md); the walk only explains.

> **Status.** One source is in the pool (POMGAT, 90 recommendations), validated and
> published. What exists is the design (`docs/`), the one schema of the pool
> (`schema/schema.yaml`) and the schema of the JSON the site publishes
> (`schema/published.yaml`), the validator that enforces it and the CI that runs it (see
> "Checks"), the pool under `data/` as it lands through pull requests, and the build
> that renders the pool into the site (see "Build"). This README describes how the
> project is worked on.

## Authors

Robert Schwarzenberg and Anton Zolkin and their agents. 

## A walk through graph.med

### The question the project answers

A clinical guideline is a long PDF. A physician wants one thing from it: *for this
patient, in this situation, what does the guideline say, and where does it say
that?* graph.med takes guidelines apart into pieces small enough to answer that
question, keeps every piece tied to the exact passage it came from, and draws the
pieces as a decision tree you can read on a phone.

Two rules shape everything else:

- **Nothing is invented.** Every piece of knowledge points at a passage in a
  public document, with a quote a machine can check. Where the project adds
  something of its own — a grouping, a wording — it says so.
- **The document is not the knowledge.** A guideline's chapters are how one
  publisher arranged one document. The knowledge is what the recommendations say,
  for whom, under which condition. The pool models the second and remembers the
  first only as provenance.

### One recommendation, from the page to the graph

Take recommendation 6.7 of POMGAT, on page 63, in section 6.1.3 "Pankreas":

> Nach Pankreasresektion kann die abdominelle Drainage im frühen postoperativen
> Verlauf (bis 4. postoperativer Tag) gezogen werden, wenn das Drainagesekret
> initial auf ein geringes Risiko einer Pankreasfistel hinweist.

Here is how it lives in the pool, layer by layer.

#### The source

The guideline itself is an entity, `sources/pomgat-lv-1.0`: a title, the public
URL at the AWMF register, a content hash of the PDF, the licence line, and the
document's complete table of contents. **The PDF is never copied into the
repository.** Everything links to the register's own copy; the hash detects if
that copy ever changes.

#### The claim — what the source says, where

```yaml
- id: claims/pomgat-lv-1.0/6b9239a9        # derived from the anchor below, never chosen
  type: claim
  lang: de
  kind: recommendation
  recommendation_no: '6.7'
  section: "6.1.3"                         # where in the document; must exist in the outline
  label: Nach Pankreasresektion kann die abdominelle Drainage im frühen postoperativen
    Verlauf (bis 4. postoperativer Tag) gezogen werden, wenn das Drainagesekret initial
    auf ein geringes Risiko einer Pankreasfistel hinweist.
  grade: '0'
  verb: kann
  direction: for
  consensus: starker_konsens
  source:
    at: sources/pomgat-lv-1.0#page=63
    quote: kann die abdominelle Drainage im frühen postoperativen
```

A **claim** is one place in one document and what is printed there: the sentence,
its grade, its verb, its direction, the consensus. The `source` is the anchor — a
physical page and a short verbatim quote. The validator can download the PDF and
check that the quote is on that page. The claim's id is a hash of the anchor, so two
people extracting the same sentence produce the same claim, and nobody can quietly
edit what the guideline said.

Claims are **mechanical**. Extracting them is reading, not judgment. That is why a
claim carries the grade and the statement below does not: grades come from
documents, never from us.

#### The statement — the proposition the claim is evidence for

```yaml
id: statements/fruehe-drainageentfernung-pankreasresektion
type: statement
lang: de
label: Nach Pankreasresektion kann die abdominelle Drainage früh (bis 4. postoperativer
  Tag) entfernt werden, wenn das Drainagesekret ein geringes Pankreasfistelrisiko anzeigt.
short_label: "Frühe Drainageentfernung bei geringem Fistelrisiko"
slots:
  population: concepts/pankreasresektion
  action: concepts/fruehe-drainageentfernung
  condition: [concepts/geringes-pankreasfistelrisiko]
source: modelling
```

A **statement** is the proposition itself, written once, in the pool's own words.
Its `source: modelling` says exactly that: no document states this sentence; a
person or agent wrote it. What ties it to the guideline is an edge:

```yaml
- [claims/pomgat-lv-1.0/6b9239a9, supports, statements/fruehe-drainageentfernung-pankreasresektion, {source: modelling}]
```

Why two layers? Because a second guideline will speak about the same thing. Its
claim will `supports` — or `contests` — **the same statement**. The statement's
evidence grows; the statement itself is untouched; and where two guidelines
disagree, the disagreement is visible on one node instead of being resolved by
whoever edited last. A statement is deliberately the *smallest unit that can be
supported or contested on its own*, which is why one guideline box with three
sentences becomes three claims and, usually, three statements.

The **slots** are what make a statement navigable: *whom* it is for (population),
*what* it recommends (action), *when* (condition), *to what end* (outcome). The
condition is a list: its entries hold at once, and a guideline's "or" is one
concept that names the alternatives. The site's decision tree is nothing but these slots drawn as questions and answers.

The `short_label` is the same proposition compressed for a box on the drawing — at
most 60 characters, and it must still tell the statement apart from its siblings.
Shortening a clinical sentence can change its meaning, so a short label goes through
the same automated checks and the same approval as everything else (see "How the pool
grows" for what that approval covers).

#### The concepts — the vocabulary

```yaml
id: concepts/geringes-pankreasfistelrisiko
type: concept
lang: de
label: geringes Risiko einer postoperativen Pankreasfistel (nach initialem Drainagesekret)
short_label: "geringes Pankreasfistelrisiko"
facet: patient_state
source: modelling
```

A **concept** is a thing the statements talk about: a procedure, a drug, a
finding, an outcome. It is thin — a label, maybe a definition, a `facet` saying
what kind of thing it is — and it *means*; it never claims. A concept cannot be
contested. Concepts are minted only after searching for an existing one, and
where a classification has a code for it, the code becomes a node of its own,
linked by a `codes_as` edge, so that two guidelines meet on the same code.

Concepts also carry a hierarchy:

```yaml
- [concepts/kolorektale-resektion, broader, concepts/kolorektale-chirurgie, {source: modelling, as_of: "2026-09-10", lang: de,
   rationale: "Die kolorektale Resektion ist der Eingriff der kolorektalen Chirurgie."}]
```

`broader` means "is a special case of", and only what is true whatever guideline
you read. It carries **no evidence and no inheritance**: a recommendation for
colorectal resection says nothing about a narrower resection unless the
guideline says so. Where the guideline is silent, the gap stays visible. That
rule is what keeps the graph from improvising.

What a guideline stipulates for its own scope is a second kind of edge:

```yaml
- [concepts/leberresektion, in_scope_of, concepts/gastrointestinale-tumoroperation, {source: modelling, as_of: "2026-09-24", lang: de,
   rationale: "Im Geltungsbereich der Leitlinie (2.1.2: …) ist die Leberresektion eine Operation eines gastrointestinalen Tumors; …"}]
```

A liver resection is not in general the operation of a gastrointestinal tumour —
it has benign indications — but inside POMGAT it is, so what POMGAT recommends
for gastrointestinal tumour surgery as such is addressed to it too. `in_scope_of`
may carry a `condition` (a medication group counts only *during* an operation in
the guideline's scope). The view names the concept its scope ends in — POMGAT's
patient target group, quoted from page 17 — and every patient group reaches it
along `broader` and `in_scope_of`: the **scope tree**, which folds the 34 patient groups
the recommendations are made for (every concept in a statement's population
slot) under five answers to the first question. Open liver resection and
the site shows its own recommendation and, set apart and marked, the ones that
apply generally; it never merges them.

#### The body text — what qualifies a recommendation

Recommendation boxes are terse; the paragraphs around them say when a
recommendation applies. Those paragraphs become claims too, related to the box by
an edge that says *how*:

```yaml
- [claims/pomgat-lv-1.0/8349aa77, refines, claims/pomgat-lv-1.0/6b9239a9, {source: modelling}]
```

The refining claim here is the criterion "Amylase-Konzentration im Drainagesekret
unter 5000 U/L am ersten postop. Tag" from page 64. It refines the recommendation;
it never inherits its grade. The other two relations are `supplements` and
`limits`. On the site they appear under "Hinweise aus dem Begleittext".

#### The direction — derived, never stored

The site shows every recommendation as one of four words: **für**, **gegen**,
**abwägen**, **Lücke**. Nobody writes that word into the data. It is computed from
the claims, each read in the grading scheme its source declares (the source quotes
its own method table): a recommendation for or against gives für or gegen —
`soll`, `sollte`, or another guideline's "Wir empfehlen" and "Wir schlagen vor"
alike —; the wording of a grade the scheme calls open, `kann` in this guideline,
gives abwägen, with the lean shown beside it; a box that says "no recommendation
possible" gives Lücke. Our example is abwägen, eher für. The rule is the same for
every statement and every guideline, so it can be changed in one place and never
drifts.

### Where the chapters went

Section 6.1.3 appears exactly once in the example: on the claim, as `section`.
Statements and concepts never carry a chapter, because a statement can be
supported from two chapters and a concept used in five. The source entity carries
the whole table of contents, so the validator can check that every claim names a
real section, and so the site can count which sections nobody has extracted yet.

On the site, a chapter is a **filter**: the `§` panel narrows the tree to what one
section supports. It is never a node in the graph. What a chapter *means*
clinically — an organ, a phase — is a grouping **axis**, and an axis is never built
in: a physician proposes one for a guideline, a tool tests whether the pool can
carry it and reports, a linking pass asserts what holds, and only then does a view
offer it as a way to fold the tree (`docs/graph-representation.md` §4.1). An axis
lies over the pool rather than inside it: its own file says which statement has
which value, or under which family each patient group hangs, choosing among the
`broader` and scope edges the pool already holds. The next guideline, organised by
stage or by symptom, proposes its own axes through the same steps. The patient
groups themselves fold by the scope tree the view declares (above), which is drawn
by the view's first axis.

### Views: the pool is one, the graphs are many

There is one pool and no separate graphs. A **view** is a named filter over the
pool — "everything drawn from POMGAT" — and every view is a page:
[graph.med/pomgat-lv-1.0](https://graph.med/pomgat-lv-1.0/). The unadorned page is
*floating*: it shows the pool as of the last build. A **cut** freezes a view at a
commit so that it can be cited, and will be added when someone needs to cite one.

Every entity has a page and a JSON document at its own identifier, so
`graph.med/statements/fruehe-drainageentfernung-pankreasresektion` is a working
link from anywhere, and `…/claims/pomgat-lv-1.0/6b9239a9` leads to the page and
the quote.

### How to read the page

Left to right: the guideline, **Welche Population?**, the families of patient
groups by weight, each unfolding into its members, then **Welche Bedingung?** where
a statement has a condition, then the recommendation as a box — coloured by its direction, stamped with the
direction's glyph, the grade as the guideline prints it and, where the grade does
not carry it, the verb, then the short label — and its aim as a tag.
Tap a box: its details open beside the graph on a wide screen, and on a phone in
a strip at the bottom that raises them over the graph. They answer in a fixed
order: what to do and how binding it is (a band in the direction's colour, with
the grade and the consensus), the exact wording, the evidence, whom it applies
to, what the body text adds, any contradicting recommendation, and where it
stands in the guideline — with the quote and a link into the PDF at the cited
page, opening in a tab of its own. The **copy** button beside a quote is for
viewers that cannot highlight the search from the link. The legend at the
bottom left names the forms, colours, letters and borders the view uses, and
only those.

The dropdown after the search box changes what the first question asks. **Population**
is the tree above; **Kapitel** asks for the chapter of the guideline first, then the
population within it; a further entry appears for every grouping axis a person has
proposed for the view, a tool has tested and a linking pass has asserted — for
POMGAT the **perioperative Phase** (`docs/graph-representation.md` §4.1). A link can
carry the choice (`?by=section`, `?by=axes/phase`).

### How the pool grows

Work is registered as **cards** on the organisation's GitHub project
`planning-graph.med` (Todo, In Progress, Done; `docs/adr/0004-planning-board-on-github-projects.md`):
a card is an issue of this repository on the board, its text the package. A
session claims the cards it is given by moving them to In Progress, does them,
and ends with a pull request that a person approves and merges (`Closes #<card>`) and a
handover comment on each card; merging moves the card to Done. `AGENTS.md`
is the short form; the board's own README carries the columns, the card
template and the initiatives. A card extracts pages of a source (claims
first, mechanical; then linking, judgment), or changes the schema, or adds a site
feature, or changes the documentation or the tooling. The rules an agent follows are short and worth reading
once: read before writing; extract first, link second; search before minting;
contest, never overwrite; every statement needs provenance; underestimate, never
upgrade; prefer an explicit gap to an invented answer.

**What a person checks, and what nobody does.** No physician reviews the content of
graph.med. A change reaches `main`, and the site, only after the automated checks pass
and a person approves the pull request; that person checks how the change works — the
checks, the build, the page — not whether a claim, a statement or a label is medically
right. The checks are mechanical: among them, that every quote stands verbatim on the
page it cites. That is by design: every statement leads to the claims it rests on, and
every claim to the passage it quotes and the page of the source it is on, so that a
reader can check it against the guideline. The review status every entity carries says
the same: pending, until a clinical review is recorded.

What is not decided yet lives in `docs/open-questions.md`, with the options and the
current leaning, so that nobody re-derives it. What was decided, and why, lives in
`.claude/memory/design/`.

### Words

| word | means |
|---|---|
| **source** | a public document: title, URL, content hash, licence, outline; never copied |
| **claim** | one passage of one source and what it states: verbatim quote, page, grade, verb |
| **statement** | a proposition in the pool's words, with slots; what claims support or contest |
| **concept** | a thing statements talk about; has a facet; can be a special case of another (`broader`) |
| **axis** | what a view's first question groups by — proposed by a person for a guideline, tested by a tool, asserted by a linking pass, then offered by the view; an overlay on the pool: its placements give each statement a value (a dimension) or pick for each concept the `broader` or `in_scope_of` edge it hangs by (a hierarchy — the tree of patient groups a view opens with is one) |
| **slot** | a statement's population, action, condition or outcome, filled with a concept (the condition with a list of them, all holding at once) |
| **edge** | a typed link: `supports`/`contests` (claim → statement), `refines`/`supplements`/`limits` (claim → claim), `disagrees_with` (claim → claim: the same source says otherwise at another place, both shown), `broader`, `in_scope_of` (concept → concept, the second only within one guideline's scope), `codes_as` (concept), `specializes`/`complements`/`conflicts` (statement → statement) |
| **section** | where in its document a claim was found; on the claim only |
| **view** | a named filter over the pool; a page on the site. A **cut** is a frozen view |
| **modelling** | provenance meaning "no document says this; we asserted it" |
| **direction** | für / gegen / abwägen / Lücke, derived from the claims |
| **card**, **initiative** | one session's registered unit of work — an issue on the board, its text the package; the scope a set of cards serves (the board's `Initiative` field) |

## Development environment

Work on this repository happens in one of two environments, and its tools take
either:

- a **Docker Sandbox (`sbx`)** — a microVM started on a contributor's machine
  (below);
- a **hosted container** — a hardened container on a server, without Docker
  ("The hosted container", after it).

Tell them apart by Docker: `docker info` answers in `sbx` and fails in the hosted
container. The agent-facing account of both is in `.claude/rules/environment/`.

### The Docker Sandbox (sbx)

`sbx` is a microVM
with its own kernel and its own network namespace, started and managed from the
host by the `sbx` CLI. Both human and agent contributions are made from one.

What that means in practice for a contributor:

- **Only this repository is mounted.** Nothing else of the host filesystem is
  visible from inside the sandbox, and paths outside the workspace do not
  resolve. Anything the project needs must live in the repository.
- **Outbound network is deny-by-default.** HTTPS reaches allowlisted domains
  only; raw TCP, UDP and ICMP are blocked. A blocked request returns HTTP 403
  with the reason in the body. Allow a domain from the host:

  ```bash
  sbx policy allow network <domain>
  sbx policy log                      # what was blocked, and by which rule
  ```

- **Installed packages are ephemeral.** They live as long as the sandbox does.
  A tool needed to build or test this project belongs in a manifest in the
  repository, not in someone's shell history.
- **A Docker daemon runs inside the sandbox**, and image pulls from Docker Hub
  pass the proxy. Images are as ephemeral as packages. The site's screenshots
  (`tools/screenshot.py`, see "Build") render in a Chromium container this way,
  because no browser can be installed in the sandbox.
- **Services are not reachable from the host** until the port is published, and
  they must bind to `0.0.0.0` or `::` rather than `127.0.0.1`:

  ```bash
  sbx ports <sandbox-name> --publish 8080:8080/tcp
  ```

- **Parallel sessions run in one sandbox**, each in a git worktree under
  `.claude/worktrees/` on its own branch (`claude --worktree <name>` inside the
  sandbox). Do not start a second sandbox on the same directory: it mounts the
  same checkout. The convention for what parallel sessions owe each other is
  `docs/adr/0002-parallel-sessions-in-git-worktrees.md` and the
  `process-work-package` skill.

### The hosted container

A hardened container on a server, its image maintained and rebuilt by the
maintainer. An agent works in it as the same GitHub App bot as in `sbx`.

- **The workspace and the home directory persist**; the rest of the system is
  read-only, and there is no root or `sudo`. Packages installed with `uv`, `npm`
  or `cargo` land in the home directory and persist, but a tool the project needs
  still belongs in a manifest in the repository. A system package is added to the
  image by the maintainer.
- **Outbound network goes through a proxy with a fixed allowlist.** A blocked
  domain answers HTTP 403 or fails to connect; the maintainer widens the list.
  Internet names do not resolve inside the container; the proxy resolves them.
- **There is no Docker, but Chromium is installed** (`$CHROME_BIN`, started with
  `$CHROMIUM_FLAGS`). The site's screenshots (`tools/screenshot.py`) and the MCP
  view check (`npm --prefix mcp run check:view`) use it when no Docker daemon
  answers, through `mcp/`'s pinned `puppeteer-core` (`npm --prefix mcp ci` once);
  `tools/screenshot-fonts.conf` gives the page's generic fonts real faces there.
- **Nothing in it is reachable from outside**: a server started inside is reached
  on `localhost` alone.
- **Git and `gh` are authenticated as the bot** by a short-lived token of the App
  that the environment refreshes; the git identity is preset.
- **Parallel sessions** run in git worktrees, as in `sbx`.

Agent-specific rules — bot identity, credentials, what an agent may and may not
do — are in [`.claude/`](.claude/README.md); [`CLAUDE.md`](CLAUDE.md) describes the
project itself.

## Checks

One check exists: the validator, `tools/validate.py`. `schema/schema.yaml` is a JSON
Schema (draft 2020-12, written in YAML) and the single point of truth; the validator
applies it to every file under `data/` — an Open Knowledge Format v0.3 bundle, one
Markdown file per entity whose frontmatter is the entity (ADR-0011) — with the standard
`jsonschema` library, has the OKF tool `okf` check the bundle's conformance and lint it,
checks that every file's body and every `index.md` is what `tools/generate.py` writes
from the frontmatter, then
checks the few cross-file rules a document schema cannot state — references resolve,
claim ids are the hash of their anchor, edges are unique, the grouping axes and a
view's scope tree hold together, a derived concept's rules point at the passages that
give them — and optionally every quote
against the cited page of its source. The commands, and
what each form checks, are in [`CLAUDE.md`](CLAUDE.md) under "Checks" — one home for
them, read by humans and agents alike. Python tooling is managed with
[`uv`](https://docs.astral.sh/uv/) (`pyproject.toml`, `uv.lock`); never pip.

The read-only MCP server in `mcp/` (`docs/publication.md` §8) has a check of its
own: scripted MCP clients walk every graph the site's index lists, and every
grouping of each, through the server's tools, and compare what they return with the
files they read — among other things that no result but provenance carries a quote of
a source. The same check runs the server as the Worker it is deployed as, in
Workers' local runtime (`wrangler dev`, no Cloudflare account needed), and measures
the requests and CPU time each call costs there. Its commands are in
[`CLAUDE.md`](CLAUDE.md) under "Checks" as well. The server is JavaScript on Node,
its dependencies pinned with npm in `mcp/` (ADR-0007), and it runs as a Cloudflare
Worker (ADR-0008; see "graph.med in Claude" below). `.github/workflows/mcp.yml` runs its check
before each deploy: on the synthetic fixture, and a short walk of each graph of the
site just published.

CI runs the same validator (`.github/workflows/validate.yml`) on every pull request —
including every push to an open pull request — and on every push to `main`, as two
jobs: the offline structural check, then the quote verification, which downloads each
source, verifies its content hash and checks every quote.

Two facts about the workflow that contributors should know:

- **Workflow files are edited by humans only.** The bot's GitHub App has no
  `workflows` permission, so GitHub refuses any push from it that touches
  `.github/workflows/`. This is deliberate: an agent cannot change what CI runs.
  When an agent needs a workflow change, it puts the file's content in the pull
  request and a person commits it.
- **The workflow's token is read-only** — a repository setting, restated as
  `permissions: contents: read` in the file — so a run can check the repository but
  never write to it, approve anything, or trigger further runs.

Running the quote check needs each source's domain on the egress allowlist — in
`sbx` with `sbx policy allow network register.awmf.org` for the first source, in the
hosted container by asking the maintainer. The download is cached under
`~/.cache/graph.med/sources/` by content hash: ephemeral in `sbx`, like everything
outside the repository; kept in the hosted container's home directory.

## Build

`tools/build.py` renders `data/` into a static site — one decision-tree page per view,
with a chapter tree that filters it and a search that highlights, one page and one
JSON document per entity, read on a phone first — as designed in
`docs/publication.md`. Each entity's JSON also carries what a program needs to
cite it and walk on: its absolute URLs, the views it belongs to, the licence line of
each source it quotes, its review status and provenance, and for a concept the
recommendations that hold it and the nodes where it appears in each of a view's
groupings (`meta`, `statements`, `appears_in`; §4 there). Beside the pages it writes
files for programs: `index.json` (every view with its groupings and files) and
`llms.txt`, which describes them, at the root, and per view a tree file for each
grouping (`<view-id>/trees/…`), the view without content (`<view-id>/view.json`) and a
search file (`<view-id>/search.json`) — none of them holds a claim sentence or a quote
(§2 and §4 there). Every key of that JSON is English, whatever the graph's language;
every file is defined by `schema/published.yaml`, published beside the pool's schema,
and the build validates each file it writes against it and stops on a mismatch. The tree is drawn by Cytoscape.js with the dagre layout,
vendored under `tools/site/static/vendor/` (MIT, pinned; see its `LICENSES.md`). The command is in [`CLAUDE.md`](CLAUDE.md) under "Build"; run
it locally and open `site/index.html`. Deployment to GitHub Pages is a workflow, and
like every workflow file it is committed by a person (see "Checks"). The same
workflow serves every open pull request at `graph.med/preview/pr<N>/`, built from
the pull request's head once its checks have run, so that a change to a page is
reviewed as the page it produces; a preview says which pull request it is and asks
not to be indexed.

## graph.med in Claude

graph.med reaches Claude, and any other MCP client, as a **remote MCP server**:
the read-only server in `mcp/`, hosted as a Cloudflare Worker (ADR-0008). Its
tools list the graphs, walk their groupings, search, and read an entity or the
verbatim passages behind it. Every result cites graph.med URLs and carries the
licence and review status. Its URL is `https://mcp.graph.med/mcp`; it has been
live there since 2026-10-06.

It runs on the project's Cloudflare account, which holds graph.med's DNS zone (the
site's records are DNS only, so the site itself is served by GitHub Pages, not through
Cloudflare). `.github/workflows/mcp.yml` deploys it after each successful Pages
deploy from `main`, with the repository secrets `CLOUDFLARE_API_TOKEN` (Workers
scripts only, no DNS permission) and `CLOUDFLARE_ACCOUNT_ID`. The custom domain
`mcp.graph.med` is attached once in the Cloudflare dashboard, not by the deploy, and
one rate-limiting rule blocks a client address that sends more than 60 requests to
`/mcp` in 10 seconds (ADR-0008).

Add it in claude.ai under **Customize > Connectors > Add
custom connector**. Enter that URL, and choose **No sign-in** for authentication:
the endpoint needs no account and no key. On the Free plan this is the one custom
connector the plan allows. On Team and Enterprise an Owner adds it under
**Organization settings > Connectors**. Claude Desktop uses the same connector,
and it appears in the mobile apps once it has been added on the web or in Desktop.

In hosts that support MCP Apps (Claude on the web and in Desktop, among others), a
call that reads a node of a graph's tree or a recommendation also shows an
interactive view in the conversation: the node's question and answers, or the
recommendation's card. A click there opens the next node or card, without a new
message, and "Claude fragen" asks Claude about what is shown. Hosts without MCP Apps
show the same results as text. After the view's page changes, a host may keep showing
the previous view until its connector's tool list is refreshed.

Every other MCP client uses the same URL with no sign-in: add
`https://mcp.graph.med/mcp` as a remote (Streamable HTTP) server in Claude Code,
Cursor, VS Code and the like, or as a connector in another vendor's assistant.
The endpoint is open to all of them; a rate limit per client address keeps one
caller from exhausting it. Programs that read the web can also use the same data
as files: [`https://graph.med/llms.txt`](https://graph.med/llms.txt) describes
them, starting from `index.json`.

## Source documents

Source documents — papers, guidelines, trial protocols, classification
releases — are **not committed to this repository**, and not rehosted anywhere
else. Third-party material carries its own licensing and does not belong in the
history of this repository. The one exception is the verbatim wording of
individual passages: each claim holds the sentence it records and a short quote
that anchors it, so that every statement can be checked against its source.
These passages are excluded from the repository's licences (see "License").
Documents that are not public, such as a confidential trial protocol or an
internal SOP, never enter the repository. An agent that needs a source downloads
it from its public URL into the session's working copy (the source's domain needs
an egress allowlist entry — see "Development environment" above), extracts what it
needs into the graph, and references the public location; the downloaded copy is
ephemeral and never committed. The reasoning is recorded in
`.claude/memory/design/sources-referenced-never-rehosted.md`.

## License

graph.med's code is open source in the OSI sense and its data is open data.
Commercial use is allowed under each licence's conditions.

| Part | Licence |
|---|---|
| The software: everything outside `data/` (`tools/`, `mcp/`, `schema/`, `docs/`, `.claude/`, this file, `AGENTS.md`, `CLAUDE.md`) | GNU Affero General Public License v3.0 or later (`AGPL-3.0-or-later`), see [`LICENSE`](LICENSE) |
| The database: `data/`, and everything the build derives from it and publishes (the entity, view, tree and search JSON, `index.json`, `llms.txt`, the MCP server's results) | Open Database License 1.0 (`ODbL-1.0`), see [`data/LICENSE`](data/LICENSE) |
| The individual contents graph.med creates (statement and concept labels, ids, edges, axes, rationales, modelling) | Database Contents License 1.0 (`DbCL-1.0`), see [`data/LICENSE`](data/LICENSE) |
| Verbatim passages from source documents | not licensed by graph.med; the rights remain with their holders (below) |
| Vendored libraries (`tools/site/static/vendor/`) | their own licences, see its `LICENSES.md` |
| The name graph.med, its logo and icons, the photos on the about page | not licensed; all rights reserved |

The AGPL also covers graph.med as a network service: whoever runs a modified
version for users over a network must offer those users its source. Versions
published before 2026-12 remain under the PolyForm Noncommercial License 1.0.0
under which they were published. How to contribute, and under which licence a
contribution falls, is in [`CONTRIBUTING.md`](CONTRIBUTING.md); the decision is
ADR-0013.

Copyright 2026 Robert Schwarzenberg, Anton Zolkin and the graph.med contributors.

### Third-party content

The source documents graph.med refers to (clinical guidelines, trial protocols,
papers, classification releases) are works of their authors and publishers.
graph.med does not store or distribute these documents. It links to their public
location, and the original document alone is authoritative. All rights in them
remain with their authors and publishers.

So that every statement can be checked against its source, the database holds
individual passages of these documents verbatim:

- every field that records text of a source as printed or as a quote: among them
  each claim's `label` (the sentence the claim records) and every `quote`; a
  claim's thresholds, combinations and evidence entries; and a source's title,
  version, date, grading scheme and licence line;
- every quotation of a source inside the `rationale` of an edge or any other
  entity;
- everything the build and the MCP server derive from these fields.

These passages are excluded from the Open Database License and from the Database
Contents License. graph.med grants no rights in them. Each passage is stored with
its source, version, page and a link to the original document at its publisher.
Each source records the document's own terms as its licence line, which is shown
with every passage. This attribution serves traceability. It is not a statement
that a passage may be reused. Whoever wants to use a passage outside graph.med must
obtain the necessary rights from its holder.

Codes from classifications (ICD-10-GM, OPS and others) appear as identifiers. Where
their texts are reproduced, the publisher's terms of use apply.

The ODbL covers graph.med's own work: the selection and arrangement of the
database, its identifiers, statements, concepts, edges, axes, views and modelling.
The individual contents created by graph.med are licensed under the Database
Contents License 1.0.

**For rights holders.** Rights holders who want an attribution corrected or
completed, or passages removed, can write to info@graph.med or open an issue in the
repository. We review every request and remove passages promptly where that is
asked.
