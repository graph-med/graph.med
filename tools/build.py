#!/usr/bin/env python3
"""Build the site under site/ from data/ and schema/schema.yaml (docs/publication.md).

    uv run tools/build.py                      # site/ for the domain (base path "/")
    uv run tools/build.py --base /graph.med/   # for graph-med.github.io/graph.med/
    uv run tools/build.py --cname graph.med    # also emit the CNAME file for Pages
    uv run tools/build.py --base /preview/pr12/ --preview 12   # the preview of pull request 12
    uv run tools/build.py --base /graph.med/ --origin https://graph-med.github.io   # a mirror under another host

Every view becomes <view-id>/index.html — one decision tree (which patient group? →
which condition? → recommendation → aim; answers on the edges; laid out left to right
in the browser by dagre) per grouping the view offers — its tree of patient groups
(the first axis of its `group_by`), the chapters of its sources, and each other axis
of its `group_by` (spec §4.1), chosen by a switch on the page —, a chapter tree
that filters it and a search that fades it (both from the sources' outline and the
claims' sections, docs/publication.md §3), with a detail section beside or below it
— plus <view-id>.json; the index is the only page where the views meet, a graph like
theirs — one question, one answer per view, each a box naming its guideline (drawn in the
browser by assets/home.js) — over one entry per view in its sheet: its source's title,
register number and licence line, and what it holds; the about page, about/index.html, reached from a node of the
index under graph.med; every entity becomes
<namespace>/<entity-id>/index.html and <namespace>/<entity-id>.json; the schema is copied to schema/schema.yaml, and beside it
schema/published.yaml, the schema of every JSON file the build writes, which it validates each against as it writes it. For
programs (docs/publication.md §4 "Files for programs"): index.json and llms.txt at the root, and per view a tree file
per grouping (<view-id>/trees/<axis>.json), the view without content (<view-id>/view.json) and a search file
(<view-id>/search.json), none with a claim sentence or a quote. Every
page carries Open Graph and Twitter Card tags with absolute URLs — the origin is https://<cname> when --cname is given, else the site's
domain, and --origin overrides both — and the one committed preview image
(tools/site/static/social-card.png, rendered from logo.svg). Offline, deterministic,
nothing authored.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from functools import cache
from pathlib import Path
from urllib.parse import quote as urlquote, urljoin

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012
from jinja2 import Environment, FileSystemLoader, select_autoescape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bundle import as_tuple, covered, heads, is_cell, quote_of, read, staleness, under   # noqa: E402 — the one reader of the pool's files (ADR-0011)

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "schema.yaml"
PUBLISHED = ROOT / "schema" / "published.yaml"   # the schema of what the build publishes (docs/publication.md §4)
SITE_SRC = Path(__file__).resolve().parent / "site"
REPO = "https://github.com/graph-med/graph.med"
SITE = "https://graph.med"   # the origin of the published site and its previews (docs/publication.md §6)
# the licences as README "License" and ADR-0013 name them: the code's, the database's and its own contents', the
# exclusion of verbatim source passages, and the repository, whose source the AGPL offers to every user of the site
# and the MCP server (§13). The page footer names them; every entity JSON's `meta` and `index.json` carry them as
# `licenses` (docs/publication.md §4), and the MCP server passes them into every result
THIRD_PARTY = ("Verbatim passages from source documents are excluded from the ODbL and the DbCL. The rights remain with "
               "their holders, and each source's own terms are given as its licence line.")
LICENSES = {
    "code": {"id": "AGPL-3.0-or-later", "url": "https://www.gnu.org/licenses/agpl-3.0.html"},
    "data": {"id": "ODbL-1.0", "url": "https://opendatacommons.org/licenses/odbl/1-0/"},
    "contents": {"id": "DbCL-1.0", "url": "https://opendatacommons.org/licenses/dbcl/1-0/"},
    "third_party": THIRD_PARTY,
    "terms": f"{REPO}/blob/main/README.md#license",
    "repository": REPO,
}
CONTRACT = f"{REPO}/blob/main/docs/publication.md#4-entity-pages-and-json"   # where the JSON's keys are described
MCP = "https://mcp.graph.med/mcp"   # the read-only MCP server (docs/publication.md §8), named in llms.txt beside the session tools
REGISTER_FIELDS = ("awmf_register",)   # the schema's register fields of a source, carried by index.json as recorded;
# `register_numbers` (spec §6.1) beside them, each its register's name and the number as printed, without its quotes

CLAIM_EDGES = ("supports", "contests")   # how a claim bears on a statement (spec §5)
STATEMENT_EDGES = ("specializes", "complements", "conflicts")
# a step the outcome of another triggers (spec §5): [later, follows, earlier]. Not an edge of the tree; the card names
# a statement's direct neighbours along it in zone 5's rows before and after, and its JSON carries them as `sequence`
SEQUENCE = "follows"
BODY_TEXT = ("limits", "refines", "supplements")   # zone 6 of the statement card, in order of their effect on the decision
# the kinds of claim that recommend nothing and so carry no grade (spec §3.1): a badge of one names its kind where a
# grade would stand ("Feststellung · Expertenkonsens"), so that it never reads as a grade left empty (badge_of, #384)
UNGRADED_KINDS = ("fact", "criterion", "definition")
# the four glyphs, on the box and in the judgement: ⚖ (U+2696) carries the text variation selector U+FE0E, or several
# platforms draw it from a colour emoji font; ✓ ✗ ∅ need none
DIRECTION_GLYPH = {"für": "✓", "gegen": "✗", "abwägen": "⚖\ufe0e", "Lücke": "∅"}
# A claim's grade, verb and consensus are read in its source's grading scheme (spec §3.1), which the source declares
# as data (`grading_scheme`): the order of the grades, their wordings and negated forms, which wording is an open
# recommendation, the consensus classes. The build names none of them — Pool reads each from the declaration.
# An evidence system's values from high to low (docs/publication.md §3, zone 4), keyed by the `system` a claim's
# `evidence` entry names: read for the range a table of rows is summarised by ("hoch bis sehr niedrig"), and for the
# form a table's one level is named in where every row carries it ("hoch"), and for nothing else — never for a
# comparison, a threshold or a derived value, and a value is never mapped onto another system's. A value is recorded
# as printed (spec §3.1), so it is matched without regard to case — a box's "Moderat" and a method section's
# "moderat" are one level — and the summary line names the level in the form this order holds.
# A system not in the table is a valid state that costs the range, never the build. A display order,
# not a fact about the world, which is why it lives here and not in the schema (WP-0025).
EVIDENCE_SCALES = {"grade": ("hoch", "moderat", "niedrig", "sehr niedrig")}
# An evidence system's name is no display word of the build: the claim's source declares it as printed, beside the
# slug (`rating_systems`, spec §3.1), and Pool reads it from there (system_name()), as it reads the grading scheme.
# The language of a page's own chrome — every word a page adds outside its source's: the legend, the controls, the
# sheet's home, the header and footer, the card, the tree's questions, `<html lang>` — is its graph's language
# (docs/publication.md §3, "Language"): a view's page, and every page and section of one of its entities, speaks the
# language its sources agree on, an entity's own page the entity's `lang`; beneath `en` everything is English, beneath
# `de` everything German (the maintainer, 2026-12-22, #505). PAGE_LANG is the language of the pages above every graph
# — the index's own words, the about page, the inline view — and of a view whose sources agree on no language. The
# words are the view layer's: one table per language under tools/site/words/, read here, handed to every page and
# never copied into assets/; this file holds no word of it. Every word below that is said "in the page language"
# is in lang_now()'s, the language of the page being rendered (speaking()).
PAGE_LANG = "de"
_PAGE_LANG_NOW: ContextVar[str] = ContextVar("page_lang", default=PAGE_LANG)


def lang_now() -> str:
    """The language of the page being rendered: PAGE_LANG outside speaking(), else the one it was given."""
    return _PAGE_LANG_NOW.get()
CARD_SLOTS = ("population", "condition", "action")   # the rows of zone 5 "Gilt für", in order; `outcome` is the dimension the certainty varies along (zone 4), not a row here
# The only words the build adds inside the graph, in the page language (lang_now(); docs/publication.md §3 "Language"):
# the two questions whose answers are the population and condition slots, the question a dimension axis
# adds where it declares none of its own (its short label filled in), the chapter question, the switch's
# entries for the chapters and for the unfolded patient groups of a view with no hierarchy axis first in its
# `group_by`, the one answer for what a grouping cannot place (spec §4.1 "4. Shown"), and the conjunction
# that joins the conditions of one answer, which all hold at once (spec §3.2). Keyed by structural key,
# never by an axis: the build knows no axis by name. They are in the view's language, like the page chrome, and the
# source's labels stand beside them as stored and are never translated (#447, #505). Add a row per page language; a
# page language without one fails the build rather than falling back to another language (the maintainer,
# 2026-12-01, #447).
WORDS = {"de": {"population": "Welche Population?", "condition": "Welche Bedingung?", "section": "Welches Kapitel?",
                "axis": "Welche {label}?", "plain": "Population", "chapter": "Kapitel", "unplaced": "nicht zugeordnet",
                "conjunction": "und"},
         "en": {"population": "Which population?", "condition": "Which condition?", "section": "Which chapter?",
                "axis": "Which {label}?", "plain": "Population", "chapter": "Chapter", "unplaced": "not assigned",
                "conjunction": "and"}}
# the claims an attestation may make (schema `attestation.claim`), in the order a review status names them
REVIEW_CLAIMS = ("expert_reviewed", "validated", "disputed")
CHAPTERS = "section"   # the URL token and grouping id of the built-in chapter grouping (`?by=section`)

# The words of the statement card (docs/publication.md §3 "What the section shows"), and of the detail
# sections of the other entities and the entity page (§4): every visible word of their chrome, in the
# page language (lang_now(), the graph's; #505) — the entity's own words keep theirs —, keyed structurally — the zone, the slot, the entity type, the concept's facet
# and the claim's kind by the schema's own enum values, so that a new value is a missing key and never a
# silent blank. A grade, a consensus class and a share are no keys: their words are the source's, from its
# grading scheme, and the table holds only the frame they stand in (`grade`, `consensus.share`), so that no
# grade stops the build. The values are fixed by the maintainer (WP-0024).
# There is no fallback: a page language that lacks any key of CARD_KEYS fails the build, naming the language
# and the keys (card_words()). A line that counts something
# is a pair, `<key>.one` and `<key>.many`, chosen by the count at render time (card_words(): word(key, count));
# the grammar sits in the pair, never in the code. The summary lines of zone 4's table (`evidence.by_outcome`,
# `evidence.by_key` and their `.one_level.many`, `.no_range.many` and `.partial.many`) have no pair: a table counts
# two rows or more, one row being the one-row line (`evidence.one_row.*`), and a range needs two values, one level
# a value every row carries (evidence_of()). A word the
# source's scheme gives is a placeholder in its frame, never a key: the share of a source that declares no class
# (`consensus.unclassed`), the description in zone 4's expert-consensus line (`evidence.ek_only`).
CARD_KEYS = ("zone.wording", "zone.evidence", "zone.applies", "zone.body_text", "zone.contested.one", "zone.contested.many",
             "zone.citation", "zone.more", "slot.population", "slot.condition", "slot.action", "slot.count", "slot.families",
             # the word joining concepts that hold at once — a statement's conditions, the conditions of a scope path (spec §3.2)
             "conjunction",
             "cite.open", "cite.quote", "cite.cell", "cite.no", "cite.page", "cite.section",
             "grade", "consensus.share",
             # a share the source prints where its scheme declares no class: named, never bare (a bare number does not
             # say what it counts, and "Konsens" alone is a class of other schemes)
             "consensus.unclassed",
             "marker.contested", "body.limits", "body.refines", "body.supplements", "body.empty",
             "evidence.single", "evidence.by_outcome", "evidence.by_outcome.no_range.many", "evidence.by_outcome.partial.many",
             # a table whose rows all carry one value names it, in place of the range (#339)
             "evidence.by_outcome.one_level.many", "evidence.by_key.one_level.many",
             "evidence.ek_only", "evidence.missing", "evidence.table.outcome", "evidence.table.certainty", "evidence.row.missing",
             # a table whose rows carry a printed key (spec §3.1): read by that key, counted in rows, not endpoints
             "evidence.by_key", "evidence.by_key.no_range.many", "evidence.by_key.partial.many", "evidence.table.key",
             # a table of one row is one line: its value, its system and what it rates — its endpoint, its key, or both
             # (docs/publication.md §3, zone 4)
             "evidence.one_row.outcome", "evidence.one_row.key", "evidence.one_row.key_outcome",
             # an entry's note (spec §3.1): words a cell prints instead of a level lead its line in the level's place,
             # never "nicht erfasst"; words beside a value stand after it, in a table in a column of their own
             "evidence.note_row.outcome", "evidence.note_row.key", "evidence.note_row.key_outcome", "evidence.table.note",
             # zone 6 past its first passages, folded; zone 5's row of the statements related to this one (spec §5)
             "body.more.one", "body.more.many", "slot.related",
             "related.specializes.to", "related.specializes.from", "related.complements.to", "related.complements.from",
             "related.conflicts.to", "related.conflicts.from", "related.more.one", "related.more.many",
             # under each related statement, closed: why the two are related — the edge's rationale, generated, and its date
             "related.why", "related.as_of",
             # the detail sections of a concept, a claim and a source, and the entity page (docs/publication.md §3, §4)
             "type.concept", "type.claim", "type.source", "type.axis",
             "facet.procedure", "facet.patient_state", "facet.medication", "facet.intervention", "facet.outcome", "facet.finding", "facet.qualifier",
             "kind.recommendation", "kind.criterion", "kind.definition", "kind.fact", "kind.gap_notice",
             "slot.outcome", "concept.uses", "concept.codes", "claim.statements", "edge.supports", "edge.contests",
             "source.open", "source.claims.one", "source.claims.many", "page.json",
             # what applies generally through a view's scope tree (docs/publication.md §3): on a concept, and on the card
             "concept.general", "scope.general_for.one", "scope.general_for.many", "scope.condition",
             # a derived concept's rule, under its row of zone 5 and on its own page (docs/publication.md §3, §4); its
             # several printings where the source prints the rule differently (spec §5 `defined_by`)
             "derivation.rule", "derivation.rules", "rule.claim", "comparator.between",
             # the other side of a disagreement the source has with itself (spec §5 `disagrees_with`), under a claim
             # wherever the card or a page shows it: a counting pair, one other printing or several
             "disagrees.one", "disagrees.many", "disagrees.differ",
             # the side the source's own precedence clause gives a printing (spec §5.2), and where the clause stands
             "precedence.prevails", "precedence.subordinate", "precedence.clause", "precedence.valid", "precedence.lower", "precedence.exception",
             # a claim whose place reads as printed in error (spec §5.2): the call for expert review, and its reason
             "suspected.head", "suspected.text", "suspected.why",
             # how a rule's parts combine (spec §3.1), by the schema's operators: the word the card says for each
             "op.all_of", "op.any_of", "op.at_least", "op.none_of", "op.not_stated", "op.sum",
             # the line over the rule of a threshold's quantity where that quantity is itself derived (a score under its
             # bound); a sum's points have no word of their own: each part's label prints its row's points cell
             "derivation.quantity.rule", "derivation.quantity.rules",
             # an axis's page (docs/publication.md §4): its carrier, rule and question, its status per view, its placements
             "carrier.dimension", "carrier.hierarchy", "axis.rule", "axis.question", "axis.views", "axis.since",
             "status.proposed", "status.asserted", "status.withdrawn", "axis.placements",
             "placement.broader", "placement.in_scope_of", "placement.none",
             # where a part of a card or an entity's section comes from (docs/publication.md §3 "Where each part comes
             # from"), by the provenance kinds of meta.provenance (§4): generated (`modelling`, `sourced`), or quoted (a claim)
             "origin.modelling", "origin.sourced", "origin.anchored",
             # the time rule a supporting claim prints (spec §3.1 `timing`), a row of zone 5
             "slot.timing", "timing.applies_if",
             # a value of a view's path, as a station on it: the heading over what is due there
             "station.due",
             # a derived concept's rule as a checklist the reader sets: its summary, what it is, the three settings, what is still open
             "check.title", "check.note", "check.met", "check.unmet", "check.unknown", "check.open",
             # the lean of an open recommendation (abwägen) whose claims share one direction, after its verbs
             "lean.for", "lean.against")
CARD_WORDS = {"de": {
    "zone.wording": "Wortlaut der Empfehlung", "zone.evidence": "Evidenz", "zone.applies": "Gilt für",
    "zone.body_text": "Hinweise aus dem Begleittext", "zone.contested.one": "Widersprechende Empfehlung",
    "zone.contested.many": "Widersprechende Empfehlungen", "zone.citation": "Beleg", "zone.more": "Mehr zu dieser Aussage",
    "slot.population": "Patientengruppe", "slot.condition": "Bedingung", "slot.action": "Maßnahme", "slot.count": "({n} Empfehlungen)",
    "slot.families": "gehört zu:", "conjunction": "und",
    "cite.open": "In der Leitlinie öffnen", "cite.quote": "Suchtext kopieren", "cite.cell": "Tabellenzelle, Zeile × Spalte",
    "cite.no": "Empf. {no}", "cite.page": "S. {no}", "cite.section": "Abschnitt {no}",
    "grade": "Grad {grade}", "consensus.share": "{name}, {share}", "consensus.unclassed": "Konsensstärke {share}",
    "marker.contested": "umstritten", "body.limits": "Grenzt ein", "body.refines": "Präzisiert", "body.supplements": "Ergänzt",
    "body.empty": "Der Begleittext schränkt diese Empfehlung nicht ein und ergänzt oder präzisiert sie nicht.",
    "evidence.single": "{value} nach {system}", "evidence.by_outcome": "für {n} Endpunkte bewertet, {highest} bis {lowest}",
    "evidence.by_outcome.no_range.many": "für {n} Endpunkte bewertet",
    "evidence.by_outcome.one_level.many": "für {n} Endpunkte bewertet, {value}",
    "evidence.by_outcome.partial.many": "für {k} von {n} Endpunkten erfasst",
    "evidence.ek_only": "{description}, keine Evidenzbewertung", "evidence.missing": "nicht erfasst",
    "evidence.table.outcome": "Endpunkt", "evidence.table.certainty": "Sicherheit", "evidence.row.missing": "nicht erfasst",
    "evidence.by_key": "in {n} Zeilen aufgeschlüsselt, {highest} bis {lowest}",
    "evidence.by_key.no_range.many": "in {n} Zeilen aufgeschlüsselt",
    "evidence.by_key.one_level.many": "in {n} Zeilen aufgeschlüsselt, {value}",
    "evidence.by_key.partial.many": "in {n} Zeilen aufgeschlüsselt, {k} davon erfasst",
    "evidence.one_row.outcome": "{value} nach {system} · Endpunkt: {outcome}",
    "evidence.one_row.key": "{value} nach {system} · Bezug: {key}",
    "evidence.one_row.key_outcome": "{value} nach {system} · Bezug: {key} · Endpunkt: {outcome}",
    "evidence.note_row.outcome": "{note} · Endpunkt: {outcome}", "evidence.note_row.key": "{note} · Bezug: {key}",
    "evidence.note_row.key_outcome": "{note} · Bezug: {key} · Endpunkt: {outcome}", "evidence.table.note": "Anmerkung",
    "body.more.one": "{n} weiterer Hinweis", "body.more.many": "{n} weitere Hinweise",
    "slot.related": "Verwandt",
    "related.specializes.to": "allgemeinere Empfehlung", "related.specializes.from": "speziellere Empfehlung",
    "related.complements.to": "ergänzende Empfehlung", "related.complements.from": "ergänzende Empfehlung",
    "related.conflicts.to": "gegenläufige Empfehlung", "related.conflicts.from": "gegenläufige Empfehlung",
    "related.more.one": "{n} weitere verwandte Empfehlung", "related.more.many": "{n} weitere verwandte Empfehlungen",
    "related.why": "Warum verwandt", "related.as_of": "Stand {date}",
    "evidence.table.key": "Bezug",
    "type.concept": "Begriff", "type.claim": "Textstelle", "type.source": "Quelle", "type.axis": "Achse",
    "facet.procedure": "Eingriff", "facet.patient_state": "Patientenzustand", "facet.medication": "Medikament",
    "facet.intervention": "Intervention", "facet.outcome": "Endpunkt", "facet.finding": "Befund", "facet.qualifier": "Qualifikator",
    "kind.recommendation": "Empfehlung", "kind.criterion": "Kriterium", "kind.definition": "Definition", "kind.fact": "Feststellung",
    "kind.gap_notice": "Lücke",
    "slot.outcome": "Endpunkt", "concept.uses": "Verwendet in", "concept.codes": "Kodiert als", "claim.statements": "Bezieht sich auf",
    "edge.supports": "stützt", "edge.contests": "widerspricht",
    "source.open": "Zur Quelle", "source.claims.one": "{n} Textstelle erfasst", "source.claims.many": "{n} Textstellen erfasst", "page.json": "JSON",
    "concept.general": "Allgemein geltende Empfehlungen", "scope.general_for.one": "Gilt allgemein auch für {n} weitere Gruppe",
    "scope.general_for.many": "Gilt allgemein auch für {n} weitere Gruppen", "scope.condition": "Voraussetzung",
    "derivation.rule": "abgeleitet, nach der Regel", "derivation.rules": "abgeleitet; die Leitlinie gibt die Regel an {n} Stellen abweichend an:",
    "rule.claim": "Textstelle", "comparator.between": "zwischen",
    "disagrees.one": "Die Leitlinie nennt hierzu eine abweichende Angabe:", "disagrees.many": "Die Leitlinie nennt hierzu abweichende Angaben:",
    "disagrees.differ": "Worin die Angaben abweichen",
    "suspected.head": "Expertenprüfung nötig", "suspected.why": "Warum",
    "suspected.text": "Diese Stelle liest sich wie ein Fehler im Quelldokument. Sie ist hier unverändert wiedergegeben; graph.med kann sie nicht abschließend beurteilen.",
    "op.all_of": "UND", "op.any_of": "ODER", "op.at_least": "mindestens {n} von {m}", "op.none_of": "keines von", "op.not_stated": "Verknüpfung nicht angegeben",
    "op.sum": "Summe der Punkte",
    "derivation.quantity.rule": "{quantity}: abgeleitet, nach der Regel",
    "derivation.quantity.rules": "{quantity}: abgeleitet; die Leitlinie gibt die Regel an {n} Stellen abweichend an:",
    "carrier.dimension": "Dimension", "carrier.hierarchy": "Hierarchie", "axis.rule": "Regel", "axis.question": "Frage",
    "axis.views": "Sichten", "axis.since": "seit {date}",
    "status.proposed": "vorgeschlagen", "status.asserted": "zugesichert", "status.withdrawn": "zurückgezogen",
    "axis.placements": "Platzierungen", "placement.broader": "Sonderfall", "placement.in_scope_of": "im Geltungsbereich",
    "placement.none": "ohne Kante",
    "origin.modelling": "KI-erzeugt", "origin.sourced": "KI-erzeugt, mit Fundstelle", "origin.anchored": "Zitat aus der Quelle",
    "slot.timing": "Zeitangabe", "timing.applies_if": "{printed} ({applies_if})", "station.due": "An dieser Stelle vorgesehen",
    "precedence.prevails": "Gültige Fassung nach der Vorrangregel der Quelle", "precedence.subordinate": "Nachrangige Fassung nach der Vorrangregel der Quelle",
    "precedence.clause": "Vorrangregel", "precedence.valid": "Gültige Fassung", "precedence.lower": "Nachrangige Fassung", "precedence.exception": "Das Protokoll druckt keine Vorrangregel; bei Studienprotokollen geht der Haupttext vor (Festlegung von graph.med).",
    "check.title": "Als Checkliste", "check.met": "erfüllt", "check.unmet": "nicht erfüllt", "check.unknown": "unbekannt",
    "check.note": "Zum Selbstsetzen: Nichts wird gespeichert, gesendet oder ausgewertet. Die Beurteilung liegt bei Ihnen.",
    "check.open": "{n} von {m} offen",
    "lean.for": "eher für", "lean.against": "eher gegen",
}, "en": {
    "zone.wording": "Wording of the recommendation", "zone.evidence": "Evidence", "zone.applies": "Applies to",
    "zone.body_text": "Notes from the surrounding text", "zone.contested.one": "Conflicting recommendation",
    "zone.contested.many": "Conflicting recommendations", "zone.citation": "Citation", "zone.more": "More on this statement",
    "slot.population": "Patient group", "slot.condition": "Condition", "slot.action": "Action", "slot.count": "({n} recommendations)",
    "slot.families": "belongs to:", "conjunction": "and",
    "cite.open": "Open in the source", "cite.quote": "Copy search text", "cite.cell": "Table cell, row × column",
    "cite.no": "Rec. {no}", "cite.page": "p. {no}", "cite.section": "Section {no}",
    "grade": "Grade {grade}", "consensus.share": "{name}, {share}", "consensus.unclassed": "Strength of consensus {share}",
    "marker.contested": "contested", "body.limits": "Limits", "body.refines": "Refines", "body.supplements": "Supplements",
    "body.empty": "The surrounding text does not limit, supplement or refine this recommendation.",
    "evidence.single": "{value} by {system}", "evidence.by_outcome": "rated for {n} endpoints, {highest} to {lowest}",
    "evidence.by_outcome.no_range.many": "rated for {n} endpoints",
    "evidence.by_outcome.one_level.many": "rated for {n} endpoints, {value}",
    "evidence.by_outcome.partial.many": "recorded for {k} of {n} endpoints",
    "evidence.ek_only": "{description}, no rating of the evidence", "evidence.missing": "not recorded",
    "evidence.table.outcome": "Endpoint", "evidence.table.certainty": "Certainty", "evidence.row.missing": "not recorded",
    "evidence.by_key": "broken down in {n} rows, {highest} to {lowest}",
    "evidence.by_key.no_range.many": "broken down in {n} rows",
    "evidence.by_key.one_level.many": "broken down in {n} rows, {value}",
    "evidence.by_key.partial.many": "broken down in {n} rows, {k} of them recorded",
    "evidence.one_row.outcome": "{value} by {system} · Endpoint: {outcome}",
    "evidence.one_row.key": "{value} by {system} · Refers to: {key}",
    "evidence.one_row.key_outcome": "{value} by {system} · Refers to: {key} · Endpoint: {outcome}",
    "evidence.note_row.outcome": "{note} · Endpoint: {outcome}", "evidence.note_row.key": "{note} · Refers to: {key}",
    "evidence.note_row.key_outcome": "{note} · Refers to: {key} · Endpoint: {outcome}", "evidence.table.note": "Note",
    "body.more.one": "{n} more note", "body.more.many": "{n} more notes",
    "slot.related": "Related",
    "related.specializes.to": "more general recommendation", "related.specializes.from": "more specific recommendation",
    "related.complements.to": "complementary recommendation", "related.complements.from": "complementary recommendation",
    "related.conflicts.to": "opposing recommendation", "related.conflicts.from": "opposing recommendation",
    "related.more.one": "{n} more related recommendation", "related.more.many": "{n} more related recommendations",
    "related.why": "Why related", "related.as_of": "as of {date}",
    "evidence.table.key": "Refers to",
    "type.concept": "Concept", "type.claim": "Passage", "type.source": "Source", "type.axis": "Axis",
    "facet.procedure": "Procedure", "facet.patient_state": "Patient state", "facet.medication": "Medication",
    "facet.intervention": "Intervention", "facet.outcome": "Endpoint", "facet.finding": "Finding", "facet.qualifier": "Qualifier",
    "kind.recommendation": "Recommendation", "kind.criterion": "Criterion", "kind.definition": "Definition", "kind.fact": "Statement of fact",
    "kind.gap_notice": "Gap",
    "slot.outcome": "Endpoint", "concept.uses": "Used in", "concept.codes": "Coded as", "claim.statements": "Refers to",
    "edge.supports": "supports", "edge.contests": "contests",
    "source.open": "To the source", "source.claims.one": "{n} passage recorded", "source.claims.many": "{n} passages recorded", "page.json": "JSON",
    "concept.general": "Recommendations that apply generally", "scope.general_for.one": "Also applies generally to {n} more group",
    "scope.general_for.many": "Also applies generally to {n} more groups", "scope.condition": "Prerequisite",
    "derivation.rule": "derived, by the rule", "derivation.rules": "derived; the source gives the rule differently in {n} places:",
    "rule.claim": "Passage", "comparator.between": "between",
    "disagrees.one": "The source gives a differing statement on this:", "disagrees.many": "The source gives differing statements on this:",
    "disagrees.differ": "How the statements differ",
    "op.all_of": "AND", "op.any_of": "OR", "op.at_least": "at least {n} of {m}", "op.none_of": "none of", "op.not_stated": "connective not stated",
    "op.sum": "sum of points",
    "derivation.quantity.rule": "{quantity}: derived, by the rule",
    "derivation.quantity.rules": "{quantity}: derived; the source gives the rule differently in {n} places:",
    "carrier.dimension": "Dimension", "carrier.hierarchy": "Hierarchy", "axis.rule": "Rule", "axis.question": "Question",
    "axis.views": "Views", "axis.since": "since {date}",
    "status.proposed": "proposed", "status.asserted": "asserted", "status.withdrawn": "withdrawn",
    "axis.placements": "Placements", "placement.broader": "special case", "placement.in_scope_of": "in scope",
    "placement.none": "no edge",
    "origin.modelling": "AI-generated", "origin.sourced": "AI-generated, with its place", "origin.anchored": "Quoted from the source",
    "lean.for": "leaning for", "lean.against": "leaning against",
    "slot.timing": "Timing", "timing.applies_if": "{printed} ({applies_if})", "station.due": "Due at this point",
    "precedence.prevails": "Valid version by the source's precedence clause", "precedence.subordinate": "Subordinate version by the source's precedence clause",
    "precedence.clause": "Precedence clause", "precedence.valid": "Valid version", "precedence.lower": "Subordinate version", "precedence.exception": "The protocol prints no precedence clause; in a trial protocol the main text prevails (a rule of graph.med).",
    "check.title": "As a checklist", "check.met": "met", "check.unmet": "not met", "check.unknown": "unknown",
    "check.note": "For you to set: nothing is stored, sent or evaluated. The judgment is yours.",
    "check.open": "{n} of {m} open",
    "suspected.head": "Expert review needed", "suspected.why": "Why",
    "suspected.text": "This place reads like an error in the source document. It is shown here unchanged; graph.med cannot judge it conclusively.",
}}
# The words of CARD_WORDS that name the kind of document, worded for a source of another kind (docs/publication.md §3 "The
# view of a trial protocol"; card #452): per language and per source `kind`, only the keys that differ — the table above is
# a guideline's. A card whose supporting claims' sources share one kind reads it there first (kind_of_sources()); a key
# here that CARD_KEYS does not list stops the build. Nothing names a source.
CARD_WORDS_OF_KIND = {"de": {"studienprotokoll": {
    "zone.wording": "Wortlaut des Protokolls", "zone.body_text": "Fußnoten und Anmerkungen des Protokolls",
    "body.empty": "Keine Fußnote und keine Anmerkung schränkt diese Vorgabe ein, ergänzt oder präzisiert sie.",
    "zone.contested.one": "Widersprechende Aussage", "zone.contested.many": "Widersprechende Aussagen",
    "zone.more": "Mehr zu dieser Vorgabe", "slot.count": "({n} Vorgaben)", "cite.open": "Im Protokoll öffnen",
    "kind.recommendation": "Vorgabe", "concept.general": "Allgemein geltende Vorgaben",
    "related.specializes.to": "allgemeinere Vorgabe", "related.specializes.from": "speziellere Vorgabe",
    "related.complements.to": "ergänzende Vorgabe", "related.complements.from": "ergänzende Vorgabe",
    "related.conflicts.to": "gegenläufige Vorgabe", "related.conflicts.from": "gegenläufige Vorgabe",
    "related.more.one": "{n} weitere verwandte Vorgabe", "related.more.many": "{n} weitere verwandte Vorgaben",
    "derivation.rules": "abgeleitet; das Protokoll gibt die Regel an {n} Stellen abweichend an:",
    "derivation.quantity.rules": "{quantity}: abgeleitet; das Protokoll gibt die Regel an {n} Stellen abweichend an:",
    "disagrees.one": "Das Protokoll nennt hierzu eine abweichende Angabe:", "disagrees.many": "Das Protokoll nennt hierzu abweichende Angaben:",
}}, "en": {"studienprotokoll": {
    "zone.wording": "Wording of the protocol", "zone.body_text": "Footnotes and notes of the protocol",
    "body.empty": "No footnote and no note limits, supplements or refines this requirement.",
    "zone.contested.one": "Conflicting statement", "zone.contested.many": "Conflicting statements",
    "zone.more": "More on this requirement", "slot.count": "({n} requirements)", "cite.open": "Open in the protocol",
    "kind.recommendation": "Requirement", "concept.general": "Requirements that apply generally",
    "related.specializes.to": "more general requirement", "related.specializes.from": "more specific requirement",
    "related.complements.to": "complementary requirement", "related.complements.from": "complementary requirement",
    "related.conflicts.to": "opposing requirement", "related.conflicts.from": "opposing requirement",
    "related.more.one": "{n} more related requirement", "related.more.many": "{n} more related requirements",
    "derivation.rules": "derived; the protocol gives the rule differently in {n} places:",
    "derivation.quantity.rules": "{quantity}: derived; the protocol gives the rule differently in {n} places:",
    "disagrees.one": "The protocol gives a differing statement on this:", "disagrees.many": "The protocol gives differing statements on this:",
}}}
# The five questions a physician brings to a recommendation, kept as the semantic mapping of the card's keys
# — what each zone answers, read by an answering layer from the statement's JSON — and never rendered
# (docs/publication.md §3 "The card").
CARD_QUESTIONS = {"judgement": "Was soll ich tun, und wie verbindlich ist das?", "wording": "Was steht genau in der Leitlinie?",
                  "evidence": "Wie gut ist das belegt?", "applies": "Gilt das für meine Patientin oder meinen Patienten?",
                  "body_text": "Was ändert oder ergänzt der umgebende Leitlinientext?", "contested": "Gibt es eine gegenläufige Empfehlung?",
                  "citation": "Wo steht es, und wie prüfe ich es nach?"}
CARD_QUESTIONS_OF_KIND = {"studienprotokoll": {"judgement": "Was schreibt das Protokoll vor, und mit welchem Wort?", "wording": "Was steht genau im Protokoll?",
                                               "evidence": "Wie gut ist das belegt? (Ein Studienprotokoll bewertet keine Evidenz.)",
                                               "applies": "Für welche Teilnehmenden gilt das, und wann?",
                                               "body_text": "Was ändern oder ergänzen die Fußnoten und Anmerkungen des Protokolls?",
                                               "contested": "Gibt es eine gegenläufige Aussage?"}}


def card_words(lang: str, kind: str | None = None):
    """The card's words for one language, and for a source of `kind` the ones CARD_WORDS_OF_KIND words for it, or the build stops naming the language and every missing key —
    nothing falls back to another language. The function returned resolves one key and stops the same
    way on a key outside CARD_KEYS (an enum value the table does not know), so a template never renders
    a blank where a word should be. With `count`, the key names a counting line and resolves to its
    `<key>.one` form for exactly one and `<key>.many` otherwise — the pair the table holds for it, both keys
    in CARD_KEYS, so that no language has the plural without the singular."""
    have = CARD_WORDS.get(lang, {})
    missing = [k for k in CARD_KEYS if k not in have]
    if missing:
        raise SystemExit(f"no card words for language {lang!r}: missing {', '.join(missing)} — add them to CARD_WORDS in tools/build.py")
    own = CARD_WORDS_OF_KIND.get(lang, {}).get(kind, {})
    if set(own) - set(CARD_KEYS):
        raise SystemExit(f"card words for source kind {kind!r} in {lang!r} name no card key: {', '.join(sorted(set(own) - set(CARD_KEYS)))}")
    have = {**have, **own}
    def word(key: str, count: int | None = None) -> str:
        if count is not None:
            key = f"{key}.{'one' if count == 1 else 'many'}"
        if key not in have:
            raise SystemExit(f"no card word {key!r} for language {lang!r} — add it to CARD_KEYS and CARD_WORDS in tools/build.py")
        return have[key]
    return word


def badge_of(c: dict) -> dict:
    """A claim's badge (docs/publication.md §3, zone 2): its grade, its consensus class and the share it prints,
    as the claim states them, the basis it prints beside its grade (`basis`, only where it carries one), and the
    source whose grading scheme they are read in — a grade of one scheme is never the same badge as the same token
    of another (spec §3.1) —, and for a claim that recommends nothing (UNGRADED_KINDS: a fact, a criterion, a
    definition) its `kind`, which the badge names where a grade would stand (#384); a recommendation or a gap notice
    whose box prints no grade carries none. The words are the scheme's and the card's, at render time."""
    b = {"source": c["source"], "grade": c.get("grade"), "consensus": c.get("consensus"), "share": c.get("consensus_share")}
    if c.get("basis"):
        b["basis"] = c["basis"]
    if c.get("kind") in UNGRADED_KINDS:
        b["kind"] = c["kind"]
    return b


def badges_of(claims: list[dict]) -> list[dict]:
    """Line 2 of the judgement (docs/publication.md §3, zone 2): one badge per supporting claim, in the order
    of the claims — the order zone 8 lists them in, which is the only thing tying a badge to its citation —
    each its grade, basis and consensus as the claim states them (badge_of); identical badges collapse into one
    with a count, a badge with a basis never into one without, a fact's never into a criterion's (its `kind`).
    Shown, never composed into one value. A claim stating none of them has no badge."""
    rows: list[dict] = []
    for c in claims:
        if c["edge"] != "supports" or not (c.get("grade") or c.get("basis") or c.get("consensus") or c.get("consensus_share")):
            continue
        b = badge_of(c)
        for r in rows:
            if {k: v for k, v in r.items() if k != "count"} == b:
                r["count"] += 1
                break
        else:
            rows.append({**b, "count": 1})
    return rows


def cell_of(ref: dict) -> dict:
    """The key a claim's row carries beside its `quote` where the claim is anchored on a table's cell (spec §6.2): the
    table, the heads and the mark as printed, a head path one text. Its `quote` is then the row's head, which is what
    the link searches for; {} for a passage."""
    if not is_cell(ref):
        return {}
    return {"cell": {"table": ref["table"], **{k: " / ".join(heads(ref[k])) for k in ("row", "to_row", "column", "to_column") if k in ref},
                     "mark": ref["mark"]}}


def excerpt(quote: str | None, sentence: str | None, cell: dict | None = None) -> dict | None:
    """How zone 8 shows a claim's quote (docs/publication.md §3): the quote is the search text that finds the
    passage in the source, often the head of a sentence and cut where a line of the PDF breaks it ("eine empi-"),
    so shown bare it reads as a mistake. The card shows it as an excerpt: a word the line break cut at its end
    dropped with its hyphen, and an ellipsis on each side where the sentence goes on — before it when the claim's sentence does not
    begin with it, after it when it does not end the sentence. The quote itself, the search text that is copied
    and linked, is never changed. A cell is shown by its heads and its mark, whole."""
    if cell:
        to = lambda k: f" – {cell['to_' + k]}" if "to_" + k in cell else ""
        return {"text": f"{cell['row']}{to('row')} × {cell['column']}{to('column')}: {cell['mark']}", "lead": False, "tail": False}
    if not quote:
        return None
    text = quote.strip()
    tail = not text.endswith((".", "!", "?", ":", ";", "“", '"', ")"))
    if tail and text.endswith("-") and text[-2:-1].isalpha() and " " in text:
        text = text.rsplit(" ", 1)[0]
    norm = lambda t: " ".join((t or "").split())
    lead = bool(sentence) and not norm(sentence).startswith(norm(text)[:24])
    return {"text": text, "lead": lead, "tail": tail}


def cited_order(claims: list[dict]) -> list[dict]:
    """A statement's supporting claims in the one order of zones 2, 3 and 8 of its card (docs/publication.md §3) —
    the badges' order is zone 8's: grouped by source, sources by their first supporting claim, the claims of a source
    as Pool.claims_for() sorts them (the guideline's order)."""
    first: dict[str, int] = {}
    for c in claims:
        if c["edge"] == "supports":
            first.setdefault(c["source"], len(first))
    return sorted((c for c in claims if c["edge"] == "supports"), key=lambda c: first[c["source"]])


def contests_of(claims: list[dict]) -> list[dict]:
    """Zone 7 of the card: the claims that contest the statement, each with its own badge by zone 2's rules,
    its wording and its own citation. Its existence is what the ⚠ marker in the judgement announces."""
    return [{"id": c["id"], "label": c["label"], "lang": c["lang"], "badge": badge_of(c),
             "recommendation_no": c.get("recommendation_no"), "page": c["page"], "section": c.get("section"), "link": c["link"], "quote": c["quote"], **({"cell": c["cell"]} if "cell" in c else {})}
            for c in claims if c["edge"] == "contests"]


def direction_of(claims: list[dict]) -> dict | None:
    """The four-word direction of a statement, derived from its supporting claims (docs/publication.md §3), each
    read in its grading scheme (Pool.claim_view, `open`): a claim whose grade the scheme makes open, or whose
    grade fixes neither a direction nor openness and whose verb is the wording of an open grade → abwägen (the
    scheme's own open recommendation); any other recommendation für or gegen by its direction — a grade that
    fixes one decides, whatever the verb; a gap notice → Lücke. Facts have no direction; claims that disagree
    give abwägen. With the word come the verbs as the claims say them (`says`) — for an against claim the
    negated form its scheme prints ("soll nicht", "schlagen nicht vor"), never the verb with a word appended —,
    the badges of the judgement's second line (badges_of), and `contested`: whether a contesting claim exists,
    which the judgement marks so that a reader who stops there does not leave with a one-sided answer."""
    sup = [c for c in claims if c["edge"] == "supports"]
    if not sup:
        return None
    if all(c.get("kind") == "gap_notice" for c in sup):
        word = "Lücke"
    elif any(c.get("open") for c in sup):
        word = "abwägen"
    else:
        dirs = {c.get("direction") for c in sup if c.get("direction")}
        if not dirs:
            return None
        word = "abwägen" if len(dirs) > 1 else ("gegen" if dirs == {"against"} else "für")
    verbs = sorted({c["says"] for c in sup if c.get("says")})
    if word == "abwägen" and len({c.get("direction") for c in sup if c.get("direction")}) == 1:
        # the lean of an open recommendation, in the page language's card words
        verbs.append(card_words(lang_now())("lean.against" if sup[0].get("direction") == "against" else "lean.for"))
    return {"word": word, "glyph": DIRECTION_GLYPH[word], "verbs": verbs, "badges": badges_of(claims),
            "contested": any(c["edge"] == "contests" for c in claims)}


def evidence_of(claims: list[dict], concept, system_name) -> dict:
    """Zone 4 of the statement card (docs/publication.md §3): how certain the evidence is, from the supporting
    claims' `evidence` entries (schema 0.6.0), in one of four states — `single` (one entry, no outcome and no key:
    one value for the whole recommendation), `by_outcome` (anything else with entries: one group per system, its
    rows the entries in the claims' order, never sorted — sorting by certainty would rank what the guideline did
    not), `ek_only` (no entry, and every supporting claim either has a grade that fixes no wording in its scheme —
    the expert consensus of spec §3.1, `unworded` — or carries a basis beside its grade, `basis`; the words are
    each one's description in its own scheme, Pool.consensus_words), `missing` (no entry). The template shows a
    group of one row as one line and a group of more as a table (the fifth form of docs/publication.md §3); the
    data has these four. A group carries its `system`, the slug as the claims store it — the statement JSON keeps
    it —, and its `system_name`, the name the claims' source declares for it (`rating_systems`, spec §3.1), never a
    word of the build; where the claims of one group come from sources that name the slug differently, the group
    carries each name, in the claims' order. An entry without a system — a note alone, where no row of its box is
    rated (schema 0.20.0) — is a group whose `system` and `system_name` are None. A row carries its printed `key`
    where the entry has one (schema 0.14.0), and its `note` — the words a cell prints instead of a level, or a
    heading prints for the kind of evidence its rows rate — where the entry has one, and only there; the template
    reads a group with a keyed row by its keys. In `by_outcome`, a group's entries that name neither an outcome nor
    a key — the box's own rating, a cell's words for the whole box — stand apart from its rows as `box` (only where
    there is one), shown beside the rows, never as one of them. Nothing is composed: no value is derived from
    several. A group counts its rows (`n`) and those that record something, a value or a note (`k`), and carries
    a range — the highest and the lowest value present, by EVIDENCE_SCALES' order, matched without regard to case
    and named in the form the order holds — only where every row has a value, the system is in that table, every
    value is on its scale and more than one level occurs; no order is guessed — a source's own level words that
    table does not hold stay unranked —, and a partial table is summarised by its count alone. A table whose rows
    all carry one value instead, matched without regard to case, carries that `level` (#339): the value every row
    prints, named once — in the form EVIDENCE_SCALES holds where the value is on its system's scale, as the range
    is, else as its first row prints it —, for any system, since naming it needs no order; nothing is composed,
    and it stays None on a group of one row, which is its own line, and wherever a row has no value. `concept` resolves
    an outcome id to {id, label, lang}; `system_name` a (source, slug) pair to the system's declared name
    (Pool.system_name)."""
    sup = [c for c in claims if c["edge"] == "supports"]
    entries = [(c, e) for c in sup for e in c.get("evidence") or []]
    if not entries:
        return {"state": "ek_only" if sup and all(c.get("unworded") or c.get("basis") for c in sup) else "missing", "groups": []}
    groups: list[dict] = []
    names: dict[str, list[str]] = {}   # slug → the names its claims' sources declare, in the claims' order
    for c, e in entries:
        system = e.get("system")
        g = next((g for g in groups if g["system"] == system), None)
        if g is None:
            g = {"system": system, "rows": []}
            groups.append(g)
        if system:
            name = system_name(c["source"], system)
            if name not in names.setdefault(system, []):
                names[system].append(name)
        row = {"outcome": concept(e["outcome"]) if e.get("outcome") else None, "value": e.get("value") or None, "lang": c["lang"]}
        if e.get("key"):
            row["key"] = e["key"]
        if e.get("note"):
            row["note"] = e["note"]
        g["rows"].append(row)
    first = groups[0]["rows"][0]
    single = len(entries) == 1 and first["outcome"] is None and "key" not in first
    whole = lambda r: r["outcome"] is None and "key" not in r   # an entry for the whole box, not for one of its rows
    for g in groups:
        g["system_name"] = " / ".join(names.get(g["system"], [])) or None
        if not single and any(whole(r) for r in g["rows"]):
            g["box"] = [r for r in g["rows"] if whole(r)]
            g["rows"] = [r for r in g["rows"] if not whole(r)]
        values = [r["value"] for r in g["rows"] if r["value"]]
        g["n"], g["k"], g["range"], g["level"] = len(g["rows"]), sum(1 for r in g["rows"] if r["value"] or r.get("note")), None, None
        scale = [s.casefold() for s in EVIDENCE_SCALES.get(g["system"], ())]
        levels = {v.casefold() for v in values}
        if scale and len(values) == g["n"] and levels <= set(scale) and len(levels) > 1:
            ranked = sorted(levels, key=scale.index)
            g["range"] = {"highest": EVIDENCE_SCALES[g["system"]][scale.index(ranked[0])],
                          "lowest": EVIDENCE_SCALES[g["system"]][scale.index(ranked[-1])]}
        if g["n"] > 1 and len(values) == g["n"] and len(levels) == 1:
            (level,) = levels
            g["level"] = EVIDENCE_SCALES[g["system"]][scale.index(level)] if level in scale else values[0]
    return {"state": "single" if single else "by_outcome", "groups": groups}


def verb_of(claims: list[dict]) -> str | None:
    """The one verb of a statement's supporting claims, as the box writes it: the verb as each claim says it
    (`says`: the wording, or for an against claim the negated form its scheme prints), exactly as direction_of()
    writes the judgement's verbs — so that box and card say the same thing. From the `supports` edges only, and
    never composed: supporting claims that disagree on the verb give none, the way claims that disagree on the
    grade give no single grade (docs/publication.md §3, "Grades are shown, never composed")."""
    verbs = {c["says"] for c in claims if c["edge"] == "supports" and c.get("says")}
    return next(iter(verbs)) if len(verbs) == 1 else None


def implied_verbs(pool) -> dict[tuple[str, str], str]:
    """The grades that determine their verb, per grading scheme — (source, grade) → verb: a grade under which every
    supporting claim of the pool from that source says the same verb (docs/publication.md §3, "the verb is a word
    where the grade does not carry it"). A grade names its scheme through its source (spec §3.1), so the grades of
    two schemes are never pooled, whatever view shows them. Computed from the claims, never declared — a grade
    under which the claims say two verbs is absent, and a box of that grade writes its verb as a word."""
    seen: dict[tuple[str, str], set] = defaultdict(set)
    for st in pool.of_type("statement"):
        for c in pool.claims_for(st["id"]):
            if c["edge"] == "supports" and c.get("grade") and c.get("verb"):
                seen[(c["source"], c["grade"])].add(c["verb"])
    return {g: next(iter(v)) for g, v in seen.items() if len(v) == 1}


@cache
def page_words(lang: str, kind: str | None = None) -> dict:
    """The view layer's table of the page chrome's words in `lang` (tools/site/words/<lang>.json). A language
    without a table stops the build, as the card's words do. Read once per language; never written to. With `kind`, the words its `by_kind` gives a
    source of that kind lie over the others, key by key (docs/publication.md §3 "The view of a trial protocol"); a
    word there that the table does not have elsewhere stops the build."""
    path = SITE_SRC / "words" / f"{lang}.json"
    if not path.exists():
        raise SystemExit(f"no page words for language {lang!r} — add {path.relative_to(ROOT)}")
    table = json.loads(path.read_text(encoding="utf-8"))
    def over(words: dict, own: dict, at: str) -> dict:
        for key in own:
            if key not in words or isinstance(own[key], dict) != isinstance(words[key], dict):
                raise SystemExit(f"{path.relative_to(ROOT)}: by_kind.{kind}{at}.{key} words nothing the table has")
        return {k: over(v, own[k], f"{at}.{k}") if isinstance(v, dict) and k in own else own.get(k, v) for k, v in words.items()}
    return over(table, table.get("by_kind", {}).get(kind, {}), "")


def kind_of_sources(sources) -> str | None:
    """The one `kind` a set of sources shares, None where they differ or there is none: what a card, a page and a view
    choose their words by, never a source's name."""
    kinds = {s.get("kind") for s in sources}
    return kinds.pop() if len(kinds) == 1 else None


def notice_of(source: dict) -> str | None:
    """What a view and a card of a source say about the kind of document they show, with its version and date — a trial
    protocol, not a treatment recommendation —, from the page chrome's words (`source.notices`, by the source's kind);
    None for a kind the table words no notice for."""
    text = page_words(lang_now())["source"]["notices"].get(source.get("kind"))
    return text.format(title=source.get("short_label") or source["title"], edition=edition_of(source) or "") if text else None


def sequence_words(words: dict, schema: dict, lang: str) -> None:
    """The page chrome's words for the steps before and after a statement (spec §5 `follows`; docs/publication.md §3
    zone 5): the two rows, the transition read from either side — `before` from the later statement's card, its
    neighbour the earlier one, `after` from the earlier's —, and the trigger. The keys are the schema's closed lists
    (`edge_props`), so that a value the schema allows and the table lacks stops the build, naming it, rather than
    leaving a blank where a word should be (as a source kind without a word does, index_path())."""
    w = words.get("sequence") or {}
    props = schema["$defs"]["edge_props"]["properties"]
    missing = [k for k in ("before", "after") if not w.get(k)] \
        + [f"transitions.{side}.{t}" for side in ("before", "after") for t in props["transition"]["enum"] if not (w.get("transitions") or {}).get(side, {}).get(t)] \
        + [f"triggers.{t}" for t in props["trigger"]["enum"] if not (w.get("triggers") or {}).get(t)]
    if missing:
        raise SystemExit(f"no page words for the steps of a sequence: missing sequence.{', sequence.'.join(missing)} — add them to tools/site/words/{lang}.json")


@cache
def session_tools() -> dict:
    """The session tools of a view page (tools/site/session-tools.json; docs/publication.md §8, "The session
    tools"): their names, the words a model reads about them, and the shape of their arguments, handed to every
    view page as data; graph.js implements each by name. Read once; a name WebMCP would refuse (letters, digits,
    `_`, `-` and `.`, at most 128), a name twice, a tool without a description or without an object schema stops
    the build, as a browser's registration would refuse it later; so does one without its `line`, which
    describe()'s brief form gives in place of the description; and so does a file without `index`, the words the
    index page's page function gives in their place (it has no tools, and names the graphs)."""
    path = SITE_SRC / "session-tools.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    names = [t.get("name", "") for t in spec["tools"]]
    for t in spec["tools"]:
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", t.get("name", "")) or not t.get("description") or not t.get("line") or (t.get("inputSchema") or {}).get("type") != "object":
            raise SystemExit(f"{path.relative_to(ROOT)}: tool {t.get('name')!r} needs a name WebMCP accepts, a description, a line and an object inputSchema")
    if not spec.get("index"):
        raise SystemExit(f"{path.relative_to(ROOT)}: `index` needs the words the index page's page function gives")
    if len(set(names)) != len(names):
        raise SystemExit(f"{path.relative_to(ROOT)}: a tool name twice: {', '.join(sorted({n for n in names if names.count(n) > 1}))}")
    return {k: v for k, v in spec.items() if k != "_"}   # the file's own note stays in the repository


def edition_of(source: dict, lang: str | None = None) -> str | None:
    """A source's version and the date it prints for it, as the page says them wherever it names the source
    (docs/publication.md §2, §3): one line, each half only where the source records it, None where it records
    neither. The words are the page chrome's (tools/site/words/<lang>.json, `source`), and so is the date's
    printed form (printed_date()). A half the source prints two ways or more (spec §6.1) names every printing, in the
    order recorded — the pages that first print them —, each with the pages its quotes name, under the words that say
    the source gives it inconsistently: none is chosen, none is set below another. Nothing is parsed out of a title,
    and a date is shown, never compared or ranked by. `lang` is the language of the page or the part of it that
    names the source (the index's entries are in their branch's language, #504), else the page's (lang_now())."""
    lang = lang or lang_now()
    words = page_words(lang).get("source")
    if not words:
        raise SystemExit(f"no page words for a source's version and date — add `source` to tools/site/words/{lang}.json")
    parts = []
    for field, shown in (("version", str), ("date", lambda v: printed_date(v, lang))):
        value = source.get(field)
        if isinstance(value, list):   # printed two ways or more: each printing, with its own quotes
            several = words["printings"]
            items = []
            for printing in value:
                refs = printing.get("source") or []
                refs = [refs] if isinstance(refs, dict) else refs
                pages = sorted({n for n in (page_of(r.get("at", "")) for r in refs) if n is not None})
                text = shown(printing[field])
                items.append(several["at"].format(value=text, pages=several["pages"].join(map(str, pages))) if pages else text)
            joined = several["list"].join(items[:-1]) + several["last"] + items[-1]
            parts.append(several[field].format(printings=joined))
        elif value:
            parts.append(words[field].format(**{field: shown(value)}))
    return words["separator"].join(parts) or None


def printed_date(value, lang: str | None = None) -> str:
    """A date as the page prints it, wherever it prints one (a source's date, the date of a reading): the page
    chrome's form (tools/site/words/<lang>.json, `source.dates`), read at the precision recorded (ISO 8601: a year,
    a month or a day; spec §6.1), the month's name from the table, in `lang` or the page's (lang_now()). Shown,
    never compared or ranked by."""
    lang = lang or lang_now()
    words = page_words(lang).get("source")
    if not words:
        raise SystemExit(f"no page words for a date — add `source` to tools/site/words/{lang}.json")
    year, month, day = (str(value).split("-") + [None, None])[:3]
    form = "day" if day else "month" if month else "year"
    named = words["months"][int(month) - 1] if month else None
    return words["dates"][form].format(year=year, month=month, day=day, month_name=named)


def review_line(citation: dict) -> str:
    """The line at the foot of the card (docs/publication.md §3, zone 8; spec §8): pending where no attestation covers
    the statement; otherwise each one that does, in the order given — its claim, its section where it covers one, the
    role that gave it and its date —, a stale one so marked. One neutral line: no colour, no badge, no mark in the
    graph. The words are the page chrome's (tools/site/words/<lang>.json, `review`); a claim without its words stops
    the build, naming it."""
    words = page_words(lang_now()).get("review") or {}
    rows = citation.get("attestations") or []
    if not rows:
        return words["pending"]
    parts = []
    for r in rows:
        key = r["claim"] + (".section" if r.get("section") else "")
        if key not in words.get("claims", {}):
            raise SystemExit(f"no page words for an attestation's claim — add review.claims.{key} to tools/site/words/{lang_now()}.json")
        line = words["claims"][key].format(by=r["by_label"], date=printed_date(r["date"]), section=r.get("section"))
        parts.append(words["stale"].format(line=line) if r["stale"] else line)
    return words["separator"].join(parts)


def sources_lang(sources: list) -> str | None:
    """The language a view's sources agree on and all record (BCP 47), None where they differ or one records none."""
    values = {s.get("lang") for s in sources}
    return None if len(values) != 1 or None in values else values.pop()


def index_path(sources: list) -> list[dict]:
    """Where a view's box hangs in the index's tree (docs/publication.md §2): under graph.med, its sources' language,
    then their kind — each level only as far as all of the view's sources agree on it, and only where they record it.
    Beneath a language every word is that language's: the language is named in its own table
    (tools/site/words/<lang>.json, `index.langs`, its recorded tag the key), and the kind by the same table's
    `index.kinds`; a value without a word stops the build, as a missing card word does (#447, #504)."""
    lang = sources_lang(sources)
    if lang is None:
        return []
    words = page_words(lang)["index"]
    path = []
    for field, table in (("lang", "langs"), ("kind", "kinds")):
        values = {s.get(field) for s in sources}
        if len(values) != 1 or None in values:
            break
        value = values.pop()
        if value not in words.get(table, {}):
            raise SystemExit(f"no page word for source {field} {value!r} — add it to index.{table} in tools/site/words/{lang}.json")
        path.append({"id": "/".join([p["value"] for p in path] + [value]), "value": value, "label": words[table][value], "lang": lang})
    return path


def tokens(pairs) -> list[str]:
    """The grades of (source, grade) pairs as the box and the legend write them: each token once, in the order given."""
    return list(dict.fromkeys(g for _, g in pairs))


def worded_verb(claims: list[dict], implied: dict[tuple[str, str], str]) -> str | None:
    """The verb a box writes as a word after its grade: only where some supporting claim's grade does not determine
    its verb in its scheme (`implied`, from implied_verbs), and never when the claims disagree on it (verb_of). One
    rule for the box and for the legend, which names the grades it applies to."""
    carried = all(implied.get((c["source"], c.get("grade"))) == c["verb"] for c in claims if c["edge"] == "supports" and c.get("verb"))
    return None if carried else verb_of(claims)


def stamp_of(claims: list[dict], pool) -> str:
    """What a statement's box writes between its direction's glyph and its short label (docs/publication.md §3): the
    grade as printed, in its scheme's order (every grade when the claims differ — shown, never composed); the basis
    printed beside it, as printed, in its scheme's order (every basis the claims carry); the verb as a word, only where
    the grades do not already carry it (worded_verb). One rule for the box in the tree and for a statement the card
    names as a step before or after its own (spec §5 `follows`), so that both read alike; empty where the claims print
    none of them."""
    sup = [c for c in claims if c["edge"] == "supports"]
    grades = {(c["source"], c["grade"]) for c in sup if c.get("grade")}   # read in each claim's own scheme
    bases = {(c["source"], c["basis"]) for c in sup if c.get("basis")}
    letters = "/".join(tokens(sorted(grades, key=lambda p: (p[0], pool.grade_rank(*p)))))
    based = "/".join(tokens(sorted(bases, key=lambda p: (p[0], pool.basis_rank(*p)))))
    return " ".join(filter(None, [letters, based, worded_verb(claims, pool.implied)]))


def box_label(st: dict, claims: list[dict], pool) -> str:
    """What a statement's box reads (docs/publication.md §3): "✗ EK soll nicht · <short label>", "✓ ⇑ EK · <short
    label>" — the direction's glyph, the redundancy for a reader who does not see the colour; then the grade, the basis
    and the verb where the grade does not carry it, as stamp_of() writes them; then the short form. One rule for the
    box in the view's tree and in the path view (§3 "The path view"), so that a statement reads alike in both."""
    d = direction_of(claims)
    stamp = " ".join(filter(None, [d["glyph"] if d else None, stamp_of(claims, pool)]))
    return (stamp + " · " if stamp else "") + (st.get("short_label") or st["label"])


def legend_of(statements: list[dict], groupings: list[dict], pool, sources: list[str]) -> dict:
    """The keys a view's legend shows (docs/publication.md §3, "The legend"): what the view draws, and nothing
    else — computed from its trees under every grouping and from its statements' claims, never declared. Each
    entry is a structural key; the words are the view layer's (tools/site/words/<lang>.json). The grades stand in
    their scheme's order (spec §3.1), a view's sources in the order of its filter. `grades` are the grades the
    boxes carry and `verb_grades` those under which a box writes its verb; where the two are the same (source,
    grade) pairs — compared before tokens() merges a grade word that two schemes share —, every grade writes its
    verb, the group is the one key `verb_grades` and `grades` is empty, so that no grade is named twice. `bases`
    are the bases the boxes' supporting claims print beside their grade (spec §3.1), apart from the grades — a
    basis is no grade —, each its token, its scheme's description and the language they are in, in their
    scheme's order and once per token and description; present only where a box carries one, as the legend has
    no key for what the view does not draw."""
    nodes = [n for g in groupings for n in g["nodes"]]
    kinds = {e["kind"] for g in groupings for e in g["edges"]}
    types = {n["type"] for n in nodes}
    boxes = [n for n in nodes if n["type"] == "statement"]
    directions = {n.get("direction") for n in boxes}
    grades: set = set()
    worded: set = set()
    based: set = set()
    for st in statements:
        claims = pool.claims_for(st["id"])
        sup = [c for c in claims if c["edge"] == "supports"]
        grades |= {(c["source"], c["grade"]) for c in sup if c.get("grade")}
        based |= {(c["source"], c["basis"]) for c in sup if c.get("basis")}
        if worded_verb(claims, pool.implied):   # the grades under which this box writes its verb
            worded |= {(c["source"], c["grade"]) for c in sup if c.get("grade") and c.get("verb") and pool.implied.get((c["source"], c["grade"])) != c["verb"]}
    order = lambda p: (sources.index(p[0]) if p[0] in sources else len(sources), p[0], pool.grade_rank(*p))
    bases: list[dict] = []
    for src, token in sorted(based, key=lambda p: (sources.index(p[0]) if p[0] in sources else len(sources), p[0], pool.basis_rank(*p))):
        key = {"basis": token, "description": pool.basis_of(src, token).get("description"), "lang": pool.entities.get(src, {}).get("lang")}
        if key not in bases:
            bases.append(key)
    return {**({"bases": bases} if bases else {}),
        "forms": [t for t in ("question", "junction", "statement", "aim") if t in types],
        "open": "junction" in types,     # a patient group the reader opened: filled
        "directions": [{"word": w, "glyph": g} for w, g in DIRECTION_GLYPH.items() if w in directions],
        "undirected": None in directions,   # a statement without a direction (a fact): the page's colours, with a border
        "grades": [] if worded == grades else tokens(sorted(grades, key=order)),   # every grade writes its verb: one key
        "verb_grades": tokens(sorted(worded, key=order)),
        "states": [s for s, on in (("contested", any(n.get("contested") for n in boxes)),
                                   ("related", "relation" in kinds),
                                   ("general", any(n.get("general") for n in nodes)),
                                   ("entered", any(n.get("entered") for n in boxes))) if on],   # the path view's: where it was opened
        "edges": [k for k in ("answer", "flow", "aim", "step") if k in kinds],   # a step: the path view's (path_of)
    }


# ── the pool ────────────────────────────────────────────────────────────────

def load(path: Path):
    """A YAML document — the schema, an axis definition not yet committed. The pool's files are read by bundle.read."""
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def page_number(claim: dict) -> int:
    """The physical page a claim's locator names (`#page=N`), 0 where it names none."""
    m = re.search(r"#page=(\d+)", str((claim.get("source") or {}).get("at", "")))
    return int(m.group(1)) if m else 0


def fillers(st: dict, slot: str, slots: dict | None = None) -> list[str]:
    """The concepts a statement holds in one slot, in order: every entry of a slot the schema makes a
    list (`condition`, the conditions that hold at once, spec §3.2), the one concept of any other, none
    when the slot is empty. Whatever reads a slot's concepts reads them through this — one code path.
    `slots` is what the statement shows (Pool.slots_of: its own and the values its axes give it); without
    it, its own slots alone."""
    value = (slots if slots is not None else st.get("slots") or {}).get(slot)
    return list(value) if isinstance(value, list) else [value] if value else []


def filled(st: dict, slots: dict | None = None) -> list[tuple[str, str]]:
    """Every (slot, concept) of a statement, a list slot entry by entry: its own slots and, given what it
    shows (`slots`, Pool.slots_of), the value of every dimension axis that places it (spec §4.1)."""
    slots = slots if slots is not None else st.get("slots") or {}
    return [(slot, cid) for slot in slots for cid in fillers(st, slot, slots)]


def places(value) -> list[str]:
    """The concepts one placement of an axis names (spec §4.1): one, or several where a proposal's rule
    yields more, and the same when written `{place, rationale}`. Whatever reads a placement reads it
    through this — the validator, the feasibility tool and the site."""
    if isinstance(value, dict):
        value = value.get("place")
    return list(value) if isinstance(value, list) else [value] if value else []


def asserted_for(axis: dict, view_id: str) -> bool:
    """Whether an axis is asserted for one view — the only state in which it groups that view."""
    return any(e.get("view") == view_id and e.get("status") == "asserted" for e in axis.get("views") or [] if isinstance(e, dict))


def asserted(axis: dict) -> bool:
    """Whether an axis is asserted for any view: then its placements are held to one place each, a hierarchy's
    to edges of the pool, and a dimension's are the values its statements have (spec §4.1)."""
    return any(e.get("status") == "asserted" for e in axis.get("views") or [] if isinstance(e, dict))


def as_stored(st: dict, slot: str, value, slots: dict | None = None):
    """`value` of each concept of a slot, in the shape the pool stores the slot: a list for a list slot —
    `condition`, one entry or more, all holding at once (spec §3.2) —, the one value of any other, None
    when the slot is empty. Whatever the site shows of a slot's concepts goes through this and fillers():
    one shape for one condition and for several, never one of them in place of the rest."""
    values = [value(cid) for cid in fillers(st, slot, slots)]
    return values if isinstance((slots if slots is not None else st.get("slots") or {}).get(slot), list) else (values[0] if values else None)


class Pool:
    def __init__(self, schema: dict):
        self.entities: dict[str, dict] = {}
        self.edges: list[tuple[str, str, str, dict]] = []
        edge_entities: dict[str, dict] = {}
        claims: list[dict] = []
        for glob in schema["x-layout"]:   # one file per entity, every claim and edge included (ADR-0011; tools/bundle.py)
            for path in sorted(ROOT.glob(glob)):
                if path.name in ("README.md", "index.md", "log.md"):
                    continue
                ent = read(path)
                if ent.get("type") == "edge":
                    self.edges.append(as_tuple(ent))
                    edge_entities[ent["id"]] = ent
                elif ent.get("type") == "claim":
                    claims.append(ent)
                else:
                    self.entities[ent["id"]] = ent
        # claims in the order their sources print them: per source, by page, then by `order`, the claim's place among
        # the claims of its page (#384, ADR-0011), so that whatever lists claims as the pool holds them lists a box's
        # sentences as the box prints them
        for ent in sorted(claims, key=lambda c: (c["id"].rsplit("/", 1)[0], page_number(c), c["order"], c["id"])):
            self.entities[ent["id"]] = ent
        # edges in the order the sources print their ends (ADR-0011): an edge file carries no order, so the edges are
        # sorted, never read in the order of their files: a claim by its place in the pool's printed order, a statement
        # by the first of the claims that bear on it, anything else after them by id; then the other end, the kind
        rank = {eid: i for i, eid in enumerate(self.entities) if eid.startswith("claims/")}
        for frm, kind, to, _ in self.edges:
            if kind in CLAIM_EDGES and frm in rank:
                rank[to] = min(rank.get(to, len(rank) + len(self.entities)), rank[frm])
        def at(eid: str) -> tuple:
            return (0, rank[eid], "") if eid in rank else (1, 0, eid)
        self.edges.sort(key=lambda e: (at(e[0]), at(e[2]), e[1], e[3].get("discriminator") or ""))
        self.out: dict[str, list] = defaultdict(list)
        self.inc: dict[str, list] = defaultdict(list)
        for frm, kind, to, props in self.edges:
            self.out[frm].append((kind, to, props))
            self.inc[to].append((kind, frm, props))
        # the review status each entity derives (spec §8): every attestation that covers it — its own, a statement's
        # with its evidence, a section's —, each read as given and as still holding or stale (tools/bundle.py, the
        # validator's reading); agents and attestations are entities of the pool, but the site gives them no page
        self.attested: dict[str, list[dict]] = defaultdict(list)
        everything = {**self.entities, **edge_entities}
        for att in sorted(self.of_type("attestation"), key=lambda a: (a["date"], a["id"])):
            agent = self.entities[att["by"]]
            row = {"id": att["id"], "claim": att["claim"], "by": att["by"], "by_label": agent["label"], "by_lang": agent["lang"],
                   "date": att["date"], "scope": att["scope"], "subject": att["subject"],
                   **({"section": att["section"]} if att.get("section") else {}), "stale": bool(staleness(att, everything))}
            for eid in covered(att, everything):
                self.attested[eid].append(row)
        # the value each dimension axis gives a statement, statement → {slot key → concept}: the axis's
        # placement once it is asserted (spec §4.1; an axis is an overlay, the statement holds no such slot)
        self.values: dict[str, dict[str, str]] = defaultdict(dict)
        for ax in sorted(self.of_type("axis"), key=lambda a: a["slot"]):
            if ax["carrier"] == "dimension" and asserted(ax):
                for sid, value in (ax.get("placements") or {}).items():
                    self.values[sid][ax["slot"]] = places(value)[0]
        # how many statements hold a concept in a slot role, (slot, concept) → n: zone 5 of the card links a
        # concept that carries more than the one statement and names the count (docs/publication.md §3)
        self.slot_uses: dict[tuple[str, str], int] = defaultdict(int)
        for st in self.of_type("statement"):
            for slot, cid in self.filled(st):
                self.slot_uses[(slot, cid)] += 1
        # the grading scheme each source declares (spec §3.1), read for the order of its grades, the wordings and
        # their negated forms, which wording is an open recommendation, and the names of its consensus classes
        self.schemes: dict[str, dict] = {sid: e.get("grading_scheme") or {} for sid, e in self.entities.items() if e.get("type") == "source"}
        # the rating systems each source declares (spec §3.1), slug → the name as the source prints it: what zone 4
        # names a system by, never its slug
        self.rating_names: dict[str, dict[str, str]] = {sid: {r["system"]: r["name"] for r in e.get("rating_systems") or []}
                                                        for sid, e in self.entities.items() if e.get("type") == "source"}
        # the numbered recommendations of each source by the page they are printed on, source → [(page, number)]:
        # where a recommendation_no that is not a number stands among them (no_key)
        self.numbered: dict[str, list[tuple[int, list]]] = defaultdict(list)
        for c in self.of_type("claim"):
            no, page = c.get("recommendation_no"), page_of(c["source"]["at"])
            if no and numbered(no) and page is not None:
                self.numbered[self.source_of(c)].append((page, natural(str(no))))
        self.implied = implied_verbs(self)   # which grades carry their verb, per scheme

    def grade_of(self, source: str, grade) -> dict:
        """A grade's entry in its own source's grading scheme, or {} for a grade the scheme does not list — which the
        validator refuses; the build shows its token as printed and stops at nothing."""
        return next((g for g in self.schemes.get(source, {}).get("grades") or [] if g.get("grade") == grade), {}) if grade else {}

    def grade_rank(self, source: str, grade) -> tuple:
        """A grade's place in its source's scheme, the order the box and the legend write (spec §3.1: the table's
        rows in the table's order — not strongest first where the table runs from for to against —, then a grade
        that fixes no wording); a grade the scheme does not list after them."""
        listed = [g.get("grade") for g in self.schemes.get(source, {}).get("grades") or []]
        return (listed.index(grade) if grade in listed else len(listed), str(grade))

    def basis_of(self, source: str, basis) -> dict:
        """A basis's entry in its own source's grading scheme (`bases`, spec §3.1), or {} for one the scheme does not
        list — which the validator refuses; the build shows its token as printed and stops at nothing."""
        return next((b for b in self.schemes.get(source, {}).get("bases") or [] if b.get("basis") == basis), {}) if basis else {}

    def basis_rank(self, source: str, basis) -> tuple:
        """A basis's place in its source's scheme (`bases`), the order the box and the legend write; one the scheme
        does not list after them."""
        listed = [b.get("basis") for b in self.schemes.get(source, {}).get("bases") or []]
        return (listed.index(basis) if basis in listed else len(listed), str(basis))

    def consensus_words(self, claims: list[dict]) -> list[str]:
        """What zone 4's expert-consensus state names (docs/publication.md §3, evidence_of `ek_only`): for each
        supporting claim, the description of its grade where that grade fixes no wording, else of the basis it
        carries — each read in the claim's own scheme, the token where the scheme describes none —; each once, in
        the claims' order. Shown, never composed: claims that rest on different things give a word each."""
        words: list[str] = []
        for c in claims:
            if c["edge"] != "supports":
                continue
            grade = self.grade_of(c["source"], c.get("grade"))
            if grade and not grade.get("verb"):
                word = grade.get("description") or c["grade"]
            elif c.get("basis"):
                word = self.basis_of(c["source"], c["basis"]).get("description") or c["basis"]
            else:
                continue
            if word not in words:
                words.append(word)
        return words

    def wording_of(self, source: str, verb) -> dict:
        """The scheme entry a claim's verb is read in (spec §3.1): the grade of its own source's scheme that gives
        the wording — or, in a scheme of wordings only (spec §5.2), the wording's own entry —, else of the first scheme
        by source id that does — the validator has checked that every scheme defining a wording reads it alike (open
        or not, one negated form). {} for a wording no scheme gives."""
        if not verb:
            return {}
        for sid in [source] + sorted(s for s in self.schemes if s != source):
            scheme = self.schemes.get(sid, {})
            entry = next((g for g in (scheme.get("grades") or []) + (scheme.get("wordings") or []) if g.get("verb") == verb), None)
            if entry:
                return entry
        return {}

    def rates_evidence(self, source: str) -> bool:
        """Whether a source rates anything: it declares grades or rating systems. A trial protocol declares neither
        (spec §5.2), and no field says so."""
        return bool(self.schemes.get(source, {}).get("grades") or self.rating_names.get(source))

    def system_name(self, source: str, system: str) -> str:
        """An evidence system's name as the claim's source declares it (`rating_systems`, spec §3.1), or the slug for
        a system the source does not declare — which the validator refuses; the build shows it and stops at nothing."""
        return self.rating_names.get(source, {}).get(system) or system

    def badge_words(self, badge: dict) -> dict:
        """The source's own words for a badge (badge_of), read in the grading scheme of the badge's source: `grade`,
        the description of a grade that fixes no wording — an expert consensus, whose token abbreviates it (spec
        §3.1) — and none for a graded one, which the card names by its token in its own frame (`grade`); `basis`,
        the description of the basis it prints beside its grade (`bases`), else its token, and none without one —
        the token itself stays on the box's stamp; `consensus`, the name of the class as the scheme prints it, else
        the value as stored; `lang`, the source's language, which these words are in."""
        g = self.grade_of(badge["source"], badge.get("grade"))
        cls = next((k for k in self.schemes.get(badge["source"], {}).get("consensus") or [] if k.get("class") == badge.get("consensus")), {})
        return {"grade": g.get("description") if g and not g.get("verb") else None,
                "basis": (self.basis_of(badge["source"], badge["basis"]).get("description") or badge["basis"]) if badge.get("basis") else None,
                "consensus": cls.get("name") or badge.get("consensus"), "lang": self.entities.get(badge["source"], {}).get("lang")}

    def no_key(self, c: dict) -> tuple:
        """Where a claim stands among its source's recommendations, for sorting (docs/publication.md §3): a numbered
        one by its number ("2.1" before "10.4"); a `recommendation_no` that is not a number ("Definition 1") by the
        page it is printed on — after every numbered recommendation of its source printed on an earlier page, before
        those on its own page and after; a claim without one first."""
        no = c.get("recommendation_no")
        if not no or numbered(no):
            return (natural(str(no or "")), 0, [])
        page = int(c["page"]) if str(c.get("page") or "").isdigit() else None
        before = [n for p, n in self.numbered.get(c["source"], []) if page is not None and p < page]
        return (max(before, default=natural("")), 1, natural(str(no)))

    def printed_key(self, c: dict) -> tuple:
        """Where a claim stands in its source as printed, for sorting (docs/publication.md §3): by its
        recommendation number (no_key), then by its place on the page — its page, then where the pool lists it
        (`place`) —, so that the sentences of one box stand in the order the box prints them (#384), never in the
        order of their ids, which hash the quote."""
        page = int(c["page"]) if str(c.get("page") or "").isdigit() else 0
        return (self.no_key(c), page, self.entities.get(c["id"], {}).get("order", 0), c["id"])

    def first_place(self, st: dict) -> tuple:
        """Where a statement first stands in its source: the page and the place on it of its first supporting claim,
        the order a view's path (`path_by`) lists what one point of it holds."""
        return min(((page_number(self.entities[c["id"]]), self.entities[c["id"]].get("order") or 0) for c in self.claims_for(st["id"]) if c["edge"] == "supports"),
                   default=(0, 0)) + (st["id"],)

    def first_no(self, st: dict) -> tuple:
        """A statement's place in its guideline: the first recommendation number among its claims (no_key), for sorting."""
        return min((self.no_key(c) for c in self.claims_for(st["id"]) if c.get("recommendation_no")), default=(natural(""), 0, []))

    def steps_of(self, statement_id: str) -> list[tuple[str, str, dict]]:
        """A statement's direct neighbours along `follows` (spec §5), each (side, neighbour, the edge's properties):
        `before` for a statement this one follows — the edge runs from it —, `after` for one that follows it; the
        befores first, each side in its guideline's order (first_no), then by id and discriminator. One edge per entry,
        as stored: two edges between one pair (each printing of an order the source states twice) are two entries.
        Read off the edges, never composed: nothing is inherited along them and no further step is reached."""
        rows = [("before", to, props) for kind, to, props in self.out.get(statement_id, []) if kind == SEQUENCE and to in self.entities] \
             + [("after", frm, props) for kind, frm, props in self.inc.get(statement_id, []) if kind == SEQUENCE and frm in self.entities]
        return sorted(rows, key=lambda r: (r[0] != "before", self.first_no(self.entities[r[1]]), r[1], r[2].get("discriminator") or ""))

    def place_of(self, statement_id: str) -> dict:
        """Where a statement stands in its guideline, as its box and its card cite it: `no`, the recommendation number of
        its first claim (no_key; the number its box carries in the tree, None where no claim carries one), and `pages`,
        the distinct pages of its supporting claims in its card's citation order (cited_order) — as printed, never a range."""
        claims = self.claims_for(statement_id)
        no = min((c for c in claims if c.get("recommendation_no")), key=self.no_key, default={}).get("recommendation_no")
        return {"no": no, "pages": list(dict.fromkeys(c["page"] for c in cited_order(claims) if c.get("page")))}

    def chain_of(self, statement_id: str) -> dict:
        """A statement's whole chain along `follows` (spec §5): every statement it is connected to by such edges, in
        either direction and through any number of them, and every `follows` edge among them — the connected
        component, whatever its shape (a branch, a join, a cycle through a re-evaluation), never cut. `nodes`, each
        {id, no, pages} (place_of), by first_no and then id; `edges`, each {from: the later statement, to: the earlier,
        transition, trigger, discriminator where the edge has one}, by the order of their later, then their earlier
        end, then discriminator. Both empty for a statement on no `follows` edge: it stands in no chain. Ids and the
        edges' keys only — no label, direction, grade, word or URL — and nothing the edges do not hold: several edges
        into one statement say neither that their earlier ends hold together nor that any one of them does. The one
        walk of a chain, for the statement JSON's `sequence.chain` and for any view of a path."""
        if not self.steps_of(statement_id):
            return {"nodes": [], "edges": []}
        seen, queue, edges = {statement_id}, [statement_id], []
        while queue:
            sid = queue.pop(0)
            for kind, to, props in self.out.get(sid, []):
                if kind == SEQUENCE and to in self.entities:
                    edges.append((sid, to, props))
                    if to not in seen:
                        seen.add(to); queue.append(to)
            for kind, frm, _ in self.inc.get(sid, []):
                if kind == SEQUENCE and frm in self.entities and frm not in seen:
                    seen.add(frm); queue.append(frm)   # its edge is listed from its own side, once
        order = sorted(seen, key=lambda s: (self.first_no(self.entities[s]), s))
        rank = {s: i for i, s in enumerate(order)}
        edges.sort(key=lambda e: (rank[e[0]], rank[e[1]], e[2].get("discriminator") or ""))
        return {"nodes": [{"id": s, **self.place_of(s)} for s in order],
                "edges": [{"from": frm, "to": to, "transition": p.get("transition"), "trigger": p.get("trigger"),
                           **({"discriminator": p["discriminator"]} if p.get("discriminator") else {})} for frm, to, p in edges]}

    def slots_of(self, st: dict) -> dict:
        """What a statement shows in its slots: its own, then the value each asserted dimension axis gives it,
        by slot key (spec §4.1) — the one place the two meet, so the card, the tree and the counts agree."""
        return {**(st.get("slots") or {}), **dict(sorted(self.values.get(st["id"], {}).items()))}

    def filled(self, st: dict) -> list[tuple[str, str]]:
        return filled(st, self.slots_of(st))

    def of_type(self, t: str):
        return [e for e in self.entities.values() if e.get("type") == t]

    def review_of(self, eid: str) -> str:
        """An entity's review status as a program reads it (`meta.review`, the card's `citation.review`; spec §8): the
        claims of the attestations that cover it and still hold, in REVIEW_CLAIMS' order, joined by ", "; `stale`
        where every one that covers it is stale; `pending` where none covers it. Derived, never stored."""
        rows = self.attested.get(eid, [])
        holding = {r["claim"] for r in rows if not r["stale"]}
        return ", ".join(c for c in REVIEW_CLAIMS if c in holding) or ("stale" if rows else "pending")

    def source_of(self, claim: dict) -> str:
        return claim["source"]["at"].split("#", 1)[0]

    def claims_for(self, statement_id: str) -> list[dict]:
        """Claims linked to a statement by supports/contests, with the edge kind: the supporting ones first, each
        group in printed order (printed_key)."""
        rows = []
        for kind, frm, _ in self.inc.get(statement_id, []):
            if kind in CLAIM_EDGES and frm in self.entities:
                rows.append({"edge": kind, **self.claim_view(self.entities[frm])})
        rows.sort(key=lambda r: (r["edge"] != "supports", self.printed_key(r)))
        return rows

    def passage_of(self, claim: dict) -> dict:
        """A claim as a card names it beside another: its sentence, where it stands — recommendation number, page,
        section — and the link into its source, searching its quote."""
        page = page_of(claim["source"]["at"])
        page = str(page) if page is not None else None
        url = self.entities.get(self.source_of(claim), {}).get("url", "")
        return {"id": claim["id"], "kind": claim.get("kind"), "label": claim["label"], "lang": claim["lang"], "source": self.source_of(claim),
                "recommendation_no": claim.get("recommendation_no"), "page": page, "section": claim.get("section"),
                "quote": quote_of(claim["source"]), "link": source_link(url, page, quote_of(claim["source"])), **cell_of(claim["source"])}

    def disagreements_of(self, claim_id: str, besides=frozenset()) -> list[dict]:
        """The other printings a claim disagrees with (spec §5 `disagrees_with`): the edge is symmetric, so both
        directions count, each other claim once, as passage_of() names it, in the source's order — by page, then
        recommendation number —, with the edge's `rationale`, which quotes both sides and says what they differ in
        (modelling, so the card tags it), its language, and the edge's `severity` with its `severity_reason`: critical
        where the two lead, for the same patient, to another decision, minor otherwise. Every one is returned; the card
        of a recommendation shows the critical ones, the passage's page every one (#480). `besides` leaves out claims
        the caller shows beside this one already (a concept's other printings). Read off the edges, never composed: no
        side is marked as the right one."""
        edges = {to: props for kind, to, props in self.out.get(claim_id, []) if kind == "disagrees_with"}
        edges.update({frm: props for kind, frm, props in self.inc.get(claim_id, []) if kind == "disagrees_with"})
        rows = [{**self.passage_of(self.entities[o]), "rationale": edges[o].get("rationale"), "rationale_lang": edges[o].get("lang"),
                 "severity": edges[o].get("severity"), "severity_reason": edges[o].get("severity_reason"),
                 # the source's own ranking of the two, read from this claim's side (spec §5.2 "A precedence clause")
                 **({"precedence": {"side": "prevails" if edges[o]["prevails"] == claim_id else "subordinate", "reason": edges[o]["precedence_reason"],
                                    "clause": self.passage_of(self.entities[edges[o]["precedence_clause"]]) if edges[o].get("precedence_clause") else None}}
                    if edges[o].get("prevails") else {})}
                for o in set(edges) - set(besides) - {claim_id} if o in self.entities]
        return sorted(rows, key=lambda r: (int(r["page"]) if r["page"] else 0, self.no_key(r), r["id"]))

    def claim_view(self, claim: dict) -> dict:
        at = claim["source"]["at"]
        src_id, _, frag = at.partition("#")
        page = frag.split("=", 1)[1] if frag.startswith("page=") else None
        src = self.entities.get(src_id, {})
        link = src.get("url", "")
        if link and page:
            link = source_link(link, page, quote_of(claim["source"]))
        row = {k: claim.get(k) for k in ("id", "kind", "recommendation_no", "section", "label", "grade", "verb", "direction", "consensus",
                                         "consensus_share", "evidence", "lang")}
        if claim.get("basis"):   # what the box prints beside its grade (spec §3.1); only where the claim carries one
            row["basis"] = claim["basis"]
        row.update({"quote": quote_of(claim["source"]), **cell_of(claim["source"]), "page": page, "source": src_id, "source_title": src.get("title"), "source_short": src.get("short_label"), "source_lang": src.get("lang"), "link": link})
        # the claim read in its grading scheme (spec §3.1). Whether it is open: its grade decides where the scheme makes
        # the grade one for or one against (never open, whatever its verb) or open (open, with or without a verb), its
        # verb's wording otherwise — a grade that fixes neither, or no grade. The verb as the sentence says it: the
        # wording, or for a claim against the negated form the scheme prints — its own grade's entry where that entry
        # gives the claim's verb, else the entry the verb is read in —, never the wording with a word appended, and
        # none where the scheme gives no negated form. Whether its grade is one that fixes no wording (an expert consensus)
        wording, grade = self.wording_of(src_id, claim.get("verb")), self.grade_of(src_id, claim.get("grade"))
        # A wording whose negated form alone is open ("not mandatory", spec §5.2) weighs only in a claim against
        weighs = wording.get("open") or (claim.get("direction") == "against" and wording.get("negated_open"))
        row["open"] = False if grade.get("direction") else True if grade.get("open") else bool(weighs)
        said = grade if claim.get("verb") and grade.get("verb") == claim["verb"] else wording
        row["says"] = (said.get("negated") if claim.get("direction") == "against" else claim["verb"]) if claim.get("verb") else None
        row["unworded"] = bool(grade) and not grade.get("verb")
        for kind, frm, _ in self.inc.get(claim["id"], []):   # what the body text adds to this claim (spec §5)
            if kind in BODY_TEXT and frm in self.entities:
                b = self.entities[frm]
                frag = b["source"]["at"].partition("#")[2]
                row.setdefault("body", []).append({"kind": kind, "id": frm, "label": b["label"], "quote": quote_of(b["source"]), **cell_of(b["source"]), "lang": b["lang"],
                                                   "page": frag.split("=", 1)[1] if frag.startswith("page=") else None, "section": b.get("section"),
                                                   "link": source_link(src.get("url", ""), frag.split("=", 1)[1] if frag.startswith("page=") else None, quote_of(b["source"])),
                                                   **({"suspected_error": b["suspected_error"]} if b.get("suspected_error") else {}),
                                                   **({"disagrees_with": d} if (d := self.disagreements_of(frm)) else {})})
        if claim.get("suspected_error"):   # the project's reading that the place is printed in error (spec §5.2)
            row["suspected_error"] = claim["suspected_error"]
        disagree = self.disagreements_of(claim["id"])   # the source's other printings of what this claim says (spec §5)
        if disagree:
            row["disagrees_with"] = disagree
        for kind, to, _ in self.out.get(claim["id"], []):
            if kind in CLAIM_EDGES:
                row.setdefault("statements", []).append({"edge": kind, "id": to, "label": self.entities.get(to, {}).get("label", to)})
        return row

    def families_of(self, concept_id: str) -> list[dict]:
        """The families a concept belongs to — every concept above it along `broader` (spec §5), nearest
        first; a concept with two parents lists both. Grouping only: nothing is inherited along the edge."""
        rows, seen, queue = [], {concept_id}, [concept_id]
        while queue:
            for kind, to, _ in sorted(self.out.get(queue.pop(0), []), key=lambda e: e[1]):
                if kind == "broader" and to in self.entities and to not in seen:
                    seen.add(to); queue.append(to)
                    rows.append({"id": to, "label": self.entities[to]["label"]})
        return rows

    def uses_of(self, concept_id: str) -> list[dict]:
        rows = []
        for st in self.of_type("statement"):
            for slot, cid in self.filled(st):
                if cid == concept_id:
                    rows.append({"id": st["id"], "label": st["label"], "lang": st["lang"], "slot": slot})
        rows.sort(key=lambda r: r["id"])
        return rows


def derivation_of(pool: "Pool", cid: str) -> dict:
    """Whether a concept is derived or stated, and by which rule (spec §3.2, docs/publication.md §3 zone 5):
    computed from its `defined_by` edges, never read off the concept — `derived` with the rules they reach,
    `stated` with none. `rules` is a list: one rule, or one per printing where the source prints the rule
    differently in several places (spec §5), in the source's order, every printing shown and none chosen —
    nothing computes a "true" rule from them. Each rule is a tree of claims, each node its claim (sentence, page, section,
    the link into the source) with the `threshold` it prints, its quantity and reference quantity resolved
    to their concepts, or the `combination` it quotes: the operator, `n`, the connective as printed with its
    pages and the link to its first quote, the reading, and its parts, each such a node in turn (spec §3.1,
    operators nesting through claims); a `sum` also its `points`, one per part and in its order, each as its row
    prints it — strings, never added up (spec §3.1). Nothing is composed and no operator is assumed: a claim without a
    combination is a single rule. A threshold whose quantity (or reference quantity) is itself derived — a score,
    the quantity a points table defines — carries that quantity's `derivation` and `rules` on the resolved
    quantity, by this same path, so that the bound a recommendation puts on a score opens to the score's criteria
    and their points; a stated quantity is resolved as before. The card shows every node that is not a sum's part by
    its claim's sentence, whether or not it prints a threshold: the sentence prints the number with the words that
    qualify it, and says itself whether a number is printed — nothing in the pool tells a quantity-like rule from a
    categorical one, so no "no threshold given" is claimed; the `threshold` stays in the node for programs. A node whose claim disagrees with another printing than its concept's own
    carries it (`disagrees_with`, Pool.disagreements_of). One code path for whatever row the concept stands in —
    anchor, condition or any other — and for the concept's own page."""
    ref = lambda q: {"id": q, "label": pool.entities[q].get("short_label") or pool.entities[q]["label"], "lang": pool.entities[q]["lang"]} \
        if q in pool.entities else {"id": q, "label": q, "lang": None}
    printings_of = lambda c: sorted((to for kind, to, _ in pool.out.get(c, []) if kind == "defined_by" and to in pool.entities),
                                    key=lambda x: (page_of(pool.entities[x]["source"]["at"]) or 0, x))
    def quantity(q: str, above: frozenset) -> dict:
        """A threshold's quantity resolved to its concept — and, where that concept is derived and not already on
        the way here (a rule that bounds its own concept would loop), with its rules under it."""
        row, printings = ref(q), printings_of(q)
        if printings and q not in above:
            row.update(derivation="derived", rules=[node(to, printings, above | {q}) for to in dict.fromkeys(printings) if to not in above])
        return row
    def node(claim_id: str, printings: list, above: frozenset) -> dict:
        claim = pool.entities[claim_id]
        view = pool.claim_view(claim)
        row = {k: view.get(k) for k in ("id", "kind", "label", "lang", "page", "section", "link", "quote")}
        row.update({k: view[k] for k in ("cell", "suspected_error") if k in view})
        disagree = pool.disagreements_of(claim_id, besides=frozenset(printings))   # the concept's other printings stand beside it
        if disagree:
            row["disagrees_with"] = disagree
        t, here = claim.get("threshold"), above | {claim_id}
        row["threshold"] = {**{k: t.get(k) for k in ("comparator", "value", "unit", "when")}, "quantity": quantity(t["quantity"], here),
                            "relative_to": quantity(t["relative_to"], here) if t.get("relative_to") else None} if t else None
        comb, row["combination"] = claim.get("combination"), None
        if comb:
            refs = comb.get("source") or []
            refs = [refs] if isinstance(refs, dict) else refs
            pages = list(dict.fromkeys(r["at"].partition("#page=")[2] for r in refs if "#page=" in r["at"]))
            url = pool.entities.get(view["source"], {}).get("url", "")
            # each part with the points its row prints, kept beside it so that a part left out keeps the rest in step
            parts = [(p, pts) for p, pts in zip(comb.get("of") or [], comb.get("points") or [None] * len(comb.get("of") or []))
                     if p in pool.entities and p not in here]   # the validator refuses a cycle
            row["combination"] = {**{k: comb.get(k) for k in ("operator", "n", "connective", "rationale")}, "pages": pages,
                                  "link": source_link(url, pages[0], refs[0]["quote"]) if pages else None,
                                  "of": [node(p, printings, here) for p, _ in parts],
                                  **({"points": [pts for _, pts in parts]} if "points" in comb else {})}
        return row
    printings = printings_of(cid)
    return {"derivation": "derived" if printings else "stated",
            "rules": [node(to, printings, frozenset({cid})) for to in dict.fromkeys(printings)]}


def criteria_of(rule: dict) -> list[dict]:
    """The single criteria of a rule's tree (derivation_of), in its order: what a reader sets one by one
    (docs/publication.md §3 "The checklist"). None where the tree adds points up (a `sum`) or leaves a combination's
    parts unnamed: then setting criteria would not be the rule."""
    comb = rule.get("combination")
    if not comb:
        return [rule]
    if comb["operator"] == "sum" or not comb["of"]:
        return []
    parts = [criteria_of(p) for p in comb["of"]]
    return [c for p in parts for c in p] if all(parts) else []


def source_link(url: str, page: str | None, quote: str) -> str:
    """The link into a PDF source (docs/publication.md §5, spec §6.1): the physical page, and the
    quote as a search so that viewers which understand it highlight the passage — Firefox's
    pdf.js (`phrase=true` makes it search the whole quote, not its words) and Acrobat do; Chrome,
    Edge and Safari ignore the search and still land on the page."""
    if not url or not page:
        return url
    return f"{url}#page={page}&search={urlquote(quote, safe='')}&phrase=true"


def natural(s: str):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", s)]


def numeral(value) -> bool:
    """Whether a threshold's value is printed as a number alone — digits with any decimal or group separator, or a
    range of two ("2", "1,5", "50 000", "65 – 74") —, so that the card joins it to a relative threshold's reference
    quantity by its own sign, "× <reference>" (docs/publication.md §3 zone 5). A value that prints a sign or a word of
    its own beside or instead of its digits ("2x", "Dreifach") is shown as printed, nothing added to it. Nothing reads
    what the value says beyond whether it is digits: no sign, word or language is recognised."""
    n = r"\d(?:[\d\s.,]*\d)?"
    return re.fullmatch(rf"{n}(?:\s*[–-]\s*{n})?", str(value).strip()) is not None


def numbered(no) -> bool:
    """Whether a `recommendation_no` is a number — digits, dot-separated ("2.1", "10.4") — which the card cites after
    its word for a recommendation; anything else ("Definition 1") names itself and is cited as printed."""
    return re.fullmatch(r"\d+(?:\.\d+)*", str(no).strip()) is not None


def page_of(at: str) -> int | None:
    """The physical page a reference's fragment names (`#page=N`), or None."""
    frag = str(at).partition("#")[2]
    return int(frag[5:]) if frag.startswith("page=") and frag[5:].isdigit() else None


# ── views ───────────────────────────────────────────────────────────────────

def members_of(view: dict, pool: Pool) -> dict[str, dict]:
    """Resolve a view's filter to its member entities (docs/publication.md §2, spec §4): the selection
    forms `sources` and, narrowing it, `section: {source, under}` — the claims of that source whose
    section is `under` or beneath it (schema x-view-filters, spec §6.7). A filter selects; it never
    adds a node or an edge."""
    f = view["filter"]
    if view["view_kind"] != "selection" or "sources" not in f:
        raise SystemExit(f"{view['id']}: only selection views over `sources` are built yet")
    sec = f.get("section")
    if sec and not any(under(str(sec["under"]), e.get("section")) for e in pool.entities[sec["source"]].get("outline") or []):
        raise SystemExit(f"{view['id']}: section {sec['under']!r} is not in the outline of {sec['source']}")
    members: dict[str, dict] = {}
    for src in f["sources"]:
        members[src] = pool.entities[src]
    for claim in pool.of_type("claim"):
        if pool.source_of(claim) in f["sources"] and (not sec or pool.source_of(claim) != sec["source"] or under(str(sec["under"]), claim.get("section"))):
            members[claim["id"]] = claim
            for kind, to, _ in pool.out.get(claim["id"], []):
                if kind in CLAIM_EDGES and to in pool.entities:
                    members[to] = pool.entities[to]
    for ent in list(members.values()):
        if ent.get("type") == "statement":
            for _, cid in pool.filled(ent):
                if cid in pool.entities:
                    members[cid] = pool.entities[cid]
    # and the families above them (spec §5 broader) — and, in a view that declares a scope tree, the
    # concepts above them along its scope edges up to its `scope_root` (spec §4, §5 `in_scope_of`)
    up = ("broader", "in_scope_of") if view.get("scope_root") else ("broader",)
    queue = [m["id"] for m in members.values() if m.get("type") == "concept"]
    while queue:
        for kind, to, _ in pool.out.get(queue.pop(), []):
            if kind in up and to in pool.entities and to not in members:
                members[to] = pool.entities[to]
                queue.append(to)
    return members


def tree_axis(view: dict, pool: Pool) -> dict | None:
    """The axis that draws a view's tree of patient groups (spec §4.1 "4. Shown"): the first entry of its
    `group_by` when that is a hierarchy over the view's anchor slot (`population` where it declares none),
    else none — then the patient groups are unfolded. The validator requires one of a view with a scope root."""
    first = pool.entities.get(((view.get("group_by") or [None])[0]) or "")
    slot = view.get("anchor_slot") or "population"
    return first if first and first.get("carrier") == "hierarchy" and first.get("slot") == slot else None


def respect_of(axis: dict | None, pool: Pool) -> dict[str, list[tuple[str, str, list[str]]]]:
    """A hierarchy axis's placements as the edges they choose, concept → [(kind, parent, condition)]: each
    placement is the `broader` or `in_scope_of` edge of the pool from the concept to its parent (spec §4.1 —
    the axis chooses, the pool states; the validator has checked the edge exists), read with its kind and,
    for a scope edge, its condition. Nothing for no axis."""
    rows: dict[str, list[tuple[str, str, list[str]]]] = defaultdict(list)
    for c, value in ((axis or {}).get("placements") or {}).items():
        for parent in places(value):
            edge = next(((kind, props) for kind, to, props in pool.out.get(c, []) if to == parent and kind in ("broader", "in_scope_of")), None)
            if edge is None:
                raise SystemExit(f"{axis['id']}: {c} is placed under {parent}, but the pool holds no broader or in_scope_of edge between them")
            kind, props = edge
            rows[c].append((kind, parent, [props["condition"]] if props.get("condition") else []))
    return rows


def scope_of(view: dict, members: dict[str, dict], pool: Pool) -> dict | None:
    """The scope tree of a view that declares `anchor_slot` and `scope_root` (spec §4, §5 `in_scope_of`),
    or None for a view that declares neither — which is then read exactly as before.

    The tree is drawn by the view's first axis (tree_axis): the `broader` and scope edges its placements
    choose, the scope edges on a path that ends at the root (open-questions.md → scope-edge-pinning: what the
    model says today). For every concept in it, the origin of what the view shows for it:
    `own` — the statements anchored on the concept itself, in the view's `anchor_slot`; and `general` — the
    statements that apply generally to it: those anchored on the upper end of a scope edge whose lower end
    the concept reaches (itself, or upwards along the tree). A path must end in a scope edge, so that along
    `broader` alone nothing moves (spec §5): a family's own statements never reach its members, while what
    the guideline addresses to a family through a scope edge reaches every special case of it. Each entry
    names the anchor, the lower end of the scope edge it came through (`via`) and the `condition` — every
    condition of the scope edges on the path, all holding at once; of several paths the one with the fewest
    conditions counts (an unconditional path makes it unconditional), ties by the conditions' ids. Nothing
    is merged: a statement stays `own` of its anchor only, and the junction's count stays its own."""
    root, slot = view.get("scope_root"), view.get("anchor_slot")
    if not root:
        return None
    if slot != "population":
        raise SystemExit(f"{view['id']}: anchor_slot {slot!r}; only a scope tree over `population` is built yet")
    axis = tree_axis(view, pool)
    if axis is None:
        raise SystemExit(f"{view['id']}: declares scope_root, but its group_by does not begin with a hierarchy axis over {slot!r}")
    chosen = respect_of(axis, pool)
    down: dict[str, list[str]] = defaultdict(list)   # to → [from], over the chosen edges, for what reaches the root
    for frm, rows in chosen.items():
        for _, to, _ in rows:
            down[to].append(frm)
    reach, stack = {root}, [root]
    while stack:
        for frm in down.get(stack.pop(), []):
            if frm not in reach:
                reach.add(frm); stack.append(frm)
    up: dict[str, list[tuple[str, str, list[str]]]] = defaultdict(list)   # from → [(kind, to, condition)], the view's tree
    for frm, rows in sorted(chosen.items()):
        for kind, to, cond in rows:
            if frm in members and to in members and (kind == "broader" or to in reach):
                up[frm].append((kind, to, cond))
    statements = sorted((m for m in members.values() if m.get("type") == "statement"), key=lambda s: pool.first_no(s) + (s["id"],))
    own: dict[str, list[str]] = defaultdict(list)
    for st in statements:
        for cid in fillers(st, slot):
            own[cid].append(st["id"])
    concepts: dict[str, dict] = {}
    for c in sorted(cid for cid in members if cid in reach):
        best: dict[str, tuple[list[str], str]] = {}   # anchor → (condition, via)
        def walk(at, cond, trail):
            for kind, to, c2 in up.get(at, []):
                if to in trail:
                    continue
                now = sorted(set(cond) | set(c2))
                if kind == "in_scope_of":
                    old = best.get(to)
                    if old is None or (len(now), now) < (len(old[0]), old[0]):
                        best[to] = (now, at)
                walk(to, now, trail | {to})
        walk(c, [], {c})
        general = [{"id": sid, "anchor": a, "via": via, "condition": cond}
                   for a, (cond, via) in best.items() for sid in own.get(a, [])]
        order = {st["id"]: i for i, st in enumerate(statements)}
        general.sort(key=lambda g: order[g["id"]])
        if own.get(c) or general:
            concepts[c] = {"own": own.get(c, []), "general": general}
    return {"anchor_slot": slot, "root": root, "concepts": concepts,
            "up": {c: [(k, to) for k, to, _ in edges] for c, edges in up.items()}}


def title_of(view: dict, members: dict[str, dict], root: bool = False) -> str:
    """What a view is called: its one source's title (several sources give the view its id), and for a
    `section` view the section's number and title after it — alone at the root of the tree (`root`),
    where the box is small and the sheet beside it names the source."""
    sources = [members[s] for s in view["filter"]["sources"]]
    sec = view["filter"].get("section")
    title = sources[0]["title"] if len(sources) == 1 else view["id"].split("/", 1)[1]
    if sec:
        entry = next(e for e in members[sec["source"]].get("outline") or [] if str(e.get("section")) == str(sec["under"]))
        return f"{entry['section']} {entry['title']}" if root else f"{title} — {entry['section']} {entry['title']}"
    return title


def clip(text: str, limit: int = 60) -> str:
    """A label the box rule allows (schema short_text: 60 characters): cut at a word boundary with an
    ellipsis only when the text is longer — a title from an outline has no short form of its own."""
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:–-")
    return cut + "…"


def groupings_of(view: dict, members: dict[str, dict], pool: Pool, scope: dict | None = None) -> list[dict]:
    """One decision tree per grouping the view offers, in the order of its switch (spec §4.1 "4. Shown",
    docs/publication.md §3): its tree of patient groups first — the first axis of `group_by` when that is a
    hierarchy over the anchor slot (tree_axis), else the patient groups unfolded under the table's word;
    then the chapters of the view's sources — built in for every view, derived from the claims' sections
    and the sources' outline (spec §6.7), no axis entity behind it; then each other axis of `group_by` by
    its label — the validator has checked that each is asserted for this view. Every grouping is one
    description the one derivation reads: a question and a partition of the statements into its answers
    (chapters, a dimension axis), or the placements the families come from (a hierarchy axis other than
    the first), or neither (the tree of patient groups)."""
    lang = members[view["filter"]["sources"][0]]["lang"]
    page_lang = lang_now()
    if page_lang not in WORDS:
        raise SystemExit(f"{view['id']}: no words for language {page_lang!r} — add a row to WORDS in tools/build.py")
    words = WORDS[page_lang]   # the page language's, the view's (docs/publication.md §3 "Language")
    statements = [m for m in members.values() if m["type"] == "statement"]
    short = lambda cid: members[cid].get("short_label") or members[cid]["label"] if cid in members else cid
    text_of = lambda cid: " ".join(filter(None, [members[cid]["label"], members[cid].get("short_label")])) if cid in members else cid

    def by_section() -> list[dict]:
        """The top-level sections of every source of the view, in outline order; a statement is behind each
        chapter one of its claims' `section` lies in, so one supported from two chapters is under both."""
        rows = []
        for sid in view["filter"]["sources"]:
            src = members[sid]
            for e in src.get("outline") or []:
                sec = str(e.get("section"))
                if "." in sec:
                    continue
                sts = [st for st in statements if any(under(sec, c.get("section")) for c in pool.claims_for(st["id"]))]
                rows.append({"id": f"{CHAPTERS}:{sid}:{sec}", "ref": "", "label": clip(f"{sec} {e['title']}"), "text": f"{sec} {e['title']}",
                             "lang": src["lang"], "facets": [], "statements": sts})
        return rows

    def by_slot(axis: dict) -> list[dict]:
        """A dimension axis's values in the declared order; a statement is behind the value the axis gives it."""
        slot = axis["slot"]
        return [{"id": v, "ref": v, "label": short(v), "text": text_of(v), "lang": members[v]["lang"] if v in members else lang,
                 "facets": [members[v]["facet"]] if members.get(v, {}).get("facet") else [],
                 "statements": [st for st in statements if v in fillers(st, slot, pool.slots_of(st))]} for v in axis["values"]]

    # each grouping's kind and short label are set here, by the code path that builds it — an axis's `carrier`
    # and `short_label`, `outline` for the chapters, `hierarchy` for patient groups without an axis, drawn by the
    # hierarchy code with nothing to fold (or the scope tree) — read by the files for programs, not by the page
    first = tree_axis(view, pool)
    head = {"axis": first["id"], "label": first["label"], "lang": first["lang"], "kind": first["carrier"], "short_label": first.get("short_label")} \
        if first else {"axis": "", "label": words["plain"], "lang": page_lang, "kind": "hierarchy", "short_label": None}
    # a view that declares `path_by` asks that dimension inside every patient group of its first tree, and in no other
    path = pool.entities.get(view.get("path_by") or "")
    path = {"slot": path["slot"], "question": path.get("question") or words["axis"].format(label=path.get("short_label") or path["label"]),
            "lang": path["lang"] if path.get("question") else page_lang, "answers": by_slot(path)} if path else None
    rows = [{**head, **decision_tree_of(view, members, pool, scope=scope, path=path)},
            {"axis": CHAPTERS, "label": words["chapter"], "lang": page_lang, "kind": "outline", "short_label": None,
             **decision_tree_of(view, members, pool, question=(f"q:{view['id']}:{CHAPTERS}", words["section"], page_lang), partition=by_section(), scope=scope)}]
    for aid in (view.get("group_by") or [])[1 if first else 0:]:
        axis = pool.entities[aid]
        asked = axis.get("question") or words["axis"].format(label=axis.get("short_label") or axis["label"])   # the axis's own, else the table's form
        asked_lang = axis["lang"] if axis.get("question") else page_lang
        tree = (decision_tree_of(view, members, pool, question=(f"q:{view['id']}:{axis['slot']}", asked, asked_lang), partition=by_slot(axis), scope=scope)
                if axis["carrier"] == "dimension" else decision_tree_of(view, members, pool, hierarchy_axis=axis))
        rows.append({"axis": aid, "label": axis["label"], "lang": axis["lang"], "kind": axis["carrier"], "short_label": axis.get("short_label"), **tree})
    return rows


def appearances(groupings: list[dict]) -> dict[str, dict[str, list[str]]]:
    """Where each entity appears in each grouping of one view (docs/publication.md §4, a concept's `appears_in`):
    entity → {the grouping's `axis` → the ids of the nodes that name it, in the tree's order, each once}. A node
    names the entity of its `ref`, and every entity an edge leading to it names in `refs` — an answer's group or
    value, a statement's conditions, which have no node of their own —: the page's own rule for where an entity
    appears (graph.js `naming`). Read from the groupings as the page draws them, never derived a second time, and
    from the tree's shape alone: no slot, axis, question or which grouping comes first. A grouping in which an
    entity appears nowhere is not listed for it."""
    rows: dict[str, dict[str, list[str]]] = defaultdict(dict)
    for g in groupings:
        led: dict[str, list[str]] = defaultdict(list)   # node → the entities the edges leading to it name
        for e in g["edges"]:
            led[e["to"]].extend(e.get("refs", []))
        for n in g["nodes"]:
            for r in dict.fromkeys(([n["ref"]] if n.get("ref") else []) + led.get(n["id"], [])):
                rows[r].setdefault(g["axis"], []).append(n["id"])
    return rows


# ── the files for programs (docs/publication.md §2, §4 "Files for programs", §8 Layer 0) ─────────────────
# Read from the groupings as the page draws them, by the tree's shape alone: node types, edge kinds, `ref`
# and `refs` — never which grouping comes first, a slot or a question's words.

LEAN_NODE = ("id", "ref", "type", "label", "lang", "direction", "grade", "verb", "no", "sections", "facets",
             "group", "general", "against", "contested")   # a node minus its content: no `text`, no `full`
LEAN_EDGE = ("from", "to", "kind", "label", "refs")          # an edge minus its `text`
DRAWN = ("axis", "label", "lang", "nodes", "edges")           # what the view JSON and the page carry of a grouping
PLAIN = "plain"   # the tree file of a grouping no axis stands behind (`axis` ""), beside `section` and `axes/<id>`


def lean(row: dict, keys: tuple[str, ...]) -> dict:
    return {k: row[k] for k in keys if k in row}


def tree_path(axis: str) -> str:
    """Where a grouping's tree file lies inside its view's directory: `trees/<axis>.json` — `trees/axes/<id>.json`
    for an axis, `trees/section.json` for the chapters — and `trees/plain.json` for a grouping without an axis.
    No reader derives it: the index gives each file's URL."""
    return f"trees/{axis or PLAIN}.json"


def root_question(g: dict) -> dict | None:
    """The question a grouping's root asks: the question node its root's `flow` edge leads to."""
    nodes = {n["id"]: n for n in g["nodes"]}
    roots = {n["id"] for n in g["nodes"] if n["type"] == "root"}
    q = next((nodes[e["to"]] for e in g["edges"] if e["from"] in roots and e["kind"] == "flow"
              and nodes.get(e["to"], {}).get("type") == "question"), None)
    return {"label": q["label"], "lang": q["lang"]} if q else None


def grouping_entry(g: dict, first: bool, tree_url: str) -> dict:
    """A grouping as the index and the per-view file list it: its id (`axis`), words, kind, whether the page
    opens with it, the question its root asks and its tree file's URL."""
    return {"axis": g["axis"], "label": g["label"], "short_label": g.get("short_label"), "lang": g["lang"],
            "kind": g["kind"], "default": first, "question": root_question(g), "tree": tree_url}


def tree_file(view_id: str, g: dict, commit: str) -> dict:
    """One grouping's tree file: its axis, words, kind and language, its nodes and edges minus content."""
    return {"view": view_id, "commit": commit, **{k: g.get(k) for k in ("axis", "label", "short_label", "kind", "lang")},
            "nodes": [lean(n, LEAN_NODE) for n in g["nodes"]], "edges": [lean(e, LEAN_EDGE) for e in g["edges"]]}


def search_file(view_id: str, commit: str, statements: list[dict], filled_of, groupings: list[dict],
                entities: dict[str, dict], scope: dict | None) -> dict:
    """A view's search file: one entry per statement, by the words its box shows and its slot concepts, with the
    direction, grade and verb its box carries in the tree; one per concept its statements hold in a slot, a node or
    answer of any grouping names, or its scope tree has as root, by label and short label, with the slots it holds
    and, in a view with a scope tree, the statements that apply generally to it as `scope.concepts` gives them. Ids
    and modelling words only: no claim sentence, no quote, no card, no rule."""
    box: dict[str, dict] = {}
    for g in groupings:
        for n in g["nodes"]:
            if n["type"] == "statement":
                box.setdefault(n["ref"], {k: n.get(k) for k in ("direction", "grade", "verb")})
    held: dict[str, list[str]] = defaultdict(list)   # concept → the slots it holds in the view's statements
    entries = []
    for st in sorted(statements, key=lambda s: s["id"]):
        slots: dict[str, list[str]] = defaultdict(list)
        for slot, cid in filled_of(st):
            slots[slot].append(cid)
            if slot not in held[cid]:
                held[cid].append(slot)
        if st["id"] not in box:
            raise SystemExit(f"{view_id}: {st['id']} is in no grouping")
        words = {"short_label": st["short_label"]} if st.get("short_label") else {"label": st["label"]}
        entries.append({"id": st["id"], "kind": "statement", "lang": st["lang"], **words, "slots": dict(slots), **box[st["id"]]})
    named = set(held) | {n["ref"] for g in groupings for n in g["nodes"] if n.get("ref")} \
        | {r for g in groupings for e in g["edges"] for r in e.get("refs", [])} | ({scope["root"]} if scope else set())
    for cid in sorted(named):
        c = entities.get(cid)
        if c is not None and c.get("type") != "concept":
            continue   # a node's statement or source
        row = {"id": cid, "kind": "concept"}
        if c is not None:   # a reference outside the pool (a terminology not imported) stays its id
            row.update({"lang": c["lang"], "label": c["label"], **({"short_label": c["short_label"]} if c.get("short_label") else {})})
        row["slots"] = held.get(cid, [])
        general = (scope["concepts"].get(cid) or {}).get("general") if scope else None
        if general:
            row["general"] = general
        entries.append(row)
    return {"view": view_id, "commit": commit, "entries": entries}


TIMELINE_SEGMENT = "timeline"   # a view's time rules on a page of their own: <view-id>/timeline/ (docs/publication.md §2, §3)
UNIT_DAYS = {"minute": 1 / 1440, "hour": 1 / 24, "day": 1, "week": 7, "month": 30, "year": 365}   # the drawing's scale, never a deadline


def timeline_of(members: dict[str, dict], pool: "Pool") -> tuple[list[dict], list[dict]]:
    """A view's time rules (spec §3.1 `timing`) as its timeline draws them (docs/publication.md §3 "The timeline"): the
    rules that name an anchor and a number, by anchor as printed, each placed on that anchor's scale in percent of its
    width; and the rest, in their words. An article before an anchor and its case make no other anchor, nor does an
    abbreviation (a single word that begins another single one, "rand" of "randomisation"); nothing else is merged,
    since two wordings may mean two events. One code path, read off the claims alone."""
    rules = []
    for c in (m for m in members.values() if m["type"] == "claim"):
        view = pool.claim_view(c)
        held = sorted(to for k, to, _ in pool.out.get(c["id"], []) if k == "supports" and to in members)
        st = members[held[0]] if len(held) == 1 else None   # a rule several statements share is named by its own sentence
        for p in c.get("timing") or []:
            rules.append({**p, "claim": c["id"], "lang": c["lang"], "page": view["page"], "link": view["link"], "statement": st["id"] if st else None,
                          "applies_if": p["applies_if"] if p.get("applies_if") and p["applies_if"] not in p["printed"] else None,
                          "label": (st.get("short_label") or st["label"]) if st else c["label"], "place": (page_number(c), c.get("order") or 0)})
    bare = lambda a: re.sub(r"^(the|a|an|der|die|das|dem|den|des) ", "", a.strip().lower())
    names = {bare(r["anchor"]) for r in rules if r.get("anchor")}
    whole = lambda n: next((m for m in sorted(names) if m != n and m.startswith(n) and " " not in m + n), n)
    def numbers(r):
        return [r[k] for k in ("lower", "upper", "value") if k in r] + list(r.get("values") or [])
    drawn: dict[str, list[dict]] = defaultdict(list)
    others = []
    for r in sorted(rules, key=lambda r: r["place"]):
        if r.get("anchor") and r.get("relation") and numbers(r) and r["kind"] in ("offset", "maximum", "minimum", "window"):
            drawn[whole(bare(r["anchor"]))].append(r)
        else:
            others.append(r)
    scales = []
    for anchor, rows in drawn.items():
        sign = lambda r: -1 if r["relation"] == "before" else 1
        at = lambda r, v: sign(r) * v * UNIT_DAYS[r["unit"]]
        points = [(at(r, v), v, r["unit"]) for r in rows for v in numbers(r)]
        lo, hi = min(0, min(points)[0]), max(0, max(points)[0])
        span = (hi - lo) / 0.92   # a margin at the far end, where a minimum stays open
        left = lo - (span - (hi - lo) if lo and not hi else 0)
        pct = lambda d: round((d - left) / span * 100, 2)
        for r in rows:
            ds = sorted(at(r, v) for v in numbers(r))
            end = 100 if sign(r) > 0 else 0
            stretch = {"offset": [(d, None) for d in ds], "window": [(ds[0], ds[-1])], "maximum": [tuple(sorted((0, d))) for d in ds]}.get(r["kind"])
            r["before"] = sign(r) < 0
            r["bars"] = [{"left": pct(a), "width": round(pct(b) - pct(a), 2) if b is not None else None} for a, b in stretch] if stretch else \
                [{"left": min(pct(d), end), "width": round(abs(end - pct(d)), 2)} for d in ds]
        rows.sort(key=lambda r: (min(abs(at(r, v)) for v in numbers(r)), r["place"]))
        ends = [p for p in (min(points), max(points)) if p[0] in (lo, hi) and p[0]]
        scales.append({"anchor": max((r["anchor"] for r in rows), key=lambda a: (len(bare(a)), a)), "rules": rows, "zero": pct(0),
                       "ends": [{"at": pct(d), "value": v, "unit": u} for d, v, u in dict.fromkeys(ends)]})
    scales.sort(key=lambda g: (-len(g["rules"]), g["rules"][0]["place"]))
    return scales, others


PATH_SEGMENT = "sequence"   # the path view's pages under their view: <view-id>/sequence/<statement>/ (docs/publication.md §2, §3)


def path_of(statement_id: str, pool: Pool, page: dict) -> dict:
    """The path view of a statement (docs/publication.md §3 "The path view"): the chain it stands in, as Pool.chain_of
    walks it — the same from whichever member it is read, uncut — with what the page draws of it. `nodes`, a box per
    statement as the view's tree writes it (box_label), with its direction and whether it is contested, and the parts
    its card's steps name it by (title, chip, stamp); `steps`, one per `follows` edge in chain_of's order, from the
    earlier statement to the later, each with what its label says, one to a line: the transition read from the
    earlier statement (the page chrome's `after` word, as on the earlier one's card), the trigger's word, and the later
    statement's condition, written as the view page's condition answer writes it — each concept by its short form on a
    line of its own, every line after the first opened by the conjunction — behind the path view's frame
    (`path.condition`); and the edge's rationale, language and date, for the step's section. Each edge is a step of its
    own: two that lead to one statement are two labels and two arrows, nothing between them. Nothing is computed that
    the edges and the slots do not hold; no threshold, nothing inherited along the chain."""
    chain = pool.chain_of(statement_id)
    def box(sid: str) -> dict:
        st, claims = pool.entities[sid], pool.claims_for(sid)
        d = direction_of(claims)
        return {"id": sid, "label": box_label(st, claims, pool), "title": st.get("short_label") or st["label"], "lang": st["lang"],
                "direction": d["word"] if d else None, "glyph": d["glyph"] if d else None, "stamp": stamp_of(claims, pool),
                "contested": any(c["edge"] == "contests" for c in claims), **pool.place_of(sid)}
    nodes = [box(n["id"]) for n in chain["nodes"]]
    at = {n["id"]: n for n in nodes}
    def stored(e: dict) -> dict:   # the stored edge behind one of chain_of's, for its rationale
        return next(p for kind, to, p in pool.out.get(e["from"], [])
                    if kind == SEQUENCE and to == e["to"] and (p.get("discriminator") or "") == (e.get("discriminator") or ""))
    W = page["sequence"]
    steps = []
    for i, e in enumerate(chain["edges"]):
        later, earlier = pool.entities[e["from"]], at[e["to"]]
        lang = later["lang"]
        short = lambda cid: (pool.entities[cid].get("short_label") or pool.entities[cid]["label"]) if cid in pool.entities else cid
        conds = [short(c) for c in fillers(later, "condition")]
        lines = [page["path"]["condition"].format(condition=conds[0])] + [WORDS[lang_now()]["conjunction"] + " " + c for c in conds[1:]] if conds else []
        p = stored(e)
        words = {"transition": W["transitions"]["after"][e["transition"]], "trigger": W["triggers"][e["trigger"]]}
        steps.append({"id": f"step:{i}", "from": e["to"], "to": e["from"], "earlier": earlier, "later": at[e["from"]], "lang": lang,
                      "transition": e["transition"], "trigger": e["trigger"], **({"discriminator": e["discriminator"]} if e.get("discriminator") else {}),
                      "words": words, "condition_lines": lines, "label": "\n".join([words["transition"], words["trigger"], *lines]),
                      "rationale": p.get("rationale"), "rationale_lang": p.get("lang"), "as_of": p.get("as_of")})
    return {"nodes": nodes, "steps": steps}


def decision_tree_of(view: dict, members: dict[str, dict], pool: Pool, question: tuple[str, str, str] | None = None,
                     partition: list[dict] | None = None, hierarchy_axis: dict | None = None, scope: dict | None = None, path: dict | None = None) -> dict:
    """One decision tree for the whole view, derived from the statements' slots
    (docs/publication.md §3). The question nodes are ours; every answer on an edge and
    every box is a slot value or a claim's grade. Patient groups are the population
    concepts and the families above them, as the placements of a hierarchy axis choose them
    (spec §4.1), answers ordered by how many recommendations they lead to; a recommendation hangs
    from the group it was made for, never from a family. Layout and folding happen in the browser
    (dagre).

    The grouping chosen (spec §4.1 "4. Shown", groupings_of): nothing for the view's tree of patient
    groups, folded by its first axis (tree_axis) or unfolded without one; a `question` (node id, text, its language)
    with a `partition` of the statements into its answers — the chapters, or a dimension axis's values —
    asked first, the population question below each answer, folded by the same tree; or a
    `hierarchy_axis` whose placements replace the tree's as the families of the population question. Whatever the grouping cannot place is one answer, "not placed", last, at
    every depth where its question is asked; the shape, the folding and where a recommendation hangs
    stay the same, by one code path.

    With the view's `scope` (scope_of), the patient groups under every grouping but a hierarchy axis are
    its scope tree: the families are the concepts below the `scope_root`, reached along `broader` and
    `in_scope_of` alike, and the root itself is no family — its own statements, if any, are one answer
    among the families, with nothing below it. A junction carries `general`, the statements that apply
    generally to its concept (they hang where they were made for, never here, and are not counted).

    With a `path` (the view's `path_by`: a dimension axis's question and its values with their statements), a
    patient group's own recommendations hang below that question, asked inside the group, its answers in the
    declared order: the way through the source, read top to bottom (spec §4.1 "4. Shown")."""
    nodes: list[dict] = []
    edges: list[dict] = []
    seen: set = set()
    def add(nid, **kw):
        if nid not in seen:
            seen.add(nid); nodes.append({"id": nid, **kw})
        return nid
    def edge(a, b, kind, label=None, refs=()):
        """An edge; an answer names its concepts in `refs`, one or more ids — a patient group, a value, the
        conditions of one statement, all holding at once — by which the page selects and deep-links it and the
        view JSON keeps them. A node stands for one entity, its `ref`."""
        e = {"from": a, "to": b, "kind": kind}
        if label: e["label"] = label
        if refs:
            e["refs"] = list(refs)
            if kind == "answer": e["text"] = " ".join(text_of(r) for r in refs)   # an answer is searchable by what it names, the way a node is
        edges.append(e)
    label = lambda cid: members[cid]["label"] if cid in members else cid
    short = lambda cid: members[cid].get("short_label") or members[cid]["label"] if cid in members else cid   # boxes and answers show the short form
    facet = lambda cid: members[cid].get("facet") if cid in members else None
    # what the search matches on a group, an aim, an answer: the concept's label and short label
    # (docs/publication.md §3; the browser folds case and diacritics)
    text_of = lambda cid: " ".join(filter(None, [label(cid), members[cid].get("short_label")])) if cid in members else cid
    slots = lambda st: st.get("slots") or {}
    first_no = pool.first_no
    sources = [members[s] for s in view["filter"]["sources"]]
    lang = sources[0]["lang"]
    page_lang = lang_now()
    words = WORDS[page_lang]   # the questions and the unplaced answer are the page's, in the view's language; the root and every label the source's
    # the root names the view's one source by its title, its version and date on a line of their own below it
    # (edition_of); a section view's root names the section, and the sheet beside it the source
    edition = edition_of(sources[0]) if len(sources) == 1 and not view["filter"].get("section") else None
    root = add(view["id"], ref=sources[0]["id"], type="root", lang=lang, label="\n".join(filter(None, [title_of(view, members, root=True), edition])))
    # the placements each hierarchy folds by: the view's first axis (None; nothing when it has none, and its
    # patient groups stay unfolded) and the axis chosen, when that is another hierarchy
    respects = {None: respect_of(tree_axis(view, pool), pool)}
    if hierarchy_axis:
        respects[hierarchy_axis["id"]] = respect_of(hierarchy_axis, pool)
    statements = sorted((m for m in members.values() if m["type"] == "statement"), key=lambda s: first_no(s) + (s["id"],))

    def hang(st, at):
        """The recommendation itself, under the junction of its group (`at`, or the question when it names
        no group): through the condition question where it has one, then its aim and its relations."""
        sl = slots(st)
        claims = pool.claims_for(st["id"])
        grades = {(c["source"], c["grade"]) for c in claims if c["edge"] == "supports" and c.get("grade")}   # read in each claim's own scheme
        conds, outc = fillers(st, "condition"), sl.get("outcome")
        d = direction_of(claims)
        again = st["id"] in seen   # under two answers (two chapters): one node, hung from both, its aim and relations once
        # the box reads "✗ EK soll nicht · <short label>", "✓ ⇑ EK · <short label>" (box_label)
        verb = verb_of(claims)
        sid = add(st["id"], ref=st["id"], type="statement", lang=st["lang"], label=box_label(st, claims, pool), full=st["label"],
                  direction=d["word"] if d else None, verb=verb, facets=sorted({f for f in (facet(c) for _, c in pool.filled(st)) if f}),
                  grade=next(iter(grades))[1] if len(grades) == 1 else ("mixed" if grades else None),
                  against={c["direction"] for c in claims if c["edge"] == "supports" and c.get("direction")} == {"against"},
                  contested=any(c["edge"] == "contests" for c in claims),
                  no=pool.place_of(st["id"])["no"],
                  sections=sorted({c["section"] for c in claims if c.get("section")}, key=natural),
                  # what the search matches: the statement, its short form, its slot concepts (label and short
                  # label), its claims' sentences and quotes (docs/publication.md §3)
                  text=" ".join(filter(None, [st["label"], st.get("short_label")] + [text_of(c) for _, c in pool.filled(st) if c in members]
                                              + [c.get("label") for c in claims] + [c.get("quote") for c in claims])))
        if conds:  # a further question, asked within the patient group
            q = f"q:{at}:condition"
            if q not in seen:
                add(q, type="question", lang=page_lang, label=words["condition"])
                edge(at, q, "flow")
            # one answer names every condition, as stored, so the box is reached once and never through one
            # of them alone (spec §3.2: they hold at once): each on its own line, every line after the first
            # opened by the conjunction, so that no label's own "oder" reads across the join. Its refs are all
            # of them, so that each condition is searched, selected and deep-linked wherever it is one (graph.js)
            edge(q, sid, "answer", ("\n" + words["conjunction"] + " ").join(short(c) for c in conds), refs=conds)
        else:
            edge(at, sid, "flow")
        if again:
            return
        if outc in members:
            add(outc, ref=outc, type="aim", lang=members[outc]["lang"], label=short(outc), full=label(outc), facets=[facet(outc)] if facet(outc) else [], text=text_of(outc))
            edge(sid, outc, "aim")
        for kind, to, _ in pool.out.get(st["id"], []):
            if kind in STATEMENT_EDGES and to in members:
                edge(sid, to, "relation", kind)

    def unplaced(q, prefix, sts):
        """The one answer for what the axis cannot place: last among the answers of `q`, a junction the
        reader unfolds like any group, counting the statements behind it; what hangs below it is
        built by the same rules."""
        j = add(f"j:{prefix}unplaced", ref="", type="junction", label=str(len(sts)), lang=page_lang, group=words["unplaced"], facets=[], text=words["unplaced"])
        edge(q, j, "answer", words["unplaced"])
        return j

    def hierarchy(parent, sts, prefix, axis_id):
        """The patient-group hierarchy under `parent` for the statements `sts`: every population concept
        and every family above it along the edges a hierarchy axis's placements choose (spec §4.1) — the
        view's first axis (`axis_id` None), or another one — a junction per concept, its count the
        recommendations anywhere below it, families first by weight. One code path for the root, for
        every value of a dimension axis and for the not-placed answer."""
        own: dict = defaultdict(list)          # statements whose population is exactly this concept
        for st in sts:
            own[slots(st).get("population")].append(st)
        concepts = set(own) & set(members)
        children: dict = defaultdict(list)
        stack = list(concepts)
        tree = scope if scope and axis_id is None else None   # a hierarchy axis folds by its own respect, never by the scope tree
        chosen = respects[axis_id]
        while stack:
            c = stack.pop()
            ups = tree["up"].get(c, []) if tree else [(kind, to) for kind, to, _ in chosen.get(c, []) if to in members]
            for _, to in ups:
                children[to].append(c)
                if to not in concepts:
                    concepts.add(to); stack.append(to)
        if tree and tree["root"] in children:   # the root is no family: the concepts below it are (spec §4)
            del children[tree["root"]]
        parents = {c for cs in children.values() for c in cs}
        def below(c, trail=()):
            if c in trail:
                return set()
            return {st["id"] for st in own.get(c, [])} | {sid for k in children.get(c, []) for sid in below(k, trail + (c,))}
        weight = {c: len(below(c)) for c in concepts}
        def branch(at, groups):
            """Every branching is a question (docs/publication.md §3): whatever forks into patient groups —
            the root into the families, a family into its members — asks "Welche Population?" first, and
            each answer leads to a group's junction. One rule for every level of the tree."""
            q = add(f"q:{at}:population", type="question", lang=page_lang, label=words["population"])
            edge(at, q, "flow")
            # heaviest first, then by label with case folded: a label is in running-text case (spec §3.2), so
            # one that opens in lower case sorts among its siblings, not after every capitalised one
            for c in sorted(groups, key=lambda c: (-weight[c], short(c).casefold())):
                junction(c, q)
            return q
        def junction(c, q):
            j = f"j:{prefix}{c}"
            edge(q, j, "answer", short(c), refs=[c])
            if j in seen:   # a group with two parents appears under both, built once
                return
            general = [g["id"] for g in scope["concepts"].get(c, {}).get("general", [])] if tree else []
            add(j, ref=c, type="junction", label=str(weight[c]), lang=members[c]["lang"], group=short(c), facets=[facet(c)] if facet(c) else [], text=text_of(c),
                **({"general": general} if general else {}))
            if children.get(c):
                branch(j, children[c])
        top = concepts - parents
        if tree and not own.get(tree["root"]):   # a root with no statement of its own is no answer either
            top.discard(tree["root"])
        # under a hierarchy axis a concept without an edge on that axis, and no member below it, has no
        # place: it is not a family of the axis, so it goes behind the not-placed answer (spec §4.1)
        rest = {c for c in top if axis_id and c not in children}
        q = branch(parent, top - rest)
        if rest:
            left = [st for c in rest for st in own[c]]
            hierarchy(unplaced(q, prefix, left), left, prefix + "unplaced:", None)
        order = lambda st: (-weight.get(slots(st).get("population"), 0), label(slots(st).get("population") or "").casefold(), first_no(st), st["id"])
        ordered = sorted((st for st in sts if slots(st).get("population") not in rest), key=order)   # the not-placed subtree hung its own
        if path:
            for pop in dict.fromkeys(slots(st).get("population") for st in ordered):
                along(f"j:{prefix}{pop}" if pop in members else q, [st for st in ordered if slots(st).get("population") == pop])
            return q
        for st in ordered:
            pop = slots(st).get("population")
            hang(st, f"j:{prefix}{pop}" if pop in members else q)   # its own group's junction, never a family's
        return q

    def along(at, sts):
        """The recommendations of one patient group along the view's path: its question under the group's junction
        `at`, an answer per value that places any of them, in the declared order, then what it places nowhere."""
        q = add(f"q:{at}:{path['slot']}", type="question", lang=path["lang"], label=path["question"])
        edge(at, q, "flow")
        sts = sorted(sts, key=pool.first_place)
        left = {st["id"] for st in sts}
        for a in path["answers"]:
            here = {st["id"] for st in a["statements"]} & left
            if not here:
                continue
            j = add(f"{at}:{a['id']}", ref=a["ref"], type="junction", label=str(len(here)), lang=a["lang"], group=a["label"], facets=a["facets"], text=a["text"])
            edge(q, j, "answer", a["label"], refs=[a["ref"]])
            for st in sts:
                if st["id"] in here:
                    hang(st, j)
            left -= here
        if left:
            j = unplaced(q, f"{at}:", [st for st in sts if st["id"] in left])
            for st in sts:
                if st["id"] in left:
                    hang(st, j)

    if partition is not None:
        qid, text, asked_lang = question   # the table's question in the page language, an axis's own in the axis's
        q = add(qid, type="question", lang=asked_lang, label=text)
        edge(root, q, "flow")
        placed: set = set()
        for a in partition:   # the given order; an answer with no statement of the view behind it is not offered
            if not a["statements"]:
                continue
            j = add(f"j:{a['id']}", ref=a["ref"], type="junction", label=str(len(a["statements"])), lang=a["lang"], group=a["label"], facets=a["facets"], text=a["text"])
            edge(q, j, "answer", a["label"], refs=[a["ref"]] if a["ref"] else [])
            hierarchy(j, a["statements"], f"{a['id']}:", None)
            placed.update(st["id"] for st in a["statements"])
        rest = [st for st in statements if st["id"] not in placed]
        if rest:
            hierarchy(unplaced(q, f"{qid}:", rest), rest, f"{qid}:unplaced:", None)
    elif hierarchy_axis:
        if hierarchy_axis["slot"] != "population":
            raise SystemExit(f"{view['id']}: {hierarchy_axis['id']} folds `{hierarchy_axis['slot']}`; only a hierarchy over `population` is built yet")
        hierarchy(root, statements, "", hierarchy_axis["id"])
    else:
        hierarchy(root, statements, "", None)
    return {"nodes": nodes, "edges": edges}


# ── rendering ───────────────────────────────────────────────────────────────

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "site")
    ap.add_argument("--base", default="/", help="base path every link starts with (default: /)")
    ap.add_argument("--cname", default=None, help="emit a CNAME file with this domain")
    ap.add_argument("--preview", type=int, default=None, metavar="N",
                    help="build the preview of pull request N: every page says so and asks not to be indexed")
    ap.add_argument("--origin", default=None, metavar="URL",
                    help="scheme and host of the absolute URLs in the share tags (default: https://<cname>, else the site's domain)")
    args = ap.parse_args(argv)
    base = args.base if args.base.endswith("/") else args.base + "/"
    origin = (args.origin or (f"https://{args.cname}" if args.cname else SITE)).rstrip("/")

    schema = load(SCHEMA)
    pool = Pool(schema)
    commit = git_commit()
    env = Environment(loader=FileSystemLoader(SITE_SRC / "templates"), autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.globals.update(base=base, origin=origin, commit=commit, built=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                       version=schema.get("x-version"), repo=REPO, licenses=LICENSES,
                       preview={"number": args.preview, "url": f"{REPO}/pull/{args.preview}"} if args.preview else None)
    env.filters["short"] = lambda eid: eid.split("/", 1)[-1]
    env.filters["lang_of"] = lambda eid: pool.entities[eid]["lang"]   # an entity's language, for the `lang` of its words where a row names it by id
    # the page chrome's words and their language, for every page — the index, each view and each entity page, and
    # the sections a view embeds — so that each declares its language and its chrome reads from the one table
    words = page_words(PAGE_LANG)
    for lang in sorted({PAGE_LANG} | {e["lang"] for e in pool.entities.values() if e.get("lang")}):
        sequence_words(page_words(lang), schema, lang)   # every table a page may speak in, checked before any page
    env.globals.update(page=words, page_lang=PAGE_LANG)

    @contextmanager
    def speaking(lang: str):
        """Render in `lang` (docs/publication.md §3 "Language", #505): the chrome's table and its language for every
        template, and lang_now() for the build's own words, until the block ends."""
        token, was = _PAGE_LANG_NOW.set(lang), (env.globals["page"], env.globals["page_lang"])
        env.globals.update(page=page_words(lang), page_lang=lang)
        try:
            yield
        finally:
            _PAGE_LANG_NOW.reset(token)
            env.globals.update(page=was[0], page_lang=was[1])
    env.globals["badge_words"] = pool.badge_words   # a badge's words, from its source's grading scheme (spec §3.1)
    # the banner's text (docs/publication.md §3, §4), defined once in banner.html: the same string goes into
    # index.json, llms.txt and every entity JSON's meta as `disclaimer`
    disclaimer = str(env.get_template("banner.html").module.text).strip()
    # a source's version and date wherever a page names it, by its id, in the page chrome's words (edition_of)
    env.globals["review_line"] = review_line
    env.globals["notice"] = lambda sid: notice_of(pool.entities[sid]) if sid in pool.entities else None   # a protocol's view and cards
    env.globals["edition"] = lambda sid, lang=None: edition_of(pool.entities[sid], lang) if sid in pool.entities else None
    env.globals["page_words"] = page_words
    env.filters["printed_date"] = printed_date      # a date in the page chrome's printed form (the date of a reading)
    env.tests["numbered"] = numbered                 # a recommendation number the card cites after its word, else as printed
    env.tests["numeral"] = numeral                   # a threshold's value the card joins to its reference quantity by "×"

    out = args.out
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / ".nojekyll").write_text("")
    if args.cname:
        (out / "CNAME").write_text(args.cname + "\n")
    (out / "schema").mkdir()
    shutil.copy(SCHEMA, out / "schema" / "schema.yaml")
    shutil.copy(PUBLISHED, out / "schema" / "published.yaml")   # beside it, at its own $id: what the build derives
    published = Published(schema)   # every JSON file below is checked against it as it is written
    shutil.copytree(SITE_SRC / "static", out / "assets")
    if base == "/":   # the domain root only (docs/publication.md §6): clients that ask /favicon.ico instead of reading <link>
        shutil.copy(SITE_SRC / "static" / "favicon.ico", out / "favicon.ico")

    dimension_axes = {a["slot"]: a for a in pool.of_type("axis") if a.get("carrier") == "dimension"}   # a slot an axis adds, by its key (spec §4.1)
    # every view's members, and the scope tree of each that declares one (scope_of): computed once, read by the
    # view page and by the concept and statement pages, which say what applies generally and to whom
    memberships = {v["id"]: members_of(v, pool) for v in pool.of_type("view")}
    scopes = {vid: sc for vid, sc in ((v["id"], scope_of(v, memberships[v["id"]], pool)) for v in sorted(pool.of_type("view"), key=lambda v: v["id"])) if sc}
    # every view's groupings, computed once: drawn by its page and its JSON, and read by the entity JSON for where
    # each concept appears in them (appearances); and the other side of the memberships, the views of each entity
    def view_lang_of(v: dict) -> str:
        """The language a view's pages speak: the one its sources agree on, else PAGE_LANG (#505)."""
        return sources_lang([pool.entities[s] for s in v["filter"]["sources"]]) or PAGE_LANG
    groupings_by_view = {}
    for v in sorted(pool.of_type("view"), key=lambda v: v["id"]):
        with speaking(view_lang_of(v)):
            groupings_by_view[v["id"]] = groupings_of(v, memberships[v["id"]], pool, scopes.get(v["id"]))
    appear = {vid: appearances(gs) for vid, gs in groupings_by_view.items()}
    views_of: dict[str, list[str]] = defaultdict(list)
    held: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))   # concept → view → the statements holding it
    for vid in sorted(memberships):
        for eid, m in sorted(memberships[vid].items()):
            views_of[eid].append(vid)
            if m["type"] == "statement":
                for slot, cid in pool.filled(m):
                    held[cid][vid].append({"id": eid, "slot": slot})
    ref = lambda cid: {"id": cid, "label": pool.entities[cid]["label"], "lang": pool.entities[cid]["lang"]}
    # the path view (docs/publication.md §3 "The path view"): a page per statement of a view that stands on a `follows`
    # edge, under that view — the statements of each view that have one, and where each one's page is
    on_chain = {vid: {sid for sid, m in ms.items() if m["type"] == "statement" and pool.steps_of(sid)} for vid, ms in memberships.items()}
    path_href = lambda vid, sid: f"{base}{vid.split('/', 1)[1]}/{PATH_SEGMENT}/{sid.split('/', 1)[1]}/"

    def general_of(cid: str) -> list[dict]:
        """The statements that apply generally to a concept, per view with a scope tree (docs/publication.md §3):
        each with the concept it was made for (its anchor), the condition of the scope edges it came through, and
        the recommendation number, page and link of its first supporting claim — set apart from the concept's own."""
        rows = []
        for vid, sc in scopes.items():
            groups: list[dict] = []   # one per anchor, in the order of its first statement; the condition is the anchor's
            for g in sc["concepts"].get(cid, {}).get("general", []):
                st = pool.entities[g["id"]]
                first = next((c for c in pool.claims_for(g["id"]) if c["edge"] == "supports"), {})
                grp = next((x for x in groups if x["anchor"]["id"] == g["anchor"]), None)
                if grp is None:
                    grp = {"anchor": ref(g["anchor"]), "condition": [ref(c) for c in g["condition"]], "statements": []}
                    groups.append(grp)
                grp["statements"].append({"id": g["id"], "label": st.get("short_label") or st["label"], "lang": st["lang"],
                                          "recommendation_no": first.get("recommendation_no"), "page": first.get("page"),
                                          "section": first.get("section"), "link": first.get("link")})
            if groups:
                rows.append({"view": vid, "slot": sc["anchor_slot"], "n": sum(len(x["statements"]) for x in groups), "groups": groups})
        return rows

    def general_for(st: dict, role: str) -> list[dict]:
        """The other side of general_of(), on the statement's card: the concepts it applies generally to, in each
        view whose anchor slot is `role` — every one, with the condition and the lower end of the scope edge it
        came through (`via`); `direct` where that is the concept itself, the ones the card names."""
        rows = []
        for vid, sc in scopes.items():
            if sc["anchor_slot"] != role:
                continue
            for cid, o in sorted(sc["concepts"].items()):
                for g in o["general"]:
                    if g["id"] == st["id"]:
                        rows.append({**ref(cid), "view": vid, "via": g["via"], "direct": g["via"] == cid, "condition": [ref(c) for c in g["condition"]]})
        return rows

    def sources_of(ent: dict) -> set[str]:
        """The sources an entity rests on: a source itself, a claim's, a statement's by its supporting claims (all its
        claims where none supports it), a concept's by the statements that hold it and the claims of its rule."""
        t = ent["type"]
        if t == "source":
            return {ent["id"]}
        if t == "claim":
            return {pool.source_of(ent)}
        if t == "statement":
            claims = pool.claims_for(ent["id"])
            return {c["source"] for c in claims if c["edge"] == "supports"} or {c["source"] for c in claims}
        if t == "concept":
            return {s for u in pool.uses_of(ent["id"]) for s in sources_of(pool.entities[u["id"]])} \
                | {pool.source_of(pool.entities[to]) for k, to, _ in pool.out.get(ent["id"], []) if k == "defined_by" and to in pool.entities}
        return set()

    def origin_of_all(ids) -> str | None:
        """The one provenance kind the statements of a list share, or None where they do not share one."""
        kinds = {kind_of(pool.entities[i].get("source")) for i in ids if i in pool.entities}
        return kinds.pop() if len(kinds) == 1 else None

    def details(ent: dict, view: str | None = None, on_path: bool = False) -> dict:
        """What the sheet and the entity page show for one entity (docs/publication.md §3, §4). Every word
        of the chrome is W(key) from CARD_WORDS in the page language (lang_now(), the graph's); its own words
        carry its `lang`, and an entity without one has no language to mark them in, so the build stops there. `view` is the
        view whose page shows it (none on the entity's own page), `on_path` that the page is that view's path view:
        a statement on a `follows` edge links its path view from its card's steps — in the view shown, or on its own
        page in each view it belongs to —, and in the path view itself links back to the view's tree at itself."""
        d = {"entity": ent}
        t = ent["type"]
        if not ent.get("lang"):
            raise SystemExit(f"{ent['id']}: no `lang` — its words on the page need one (docs/publication.md §3 \"Language\")")
        # the words are chosen by the kind of the sources the entity rests on: a statement's supporting claims, a concept's
        # statements, a claim's or a source's own (docs/publication.md §3 "The view of a trial protocol"; card #452)
        kind = kind_of_sources([pool.entities[s] for s in sources_of(ent) if s in pool.entities])
        W = d["W"] = card_words(lang_now(), kind)
        d["page"] = page_words(lang_now(), kind)
        # where the entity's own words come from (docs/publication.md §3 "Where each part comes from"), by the kind
        # meta.provenance gives it: a claim is quoted from its passage, a statement or concept its stored `source`;
        # a list of statements (a concept's) is marked only where all of them share one kind
        d["origin_kind"] = "anchored" if t == "claim" else kind_of(ent.get("source")) if t in ("statement", "concept") else None
        d["origin_of_all"] = origin_of_all
        if t == "statement":
            d["card"] = card_of(ent)
            if on_path:
                d["tree_link"] = f"{base}{view.split('/', 1)[1]}/#{ent['id']}"
            else:
                d["paths"] = [{"view": v.split("/", 1)[1], "href": path_href(v, ent["id"])}
                              for v in ([view] if view else views_of.get(ent["id"], [])) if ent["id"] in on_chain.get(v, ())]
            # zone 4's expert-consensus state names what each supporting claim rests on, in its scheme's words; read
            # here for the template, not stored in the card, whose `evidence` keeps its state alone
            d["consensus_words"] = pool.consensus_words(pool.claims_for(ent["id"])) if (d["card"]["evidence"] or {}).get("state") == "ek_only" else []
        elif t == "concept":
            # the statements that hold the concept, each under the name of its slot: the card's own word for
            # the card's slots, the axis's short label for a slot a dimension axis adds — never a slot key
            slot_name = lambda slot: (dimension_axes[slot].get("short_label") or dimension_axes[slot]["label"]) \
                if slot not in CARD_SLOTS + ("outcome",) and slot in dimension_axes else W("slot." + slot)
            order = list(CARD_SLOTS) + ["outcome"] + sorted(dimension_axes)   # grouped by slot, the card's slots first, ids within
            d["uses"] = sorted(({**u, "slot_label": slot_name(u["slot"])} for u in pool.uses_of(ent["id"])),
                               key=lambda u: (order.index(u["slot"]) if u["slot"] in order else len(order), u["id"]))
            d["codes"] = [to for k, to, _ in pool.out.get(ent["id"], []) if k == "codes_as"]
            d["general"] = general_of(ent["id"])
            d["stations"] = stations_of(ent["id"], view)
            shown = {(v["slot"], ent["id"]) for v in d["stations"]}
            d["uses"] = [u for u in d["uses"] if (u["slot"], ent["id"]) not in shown]   # listed there, with what each says
            d.update(derivation_of(pool, ent["id"]))   # its rule, when it is derived (spec §3.2)
            d["checklists"] = [r for r in d["rules"] if r["combination"] and criteria_of(r)]
        elif t == "claim":
            d["claim"] = pool.claim_view(ent)
            d["claim"]["excerpt"] = excerpt(d["claim"].get("quote"), d["claim"].get("label"), d["claim"].get("cell"))
            j = direction_of([{"edge": "supports", **d["claim"]}])   # the claim's own judgement, in the card's four words (zone 2)
            d["claim"]["judgement"] = {"direction": j["word"], "glyph": j["glyph"], "verbs": j["verbs"]} if j else None
        elif t == "source":
            d["claim_count"] = sum(1 for c in pool.of_type("claim") if pool.source_of(c) == ent["id"])
        elif t == "axis":
            d.update(placements_of(ent))
        return d

    def stations_of(cid: str, view: str | None) -> list[dict]:
        """A value of a view's path (`path_by`) as a station on it (docs/publication.md §3 "The patient path"): per view
        whose path has the value — the one shown, or on the value's own page each —, its statements by patient group,
        the scope root first and each group after the one it hangs from, and of each what its card says: conditions, the printed times, the values the
        other dimension axes give it, the body text that refines, limits or supplements it, and where it stands."""
        rows = []
        for vid in [view] if view else sorted(scopes):
            v = pool.entities[vid]
            axis = pool.entities.get(v.get("path_by") or "")
            if not axis or cid not in axis["values"]:
                continue
            tree = scopes.get(vid)
            def depth(c, trail=()):
                ups = [to for _, to in tree["up"].get(c, [])] if tree and c not in trail else []
                return 1 + min(depth(to, trail + (c,)) for to in ups) if ups else 0
            groups: dict[str, list[dict]] = defaultdict(list)
            for sid, m in memberships[vid].items():
                if m["type"] == "statement" and cid in fillers(m, axis["slot"], pool.slots_of(m)):
                    groups[(m.get("slots") or {}).get("population")].append(m)
            named = lambda c: {"id": c, "label": pool.entities[c].get("short_label") or pool.entities[c]["label"], "lang": pool.entities[c]["lang"]}
            def entry(st):
                c = card_of(st)
                at = c["citation"]["sources"][0]["claims"][0] if c["citation"]["sources"] else None
                return {"id": st["id"], "label": c["title"], "lang": st["lang"], "glyph": c["judgement"]["glyph"], "direction": c["judgement"]["direction"],
                        "condition": (c["applies"] or {}).get("condition") or [], "timing": c.get("timing") or [],
                        "others": [r for k, r in (c["applies"] or {}).items() if r and k in dimension_axes and k != axis["slot"]],
                        "notes": [{"kind": k, **b} for k in BODY_TEXT for b in c["body_text"][k]], "at": at}
            rows.append({"slot": axis["slot"], "view": vid, "n": sum(len(g) for g in groups.values()),
                         "groups": [{"group": named(p) if p in pool.entities else None, "statements": [entry(st) for st in sorted(groups[p], key=pool.first_place)]}
                                    for p in sorted(groups, key=lambda p: (depth(p), -len(groups[p]), p or ""))]})
        return rows

    def placements_of(axis: dict) -> dict:
        """What an axis's page shows of its placements (spec §4.1, docs/publication.md §4), grouped by where they
        place: a dimension's statements under each of its values, in the declared order; a hierarchy's concepts
        under each parent, parents from the top of the tree down and by label, members by label, each member with the kind of the pool edge it hangs by —
        or none, which a proposal may name and an asserted axis may not. A placement's rationale, where it has
        one, goes with it. The axis is an overlay, so this is the one place the site shows the grouping as data."""
        label = lambda eid: (pool.entities[eid].get("short_label") or pool.entities[eid].get("label") or eid) if eid in pool.entities else eid
        lang = lambda eid: pool.entities.get(eid, {}).get("lang") or axis["lang"]
        groups: dict[str, list[dict]] = defaultdict(list)
        for key, value in (axis.get("placements") or {}).items():
            for place in places(value):
                kind = next((k for k, to, _ in pool.out.get(key, []) if to == place and k in ("broader", "in_scope_of")), None) \
                    if axis["carrier"] == "hierarchy" else None
                groups[place].append({"id": key, "label": label(key), "lang": lang(key), "kind": kind or ("none" if axis["carrier"] == "hierarchy" else None),
                                      "rationale": value.get("rationale") if isinstance(value, dict) else None})
        up = {key: places(value) for key, value in (axis.get("placements") or {}).items()}
        def depth(c, trail=()):   # how far a parent lies below the top of the axis's tree: the tree is read from the root down
            return 0 if c in trail or not up.get(c) else 1 + min(depth(p, trail + (c,)) for p in up[c])
        order = axis.get("values") or sorted(groups, key=lambda p: (depth(p), label(p).casefold(), p))
        return {"placed": [{"id": p, "label": label(p), "lang": lang(p), "members": sorted(groups[p], key=lambda m: (m["label"].casefold(), m["id"]))}
                           for p in order if groups.get(p)],
                "placed_n": sum(len(v) for v in groups.values()),
                "axis_views": [{**e, "label": e["view"].split("/", 1)[-1]} for e in axis.get("views") or []]}

    def card_of(st: dict) -> dict:
        """The statement card (docs/publication.md §3 "What the section shows"), assembled once: the template
        renders it and the statement's JSON carries it, under the keys the five questions map to (CARD_QUESTIONS)
        — `judgement` (zone 2), `wording` (3), `evidence` (4), `applies` (5), `body_text` (6), `contested` (7),
        `citation` (8) — with the title (zone 1) and the modelling data of zone 9 (`more`). Every value comes from the
        claims, the slots, the edges and the source; the build adds only the words of CARD_WORDS, at render time."""
        slots = pool.slots_of(st)   # its own, and the value each dimension axis gives it (spec §4.1)
        claims = pool.claims_for(st["id"])
        sup = cited_order(claims)   # the supporting claims in one order for zones 2, 3 and 8 (§3)
        claims = sup + [c for c in claims if c["edge"] != "supports"]
        d = direction_of(claims)
        concept = lambda cid: {"id": cid, "label": pool.entities[cid]["label"], "lang": pool.entities[cid]["lang"]} if cid in pool.entities \
            else {"id": cid, "label": cid, "lang": st["lang"]}   # a reference outside the pool (a terminology not imported) shows as its id

        def slot_row(role, cid):
            """One concept of a row of zone 5: plain when it carries only this statement in that role, linked with
            the count (this statement included) when it carries more — a reference outside the pool (a terminology
            not imported) plain, by its id, never dropped; the population keeps its families below it. A slot a
            dimension axis adds carries that axis, whose short label (else label) names the row. The row of a list
            slot (`condition`) holds one of these per entry, all holding at once (as_stored)."""
            n = pool.slot_uses[(role, cid)]
            row = {**concept(cid), "count": n, "linked": n > 1 and cid in pool.entities, **derivation_of(pool, cid)}
            if role == "population":
                row["families"] = [{**f, "lang": pool.entities[f["id"]]["lang"]} for f in pool.families_of(cid)]
            general = general_for(st, role)   # the anchor of a view with a scope tree: to whom it applies generally too
            if general:
                row["general"] = general
            if role in dimension_axes:
                a = dimension_axes[role]
                row["axis"] = {"id": a["id"], "label": a.get("short_label") or a["label"], "lang": a["lang"]}
            return row

        passage = lambda b: {k: b[k] for k in ("id", "label", "lang", "page", "section", "link", "quote", "cell", "suspected_error", "disagrees_with") if k in b}
        # the card's slots, then every slot a dimension axis adds that the statement fills, by slot key (spec §4.1),
        # each in the shape the pool stores it: the conditions a list, one row per condition
        applies = {role: as_stored(st, role, lambda cid, role=role: slot_row(role, cid), slots)
                   for role in list(CARD_SLOTS) + sorted(s for s in slots if s in dimension_axes and s not in CARD_SLOTS)}
        times = []
        for c in sup:
            parts = [{k: p[k] for k in ("printed", "applies_if") if k in p} for p in pool.entities[c["id"]].get("timing") or []]
            if parts and parts not in [x["parts"] for x in times]:
                times.append({"claim": c["id"], "lang": c["lang"], "parts": parts})
        handed = list(dict.fromkeys(c["verb"] for c in sup if c.get("open") and c.get("verb") and not pool.schemes.get(c["source"], {}).get("grades")))
        cited = []   # zone 8: each source named once, its supporting claims' entries under it, in `sup`'s order
        for c in sup:
            if not cited or cited[-1]["id"] != c["source"]:
                cited.append({"id": c["source"], "title": c["source_title"], "short_label": c["source_short"], "lang": c["source_lang"], "claims": []})
            cited[-1]["claims"].append({**{k: c.get(k) for k in ("id", "recommendation_no", "page", "section", "link", "quote", "lang")},
                                        **({"cell": c["cell"]} if "cell" in c else {}),
                                        "excerpt": excerpt(c.get("quote"), c.get("label"), c.get("cell"))})
        rel = lambda eid: {"label": pool.entities[eid]["label"], "title": pool.entities[eid].get("short_label") or pool.entities[eid]["label"], "lang": pool.entities[eid]["lang"]}
        # why two statements are related is the edge's own rationale, as stored, with its language and date: a reading
        # (always `modelling`, schema `modelling_edge_props`), shown on the card closed and tagged so, never composed
        why = lambda props: {"rationale": props.get("rationale"), "rationale_lang": props.get("lang"), "as_of": props.get("as_of")}
        related = [{"edge": k, "to": to, **rel(to), **why(props)} for k, to, props in pool.out.get(st["id"], []) if k in STATEMENT_EDGES and to in pool.entities] \
                + [{"edge": k, "from": frm, **rel(frm), **why(props)} for k, frm, props in pool.inc.get(st["id"], []) if k in STATEMENT_EDGES and frm in pool.entities]
        def step(side, eid, props):
            """A neighbour along `follows` (Pool.steps_of), as zone 5's rows before and after name it: its short label,
            its direction and its stamp as its box writes them (stamp_of) — every neighbour shows its grade, so that a
            chain of open recommendations reads as what the guideline says, never as a protocol —, the edge's
            `transition` and `trigger` as stored (their words are the page chrome's), and why: the edge's rationale,
            which quotes the trigger's wording as printed, with its language and date — a reading, shown closed and
            tagged so. `to` for a statement this one follows, `from` for one that follows it, as `related` has them."""
            oc = pool.claims_for(eid)
            od = direction_of(oc)
            return {("to" if side == "before" else "from"): eid, **rel(eid), "direction": od["word"] if od else None,
                    "glyph": od["glyph"] if od else None, "stamp": stamp_of(oc, pool), "transition": props.get("transition"),
                    "trigger": props.get("trigger"), **({"discriminator": props["discriminator"]} if props.get("discriminator") else {}), **why(props)}
        follows = [step(*s) for s in pool.steps_of(st["id"])]
        return {
            "lang": st["lang"], "questions": {**CARD_QUESTIONS, **CARD_QUESTIONS_OF_KIND.get(kind_of_sources([pool.entities[s] for s in sources_of(st)]), {})},
            "title": st.get("short_label") or st["label"], "label": st["label"],
            "judgement": {"direction": d["word"] if d else None, "glyph": d["glyph"] if d else None, "verbs": d["verbs"] if d else [],
                       "badges": d["badges"] if d else badges_of(claims), "contested": d["contested"] if d else any(c["edge"] == "contests" for c in claims),
                       # the wordings that leave the decision to someone (spec §5.2, a delegation): open in a scheme of wordings only
                       **({"delegated": handed} if handed else {})},
            "wording": [{k: c[k] for k in ("id", "label", "lang", "suspected_error", "disagrees_with") if k in c} for c in sup],
            # a source that declares neither grades nor rating systems rates no evidence: the zone is left out, not empty
            "evidence": evidence_of(claims, concept, pool.system_name) if not sup or any(pool.rates_evidence(c["source"]) for c in sup) else None,
            "applies": applies if any(applies.values()) else None,
            # when it is done, as its supporting claims print it (spec §3.1 `timing`): each part's words and the
            # circumstance it holds under, never its parse, each claim's parts together and the same words once
            **({"timing": times} if times else {}),
            "body_text": {k: [passage(b) for c in claims for b in c.get("body", []) if b["kind"] == k] for k in BODY_TEXT},
            "contested": contests_of(claims),
            # the review status (spec §8): its token, and the attestations that cover the statement where any does
            "citation": {"sources": cited, "review": pool.review_of(st["id"]),
                         **({"attestations": pool.attested[st["id"]]} if pool.attested.get(st["id"]) else {})},
            "more": {"id": st["id"], "slots": {slot: as_stored(st, slot, concept, slots) for slot in slots},
                     "related": related, "follows": follows, "claims": [{"edge": c["edge"], "id": c["id"]} for c in claims], "source": st.get("source")},
        }

    def edges_json(eid: str) -> dict:
        return {"out": [{"kind": k, "to": to, **p} for k, to, p in pool.out.get(eid, [])],
                "in": [{"kind": k, "from": frm, **p} for k, frm, p in pool.inc.get(eid, [])]}

    at = lambda path: f"{origin}{base}{path}"   # an absolute URL: a preview build gives the preview's
    view_at = lambda vid: {"id": vid, "url": at(vid.split("/", 1)[1] + "/"), "json": at(vid.split("/", 1)[1] + ".json")}   # views live at the root (§2)
    kind_of = lambda source: "modelling" if source == "modelling" else "sourced"   # a stored provenance value (spec §6)

    def sources_named(doc) -> list[str]:
        """Every source whose words an entity's JSON may carry: each string in it that is a source's id or a
        reference to one (`sources/<id>#page=N`), or a claim's id, whose sentence and quote come from its source."""
        found: set[str] = set()
        def walk(x):
            if isinstance(x, dict):
                for v in x.values(): walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
            elif isinstance(x, str):
                e = pool.entities.get(x.split("#", 1)[0])
                if e and e["type"] == "source":
                    found.add(e["id"])
                elif e and e["type"] == "claim":
                    found.add(pool.source_of(e))
        walk(doc)
        return sorted(found)

    def provenance_of(ent: dict) -> dict:
        """Where an entity's content comes from, per type (docs/publication.md §4): a claim is anchored in its
        passage, a source is the document, an axis is modelling, a statement's wording is as stored with the claims
        behind it counted per source, anything else its `source` as stored. One path per type, none per entity."""
        t = ent["type"]
        if t == "claim":
            return {"kind": "anchored", "at": ent["source"]["at"], "link": pool.claim_view(ent)["link"]}
        if t == "source":
            return {"kind": "document", "url": ent.get("url"), "content_hash": ent.get("content_hash")}
        if t == "axis":
            return {"kind": "modelling", "proposed_by": ent.get("proposed_by")}
        if t == "view":   # a filter over the pool, written by its authors; it carries no `source`
            return {"kind": "modelling"}
        row = {"kind": kind_of(ent.get("source")), "source": ent.get("source")}
        if t == "statement":
            for edge in CLAIM_EDGES:
                n: dict[str, int] = defaultdict(int)
                for c in pool.claims_for(ent["id"]):
                    if c["edge"] == edge:
                        n[c["source"]] += 1
                row[{"supports": "supported_by", "contests": "contested_by"}[edge]] = dict(sorted(n.items()))
        return row

    def meta_of(ent: dict, doc: dict) -> dict:
        """What a program needs to cite an entity's JSON and walk on from it (docs/publication.md §4): its absolute
        URLs, the views it belongs to, the sources whose words it carries with their licence lines as recorded, the
        licences (code, data, contents, the third-party exclusion, the repository), the review status, its provenance, the build commit and the schema version."""
        eid = ent["id"]
        urls = view_at(eid) if ent["type"] == "view" else {"url": at(eid + "/"), "json": at(eid + ".json")}   # a view lives at the root (§2)
        views = [{**view_at(e["view"]), "status": e["status"], "since": e["since"]} for e in ent.get("views") or []] \
            if ent["type"] == "axis" else [view_at(vid) for vid in views_of.get(eid, [])]   # an axis names its views itself
        return {"url": urls["url"], "json": urls["json"], "views": views,
                "sources": [{"id": s, "json": at(s + ".json"), "license": pool.entities[s].get("license")} for s in sources_named(doc)],
                "licenses": LICENSES,
                "review": pool.review_of(eid),   # derived from the attestations that cover it (spec §8; Pool.review_of)
                "provenance": provenance_of(ent), "disclaimer": disclaimer, "commit": commit, "schema_version": schema.get("x-version")}

    def walk_of(cid: str) -> dict:
        """A concept's recommendations and places, per view it belongs to (docs/publication.md §4): `statements`, the
        view's statements that hold it, each with its slot, and in a view with a scope tree its `own` and `general`
        as the view's `scope.concepts` gives them; `appears_in`, per grouping of each view, the nodes naming it."""
        statements = {}
        for vid in views_of.get(cid, []):
            row = {"held_by": held[cid].get(vid, [])}
            if vid in scopes:
                row.update({k: scopes[vid]["concepts"].get(cid, {}).get(k, []) for k in ("own", "general")})
            statements[vid] = row
        return {"statements": statements, "appears_in": {vid: appear[vid][cid] for vid in sorted(appear) if cid in appear[vid]}}

    def sequence_of(sid: str) -> dict:
        """A statement's place in its sequences, for a program that reads the chain without the page
        (docs/publication.md §4): `before`, the statements it follows, and `after`, those that follow it, each with its
        id, the absolute URLs of its page and JSON, where it stands (`no`, `pages`: Pool.place_of) and the edge's
        `transition` and `trigger` as stored — and its `discriminator` where the edge has one —, in Pool.steps_of's
        order; and `chain`, the whole connected component along `follows` (Pool.chain_of), ids and keys only. All
        empty for a statement on no such edge. Nothing the edges do not hold."""
        rows: dict[str, list] = {"before": [], "after": []}
        for side, eid, props in pool.steps_of(sid):
            rows[side].append({"id": eid, "url": at(eid + "/"), "json": at(eid + ".json"), **pool.place_of(eid),
                               "transition": props.get("transition"), "trigger": props.get("trigger"),
                               **({"discriminator": props["discriminator"]} if props.get("discriminator") else {})})
        return {**rows, "chain": pool.chain_of(sid)}

    entity_tpl = env.get_template("entity.html")
    detail_tpl = env.get_template("details.html")
    for eid, ent in sorted(pool.entities.items()):
        if ent["type"] in ("view", "agent", "attestation"):   # a view is its own page; an agent and an attestation have none yet
            continue
        with speaking(ent["lang"] if ent.get("lang") else PAGE_LANG):   # an entity's page speaks its own language (#505)
            d = details(ent)
            (out / eid).mkdir(parents=True, exist_ok=True)
            (out / eid / "index.html").write_text(entity_tpl.render(**d), encoding="utf-8")
        doc = {**ent, "edges": edges_json(eid), **({"card": d["card"]} if "card" in d else {}),
               **({k: d[k] for k in ("derivation", "rules")} if "derivation" in d else {}),
               **(walk_of(eid) if ent["type"] == "concept" else {}),
               **({"sequence": sequence_of(eid)} if ent["type"] == "statement" else {})}
        published.write(out, eid + ".json", {**doc, "meta": meta_of(ent, doc)}, "entity")

    views = []
    machine = []   # each view's entry in index.json
    view_tpl = env.get_template("view.html")
    path_tpl, step_tpl = env.get_template("path.html"), env.get_template("step.html")
    for view in sorted(pool.of_type("view"), key=lambda v: v["id"]):
        with speaking(view_lang_of(view)):   # a view, its sections and its path views speak its language (#505)
            vid = view["id"].split("/", 1)[1]
            members = memberships[view["id"]]
            scope = scopes.get(view["id"])
            groupings = groupings_by_view[view["id"]]
            # every entity the page can select, each with its details: what a node stands for, and every concept an answer names
            refs = {n["ref"] for g in groupings for n in g["nodes"] if n.get("ref")} | {r for g in groupings for e in g["edges"] for r in e.get("refs", [])}
            sources = [members[s] for s in view["filter"]["sources"]]
            title = title_of(view, members)
            counts = {t: sum(1 for m in members.values() if m["type"] == t) for t in ("statement", "concept", "claim")}
            sec = view["filter"].get("section")   # a section view's chapter tree is that section and what lies beneath it
            outline = [{"source": s["id"], **e} for s in sources for e in s.get("outline") or []
                       if not sec or s["id"] != sec["source"] or under(str(sec["under"]), e.get("section"))]   # spec §6.7; a chapter is a filter, never a node
            data = {"id": view["id"], "title": title, "sources": [s["id"] for s in sources], "commit": commit, "outline": outline,
                    "facets": sorted({f for g in groupings for n in g["nodes"] for f in n.get("facets", [])}),
                    "groupings": [{k: g[k] for k in DRAWN} for g in groupings],   # a grouping's kind and short label are the files' for programs
                    "html": {r: detail_tpl.render(**details(pool.entities[r], view=view["id"])) for r in sorted(refs) if r in pool.entities},
                    # every concept the view's statements hold, derived or stated, with its rule — the keys of a card's row (zone 5)
                    "concepts": {cid: derivation_of(pool, cid) for m in members.values() if m["type"] == "statement"
                                 for _, cid in pool.filled(m) if cid in pool.entities}}
            data["legend"] = legend_of([m for m in members.values() if m["type"] == "statement"], groupings, pool, view["filter"]["sources"])   # what the view draws, keyed
            if scope:   # the origin of what the page shows for each concept, own or applying generally, for a reader of the JSON
                data["scope"] = {k: scope[k] for k in ("anchor_slot", "root", "concepts")}
            # the facet filter's entries: each facet the view draws by its word in the page language, like the switch's
            # entries (docs/publication.md §3 "Language") — the card's table, which knows every facet of the schema
            facet_word = card_words(lang_now())
            kind = kind_of_sources(sources)
            own_words = page_words(lang_now(), kind)   # the page chrome's words for a view of this kind of source (#452)
            view_lang = sources[0]["lang"]   # the language of the view's title and graph, its source's
            facets = [{"value": f, "label": facet_word("facet." + f), "lang": lang_now()} for f in data["facets"]]
            (out / vid).mkdir(parents=True, exist_ok=True)
            scales, others = timeline_of(members, pool)   # a page of its own where a claim's time rule can stand on a scale
            if scales:
                (out / vid / TIMELINE_SEGMENT).mkdir(exist_ok=True)
                (out / vid / TIMELINE_SEGMENT / "index.html").write_text(env.get_template("timeline.html").render(
                    page=own_words, vid=vid, title=title, sources=sources, lang=view_lang, scales=scales, others=others), encoding="utf-8")
            (out / vid / "index.html").write_text(
                view_tpl.render(page=own_words, timeline=bool(scales), view=view, vid=vid, title=title, sources=sources, counts=counts, legend=data["legend"], facets=facets,
                                graph_json=dumps(data).replace("</", "<\\/"),   # safe inside <script>
                                tools_json=dumps({k: v for k, v in session_tools().items() if k != "index"}).replace("</", "<\\/")), encoding="utf-8")
            published.write(out, vid + ".json", data, "view")
            # the path view (docs/publication.md §3 "The path view"): a page for every statement of the view on a `follows`
            # edge, <view-id>/sequence/<statement>/, drawing the chain it stands in (path_of) entered from it — the same
            # chain from each of its members, the member marked —, never an entry of the grouping switch; its legend keys
            # what it draws (legend_of). The cards and the steps of one chain are rendered once for all its pages
            drawn: dict[tuple, dict] = {}
            for sid in sorted(on_chain[view["id"]]):
                chain = path_of(sid, pool, page_words(lang_now()))
                key = tuple(n["id"] for n in chain["nodes"])
                if key not in drawn:
                    drawn[key] = {**{n["id"]: detail_tpl.render(**details(pool.entities[n["id"]], view=view["id"], on_path=True)) for n in chain["nodes"]},
                                  **{s["id"]: step_tpl.render(page=own_words, step=s, W=card_words(lang_now(), kind)) for s in chain["steps"]}}
                boxes = [{**n, "type": "statement", "entered": n["id"] == sid} for n in chain["nodes"]]
                legend = legend_of([pool.entities[n["id"]] for n in boxes], [{"nodes": boxes, "edges": [{"kind": "step"}] if chain["steps"] else []}],
                                   pool, view["filter"]["sources"])
                drawing = {"view": view["id"], "entered": sid, "html": drawn[key],
                           "nodes": [{k: n[k] for k in ("id", "label", "direction", "contested")} for n in chain["nodes"]],
                           "steps": [{k: s[k] for k in ("id", "from", "to", "trigger", "label")} for s in chain["steps"]]}
                slug = sid.split("/", 1)[1]
                (out / vid / PATH_SEGMENT / slug).mkdir(parents=True, exist_ok=True)
                (out / vid / PATH_SEGMENT / slug / "index.html").write_text(path_tpl.render(page=own_words,
                    vid=vid, slug=slug, segment=PATH_SEGMENT, title=title, sources=sources, lang=view_lang, legend=legend,
                    entered=next(n for n in chain["nodes"] if n["id"] == sid), steps=chain["steps"],
                    path_json=dumps(drawing).replace("</", "<\\/")), encoding="utf-8")   # safe inside <script>
            # the view's entry on the index (docs/publication.md §2): what it holds — its recommendations, the patient
            # groups a reader meets in its tree (the junctions of its first grouping, each concept once) and its claims
            # — and its sources, each with its register number and licence line; the title in its source's language
            # the sequences the view holds (spec §5 `follows`; card #294 Decision 10 (d)): the edges between two of its
            # statements, and how many of them name no kind of outcome (`trigger: other`) — a count each linking pass
            # reports its measure by, never a failure
            steps = [p for frm, kind, to, p in pool.edges if kind == SEQUENCE and members.get(frm, {}).get("type") == "statement"
                     and members.get(to, {}).get("type") == "statement"]
            print(f"{view['id']}: {len(steps)} follows edge(s), {sum(1 for p in steps if p.get('trigger') == 'other')} with trigger: other")
            groups = len({n["ref"] for n in groupings[0]["nodes"] if n["type"] == "junction" and n.get("ref")})
            views.append({"id": view["id"], "vid": vid, "title": title, "lang": sources[0].get("lang") if len(sources) == 1 else None, "sources": sources,
                          "holds": {"statement": counts["statement"], "group": groups, "claim": counts["claim"]}, "path": index_path(sources),
                          # the entry's words are its branch's: the language its sources agree on, else the page's (#504),
                          # worded for the kind of its sources (#452)
                          "words_lang": sources_lang(sources) or PAGE_LANG,
                          "counts": page_words(sources_lang(sources) or PAGE_LANG, kind)["index"]["counts"],
                          "unlinked": page_words(sources_lang(sources) or PAGE_LANG, kind)["index"]["unlinked"]})

            # the files for programs (docs/publication.md §4 "Files for programs"): a tree file per grouping, the
            # per-view file — the view JSON minus content and minus its groupings, which it lists by their tree
            # files, so nothing is published twice — and the search file; each from the groupings above
            paths = [tree_path(g["axis"]) for g in groupings]
            if len(set(paths)) != len(paths):
                raise SystemExit(f"{view['id']}: two groupings share a tree file ({paths})")
            entries = [grouping_entry(g, i == 0, at(f"{vid}/{path}")) for i, (g, path) in enumerate(zip(groupings, paths))]
            for g, path in zip(groupings, paths):
                (out / vid / path).parent.mkdir(parents=True, exist_ok=True)
                published.write(out, f"{vid}/{path}", tree_file(view["id"], g, commit), "tree_file")
            lean_doc = {k: data[k] for k in ("id", "title", "sources", "commit", "outline", "facets", "legend", "scope") if k in data}
            lean_doc["groupings"] = entries
            published.write(out, f"{vid}/view.json", {**lean_doc, "meta": meta_of(view, lean_doc)}, "lean_view")
            published.write(out, f"{vid}/search.json", search_file(view["id"], commit, [m for m in members.values() if m["type"] == "statement"],
                                                                 pool.filled, groupings, pool.entities, scope), "search_file")
            machine.append({"id": view["id"], "title": title, "lang": views[-1]["lang"], **view_at(view["id"]),
                            "lean": at(f"{vid}/view.json"), "search": at(f"{vid}/search.json"), "groupings": entries,
                            "root": {"id": scope["root"], "json": at(scope["root"] + ".json")} if scope else None,
                            "holds": views[-1]["holds"],
                            "sources": [{**{k: s[k] for k in ("id", "title", "lang", "url", "license", *REGISTER_FIELDS) if k in s},
                                          # what kind of document it is, and its version and date where it prints one of each
                                          **{k: str(s[k]) for k in ("kind", "version", "date") if s.get(k) and not isinstance(s[k], list)},
                                         **({"register_numbers": [{k: r[k] for k in ("register", "number")} for r in s["register_numbers"]]}
                                            if s.get("register_numbers") else {}),
                                         "page": at(s["id"] + "/"), "json": at(s["id"] + ".json")} for s in sources]})

    # the index: the only page where the views meet — one question, a box and an entry per view, the box drawn by
    # assets/home.js from the entry; its words are the page chrome's (tools/site/words/)
    # and, for an assistant beside its reader, what its page function gives in place of tools: the words, the graphs
    # it reads from the entries (home.js)
    agent = {"version": session_tools()["version"], "about": session_tools()["index"]}
    (out / "index.html").write_text(env.get_template("index.html").render(views=views, agent_json=dumps(agent).replace("</", "<\\/")), encoding="utf-8")
    # the about page (docs/publication.md §2): what graph.med is for and who makes it, its words in its template
    (out / "about").mkdir(exist_ok=True)
    (out / "about" / "index.html").write_text(env.get_template("about.html").render(), encoding="utf-8")
    # the index for programs and its description (docs/publication.md §2, §4): every view with its files and groupings,
    # at the root of the site and of every preview; llms.txt describes, in English, and instructs nothing
    index = {"commit": commit, "schema": {"version": schema.get("x-version"), "url": at("schema/schema.yaml")},
             "published_schema": {"version": published.version, "url": at("schema/published.yaml")},
             "licenses": LICENSES, "disclaimer": disclaimer, "contract": CONTRACT, "llms_txt": at("llms.txt"), "views": machine}
    # the inline view for MCP hosts (docs/publication.md §8; card #278): one self-contained page the MCP server serves
    # as a ui:// resource named after its hash, so that a host's cached copy never outlives a change
    app_page = env.get_template("mcp-app.html").render(
        ext_apps=module_as_object(SITE_SRC / "static" / "vendor" / EXT_APPS, "ExtApps"),
        site_css=themed_css((SITE_SRC / "static" / "site.css").read_text(encoding="utf-8")),
        words={**env.globals["page"]["widget"], "card": {k: CARD_WORDS[PAGE_LANG][k] for k in WIDGET_CARD_KEYS}}, glyphs=DIRECTION_GLYPH, page_lang=PAGE_LANG,
        # each source's consensus classes by the names its grading scheme prints (spec §3.1), as the card shows them
        consensus={sid: {k["class"]: k.get("name") or k["class"] for k in sch.get("consensus") or [] if k.get("class")} for sid, sch in pool.schemes.items()})
    (out / "mcp-app.html").write_text(app_page, encoding="utf-8")
    index["mcp_app"] = {"url": at("mcp-app.html"), "sha256": hashlib.sha256(app_page.encode("utf-8")).hexdigest()}
    published.write(out, "index.json", index, "index")
    (out / "llms.txt").write_text(env.get_template("llms.txt").render(
        index=index, index_url=at("index.json"), site=at(""), cards=list(CARD_QUESTIONS), directions=list(DIRECTION_GLYPH),
        plain=PLAIN, chapters=CHAPTERS, lean_node=LEAN_NODE, lean_edge=LEAN_EDGE, tools=session_tools(), mcp=MCP,
        transitions=schema["$defs"]["edge_props"]["properties"]["transition"]["enum"],
        triggers=schema["$defs"]["edge_props"]["properties"]["trigger"]["enum"]), encoding="utf-8")
    published.verdict()
    print(f"built {len(views)} view(s) and {sum(1 for e in pool.entities.values() if e['type'] not in ('view', 'agent', 'attestation'))} entity pages into {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} (base {base}{', preview of pull request ' + str(args.preview) if args.preview else ''})")
    return 0


# the statement card's words the inline view shows too (CARD_WORDS), so that its card and the site's say the same
WIDGET_CARD_KEYS = ("zone.wording", "zone.applies", "slot.population", "slot.condition", "slot.action", "slot.outcome",
                    "cite.page", "cite.section", "cite.no", "grade", "consensus.share", "marker.contested",
                    "type.concept", "type.claim", "edge.supports", "edge.contests")
EXT_APPS = "ext-apps-2.0.3.js"   # the MCP Apps client, vendored (tools/site/static/vendor/LICENSES.md)


def module_as_object(path: Path, name: str) -> str:
    """An ES module bundle inlined into one page, in a scope of its own so that its names meet none of the page's:
    `const <name> = (() => { <bundle> return {B: a, …}; })();` from its closing `export {a as B, …}`."""
    src = path.read_text(encoding="utf-8")
    m = re.search(r"export\s*\{([^}]*)\}\s*;?\s*$", src)
    if not m or re.search(r"</script|<!--|<script", src, re.I):   # each would end or bend the inline <script> it goes in
        raise SystemExit(f"{path}: not a self-contained ES module bundle")
    pairs = [p.strip().split(" as ") for p in m.group(1).split(",") if p.strip()]
    return f"const {name} = (() => {{\n{src[:m.start()]}\nreturn {{{', '.join(f'{p[-1]}: {p[0]}' for p in pairs)}}};\n}})();\n"


def themed_css(css: str) -> str:
    """The site's stylesheet for the inline view, where the host's theme decides, not only the device's: its one
    dark block also applies under `data-theme="dark"` (the theme the host passes in its context) and no longer
    under `data-theme="light"`. The dark colours stay the stylesheet's own."""
    blocks = list(re.finditer(r"@media \(prefers-color-scheme: dark\) \{\s*:root \{([^}]*)\}\s*\}", css))
    if len(blocks) != 1:
        raise SystemExit("site.css: the inline view expects exactly one `@media (prefers-color-scheme: dark) { :root {…} }`")
    m = blocks[0]
    return (css[:m.start()] + css[m.start():m.end()].replace(":root {", ':root:not([data-theme="light"]) {', 1) + css[m.end():]
            + f'\n:root[data-theme="dark"] {{{m.group(1)} color-scheme: dark; }}\n:root[data-theme="light"] {{ color-scheme: light; }}\n')


class Published:
    """The schema of what the build publishes (schema/published.yaml, docs/publication.md §4), applied to every JSON
    file as it is written, offline: the pool's schema is in the same registry, so that the one may refer to the other
    and nothing is fetched. A file is validated as its bytes read back, against the definition its form names
    (`x-forms` there); an entity's JSON is also split — the keys the published definition names beside `id` and
    `type` are the build's, the rest is the entity as stored, validated against the pool's definition `x-stored`
    names for its type. Every mismatch is collected, and verdict() stops the build naming each, the files left
    written for a reader to look at."""

    def __init__(self, pool_schema: dict):
        pub = load(PUBLISHED)
        Draft202012Validator.check_schema(pub)
        registry = Registry().with_resources(
            [(s["$id"], Resource.from_contents(s, default_specification=DRAFT202012)) for s in (pool_schema, pub)])
        docs = {pool_schema["$id"]: pool_schema, pub["$id"]: pub}

        def inline(node, base: str, stack: tuple = ()):
            """A definition with every `$ref` replaced by what it points to, but for one that recurs (a rule's parts),
            left to the registry: validating against the inlined form is three times faster, the result the same."""
            if isinstance(node, list):
                return [inline(v, base, stack) for v in node]
            if not isinstance(node, dict):
                return node
            out = {k: v if k in ("const", "enum") else inline(v, base, stack) for k, v in node.items() if k != "$ref"}
            if "$ref" not in node:
                return out
            uri = urljoin(base, node["$ref"])
            if uri in stack:
                return {**out, "$ref": uri}
            doc, _, pointer = uri.partition("#")
            target = docs[doc]
            for part in filter(None, pointer.split("/")):
                target = target[part]
            target = inline(target, doc, stack + (uri,))
            return {"allOf": [target], **out} if out else target

        at = lambda ref: Draft202012Validator(inline({"$ref": ref}, pub["$id"]), registry=registry)
        self.version = pub.get("x-version")
        self.forms = {name: at(f"{pub['$id']}#/$defs/{name}") for name in pub["$defs"]}
        base = pub["$id"].rsplit("/", 1)[0] + "/"
        self.stored = {t: at(base + ref) for t, ref in pub["x-stored"].items()}
        self.added = set(pub["$defs"]["entity"]["properties"]) - {"id", "type"}
        clash = {k for d in (pool_schema["$defs"].get(t, {}) for t in self.stored) for k in d.get("properties", {})} & self.added
        if clash:
            raise SystemExit(f"{PUBLISHED.name}: the build adds a key the pool stores: {', '.join(sorted(clash))}")
        self.errors: list[str] = []
        self.files = 0

    def write(self, out: Path, rel: str, doc, form: str) -> None:
        text = dumps(doc)
        (out / rel).write_text(text, encoding="utf-8")
        self.files += 1
        doc = json.loads(text)
        problems = [(e, "") for e in self.forms[form].iter_errors(doc)]
        if form == "entity" and isinstance(doc, dict):
            check = self.stored.get(doc.get("type"))
            if check is None:
                problems.append((None, f"no stored definition for type {doc.get('type')!r} (x-stored)"))
            else:
                problems += [(e, " (as stored)") for e in check.iter_errors({k: v for k, v in doc.items() if k not in self.added})]
        for e, note in problems:
            if e is None:
                self.errors.append(f"{rel}: {note}")
                continue
            while e.context:   # a oneOf or anyOf: the alternative that came closest — the error deepest in the file
                e = max(e.context, key=lambda c: (len(c.absolute_path), c.validator != "type"))
            message = e.message if len(e.message) <= 160 else e.message[:157] + "…"
            self.errors.append(f"{rel}: /{'/'.join(str(p) for p in e.absolute_path)}{note}: {message}")

    def verdict(self) -> None:
        if self.errors:
            shown = self.errors[:20]
            more = f"\n  … and {len(self.errors) - len(shown)} more" if len(self.errors) > len(shown) else ""
            raise SystemExit(f"{len(self.errors)} mismatch(es) with {PUBLISHED.relative_to(ROOT)}:\n  " + "\n  ".join(shown) + more)
        print(f"{self.files} JSON file(s) valid against {PUBLISHED.relative_to(ROOT)}")


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True, cwd=ROOT).stdout.strip()
    except Exception:  # noqa: BLE001 — a tarball build has no git
        return "unknown"


if __name__ == "__main__":
    sys.exit(main())
