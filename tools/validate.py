#!/usr/bin/env python3
"""Validate the pool under data/ against schema/schema.yaml.

The schema is a JSON Schema (draft 2020-12) and the single point of truth. This
script only (1) validates each data file against the definition the schema's
`x-layout` assigns to it, using the jsonschema library, and (2) checks the few
rules a document schema cannot state because they span files:

  - every file under data/ is an Open Knowledge Format v0.3 concept whose frontmatter is one
    entity (ADR-0011; tools/bundle.py reads it): no key twice, no unquoted YAML 1.1 boolean;
    the bundle is conformant by the OKF tool (`okf validate`) and clean by its lint (`okf lint`),
    where it is installed (#440); every body and index file is what tools/generate.py writes from the
    frontmatter, and data/index.md declares okf_version "0.3", a title, a description and a licence;
  - every id is unique and equals the file's path below data/ without `.md`;
  - an edge's id is edges/<first 8 hex of sha256("<from>|<kind>|<to>|<discriminator>")>;
  - every entity reference in the data resolves (terminology codes excepted), each entry
    of a list on its own — a statement's conditions, say;
  - a claim's id is claims/<source-id>/<first 8 hex of sha256("<at>|<quote>")>, or for a claim on a table's
    cell of sha256("<at>|<table>|<row>|<column>") (spec §6.2);
  - edges are unique per (from, kind, to, discriminator);
  - a view id is not a namespace name, `schema` or `index` (views are served at the site root, beside
    schema/ and index.json);
  - a claim's `section` names an entry of its source's `outline` (spec §6.7);
  - `broader` edges form no cycle (spec §5);
  - the grouping axes hold together (spec §4.1), an axis being an overlay whose
    placements are the grouping: a dimension axis keys its values by a slot no
    statement has of its own and no other axis declares, a hierarchy axis folds
    one the statements have; an axis's `values` are concepts of facet
    `qualifier`; placements resolve, and a dimension's are among its `values`;
    once an axis is asserted for any view, it places each statement or concept
    once (unless a hierarchy says `several`), and every hierarchy placement is a
    `broader` or `in_scope_of` edge the pool holds — the axis chooses, the pool
    states; a view's `group_by` names axes asserted for that view, its `path_by` a dimension among those;
  - a view that declares a scope tree holds together (spec §4, §5), the four rules
    of the scope tree: (1) its `anchor_slot` is one of the statement's own slots
    and every member statement fills it with exactly one concept; (2) the first
    entry of its `group_by` is a hierarchy axis over that slot, asserted for the
    view, and every anchor reaches the view's `scope_root` along its placements;
    (3) a scope edge's `condition` is a concept and every scope edge has a
    rationale (the schema and the reference check carry this one); (4)
    `in_scope_of` forms no cycle, alone or with `broader`, and never doubles a
    `broader` edge between the same two concepts. A view without `scope_root`
    is not checked for (1) and (2);
  - a derived concept's rule holds together (spec §3.1, §5): a concept has one
    `defined_by` edge, discriminator or not — several rules combine on the claim it
    reaches, as the page prints it, and a second edge would be a combination
    nobody extracted —, to a claim of kind `criterion` or `definition`; or one per
    printing, where its source prints the rule differently in several places and
    every pair of those claims is joined by `disagrees_with`; a
    `combination`'s parts are claims of those kinds from the claim's own source,
    its connective's quotes are from that source too, each piece of the connective
    lies in one of them, `at_least` counts no more parts than it names, and
    combinations — `none_of`, an exclusion list, like any other — nest through claims without a cycle; a `sum` — a points table —
    gives each of its parts the points printed for it, one per entry of `of`,
    and is a part of no combination, since it yields a number, not whether a
    rule holds; a concept whose rule is a sum is a score, a quantity, which a
    threshold may bound (`quantity`, `relative_to`) but which fills no
    statement slot and no axis placement, a quantity being no group; a
    threshold's `quantity` and `relative_to` resolve like every reference and
    are concepts of facet `finding`, a measured or scored quantity (spec §3.2),
    never the state the bound establishes; and a relative threshold is relative
    to another quantity than the one it bounds;
  - a disagreement is the source's own (spec §5, §5.1 D): `disagrees_with` joins two
    claims of one source — between two sources it is `contests` —, never a claim
    to itself, and once per pair, whichever its direction, being symmetric;
  - a sequence holds together (spec §5 `follows`, [later, follows, earlier]):
    (a) some one source has claims supporting both statements, so that no chain
    runs across guidelines; (b) the later statement's `population` does not lie
    strictly above the earlier's along `broader` and `in_scope_of` — the same
    population, a narrower one or an unrelated one passes; (c) the `follows`
    edges whose `trigger` is neither `reevaluation` nor `target_reached` form no
    cycle, a loop through a re-evaluation or a reached target staying allowed,
    and so does one through an edge whose two statements are supported by
    claims `disagrees_with` joins: the source stating their order both ways.
    That `transition` and `trigger` stand on `follows` alone, both present and
    from their closed lists, is the schema's; nothing relates the edge to the
    later statement's `condition`;
  - a claim is read in its source's grading scheme (spec §3.1): its `grade` is
    one its own source's `grading_scheme` lists, its `basis` one of its bases
    and its `consensus` one of its classes; its `direction` is the one its grade
    fixes, where the grade fixes one; its `verb` is a wording some declared
    scheme defines, under a grade or among a scheme of wordings only (spec
    §5.2) — its own source's, or others that read it alike (open or
    not, one negated form); a printed `consensus_share` shows a number, carries
    the class where its source classes shares, and lies within that class's
    bounds where the scheme reads them as numbers; within a scheme a grade, a
    basis and a class are listed once, a wording once or under grades that each
    fix another direction and read it alike, and a scheme of wordings lists each
    wording once; every word of a grade, wording,
    negated form, basis, class name and bounds lies as a whole word in one of
    the quotes that give it — a token of no word character, a symbol, as a whole
    token, never inside a longer run of symbols —, and those quotes are the
    source's own;
  - a trial protocol is read without a guideline's apparatus (spec §5.2): a claim
    of a source of kind `studienprotokoll` carries no `grade`, `basis`,
    `consensus`, `consensus_share`, `recommendation_no` or `evidence` (that the
    source declares no rating systems and a grading scheme of wordings only is
    the schema's);
  - a claim's time rule is read off its passage (spec §3.1 `timing`, §5.2): every part's `printed`
    words and its `applies_if` lie whole in the claim's own quote; its `anchor` lies there too, or else
    in a quote of the claim's `provenance.timing` with a `rationale` saying how it is read; those quotes
    are the claim's own source's; and where a part prints numbers in digits, they are exactly the ones
    it parses (`value`, `values`, `lower`, `upper`) — a number printed in words is the judge's to read,
    so no number word of any language is held here, and nothing computes with a time rule;
  - a source's register numbers are printed where it says (spec §6.1): every
    word of an entry's register name and of its number lies as a whole word in
    one of its quotes, which are the source's own;
  - an evidence row names its endpoint as `outcome` and anything else as its
    printed `key` (spec §3.1): an entry's `outcome` is a concept of facet
    `outcome`, so a component, a subgroup, an arm, a comparator, a device or a
    regimen is never recorded as one; and each entry has its quote — the
    provenance of `evidence` holds at least one quote per entry, the lines a
    box prints once for its rows following them (that an entry states an
    outcome, a value or a note, and its system wherever it states an outcome or
    a value, is the schema's);
  - a quote ends on a whole word (spec §6.2): none ends in a hyphen after a
    letter or a digit, the cut a line-end hyphen leaves — the rest of the
    whole-word rule needs the page, below; and a quote holds no ASCII double
    quote, which pdf.js strips from the link's search, so the link would not
    find it;
  - a source's version and the date it prints for it hold together (spec §6.1):
    the date is a real calendar date at the precision recorded (a year, a month
    or a day), and every word of the version lies as a whole word in one of the
    quotes that give it, which are the source's own; where the source prints
    either two ways, each printing is held so to its own quotes, none is listed
    twice, and they stand in the order of the pages that first print them, so
    that none is chosen by its place in the list; reading a printed date as
    ISO 8601 is left to review, so no month name of any language is held here;
  - an evidence row is rated in a system its source declares (spec §3.1): an
    entry's `system` is one its claim's own source lists in `rating_systems`;
    within a source a slug is declared once, every word of a system's `name`
    lies as a whole word in one of the quotes that give it, and those quotes
    are the source's own;
  - an attestation holds together (spec §8): a `section` attestation's subject is a
    source and its `section` an entry of that source's outline; a `with_evidence`
    attestation's subject is a statement; a `validated` one's subject is a claim, or
    a source with its section, and its agent may be software, while `expert_reviewed`
    may not be given by a software agent. Whether it still holds — its `subject_hash`
    against the current canonical form of what it covers (tools/bundle.py `covered`),
    a `validated` one's `source_hash` against its source's `content_hash` — is
    reported as stale, never refused: stale downgrades, only invalid blocks;

With --verify-quotes it also downloads each source (hash-checked, cached) and
verifies every quote is a verbatim passage of `pdftotext -layout` on the cited
physical page, read as spec §6.2 reads it: a line parts where its columns
part, and a line set in justified type stays one inside its column
(`line_pieces`); a line runs on to the next line of its column, a line break
reads as a space, and a hyphen at a line end either joins the word it breaks
or stays with the compound it belongs to (`page_reading`, `quote_pattern`);
that it lies there on whole words,
neither starting nor ending inside a word of the page (`locate`); and that a
claim's quote lies there once, counted the way the link's search counts
(`places`): pdf.js ignores case, matches inside a word too, and lands on the
page's first match. Any other quote that lies on its page more than once is
reported, not refused: a claim's grade, consensus or evidence row is fixed by
its anchor (spec §6.2). A claim anchored on a cell is checked against the
page's ruled tables, read from its geometry (tools/tables.py): its table and its
heads each named once, the cell where they cross holding the mark, and every
footnote mark they print recorded. Exit status 1 on any error.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import re
import subprocess
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bundle   # noqa: E402
import tables   # noqa: E402
from bundle import FrontmatterError, as_tuple, edge_id, entity_id, read, staleness   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "schema.yaml"


NOT_ENTITIES = {"README.md", "index.md", "log.md"}   # in the bundle, but no entity (OKF §3.1, §3.2; ADR-0011)


def check_okf(require: bool) -> tuple[list[str], str]:
    """OKF v0.3 conformance and health of data/, by the OKF tool `okf` (ADR-0011; pinned in tools/okf-version,
    installed by tools/install-okf.sh): `okf validate` (conformance, OKF §11.1, reserved names, frontmatter) and
    `okf lint` (links resolve, every concept linked or listed, bodies headed). An error of either, or any
    warning of the lint, is an error here; validate's warnings and both tools' notes are counted. Where the tool
    is not installed, a note — or an error with --require-okf."""
    import shutil
    local = ROOT / ".tools" / "bin" / "okf"   # where tools/install-okf.sh puts the pinned version
    exe = str(local) if local.exists() else shutil.which("okf")
    if exe is None:
        msg = "the OKF tool `okf` is not installed (tools/install-okf.sh): OKF conformance not checked"
        return ([msg] if require else []), ("" if require else "note: " + msg)
    errors, notes = [], []
    for command in ("validate", "lint"):
        run = subprocess.run([exe, command, str(ROOT / "data")], capture_output=True, text=True)
        lines = [l for l in (run.stdout + run.stderr).strip().splitlines() if l.strip()]
        # validate's warnings (OKF's recommended `title`, `description` and `generated`, which the pool's entities
        # do not carry; the README.md files, no concepts) and both tools' notes (keys without the `x-` prefix;
        # no `verified` events) are expected and many: only the rest is shown, `.tools/bin/okf <command> data`
        # prints them all.
        quiet = ("[warning]", "[info]") if command == "validate" else ("[info]",)
        shown = "\n".join(l.replace(str(ROOT) + "/", "") for l in lines if not l.lstrip().startswith(quiet))
        if run.returncode != 0:
            errors.append(f"okf {command} data/ failed (exit {run.returncode}):\n{shown}")
        else:
            notes.append(f"okf {command} data/: {shown}" if shown else f"okf {command} data/: clean")
    return errors, "\n".join(notes)


def check_generated() -> list[str]:
    """Every body and index file is what tools/generate.py writes (ADR-0011): derived from the frontmatter, never
    edited by hand; and the bundle root's index file declares the OKF version (OKF §8.1)."""
    import generate
    errors = [f"{p.relative_to(ROOT)}: not as tools/generate.py writes it (run it)" for p in generate.stale()]
    root_index = ROOT / "data" / "index.md"
    try:
        meta = read(root_index) if root_index.exists() else {}
    except (yaml.YAMLError, FrontmatterError) as exc:
        return errors + [f"data/index.md: frontmatter error: {exc}"]
    if meta.get("okf_version") != "0.3":
        errors.append("data/index.md: the bundle root declares okf_version \"0.3\" (OKF §8.1)")
    for key in ("title", "description", "license"):
        if not meta.get(key):
            errors.append(f"data/index.md: the bundle root has no {key} (OKF §8.1)")
    return errors


def check_attestations(entities: dict) -> tuple[list[str], list[str]]:
    """Attestations (spec §8): the errors — what an attestation names that does not fit its scope or its claim — and,
    apart from them, the stale ones, each with why. An attestation whose subject does not resolve is the reference
    check's; it is not read further here."""
    errors, stale = [], []
    for aid, att in sorted(entities.items()):
        if att.get("type") != "attestation":
            continue
        subject = entities.get(att.get("subject"))
        if subject is None:
            continue
        rel = f"data/{aid}.md"
        scope, claim = att.get("scope"), att.get("claim")
        if scope == "section":
            if subject.get("type") != "source":
                errors.append(f"{rel}: scope section needs a source as its subject, not {att['subject']}")
                continue
            if str(att.get("section")) not in {str(e.get("section")) for e in subject.get("outline") or [] if isinstance(e, dict)}:
                errors.append(f"{rel}: section {att.get('section')!r} is not in the outline of {att['subject']}")
                continue
        elif scope == "with_evidence" and subject.get("type") != "statement":
            errors.append(f"{rel}: scope with_evidence covers a statement and its evidence; {att['subject']} is a {subject.get('type')}")
            continue
        if claim == "validated" and not (subject.get("type") == "claim" or scope == "section"):
            errors.append(f"{rel}: validated records a quote checked against its source (spec §8): its subject is a claim "
                          f"or a section of a source, not {att['subject']}")
        agent = entities.get(att.get("by"), {})
        if claim == "expert_reviewed" and agent.get("kind") == "software":
            errors.append(f"{rel}: expert_reviewed may not be given by a software agent ({att['by']}; spec §8)")
        for why in staleness(att, entities):
            stale.append(f"{aid} ({claim} of {att['subject']}{' section ' + str(att['section']) if scope == 'section' else ''} "
                         f"by {att.get('by')}, {att.get('date')}): {why}")
    return errors, stale


def load(path: Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def walk(node, path=()):
    """Yield (path, value) for every scalar and container in a YAML document."""
    yield path, node
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, path + (i,))


def as_refs(refs) -> list[dict]:
    """A provenance value as a list of references: one reference, a list of them, or none (`modelling`)."""
    if isinstance(refs, dict):
        return [refs]
    return [r for r in refs if isinstance(r, dict)] if isinstance(refs, list) else []


def printed(token: str, quote) -> bool:
    """Whether a quote prints a token whole: a word with no word character beside it, not inside a longer one; a
    symbol with no other symbol beside it, never inside a longer run of symbols."""
    beside = r"\w" if re.search(r"\w", token) else r"[^\w\s]"
    return re.search(rf"(?<!{beside}){re.escape(token)}(?!{beside})", str(quote)) is not None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--verify-quotes", action="store_true", help="download sources and verify every quote")
    ap.add_argument("--cache", type=Path, default=Path.home() / ".cache" / "graph.med" / "sources")
    ap.add_argument("--require-okf", action="store_true",
                    help="fail when the OKF tool `okf` is not installed, instead of noting it (CI, once #440 is done)")
    args = ap.parse_args(argv)
    errors: list[str] = []

    schema = load(SCHEMA)
    Draft202012Validator.check_schema(schema)
    terminologies = set(schema["x-namespaces"]["terminologies"])
    namespaces = set(schema["x-namespaces"]) - {"terminologies"}
    reserved = namespaces | terminologies | {"schema", "index", "about"}   # a view is served at the site root, beside schema/, index.json and about/ (docs/publication.md §2)

    # 1. each file against its definition ------------------------------------
    docs: list[tuple[str, object, bool]] = []   # (relative path, document, one_per_file)
    for glob, entry in schema["x-layout"].items():
        validator = Draft202012Validator({"$defs": schema["$defs"], **entry["schema"]})
        for path in sorted(ROOT.glob(glob)):
            if path.name in NOT_ENTITIES:
                continue
            rel = str(path.relative_to(ROOT))
            try:
                doc = read(path)
            except (yaml.YAMLError, FrontmatterError) as exc:
                errors.append(f"{rel}: frontmatter error: {exc}")
                continue
            for err in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path)):
                where = "/".join(str(p) for p in err.absolute_path) or "."
                errors.append(f"{rel} at {where}: {err.message}")
            docs.append((rel, doc, True))

    # 2. cross-file rules -------------------------------------------------------
    ids: dict[str, str] = {}
    entities: dict[str, dict] = {}
    for rel, doc, one_per_file in docs:
        for ent in (doc if isinstance(doc, list) else [doc]):
            if not (isinstance(ent, dict) and isinstance(ent.get("id"), str)):
                continue
            eid = ent["id"]
            if eid in ids:
                errors.append(f"{rel}: duplicate id {eid} (also in {ids[eid]})")
            ids[eid] = rel
            entities[eid] = ent
            if one_per_file and eid != entity_id(ROOT / rel):
                errors.append(f"{rel}: id {eid} does not match the file's path")
            if ent.get("type") == "view" and eid.split("/", 1)[-1] in reserved:
                errors.append(f"{rel}: view id {eid} collides with a reserved name (a namespace, schema, index or about); it would shadow that path on the site")
            if ent.get("type") == "claim" and isinstance(ent.get("source"), dict):
                at = str(ent["source"].get("at", ""))
                digest = hashlib.sha256(bundle.anchor_of(ent["source"]).encode("utf-8")).hexdigest()[:8]
                expected = f"claims/{at.split('/', 1)[-1].split('#')[0]}/{digest}"
                if eid != expected:
                    errors.append(f"{rel}: claim {eid} should be {expected} (sha256 of its anchor, spec §2)")

    # a claim's section must be a section of its source's outline (spec §6.7)
    outlines: dict[str, set[str]] = {}
    for _, doc, _ in docs:
        if isinstance(doc, dict) and doc.get("type") == "source" and isinstance(doc.get("outline"), list):
            outlines[doc["id"]] = {str(e.get("section")) for e in doc["outline"] if isinstance(e, dict)}
    for rel, doc, _ in docs:
        for ent in (doc if isinstance(doc, list) else [doc]):
            if isinstance(ent, dict) and ent.get("type") == "claim" and "section" in ent and isinstance(ent.get("source"), dict):
                src = str(ent["source"].get("at", "")).split("#")[0]
                if src not in outlines:
                    errors.append(f"{rel}: claim {ent.get('id')} has section {ent['section']!r} but {src} has no outline")
                elif str(ent["section"]) not in outlines[src]:
                    errors.append(f"{rel}: claim {ent.get('id')} names section {ent['section']!r}, not in the outline of {src}")

    ref_pattern = re.compile(rf"^({'|'.join(map(re.escape, namespaces))})/")
    seen_edges: set[tuple] = set()
    broader: list[tuple[str, int, str, str, dict]] = []   # (file, index, from, to, props)
    scope: list[tuple[str, int, str, str, dict]] = []     # the same, for in_scope_of
    defined_by: list[tuple[str, int, str, str, dict]] = []   # the same, for defined_by
    disagree: list[tuple[str, int, str, str, dict]] = []     # the same, for disagrees_with
    follows: list[tuple[str, int, str, str, dict]] = []      # the same, for follows
    supports: list[tuple[str, int, str, str, dict]] = []     # the same, for supports
    for rel, doc, _ in docs:
        for path, value in walk(doc):
            if isinstance(value, str) and ref_pattern.match(value) and value.split("#")[0] not in ids:
                errors.append(f"{rel} at {'/'.join(map(str, path))}: {value} does not resolve")
        if isinstance(doc, dict) and doc.get("type") == "edge" and all(isinstance(doc.get(k), str) for k in ("from", "kind", "to")):
            for i, edge in enumerate([as_tuple(doc)]):
                expected = edge_id(edge[0], edge[1], edge[2], edge[3].get("discriminator"))
                if doc.get("id") != expected:
                    errors.append(f"{rel}: edge {doc.get('id')} should be {expected} (sha256 of from|kind|to|discriminator)")
                if True:
                    key = (edge[0], edge[1], edge[2], edge[3].get("discriminator"))
                    if key in seen_edges:
                        errors.append(f"{rel} at {i}: duplicate edge; parallel edges need a discriminator")
                    seen_edges.add(key)
                    if edge[1] == "broader":
                        broader.append((rel, i, edge[0], edge[2], edge[3]))
                    elif edge[1] == "in_scope_of":
                        scope.append((rel, i, edge[0], edge[2], edge[3]))
                    elif edge[1] == "defined_by":
                        defined_by.append((rel, i, edge[0], edge[2], edge[3]))
                    elif edge[1] == "disagrees_with":
                        disagree.append((rel, i, edge[0], edge[2], edge[3]))
                    elif edge[1] == "follows":
                        follows.append((rel, i, edge[0], edge[2], edge[3]))
                    elif edge[1] == "supports":
                        supports.append((rel, i, edge[0], edge[2], edge[3]))

    okf_errors, okf_note = check_okf(args.require_okf)
    errors += okf_errors
    if okf_note:
        print(okf_note)
    if not any("frontmatter error" in e for e in errors):   # the generator reads every file's frontmatter
        errors += check_generated()
    errors += check_axes(schema, ids, entities, broader, scope)
    errors += check_scope_edges(broader, scope)
    errors += check_definitions(ids, entities, defined_by, disagree)
    errors += check_disagreements(entities, disagree)
    errors += check_sequences(entities, broader, scope, supports, follows, disagree)
    errors += check_grading(ids, entities)
    errors += check_evidence(ids, entities)
    errors += check_quote_form(docs)
    errors += check_version_and_date(ids, entities)
    errors += check_rating_systems(ids, entities)
    errors += check_protocols(ids, entities)
    errors += check_timing(ids, entities)
    errors += check_register_numbers(ids, entities)
    found, stale = check_attestations(entities)
    errors += found
    if any(e.get("type") == "view" and "scope_root" in e for e in entities.values()):
        if errors:   # members are computed by the build's reader, which expects a pool that fits the schema
            print("the scope trees of views are checked once the errors below are fixed")
        else:
            errors += check_scope_views(schema, ids, entities)

    n_entities, n_edges = sum(1 for i in ids if not i.startswith("edges/")), len(seen_edges)
    print(f"checked {n_entities} entities and {n_edges} edges against schema {schema.get('x-version')}")
    for line in stale:
        print(f"stale: {line}")
    if stale:
        print(f"{len(stale)} attestation(s) stale: reported, not refused (spec §8)")

    # 3. quotes against the source text (optional) ------------------------------
    if args.verify_quotes:
        sources = {eid: next(e for _, d, _ in docs for e in (d if isinstance(d, list) else [d])
                             if isinstance(e, dict) and e.get("id") == eid)
                   for eid in ids if eid.startswith("sources/")}
        found, notices = verify_quotes(docs, sources, args.cache)
        errors += found
        print("verified quotes against the source text")
        for line in notices:
            print(f"notice: {line}")
        if notices:
            print(f"{len(notices)} quote(s) other than a claim's lie more than once on their page: reported, not refused "
                  f"(spec §6.2)")

    for line in errors:
        print(f"error: {line}")
    print(f"{len(errors)} error(s)" if errors else "ok")
    return 1 if errors else 0


def check_axes(schema: dict, ids: dict[str, str], entities: dict[str, dict],
               broader: list[tuple[str, int, str, str, dict]],
               scope: list[tuple[str, int, str, str, dict]]) -> list[str]:
    """Grouping axes (spec §4.1) and the `broader` hierarchy (spec §5): what the axis
    definitions, the edges, the statements and the views owe each other. An axis is an
    overlay — its placements are the grouping, before and after assertion — so what
    changes at assertion is what they must be: one place each (unless a hierarchy says
    `several`), and for a hierarchy an edge the pool already holds, which also keeps an
    axis free of cycles, the edges having none. The statement's own slots are read from
    the schema, so no slot is named here."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build import asserted, places   # noqa: E402 — one reading of a placement for the validator, the tool and the site
    errs: list[str] = []
    core = list(schema["$defs"]["statement"]["properties"]["slots"]["properties"])
    axes = {eid: e for eid, e in entities.items() if e.get("type") == "axis"}
    by_slot: dict[str, str] = {}   # a dimension's slot key → the one axis declaring it
    held = {(frm, to) for _, _, frm, to, _ in broader + scope}   # what a hierarchy placement may pick

    for aid, ax in sorted(axes.items()):
        rel, carrier, slot = ids[aid], ax.get("carrier"), ax.get("slot")
        if carrier == "dimension":
            if slot in core:
                errs.append(f"{rel}: dimension axis {aid} declares slot {slot!r}, which every statement has of its own")
            elif slot in by_slot:
                errs.append(f"{rel}: slot {slot!r} is declared by both {by_slot[slot]} and {aid}; one dimension axis per slot")
            else:
                by_slot[slot] = aid
            for value in ax.get("values") or []:
                if value in entities and entities[value].get("facet") != "qualifier":
                    errs.append(f"{rel}: value {value} of {aid} has facet {entities[value].get('facet')!r}, not qualifier")
        elif carrier == "hierarchy" and slot not in core:
            errs.append(f"{rel}: hierarchy axis {aid} folds slot {slot!r}, which no statement has (one of {', '.join(core)})")
        seen: set[str] = set()
        for entry in ax.get("views") or []:
            if isinstance(entry, dict):
                if entry.get("view") in seen:
                    errs.append(f"{rel}: {aid} lists {entry.get('view')} twice under views; one entry per view")
                seen.add(entry.get("view"))
        fixed = asserted(ax)
        for key, val in (ax.get("placements") or {}).items():   # keys are not walked as references
            if key not in ids:
                errs.append(f"{rel}: placement {key} of {aid} does not resolve")
            where = places(val)
            if carrier == "dimension":
                for place in where:
                    if place not in (ax.get("values") or []):
                        errs.append(f"{rel}: placement of {key} in {aid} is {place}, not one of its values")
            if not fixed:
                continue   # a proposal may name parents the pool lacks, and several places: that is what it measures
            if len(where) > 1 and not (carrier == "hierarchy" and ax.get("several")):
                errs.append(f"{rel}: {aid} is asserted and places {key} {len(where)} times; an asserted axis places each once"
                            + (" unless it says `several`" if carrier == "hierarchy" else ""))
            if carrier == "hierarchy":
                for parent in where:
                    if (key, parent) not in held:
                        errs.append(f"{rel}: {aid} is asserted and places {key} under {parent}, but the pool holds no "
                                    f"broader or in_scope_of edge between them; the axis chooses an edge, it states none")

    # broader is a hierarchy (spec §5): no cycle
    graph: dict[str, list[str]] = {}
    for _, _, frm, to, _ in broader:
        graph.setdefault(frm, []).append(to)
    for cycle in cycles(graph):
        errs.append(f"broader edges form a cycle: {' -> '.join(cycle)}")

    # a view offers only axes asserted for it
    for vid, view in sorted(entities.items()):
        if view.get("type") != "view":
            continue
        for axis in view.get("group_by") or []:
            if axis not in axes:
                continue   # an unresolved reference is reported as such
            status = {e.get("view"): e.get("status") for e in axes[axis].get("views") or [] if isinstance(e, dict)}.get(vid)
            if status != "asserted":
                errs.append(f"{ids[vid]}: group_by names {axis}, which is {status or 'not proposed'} for {vid}; only an asserted axis groups a view")
        # the path inside its patient groups (spec §4.1 "4. Shown"): a dimension, asserted for it like any axis it draws
        if view.get("path_by") in axes:
            path = axes[view["path_by"]]
            status = {e.get("view"): e.get("status") for e in path.get("views") or [] if isinstance(e, dict)}.get(vid)
            if path.get("carrier") != "dimension" or status != "asserted":
                errs.append(f"{ids[vid]}: path_by names {view['path_by']}, a {path.get('carrier')} axis {status or 'not proposed'} for {vid}; it takes a dimension axis asserted for the view")
    return errs


def check_scope_edges(broader: list[tuple[str, int, str, str, dict]],
                      scope: list[tuple[str, int, str, str, dict]]) -> list[str]:
    """Rule (4) of the scope tree (spec §5): `in_scope_of` forms no cycle — on its own or together
    with `broader`, since a view walks both to its root — and never repeats a `broader` edge between
    the same two concepts, which would state one relation twice with two meanings. Rule (3) needs
    no code here: the schema gives every scope edge a rationale and a `condition` of the shape of
    a concept reference, and the reference check resolves it."""
    errs: list[str] = []
    pairs = {(frm, to) for _, _, frm, to, _ in broader}
    graph: dict[str, list[str]] = {}
    for rel, i, frm, to, _ in scope:
        if (frm, to) in pairs:
            errs.append(f"{rel} at {i}: {frm} in_scope_of {to} doubles a broader edge between the same concepts; one of the two is wrong")
        graph.setdefault(frm, []).append(to)
    alone: set[frozenset] = set()
    for cycle in cycles(graph):
        alone.add(frozenset(cycle))
        errs.append(f"in_scope_of edges form a cycle: {' -> '.join(cycle)}")
    if scope:   # a cycle of broader alone is reported by check_axes
        sub: dict[str, list[str]] = {}
        for _, _, frm, to, _ in broader:
            sub.setdefault(frm, []).append(to)
        alone |= {frozenset(c) for c in cycles(sub)}
        both = {c: graph.get(c, []) + sub.get(c, []) for c in set(graph) | set(sub)}
        for cycle in cycles(both):
            if frozenset(cycle) not in alone:
                errs.append(f"in_scope_of and broader edges form a cycle together: {' -> '.join(cycle)}")
    return errs


def check_definitions(ids: dict[str, str], entities: dict[str, dict],
                      defined_by: list[tuple[str, int, str, str, dict]],
                      disagree: list[tuple[str, int, str, str, dict]]) -> list[str]:
    """A derived concept's rule (spec §3.1, §3.2, §5). A concept has one `defined_by` edge, to a claim of kind
    `criterion` or `definition` — the passage that gives the rule, not a recommendation that uses the term.
    Several rules of one concept are the parts of a `combination` on that claim, with the connective the page
    prints; a second edge would join them by a default nobody read off the page, so it is refused, to the same
    claim or another, discriminator or not — unless the source prints the rule differently in several places:
    then the concept reaches each printing by an edge of its own, and every pair of those claims is joined by
    `disagrees_with`, so that the second edge records a disagreement the pool states rather than a combination
    nobody read (spec §5; a claim never disagrees with itself, so two edges to one claim stay refused). A
    combination's parts are criterion or definition claims of the
    claim's own source, as are the quotes of its connective, and every piece of the connective ("entweder …
    oder") lies in one of those quotes, so that --verify-quotes checks the words on the page; `at_least` names
    at most as many as its parts; combinations nest through claims and never reach their own claim. A `sum`, the
    operator of a points table, gives each part the points its row prints, so it holds one entry of `points` per
    entry of `of`; its result is a number, not whether a rule holds, so a sum is a part of no combination; and
    the concept a `defined_by` edge leads to it from — a score, a quantity — is what a threshold bounds, never a
    group: it fills no statement slot and no placement of an axis, as a key or as a place, and stands as a
    threshold's `quantity` or `relative_to` instead. That the operator states its parts, connective, `n` and
    `points`, that `points` stands with a sum alone, and that a combining claim prints no threshold, is the
    schema's. A threshold's `quantity` and its `relative_to` are measured or scored quantities, concepts of facet
    `finding` (spec §3.2): the schema cannot see a concept's facet, so this is where the state a bound establishes
    — a concept of its own, reaching the claim by its `defined_by` edge — is kept from standing as the quantity
    the bound is on, as check_evidence holds an evidence row's endpoint to facet `outcome`. `relative_to` names
    another quantity than `quantity`; that both resolve is the reference check's. No operator word, kind of
    concept, quantity, point value or unit of a guideline is named here."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build import fillers, places   # noqa: E402 — one reading of a slot and a placement for the validator, the tool and the site
    errs: list[str] = []
    rules = ("criterion", "definition")
    joined = {frozenset((frm, to)) for _, _, frm, to, _ in disagree}
    operator = lambda cid: ((entities.get(cid) or {}).get("combination") or {}).get("operator")
    earlier: dict[str, list[tuple[str, str]]] = defaultdict(list)   # concept → [(where, claim)] of its edges so far
    for rel, i, frm, to, _ in defined_by:
        kind = entities.get(to, {}).get("kind")
        if to in entities and kind not in rules:
            errs.append(f"{rel} at {i}: {frm} defined_by {to}, a claim of kind {kind!r}; a rule is a criterion or a definition")
        for where, other in earlier[frm]:
            if frozenset((to, other)) not in joined or to == other:
                errs.append(f"{rel} at {i}: {frm} has a second defined_by edge (to {to}; another, to {other}, is in {where}), and "
                            f"the two claims are not joined by disagrees_with; several rules combine on one claim as the page "
                            f"prints it (`combination`), and a concept reaches several only where they are printings of its rule "
                            f"that disagree (spec §5)")
        earlier[frm].append((f"{rel} at {i}", to))
    source_of = lambda at: str(at).split("#")[0]
    graph: dict[str, list[str]] = {}
    for cid, claim in sorted(entities.items()):
        if claim.get("type") != "claim":
            continue
        th = claim.get("threshold")
        if isinstance(th, dict) and "relative_to" in th and th.get("relative_to") == th.get("quantity"):
            errs.append(f"{ids[cid]}: the threshold of {cid} is relative to {th['quantity']}, its own quantity; a relative threshold names the quantity it is relative to")
        for field in ("quantity", "relative_to"):
            ref = th.get(field) if isinstance(th, dict) else None
            concept = entities.get(ref) if isinstance(ref, str) else None
            if concept is not None and concept.get("facet") != "finding":
                errs.append(f"{ids[cid]}: the threshold of {cid} names {ref} as its `{field}`, a concept of facet "
                            f"{concept.get('facet') or 'none'}; what a threshold bounds, and what a relative one is "
                            f"relative to, is a measured or scored quantity, a concept of facet `finding` — the state "
                            f"the bound establishes is a concept of its own, whose defined_by edge reaches this claim "
                            f"(spec §3.2)")
        comb = claim.get("combination")
        if not isinstance(comb, dict):
            continue
        rel, own = ids[cid], source_of((claim.get("source") or {}).get("at", ""))
        parts = [p for p in comb.get("of") or [] if isinstance(p, str)]
        graph[cid] = parts
        for part in parts:
            if part not in entities:
                continue   # the reference check reports it
            if entities[part].get("kind") not in rules:
                errs.append(f"{rel}: the combination of {cid} names {part}, a claim of kind {entities[part].get('kind')!r}; a part is a criterion or a definition")
            if source_of((entities[part].get("source") or {}).get("at", "")) != own:
                errs.append(f"{rel}: the combination of {cid} names {part}, a claim of another source; a combination is read off one passage")
            if operator(part) == "sum":
                errs.append(f"{rel}: the combination of {cid} names {part}, a sum; a sum yields a number, not whether a rule "
                            f"holds, so it is a part of no combination — a bound on it is a threshold on its concept")
        if comb.get("operator") == "at_least" and isinstance(comb.get("n"), int) and comb["n"] > len(parts):
            errs.append(f"{rel}: the combination of {cid} asks for at least {comb['n']} of {len(parts)} parts")
        if comb.get("operator") == "sum" and isinstance(comb.get("points"), list) and len(comb["points"]) != len(comb.get("of") or []):
            errs.append(f"{rel}: the sum of {cid} gives {len(comb['points'])} points for {len(comb.get('of') or [])} parts; "
                        f"each part has the points its row prints, one entry of `points` per entry of `of`, in its order")
        refs = comb.get("source")
        refs = [refs] if isinstance(refs, dict) else [r for r in refs or [] if isinstance(r, dict)]
        for r in refs:
            if source_of(r.get("at", "")) != own:
                errs.append(f"{rel}: the connective of {cid} is quoted from {source_of(r.get('at', ''))}, not from its own source {own}")
        if isinstance(comb.get("connective"), str):
            for piece in (x.strip() for x in comb["connective"].split("…")):
                if piece and not any(piece in str(r.get("quote", "")) for r in refs):
                    errs.append(f"{rel}: the connective of {cid} prints {piece!r}, which none of its quotes contains")
    for cycle in cycles(graph):
        errs.append(f"combinations form a cycle through claims: {' -> '.join(cycle)}")
    scores = {frm: to for _, _, frm, to, _ in defined_by if operator(to) == "sum"}   # a concept whose rule is a sum → that sum
    for eid, ent in sorted(entities.items()):
        held = []   # (where, concept) of every slot or placement that holds a concept
        if ent.get("type") == "statement":
            held = [(f"slot {slot!r}", c) for slot in (ent.get("slots") or {}) for c in fillers(ent, slot)]
        elif ent.get("type") == "axis":
            for key, val in (ent.get("placements") or {}).items():
                held += [(f"placements, as the placed {key}", key)] + [(f"placements, as the place of {key}", c) for c in places(val)]
        for where, concept in held:
            if concept in scores:
                errs.append(f"{ids[eid]}: {eid} holds {concept} in {where}, a score — its rule {scores[concept]} is a sum, "
                            f"so it is a quantity, no group; the group a bound on it gives is a concept of its own, whose "
                            f"rule is the claim printing that bound as a threshold on {concept}")
    return errs


def check_disagreements(entities: dict[str, dict], disagree: list[tuple[str, int, str, str, dict]]) -> list[str]:
    """A disagreement the source has with itself (spec §5, §5.1 D): `disagrees_with` joins two claims of one source,
    each kept as printed — the edge records that they answer one question differently and decides nothing. Between
    two sources the relation is `contests` (a claim against another source's statement), so an edge across sources
    is refused; a claim does not disagree with itself; and the edge is symmetric, so a pair is joined once, in
    either direction, and a second edge between the same two claims — reversed or with a discriminator — is
    refused. A pair may carry the precedence the source itself gives (spec §5.2): `prevails` is one of its two claims and
    `precedence_clause` a third claim of the same source, the one that prints the clause; without a clause it is allowed
    in a trial protocol alone, whose main text prevails (memory source-disagreements-shown), and only while that
    protocol prints no clause the pool holds. That the rationale quotes both sides is the judge's to read (spec §8.1)."""
    clauses: dict[str, set[str]] = {}
    for _, _, frm, _, props in disagree:
        if props.get("precedence_clause"):
            clauses.setdefault(str((entities.get(frm, {}).get("source") or {}).get("at", "")).split("#")[0], set()).add(props["precedence_clause"])
    errs: list[str] = []
    source_of = lambda cid: str((entities.get(cid, {}).get("source") or {}).get("at", "")).split("#")[0]
    seen: dict[frozenset, str] = {}
    for rel, i, frm, to, props in disagree:
        where = f"{rel} at {i}"
        if props.get("prevails"):
            clause, src = props.get("precedence_clause"), source_of(frm)
            if props["prevails"] not in (frm, to):
                errs.append(f"{where}: prevails names {props['prevails']}, which is neither end of the edge")
            if clause and (clause in (frm, to) or source_of(clause) != src):
                errs.append(f"{where}: precedence_clause names {clause}; it is another claim of the same source, the one printing the clause")
            if not clause and entities.get(src, {}).get("kind") != "studienprotokoll":
                errs.append(f"{where}: prevails without a precedence_clause; only a trial protocol's main text prevails without one (spec §5.2)")
            if not clause and clauses.get(src):
                errs.append(f"{where}: prevails without a precedence_clause, but {src} prints one ({', '.join(sorted(clauses[src]))})")
        if frm == to:
            errs.append(f"{where}: {frm} disagrees_with itself; a disagreement joins two places of the source")
            continue
        if frm in entities and to in entities and source_of(frm) != source_of(to):
            errs.append(f"{where}: {frm} disagrees_with {to}, a claim of another source ({source_of(to)}, not {source_of(frm)}); "
                        f"a source disagreeing with itself is disagrees_with, two sources are `contests` (spec §5)")
        pair = frozenset((frm, to))
        if pair in seen:
            errs.append(f"{where}: {frm} and {to} are already joined by disagrees_with ({seen[pair]}); the edge is symmetric, "
                        f"one per pair")
        seen.setdefault(pair, where)
    return errs


def check_sequences(entities: dict[str, dict], broader: list[tuple[str, int, str, str, dict]],
                    scope: list[tuple[str, int, str, str, dict]], supports: list[tuple[str, int, str, str, dict]],
                    follows: list[tuple[str, int, str, str, dict]],
                    disagree: list[tuple[str, int, str, str, dict]]) -> list[str]:
    """A sequence (spec §5 `follows`): [later, follows, earlier], the later recommendation's step taken because of how
    the earlier one's measure went. Three facts across files, none a clinical reading. (a) One source: some source has
    claims supporting both statements, read off their `supports` edges, since a chain never runs across guidelines;
    a statement no claim supports has no source and joins none. (b) Population: a step the outcome of another
    triggers is never for a wider group than that one, so the later statement's `population` never lies strictly
    above the earlier's along `broader` and `in_scope_of`, the edges a view climbs to its root; the same population or
    a narrower one passes, an unrelated one too, the pool stating no relation to check, and a statement without one
    is not compared. (c) Cycles: the `follows` edges whose
    `trigger` is neither `reevaluation` nor `target_reached` form no cycle, by the one cycle check `broader` uses; a
    loop through a re-evaluation or a reached target is one the guideline may run, and stays allowed. So is a loop
    through an edge whose two statements are supported by claims that `disagrees_with` joins: where the source states
    the order of two recommendations both ways, each printing is shown and none chosen (spec §5, §5.1 D), so the
    check never makes a linking pass drop one. That
    `transition` and `trigger` are present, closed and on `follows` alone is the schema's; that the page bears them,
    and the edge at all, is the judge's (spec §8.1). Nothing here relates the edge to the later statement's
    `condition`, which the edge never writes (spec §5.1 N3). No trigger beyond the two that close a loop, no
    population and no guideline is named here."""
    errs: list[str] = []
    source_of = lambda cid: str((entities.get(cid, {}).get("source") or {}).get("at", "")).split("#")[0]
    sources: dict[str, set[str]] = defaultdict(set)   # statement → the sources of the claims supporting it
    claims: dict[str, set[str]] = defaultdict(set)    # statement → the claims supporting it
    for _, _, claim, statement, _ in supports:
        claims[statement].add(claim)
        if claim in entities:
            sources[statement].add(source_of(claim))
    joined = {frozenset((frm, to)) for _, _, frm, to, _ in disagree}
    disagree_on = lambda a, b: any(frozenset((x, y)) in joined for x in claims[a] for y in claims[b])
    wider: dict[str, list[str]] = defaultdict(list)   # concept → the concepts it is a case of
    for _, _, frm, to, _ in broader + scope:
        wider[frm].append(to)

    def above(concept: str) -> set[str]:
        seen: set[str] = set()
        todo = list(wider.get(concept, []))
        while todo:
            c = todo.pop()
            if c not in seen:
                seen.add(c)
                todo.extend(wider.get(c, []))
        return seen

    population = lambda sid: ((entities.get(sid) or {}).get("slots") or {}).get("population")
    loops = ("reevaluation", "target_reached")
    graph: dict[str, list[str]] = {}
    for rel, i, later, earlier, props in follows:
        where = f"{rel} at {i}"
        if later in entities and earlier in entities and not sources[later] & sources[earlier]:
            errs.append(f"{where}: {later} follows {earlier}, but no one source has claims supporting both "
                        f"({', '.join(sorted(sources[later])) or 'none'} / {', '.join(sorted(sources[earlier])) or 'none'}); "
                        f"a sequence runs within one guideline (spec §5)")
        lp, ep = population(later), population(earlier)
        if lp and ep and lp != ep and lp in above(ep):
            errs.append(f"{where}: {later} follows {earlier}, but its population {lp} lies above the earlier's, {ep}, along "
                        f"broader and in_scope_of; a later step is never for a wider group than the one whose outcome triggers it (spec §5)")
        if props.get("trigger") not in loops and not disagree_on(later, earlier):
            graph.setdefault(later, []).append(earlier)
    for cycle in cycles(graph):
        errs.append(f"follows edges form a cycle with no trigger of {' or '.join(loops)}: {' -> '.join(cycle)}; only a "
                    f"re-evaluation or a reached target closes a loop, or the source stating an order both ways, its "
                    f"claims joined by disagrees_with (spec §5)")
    return errs


def check_grading(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """A claim's grade, verb, direction, basis and consensus in its source's grading scheme (spec §3.1, §6.5). A source
    declares the scheme as data, quoted from its own pages; the schema enumerates none of its words, so this is where a
    claim's values are held to them. `grade`, `basis` and `consensus` are its own source's; `direction` is the one its
    grade fixes, where the scheme makes the grade one for or one against; `verb` may be another guideline's wording —
    recorded wherever a declared scheme defines it, read in its own source's scheme first, otherwise in the schemes
    that define it, which must read it alike, or its direction would depend on which guideline one asked. A printed
    share carries its class where the source classes shares, and lies within the class's bounds where the scheme
    reads them as numbers. Within a scheme, each grade, basis and class is listed once; a wording is listed once, or
    under grades that each fix another direction and read it alike (open or not, one negated form), so that a
    sentence's wording and direction name its grade. Every word of a grade, wording, negated form, basis, class name
    and bounds lies, as a whole word, in one of the quotes that give it — quotes from the source itself — so that the
    words are the source's; a token of no word character, a symbol, lies there as a whole token, so that a symbol is
    never found inside a longer run of symbols; a form marked `modelling` is not read against quotes. That grade and
    verb agree is not checked: which grade a sentence carries is the rule of §3.1 and §5.1. No grade, verb, basis,
    class or scheme of any guideline is named here."""
    errs: list[str] = []
    source_of = lambda at: str(at).split("#")[0]
    schemes: dict[str, dict] = {}
    readings: dict[str, dict[str, tuple]] = {}   # a wording → {source: (open, negated_open, negated)}
    for sid, src in sorted(entities.items()):
        if src.get("type") != "source" or not isinstance(src.get("grading_scheme"), dict):
            continue
        rel, scheme = ids[sid], src["grading_scheme"]
        grades = [g for g in scheme.get("grades") or [] if isinstance(g, dict)]
        wordings = [w for w in scheme.get("wordings") or [] if isinstance(w, dict)]   # a scheme of wordings only (spec §5.2)
        bases = [b for b in scheme.get("bases") or [] if isinstance(b, dict)]
        classes = [c for c in scheme.get("consensus") or [] if isinstance(c, dict)]
        schemes[sid] = {"grades": [g.get("grade") for g in grades], "verbs": {g["verb"] for g in grades + wordings if "verb" in g},
                        "bases": [b.get("basis") for b in bases], "classes": {c.get("class"): c for c in classes},
                        "fixed": {g["grade"]: g["direction"] for g in grades
                                  if isinstance(g.get("grade"), str) and g.get("direction") in ("for", "against")}}
        for field, entries, what in (("grade", grades, "grade"), ("verb", wordings, "wording"), ("basis", bases, "basis"),
                                     ("class", classes, "consensus class")):
            values = [e[field] for e in entries if field in e]
            for value in sorted({v for v in values if values.count(v) > 1}, key=str):
                errs.append(f"{rel}: the grading scheme lists the {what} {value!r} more than once")
        for verb in sorted({g["verb"] for g in grades if isinstance(g.get("verb"), str)}):
            under = [g for g in grades if g.get("verb") == verb]
            if len(under) < 2:
                continue
            names = ", ".join(repr(g.get("grade")) for g in under)
            fixed = [g.get("direction") for g in under]
            if None in fixed or len(set(fixed)) < len(fixed):
                errs.append(f"{rel}: the grading scheme lists the wording {verb!r} under the grades {names}, which do not "
                            f"each fix another direction; a wording stands under several grades only where its direction "
                            f"tells them apart")
            if len({(bool(g.get("open")), g.get("negated")) for g in under}) > 1:
                errs.append(f"{rel}: the grading scheme reads the wording {verb!r} differently under the grades {names} "
                            f"(open or not, or another negated form)")
        for entry, fields in ([(g, ("grade", "verb", "negated")) for g in grades] + [(w, ("verb", "negated")) for w in wordings]
                              + [(b, ("basis",)) for b in bases] + [(c, ("name", "bounds")) for c in classes]):
            name = entry.get("grade", entry.get("basis", entry.get("class", entry.get("verb"))))
            quoted = as_refs(entry.get("source")) + [r for v in (entry.get("provenance") or {}).values() for r in as_refs(v)]
            for other in sorted({source_of(r.get("at", "")) for r in quoted} - {sid}):
                errs.append(f"{rel}: the grading scheme quotes {other} for {name!r}; a scheme is read off its own source")
            for field in fields:
                if field not in entry:
                    continue
                given = (entry.get("provenance") or {}).get(field, entry.get("source"))
                if given == "modelling":
                    continue
                refs = as_refs(given)
                missing = [w for w in str(entry[field]).split() if not any(printed(w, r.get("quote")) for r in refs)]
                if missing:
                    errs.append(f"{rel}: the {field} {entry[field]!r} of {name!r} in the grading scheme prints "
                                f"{', '.join(map(repr, missing))}, which none of its quotes contains as a word")
        for g in grades + wordings:
            if "verb" in g:
                readings.setdefault(g["verb"], {})[sid] = (bool(g.get("open")), bool(g.get("negated_open")), g.get("negated"))
    for cid, claim in sorted(entities.items()):
        if claim.get("type") != "claim":
            continue
        rel, own = ids[cid], source_of((claim.get("source") or {}).get("at", ""))
        scheme = schemes.get(own)
        fixed = scheme["fixed"].get(claim.get("grade")) if scheme and isinstance(claim.get("grade"), str) else None
        if fixed and "direction" in claim and claim["direction"] != fixed:
            errs.append(f"{rel}: {cid} has grade {claim['grade']!r}, which fixes the direction {fixed!r} in the grading "
                        f"scheme of {own}, and direction {claim['direction']!r}")
        for field, listed in (("grade", "grades"), ("basis", "bases"), ("consensus", "classes")):
            if field not in claim:
                continue
            if scheme is None:
                errs.append(f"{rel}: {cid} carries {field} {claim[field]!r}, but {own} declares no grading scheme to read it in")
            elif claim[field] not in scheme[listed]:
                errs.append(f"{rel}: {cid} has {field} {claim[field]!r}, which the grading scheme of {own} does not list "
                            f"({', '.join(map(str, scheme[listed])) or 'none'})")
        if "verb" in claim and not (scheme and claim["verb"] in scheme["verbs"]):
            others = readings.get(claim["verb"], {})
            if not others:
                errs.append(f"{rel}: {cid} has verb {claim['verb']!r}, which no declared grading scheme defines")
            elif len(set(others.values())) > 1:
                errs.append(f"{rel}: {cid} has verb {claim['verb']!r}, which {own} does not define and the grading schemes of "
                            f"{', '.join(sorted(others))} read differently (open or not, or another negated form); "
                            f"its reading would depend on which guideline one asked")
        if "consensus_share" in claim:
            number = re.search(r"\d+(?:[.,]\d+)?", str(claim["consensus_share"]))
            cls = (scheme or {}).get("classes", {}).get(claim.get("consensus"))
            if not number:
                errs.append(f"{rel}: {cid} has consensus_share {claim['consensus_share']!r}, which prints no number")
            elif scheme and scheme["classes"] and "consensus" not in claim:
                errs.append(f"{rel}: {cid} prints a share, and the grading scheme of {own} classes shares; carry its class as `consensus` beside it")
            elif cls:
                share = float(number.group().replace(",", "."))
                outside = [f"{k} {cls[k]}" for k, fits in (("above", lambda b: share > b), ("at_least", lambda b: share >= b),
                                                           ("at_most", lambda b: share <= b), ("below", lambda b: share < b))
                           if isinstance(cls.get(k), (int, float)) and not fits(cls[k])]
                if outside:
                    errs.append(f"{rel}: {cid} prints the share {claim['consensus_share']!r}, outside the bounds of "
                                f"{claim['consensus']!r} in the grading scheme of {own} ({', '.join(outside)})")
    return errs


def check_version_and_date(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """A source's version and the date it prints for it (spec §6.1). The schema holds the shape — the version is
    text, the date ISO 8601 at a year's, a month's or a day's precision, each with its quotes, or, where the source
    prints it two ways or more, a list of its printings, each with its own — and this checks what it cannot: that a
    date is one the calendar has at that precision, and that every word of a version lies, as a whole word, in one of
    the quotes that give it, as a grading scheme's words do (check_grading), quotes from the source itself. A printing
    is held to its own quotes, never to another's, since one label can lie inside another ("1" in "Version 1.1"). A
    field printed several ways lists each printing once — one value printed in several places is one printing with a
    quote for each — and in the order of the pages that first print them, so that the first is first by its page, not
    chosen; within one page, which comes first is the reading's. A date is not held to its quotes: reading "November
    2023" or "30.04.2025" as ISO is a reading for review, and no month name of any language enters this file."""
    errs: list[str] = []
    for sid, src in sorted(entities.items()):
        if src.get("type") != "source":
            continue
        rel, given = ids[sid], src.get("provenance") or {}
        printings = {field: printings_of(src, field) for field in ("version", "date")}
        quoted = [r for refs in given.values() for r in as_refs(refs)] + \
                 [r for field in printings.values() for _, refs in field for r in refs]
        for other in sorted({str(r.get("at", "")).split("#")[0] for r in quoted} - {sid}):
            errs.append(f"{rel}: the version or date of {sid} is quoted from {other}; a source's version and date are read off the source itself")
        for date, _ in printings["date"]:
            if isinstance(date, str) and re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", date):
                year, month, day = (list(map(int, date.split("-"))) + [1, 1])[:3]
                try:
                    datetime.date(year, month, day)
                except ValueError:
                    errs.append(f"{rel}: the date {date!r} is no calendar date at the precision it is recorded")
        for version, refs in printings["version"]:
            missing = [w for w in str(version).split() if not any(printed(w, r.get("quote")) for r in refs)]
            if refs and missing:
                errs.append(f"{rel}: the version {version!r} prints {', '.join(map(repr, missing))}, "
                            f"which none of its quotes contains as a word")
        for field, listed in printings.items():
            if not isinstance(src.get(field), list):
                continue
            values = [v for v, _ in listed]
            for twice in sorted({v for v in values if values.count(v) > 1}, key=str):
                errs.append(f"{rel}: the {field} {twice!r} is listed as more than one printing; one {field} printed in "
                            f"several places is one printing with a quote for each (spec §6.1)")
            firsts = []   # each printing with the first page its quotes name; one quoted on no page is not ordered
            for value, refs in listed:
                pages = [n for n in map(page_of, refs) if n]
                if pages:
                    firsts.append((value, min(pages)))
            for (a, pa), (b, pb) in zip(firsts, firsts[1:]):
                if pb < pa:
                    errs.append(f"{rel}: the {field} printing {b!r} (first printed on page {pb}) is listed after {a!r} "
                                f"(page {pa}); the printings stand in the order of the pages that first print them, "
                                f"none chosen by its place (spec §6.1)")
    return errs


def printings_of(src: dict, field: str) -> list[tuple[object, list[dict]]]:
    """A source's `version` or `date` as its printings, each (value, its quotes): one printing, quoted under
    `provenance`, where the source prints the field one way; each listed printing with its own `source` where it
    prints it two ways or more; none where it records none."""
    value = src.get(field)
    if isinstance(value, list):
        return [(p.get(field), as_refs(p.get("source"))) for p in value if isinstance(p, dict)]
    if value is None:
        return []
    return [(value, as_refs((src.get("provenance") or {}).get(field)))]


def page_of(ref: dict) -> int | None:
    """The physical page a reference's locator names (`#page=N`), or None where it names none."""
    m = re.search(r"#page=(\d+)$", str(ref.get("at", "")))
    return int(m.group(1)) if m else None


def check_evidence(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """A claim's evidence entries (spec §3.1): one per row of the box's evidence block, and per endpoint where a row
    names several, keyed by its endpoint (`outcome`) and, where the row names anything else, by its printed `key`. The
    schema cannot see a concept's facet, so this is where an `outcome` is held to be an endpoint — a concept of facet
    `outcome` — and a row keyed by a component, a subgroup, an arm, a comparator, a device or a regimen cannot pass that
    key off as one. That no two entries are alike is the schema's (`uniqueItems`); the key is what keeps rows apart
    that would otherwise be one entry. That an entry states an outcome, a value or a note, and a system wherever it
    states an outcome or a value, is the schema's too. And each entry has its quote: the provenance of `evidence` (the
    claim's `source` where it gives none) holds at least as many quotes as there are entries, quote i being entry i's;
    the lines a box prints once for its rows (the method line, the notation line, the heading) follow them, so there
    may be more, and which line a quote is stays the judge's reading. No system, value, note or kind of row is named
    here."""
    errs: list[str] = []
    for cid, claim in sorted(entities.items()):
        if claim.get("type") != "claim" or not isinstance(claim.get("evidence"), list):
            continue
        for i, entry in enumerate(claim["evidence"]):
            outcome = entry.get("outcome") if isinstance(entry, dict) else None
            concept = entities.get(outcome) if isinstance(outcome, str) else None
            if concept is not None and concept.get("facet") != "outcome":
                errs.append(f"{ids[cid]}: {cid} evidence {i}: {outcome} is no endpoint (facet {concept.get('facet') or 'none'}); "
                            f"a row naming a component, a subgroup, an arm, a comparator, a device or a regimen records it as "
                            f"its printed `key`, its endpoint as `outcome`")
        given = (claim.get("provenance") or {}).get("evidence", claim.get("source"))
        quotes = 1 if isinstance(given, dict) else len(given) if isinstance(given, list) else 0
        if quotes < len(claim["evidence"]):
            errs.append(f"{ids[cid]}: {cid} has {len(claim['evidence'])} evidence entries and {quotes} evidence quote(s); "
                        f"each entry has its quote, in the entries' order — the line that prints its key or endpoint, "
                        f"or the rating's own line where the row prints neither")
    return errs


def check_rating_systems(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """The rating systems a source declares (spec §3.1): the systems its evidence rows are rated in, each by its slug
    and its name as the source prints it, quoted from the source's own line that prints the name. A declaration is
    read off its own source, as a grading scheme is: its quotes are the source's pages, every word of the name lies
    as a whole word in one of them, and a slug is declared once per source. An evidence entry's `system` is one its
    claim's own source declares; an entry without a `system` is not checked. No system, slug or name of any
    guideline is named here, and nothing is mapped between systems."""
    errs: list[str] = []
    source_of = lambda at: str(at).split("#")[0]
    as_refs = lambda refs: [refs] if isinstance(refs, dict) else [r for r in refs or [] if isinstance(r, dict)] if isinstance(refs, list) else []
    printed = lambda word, quote: re.search(rf"(?<!\w){re.escape(word)}(?!\w)", str(quote)) is not None
    declared: dict[str, set] = {}
    for sid, src in sorted(entities.items()):
        if src.get("type") != "source" or not isinstance(src.get("rating_systems"), list):
            continue
        rel = ids[sid]
        systems = [r for r in src["rating_systems"] if isinstance(r, dict)]
        slugs = [r.get("system") for r in systems]
        declared[sid] = set(slugs)
        for slug in sorted({s for s in slugs if slugs.count(s) > 1}, key=str):
            errs.append(f"{rel}: the rating systems declare {slug!r} more than once")
        for r in systems:
            refs = as_refs(r.get("source"))
            for other in sorted({source_of(q.get("at", "")) for q in refs} - {sid}):
                errs.append(f"{rel}: the rating system {r.get('system')!r} quotes {other}; a declaration is read off its own source")
            missing = [w for w in str(r.get("name", "")).split() if not any(printed(w, q.get("quote")) for q in refs)]
            if missing:
                errs.append(f"{rel}: the name {r.get('name')!r} of the rating system {r.get('system')!r} prints "
                            f"{', '.join(map(repr, missing))}, which none of its quotes contains as a word")
    for cid, claim in sorted(entities.items()):
        if claim.get("type") != "claim" or not isinstance(claim.get("evidence"), list):
            continue
        own = source_of((claim.get("source") or {}).get("at", ""))
        for i, entry in enumerate(claim["evidence"]):
            if not isinstance(entry, dict) or "system" not in entry:
                continue
            if entry["system"] not in declared.get(own, set()):
                has = ", ".join(sorted(map(str, declared[own]))) if own in declared else "none"
                errs.append(f"{ids[cid]}: {cid} evidence {i} names the system {entry['system']!r}, which {own} does not "
                            f"declare in its `rating_systems` ({has})")
    return errs


# what a guideline's box prints and a trial protocol does not (spec §5.2): no grades, no votes, no numbered boxes, no
# rating of evidence. A source's kind is schema vocabulary, so this names no source
PROTOCOL_KIND = "studienprotokoll"
PROTOCOL_ABSENT = ("grade", "basis", "consensus", "consensus_share", "recommendation_no", "evidence")


def check_protocols(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """A trial protocol's claims (spec §5.2): a protocol has no boxes, grades or votes, and rates no evidence, so a claim
    of a source of kind `studienprotokoll` carries none of PROTOCOL_ABSENT — its strength is its `verb` as printed,
    read in its source's scheme of wordings, and its `direction`. The schema cannot see a claim's source, so this is
    where it is held; that the source declares no rating systems and a scheme of wordings only is the schema's."""
    errs: list[str] = []
    kind_of = {sid: e.get("kind") for sid, e in entities.items() if e.get("type") == "source"}
    for cid, claim in sorted(entities.items()):
        if claim.get("type") != "claim":
            continue
        own = str((claim.get("source") or {}).get("at", "")).split("#")[0]
        if kind_of.get(own) != PROTOCOL_KIND:
            continue
        for field in PROTOCOL_ABSENT:
            if field in claim:
                errs.append(f"{ids[cid]}: {cid} carries {field}, and {own} is a trial protocol ({PROTOCOL_KIND}), which prints "
                            f"no grades, votes or numbered boxes and rates no evidence; its strength is the verb as printed "
                            f"(spec §5.2)")
    return errs


DIGITS = re.compile(r"\d+(?:[.,]\d+)?")   # a number printed in digits, with a decimal mark ("4", "1,5"); "4-8" is two


def check_timing(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """A claim's time rule (spec §3.1 `timing`, §5.2): each part as printed, read off the claim's passage like a
    threshold. A part's `printed` words and its `applies_if` lie whole in the claim's own quote, which is where the
    part is printed; its `anchor` lies there as well, or — printed earlier in the sentence or in another clause — in
    a quote of the claim's `provenance.timing`, from the claim's own source, with a `rationale`, the reading being
    modelling. Where a part prints numbers in digits, the numbers it parses are exactly those, in any order; a part
    that prints its number in words ("six weeks") is read by the judge, so no number word of any language and no unit
    word is named here. Whitespace is compared as one space, as a quote reads a line break."""
    def flat(text) -> str:
        return " ".join(str(text or "").split())

    errs: list[str] = []
    for cid, claim in sorted(entities.items()):
        if claim.get("type") != "claim" or not isinstance(claim.get("timing"), list):
            continue
        rel, own = ids[cid], claim.get("source") or {}
        own_source = str(own.get("at", "")).split("#")[0]
        own_quote = flat(bundle.printed_at(own)) if own else ""
        given = as_refs((claim.get("provenance") or {}).get("timing"))
        for other in sorted({str(r.get("at", "")).split("#")[0] for r in given} - {own_source}):
            errs.append(f"{rel}: the time rule of {cid} is quoted from {other}; a claim's time rule is read off its own "
                        f"source ({own_source})")
        elsewhere = [flat(r.get("quote")) for r in given]
        for i, part in enumerate(p for p in claim["timing"] if isinstance(p, dict)):
            for field in ("printed", "applies_if"):
                if field in part and not printed(flat(part[field]), own_quote):
                    errs.append(f"{rel}: {cid} timing {i}: its {field} {part[field]!r} does not lie, as whole words, in the "
                                f"claim's quote; a part of a time rule is printed where its claim is")
            if "anchor" in part:
                anchor = flat(part["anchor"])
                if not printed(anchor, own_quote):
                    if not any(printed(anchor, q) for q in elsewhere):
                        errs.append(f"{rel}: {cid} timing {i}: its anchor {part['anchor']!r} lies neither in the claim's "
                                    f"quote nor in a quote of its provenance.timing; an anchor is named as printed")
                    elif "rationale" not in part:
                        errs.append(f"{rel}: {cid} timing {i}: its anchor {part['anchor']!r} is printed outside the "
                                    f"claim's quote, so the part says in `rationale` how it is read to count from it")
            shown = sorted(float(n.replace(",", ".")) for n in DIGITS.findall(flat(part.get("printed"))))
            parsed = sorted(float(n) for n in ([part.get("value")] + list(part.get("values") or [])
                                               + [part.get("lower"), part.get("upper")])
                            if isinstance(n, (int, float)) and not isinstance(n, bool))
            if shown and shown != parsed:
                errs.append(f"{rel}: {cid} timing {i}: {part.get('printed')!r} prints "
                            f"{', '.join(f'{n:g}' for n in shown)}, and the part parses "
                            f"{', '.join(f'{n:g}' for n in parsed) or 'none'}; the numbers parsed are the ones printed")
    return errs


def check_register_numbers(ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """A source's register numbers (spec §6.1): each the register's name and the number as the source prints them, so
    every word of both lies, as a whole word, in one of the entry's quotes, and the quotes are the source's own — as a
    version's words lie in its quotes (check_version_and_date). Nothing is parsed out of a number and no register is
    named here."""
    errs: list[str] = []
    for sid, src in sorted(entities.items()):
        if src.get("type") != "source" or not isinstance(src.get("register_numbers"), list):
            continue
        rel = ids[sid]
        for entry in (e for e in src["register_numbers"] if isinstance(e, dict)):
            refs = as_refs(entry.get("source"))
            for other in sorted({str(r.get("at", "")).split("#")[0] for r in refs} - {sid}):
                errs.append(f"{rel}: the register number {entry.get('number')!r} is quoted from {other}; a source's register "
                            f"numbers are read off the source itself")
            for field in ("register", "number"):
                missing = [w for w in str(entry.get(field, "")).split() if not any(printed(w, r.get("quote")) for r in refs)]
                if missing:
                    errs.append(f"{rel}: the {field} {entry.get(field)!r} of a register number prints "
                                f"{', '.join(map(repr, missing))}, which none of its quotes contains as a word")
    return errs


def check_scope_views(schema: dict, ids: dict[str, str], entities: dict[str, dict]) -> list[str]:
    """Rules (1) and (2) of the scope tree (spec §4), for each view that declares `scope_root`:
    its `anchor_slot` is one of the statement's own slots, read from the schema, so no slot is
    named here; every member statement fills it with exactly one concept; the first entry of its
    `group_by` is a hierarchy axis over that slot, asserted for the view — the axis that draws the
    scope tree (spec §4.1 "4. Shown") —, and every anchor reaches the `scope_root` along that axis's
    placements. That each placement is an edge of the pool check_axes has said. Members are the
    build's (`members_of`), one membership computation for the validator, the tool and the site."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build import Pool, asserted_for, fillers, members_of, places   # noqa: E402 — imported only when a view declares a scope tree
    errs: list[str] = []
    core = list(schema["$defs"]["statement"]["properties"]["slots"]["properties"])
    pool = Pool(schema)
    for vid, view in sorted(entities.items()):
        if view.get("type") != "view" or "scope_root" not in view:
            continue
        rel, slot, root = ids[vid], view.get("anchor_slot"), view["scope_root"]
        if slot not in core:
            errs.append(f"{rel}: anchor_slot {slot!r} is not one of the statement's own slots ({', '.join(core)})")
            continue
        first = pool.entities.get(((view.get("group_by") or [None])[0]) or "")
        if not (first and first.get("carrier") == "hierarchy" and first.get("slot") == slot and asserted_for(first, vid)):
            errs.append(f"{rel}: declares scope_root, so the first entry of its group_by must be a hierarchy axis over "
                        f"{slot!r} asserted for {vid} — the axis that draws its scope tree (spec §4.1)")
            continue
        up = {c: places(v) for c, v in (first.get("placements") or {}).items()}
        try:
            members = members_of(view, pool)
        except SystemExit as exc:
            errs.append(f"{rel}: its scope tree cannot be checked: {exc}")
            continue
        reaches: dict[str, bool] = {}
        def reach(cid: str) -> bool:
            if cid not in reaches:
                seen, queue = {cid}, [cid]
                while queue and root not in seen:
                    for nxt in up.get(queue.pop(), []):
                        if nxt not in seen:
                            seen.add(nxt); queue.append(nxt)
                reaches[cid] = root in seen
            return reaches[cid]
        for sid, st in sorted(members.items()):
            if st.get("type") != "statement":
                continue
            anchors = fillers(st, slot)
            if len(anchors) != 1:
                errs.append(f"{ids[sid]}: statement {sid} has {len(anchors)} concepts in {slot!r}, the anchor slot of {vid}; it needs exactly one")
            elif not reach(anchors[0]):
                errs.append(f"{ids[sid]}: the anchor {anchors[0]} of {sid} does not reach {root}, the scope_root of {vid}, along the placements of {first['id']}")
    return errs


def cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    """Every elementary cycle reachable in a directed graph, each reported once from its first node."""
    found: list[list[str]] = []
    state: dict[str, int] = {}          # 1 on the current path, 2 finished
    path: list[str] = []
    def visit(node: str) -> None:
        state[node] = 1
        path.append(node)
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                found.append(path[path.index(nxt):] + [nxt])
            elif nxt not in state:
                visit(nxt)
        path.pop()
        state[node] = 2
    for start in sorted(graph):
        if start not in state:
            visit(start)
    return found


def check_quote_form(docs) -> list[str]:
    """What a quote's own text shows of spec §6.2, without its page. A quote that ends in a hyphen after a letter or
    a digit stops inside a word — a line-end hyphen it did not join, or a compound it broke off ("Vasop-",
    "Povidon-"); every other cut needs the page and is --verify-quotes' (`locate`). And a quote holds no ASCII double
    quote: the link into the source carries the quote as its search (`#search=<quote>&phrase=true`), and pdf.js
    removes every `"` from that search before it looks, so a quote holding one is never found. Typographic quotation
    marks („ “ ” « ») are no such character and stay."""
    errs: list[str] = []
    for rel, doc, _ in docs:
        for path, value in walk(doc):
            if not (isinstance(value, dict) and "at" in value and isinstance(value.get("quote"), str)):
                continue
            where, quote = f"{rel} at {'/'.join(map(str, path))}", value["quote"]
            if re.search(r"[^\W_]-$", quote):
                errs.append(f"{where}: quote ends inside a word, in a hyphen ({quote!r}); "
                            f"a quote ends on a whole word, across the line where the word goes on")
            if '"' in quote:
                errs.append(f"{where}: quote holds an ASCII double quote ({quote!r}), which pdf.js strips from the "
                            f"link's search, so the link would not find it; cut the quote beside it (spec §6.2)")
    return errs


def verify_quotes(docs, sources: dict[str, dict], cache: Path) -> tuple[list[str], list[str]]:
    """Every quote against its page (spec §6.2): errors, and notices of quotes other than a claim's that recur there."""
    errors: list[str] = []
    notices: list[str] = []
    pdfs: dict[str, Path | None] = {}
    pages: dict[tuple[str, int], str] = {}

    def pdf_for(source_id: str) -> Path | None:
        if source_id in pdfs:
            return pdfs[source_id]
        ent = sources[source_id]
        expected = ent["content_hash"].split(":", 1)[1]
        cache.mkdir(parents=True, exist_ok=True)
        target = cache / f"{expected}.pdf"
        try:
            if not target.exists():
                with urllib.request.urlopen(ent["url"], timeout=120) as resp:
                    target.write_bytes(resp.read())
            if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
                target.unlink()
                raise ValueError("content_hash mismatch")
        except Exception as exc:  # noqa: BLE001 — reported, not raised
            errors.append(f"{source_id}: cannot verify quotes: {exc}")
            target = None
        pdfs[source_id] = target
        return target

    def page_text(source_id: str, page: int) -> str | None:
        """The page's reading (`page_reading`) of its `pdftotext -layout` text."""
        pdf = pdf_for(source_id)
        if pdf is None:
            return None
        if (source_id, page) not in pages:
            out = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(pdf), "-"],
                                 capture_output=True, text=True, check=False)
            pages[(source_id, page)] = page_reading(out.stdout)
        return pages[(source_id, page)]

    ruled: dict[tuple[str, int], tuple] = {}   # a page's words and its ruled tables (tools/tables.py)

    def cell_error(ref: dict) -> str | None:
        """What is wrong with a reference to a table's cell (spec §6.2), read from the page's geometry."""
        source_id, _, page = str(ref["at"]).partition("#page=")
        pdf = pdf_for(source_id) if source_id in sources else None
        if pdf is None:
            return None   # an unknown source, or one that cannot be read, is reported once elsewhere
        key = (source_id, int(page))
        if key not in ruled:
            words = tables.page_words(pdf, key[1])
            ruled[key] = words, tables.page_tables(words, *tables.page_rules(pdf, key[1]))
        return tables.check_cell(ref, *ruled[key], reads)

    for rel, doc, _ in docs:
        if doc.get("type") == "claim" and bundle.is_cell(doc.get("source")):
            wrong = cell_error(doc["source"])
            if wrong:
                errors.append(f"{rel} at source: {wrong} (page {str(doc['source']['at']).partition('=')[2]}, spec §6.2)")
        for path, value in walk(doc):
            if not (isinstance(value, dict) and "at" in value and "quote" in value):
                continue
            m = re.match(r"^(sources/[^#]+)(?:#page=(\d+))?$", str(value["at"]))
            if not m or m.group(1) not in sources:
                continue
            where = f"{rel} at {'/'.join(map(str, path))}"
            if not m.group(2):
                errors.append(f"{where}: locator has no #page=N, quote cannot be verified")
                continue
            text = page_text(m.group(1), int(m.group(2)))
            found = locate(str(value["quote"]), text) if text is not None else "whole"
            if found == "missing":
                errors.append(f"{where}: quote not found on page {m.group(2)}: {value['quote']!r}")
                continue
            elif found != "whole":
                errors.append(f"{where}: quote {found}s inside a word on page {m.group(2)}: {value['quote']!r}; "
                              f"a quote is whole words, across the line where a word goes on (spec §6.2)")
            n = places(str(value["quote"]), text) if text is not None else 1
            if n > 1:
                owner = doc
                for key in path[:-1]:
                    owner = owner[key]
                if path and path[-1] == "source" and isinstance(owner, dict) and owner.get("type") == "claim":
                    errors.append(f"{where}: the quote of {owner.get('id')} lies {n} times on page {m.group(2)}: "
                                  f"{value['quote']!r}; a claim's quote lies once on its page, lengthened until it is "
                                  f"unique, since the link lands on the first and the id hashes the quote (spec §6.2)")
                else:
                    notices.append(f"{where}: quote lies {n} times on page {m.group(2)}: {value['quote']!r}")
    return errors, notices


BREAK = "\x00"   # in a page's reading: a line break after a hyphen, which a quote may read three ways (quote_pattern)


def page_reading(text: str) -> str:
    """A page's `pdftotext -layout` text as a quote reads it (spec §6.2): its lines run on in columns. Each line is
    cut into pieces where its columns part, so that the columns of a box or a table stay apart, and a line set in
    justified type stays one piece inside its column (`line_pieces`). A piece runs on to the first later line with
    text under it, when that text starts in the piece's column or lies within its width (a centred line); otherwise
    it ends there. A line break reads as a space, except after a hyphen, where it is marked: whether that hyphen
    breaks a word or belongs to it is a reading of the page, which the quote states (`quote_pattern`). Every run of
    pieces is one line of the result, so a quote never crosses from one into the next, and every piece lies in
    exactly one run: a quote on one line of the text, inside one column, lies in the reading too. No column, word or
    hyphen of any source is named here."""
    lines = text.replace("\f", "").split("\n")
    pieces = line_pieces(lines)
    after: dict[tuple[int, int], tuple[int, int]] = {}
    for i, row in enumerate(pieces):
        for k, (start, end, _) in enumerate(row):
            for j in range(i + 1, len(pieces)):
                under = [(p, n) for n, p in enumerate(pieces[j]) if p[0] < end and p[1] > start]
                if under:
                    (s, e, _), n = min(under)
                    if s == start or (s > start and e <= end):
                        after[(i, k)] = (j, n)
                    break
    continued = set(after.values())
    runs = []
    for i, row in enumerate(pieces):
        for k in range(len(row)):
            if (i, k) in continued:
                continue
            run, node = row[k][2], after.get((i, k))
            while node is not None:
                run += (BREAK if run.endswith("-") else " ") + pieces[node[0]][node[1]][2]
                node = after.get(node)
            runs.append(run)
    return "\n".join(runs)


def line_pieces(lines: list[str]) -> list[list[tuple[int, int, str]]]:
    """Each line's pieces as a quote reads them (spec §6.2): (start column, end column, text). A line is cut at runs
    of two or more spaces, where the columns of a box or a table part; a line set in justified type has such runs
    between its words as well. So two neighbouring pieces of a line are one, read with one space between them, where
    the gap between them lies inside one column of its block (the lines between two blank lines): another line of
    the block runs across the whole gap, and no other line of the block starts a piece inside it, up to where the
    second piece starts. Both are read off the lines as cut, before any is joined. Neither alone tells a column: a
    table whose rows stand apart by blank lines has no other row in a row's block to start the next column, and a
    heading set in one block with a box runs across the gutter beside the box's labels."""
    cut = [[(m.start(), m.end()) for m in re.finditer(r"\S+(?: \S+)*", line)] for line in lines]
    block, b = [], 0
    for row in cut:
        b += not row
        block.append(b)
    pieces = []
    for i, row in enumerate(cut):
        others = [p for j, other in enumerate(cut) if j != i and block[j] == block[i] for p in other]
        groups: list[list[tuple[int, int]]] = []
        for s, e in row:
            if groups:
                end = groups[-1][-1][1]
                if (any(os <= end and oe >= s for os, oe in others)
                        and not any(end < os <= s for os, _ in others)):
                    groups[-1].append((s, e))
                    continue
            groups.append([(s, e)])
        pieces.append([(g[0][0], g[-1][1], " ".join(lines[i][s:e] for s, e in g)) for g in groups])
    return pieces


def quote_pattern(quote: str) -> re.Pattern:
    """Where a quote may lie in a page's reading (`page_reading`): its text as printed, a space where the line
    breaks, and at a hyphen that ends a line the reading the quote states — the word joined, the hyphen dropped
    ("Volu-" + "men" → "Volumen"); a compound kept ("Povidon-" + "Iod" → "Povidon-Iod"); or the hyphen before a
    space ("Ein-" + "und" → "Ein- und"). The validator cannot tell these apart, so it accepts each; the match is
    exact otherwise. The pattern is a lookahead, so `finditer` yields every place it lies, overlapping or not."""
    out = []
    for i, ch in enumerate(quote):
        if ch == " ":
            out.append(f"[ {BREAK}]")
            continue
        if i and quote[i - 1] != " ":
            out.append(f"(?:-{BREAK})?")
        out.append(re.escape(ch))
        if ch == "-" and i < len(quote) - 1:
            out.append(f"{BREAK}?")
    return re.compile(f"(?=({''.join(out)}))")


def reads(text: str, reading: str) -> bool:
    """Whether a text is a reading, whole, a line-end hyphen read either way (`quote_pattern`)."""
    m = quote_pattern(text).match(reading)
    return m is not None and m.end(1) == len(reading)


def places(quote: str, reading: str) -> int:
    """How many places of a page the link into the source finds a quote at (spec §6.2). The link's search is pdf.js's
    find (`#search=<quote>&phrase=true`), which ignores case, matches inside a word as well, and lands on the page's
    first match; so the quote's pattern (`quote_pattern`) is matched in the page's reading ignoring case, cut or whole,
    each place counted once where matches overlap, as pdf.js counts them."""
    pattern, count, end = re.compile(quote_pattern(quote).pattern, re.IGNORECASE), 0, -1
    for m in pattern.finditer(reading):
        if m.start(1) >= end:
            count, end = count + 1, m.end(1)
    return count


def locate(quote: str, reading: str) -> str:
    """Whether a quote lies in a page's reading on whole words (spec §6.2): 'whole' where it does somewhere,
    'start' or 'end' where it lies there only cut at that end, 'missing' where it does not lie there at all. A quote
    starts inside a word where the page goes on before it with a letter after a letter, a digit after a digit
    (also across a decimal mark), the head of a compound ("Sepsis-" before "assoziierten"), or a line-end hyphen; it
    ends inside one likewise, and where it ends in a hyphen the line breaks after. A letter beside a digit is a word's
    end, so a reference mark the text glues to a word ("beschrieben263") does not cut it."""
    same = lambda a, b: (a.isalpha() and b.isalpha()) or (a.isdigit() and b.isdigit())
    char = lambda i: reading[i] if 0 <= i < len(reading) else "\n"
    if not quote:
        return "missing"
    first, last, cut = quote[0], quote[-1], ""
    for m in quote_pattern(quote).finditer(reading):
        s, e = m.span(1)
        before, before2, after, after2 = char(s - 1), char(s - 2), char(e), char(e + 1)
        starts = first.isalnum() and (before == BREAK or same(before, first) or (before == "-" and before2.isalnum())
                                      or (first.isdigit() and before in ",." and before2.isdigit()))
        ends = (last == "-" and after == BREAK) or (last.isalnum() and (
            same(last, after) or (after == "-" and (after2.isalnum() or after2 == BREAK))
            or (last.isdigit() and after in ",." and after2.isdigit())))
        if not starts and not ends:
            return "whole"
        cut = cut or ("start" if starts else "end")
    return cut or "missing"


if __name__ == "__main__":
    sys.exit(main())
