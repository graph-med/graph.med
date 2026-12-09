# ADR-0013 — The code under the AGPL, the data under the ODbL

Status: accepted, 2026-12-09 (the maintainers: code AGPL-3.0, data ODbL 1.0, 2026-12-07;
the remaining points decided 2026-12-09; card #482, answering #282). Supersedes the
PolyForm Noncommercial License 1.0.0 for everything published from this change on.

## Context

The repository was licensed under the PolyForm Noncommercial License 1.0.0. That
licence speaks of "the software" and permits "any noncommercial purpose" without
defining commercial. Most of what graph.med publishes is data: the pool, the files
for programs and the MCP server's results, which reach commercial chat hosts, model
providers and clinicians at work (#282). The pool had no licence of its own for data,
and the README called the repository and its links "the only assets", although every
claim holds the sentence it records, verbatim.

## Decision

- **The software is licensed under the AGPL-3.0-or-later**: the code and its
  documentation, the schemas included. The AGPL is written for programs and covers
  graph.med as a network service (its section 13). "Or later" because, without a
  contributor agreement, moving to a future AGPL version would otherwise need every
  contributor. A schema is software: it ships with the code that enforces it, and
  programs validating against it should not take on database share-alike.
- **The database is licensed under the ODbL 1.0**, and everything derived from it
  and published. For a database the AGPL's "Corresponding Source",
  "conveying" and the EU database right (§§ 87a ff. UrhG) are unclear; the ODbL
  addresses them and requires attribution and share-alike for a public derived
  database. The ODbL over CC BY: share-alike keeps derived databases open.
- **The individual contents graph.med creates are licensed under the DbCL 1.0.** The
  ODbL licenses the database right and expressly not the contents (its §2.4); the
  ODbL's own recommended notice names the DbCL, the pair OpenStreetMap uses. This
  revises "no third licence" of 2026-12-07.
- **Verbatim passages from source documents are excluded** from both data licences:
  the rights remain with their holders, and the notice (README "License", the
  database's licence file) asserts no legal basis. What is published carries the
  same notice (#483) and names the licences (#484).
- **Not licensed:** the name graph.med, its logo and images of persons. Third-party
  software included in the repository keeps its own licence.
- **Contributions** are licensed as the part they belong to; outside contributors sign
  off under the DCO; maintainers' and the bot's commits need none, the approving
  maintainer answering for them (`CONTRIBUTING.md`). A contributor agreement is
  introduced before the first outside contribution is merged, so that graph.med can
  keep licensing its own work on other terms, for example a private instance for a
  confidential protocol (#444).
- **Consent:** both copyright holders consented, one in a session on 2026-12-09, the
  other by approving the pull request that makes this change.
- **The past is not relicensed:** versions published before this change remain under
  PolyForm Noncommercial 1.0.0; history is not rewritten.

## Consequences

Commercial use of code and data is allowed under each licence's conditions, which
answers #282. `LICENSE` holds the AGPL text; the database's licence file holds the
ODbL text with the DbCL grant and the third-party notice, and the database declares
`ODbL-1.0`. The risks
accepted: where code written by an agent carries no human authorship, there may be no
copyright to enforce, and the licences bind what is protectable; share-alike keeps the
data out of CC0 and CC BY projects; whole sentences of source documents may go beyond the
quotation right, mitigated by prompt removal on request and by asking the publishers
(#281); until the contributor agreement, a later relicensing needs every contributor.
The texts defining each part stay abstract — no folder, document type or field is
named — so that they do not drift as the repository changes (the reviewing
maintainer, 2026-12-09).
