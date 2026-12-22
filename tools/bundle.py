#!/usr/bin/env python3
"""Read the pool's files: an Open Knowledge Format v0.3 bundle under data/ (ADR-0011).

Every entity — every claim and every edge included — is one Markdown file
`data/<namespace>/<entity-id>.md`; its YAML frontmatter is the entity, its body is
generated from the frontmatter and is never part of the entity (spec §2). This module
is the one reader of those files for the validator, the build and the axes tool:

  - `read(path)` returns the entity of a `.md` file, or the document of a `.yaml` file
    (the schema, an axis definition not yet committed);
  - the frontmatter is read as OKF §4 asks: the file starts with a line `---`, the
    block ends at the next line `---`, and it is one YAML mapping. Two keys alike in
    one mapping are refused, and so is a plain value that YAML 1.1 reads as a boolean
    (`yes`, `no`, `on`, `off`, `y`, `n`) where OKF's YAML 1.2 reads a string: such a
    value is quoted;
  - an edge is an entity of `type: edge`, `edge_id` derives its id from its tuple and
    `as_tuple` gives it as (from, kind, to, properties), the shape the tools reason in;
  - `canonical` is an entity's one canonical form and `content_hash` its hash (spec §2);
    `covered`, `composed_hash` and `staleness` say what an attestation vouches for and
    whether it still holds (spec §8), for the validator and the build alike.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EDGE_KEYS = ("id", "type", "from", "kind", "to")       # an edge's own keys; every other key is a property (spec §5)
YAML11_BOOLEANS = {"yes", "no", "on", "off", "y", "n"}


class FrontmatterError(ValueError):
    """A file whose frontmatter OKF §4 does not admit."""


class _StrictLoader(yaml.SafeLoader):
    """SafeLoader that refuses a key twice in one mapping and a plain YAML 1.1 boolean."""


def _construct_mapping(loader: _StrictLoader, node: yaml.MappingNode, deep: bool = False):
    seen: set = set()
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise FrontmatterError(f"line {key_node.start_mark.line + 1}: the key {key!r} twice in one mapping")
        seen.add(key)
        if isinstance(value_node, yaml.ScalarNode) and value_node.style is None \
                and value_node.value.lower() in YAML11_BOOLEANS and value_node.value.lower() not in ("true", "false"):
            raise FrontmatterError(f"line {value_node.start_mark.line + 1}: {value_node.value!r} unquoted; "
                                   "YAML 1.1 reads it as a boolean, YAML 1.2 as a string — quote it")
    return loader.construct_mapping(node, deep=deep)


_StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def split(text: str) -> tuple[str, str]:
    """The frontmatter and the body of a Markdown file's text (OKF §4)."""
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        raise FrontmatterError("line 1: the file does not start with a line '---'")
    for i, line in enumerate(lines[1:], start=1):
        if line.rstrip("\r") == "---":
            return "\n".join(lines[1:i]) + "\n", "\n".join(lines[i + 1:])
    raise FrontmatterError("the frontmatter has no closing line '---'")


def parse(text: str):
    """The entity a Markdown file's text holds: its frontmatter, one mapping."""
    front, _ = split(text)
    doc = yaml.load(front, Loader=_StrictLoader)
    if not isinstance(doc, dict):
        raise FrontmatterError("the frontmatter is not a mapping")
    return doc


def read(path: Path):
    """The entity of a `.md` file, or the document of a `.yaml` file."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        return parse(text)
    return yaml.safe_load(text)


def entity_id(path: Path) -> str:
    """The id a file under data/ must carry: its path below data/ without `.md` (OKF's concept id)."""
    return path.relative_to(DATA).with_suffix("").as_posix()


def edge_id(frm: str, kind: str, to: str, discriminator: str | None = None) -> str:
    """An edge's id, derived from its tuple (spec §2, the identity cascade): edges/<first 8 hex of
    sha256("<from>|<kind>|<to>|<discriminator>")>, the discriminator empty where the edge has none."""
    digest = hashlib.sha256(f"{frm}|{kind}|{to}|{discriminator or ''}".encode("utf-8")).hexdigest()[:8]
    return f"edges/{digest}"


def as_tuple(edge: dict) -> tuple[str, str, str, dict]:
    """An edge entity as (from, kind, to, properties)."""
    return edge["from"], edge["kind"], edge["to"], {k: v for k, v in edge.items() if k not in EDGE_KEYS}


# ── canonical form, and what an attestation covers (spec §2, §8) ────────────────

def canonical(entity: dict) -> bytes:
    """An entity's one canonical serialisation (spec §2): its frontmatter as JSON, keys sorted, no whitespace between
    tokens, UTF-8 unescaped. The body is never part of it. Fixed here; changing it is a migration, since every
    attestation's `subject_hash` was computed from it."""
    return json.dumps(entity, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")


def content_hash(entity: dict) -> str:
    """The hash of an entity's canonical form: `sha256:<hex>`, what an attestation of scope `content` pins."""
    return "sha256:" + hashlib.sha256(canonical(entity)).hexdigest()


def under(section: str, s) -> bool:
    """Whether outline section `s` is `section` or lies beneath it ("7.4" holds "7.4.2.1")."""
    return s is not None and (str(s) == str(section) or str(s).startswith(str(section) + "."))


def is_cell(ref) -> bool:
    """Whether a reference anchors a claim on a table's cell rather than on a passage (spec §6.2, "A cell")."""
    return isinstance(ref, dict) and "row" in ref and "quote" not in ref


def heads(value) -> list[str]:
    """A row's or a column's head as a list: the one printed, or the heads that name it one inside the other."""
    return [str(value)] if isinstance(value, str) else [str(v) for v in value or []]


def quote_of(ref: dict) -> str:
    """The words a link into the source searches for: a passage's quote, or a cell's row head."""
    return heads(ref["row"])[-1] if is_cell(ref) else str(ref.get("quote", ""))


def anchor_of(ref: dict) -> str:
    """What a claim's id hashes (spec §2): "<at>|<quote>", or for a cell "<at>|<table>|<row>|<column>", each head
    path joined by " / ". A cell spanning several columns or rows is named by its first, which no other cell has."""
    if is_cell(ref):
        return "|".join([str(ref.get("at", "")), str(ref.get("table", "")), " / ".join(heads(ref["row"])),
                         " / ".join(heads(ref.get("column")))])
    return f"{ref.get('at', '')}|{ref.get('quote', '')}"


def printed_at(ref: dict) -> str:
    """The words a claim's anchor holds, for what must be printed there: its quote, or its cell's heads and mark,
    kept apart so that no phrase reads across two of them."""
    if is_cell(ref):
        return " | ".join([*heads(ref["row"]), *heads(ref.get("to_row")), *heads(ref.get("column")), *heads(ref.get("to_column")),
                           str(ref.get("mark", ""))])
    return str(ref.get("quote", ""))


def source_of_claim(claim: dict) -> str | None:
    """The source a claim is anchored in: its locator without the page."""
    at = (claim.get("source") or {}).get("at") if isinstance(claim.get("source"), dict) else None
    return at.split("#", 1)[0] if isinstance(at, str) else None


def covered(att: dict, entities: dict[str, dict]) -> list[str]:
    """The ids an attestation vouches for at the content it was given (spec §8), each by its own canonical form, the
    hash over all of them being the attestation's `subject_hash` (`composed_hash`):

      - scope `content`: the subject alone;
      - scope `with_evidence`: the statement, every `supports` and `contests` edge into it and the claim at its other
        end — a new contesting claim stales the review;
      - scope `section`: every claim of the subject source whose `section` is the attestation's `section` or lies
        beneath it, every statement those claims support, and those `supports` edges — a claim added to the section,
        changed, or linked to another statement stales it.

    `entities` holds every entity of the pool by id, edges included."""
    subject, scope = att.get("subject"), att.get("scope")
    if scope == "content":
        return [subject] if subject in entities else []
    edges = [e for e in entities.values() if e.get("type") == "edge"]
    if scope == "with_evidence":
        ids = {subject} if subject in entities else set()
        for e in edges:
            if e.get("kind") in ("supports", "contests") and e.get("to") == subject:
                ids |= {e["id"], e["from"]}
        return sorted(i for i in ids if i in entities)
    if scope == "section":
        claims = {eid for eid, e in entities.items() if e.get("type") == "claim"
                  and source_of_claim(e) == subject and under(att.get("section"), e.get("section"))}
        ids = set(claims)
        for e in edges:
            if e.get("kind") == "supports" and e.get("from") in claims and e.get("to") in entities:
                ids |= {e["id"], e["to"]}
        return sorted(ids)
    return []


def composed_hash(att: dict, entities: dict[str, dict]) -> str:
    """The current hash of what an attestation covers: for scope `content` the subject's own content hash; for the
    others the hash of the canonical JSON list of [id, content hash] over `covered`, in id order — so that any member
    changed, added or removed changes it."""
    ids = covered(att, entities)
    if att.get("scope") == "content":
        return content_hash(entities[ids[0]]) if ids else ""
    members = [[i, content_hash(entities[i])] for i in ids]
    return "sha256:" + hashlib.sha256(json.dumps(members, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def staleness(att: dict, entities: dict[str, dict]) -> list[str]:
    """Why an attestation is stale (spec §8), empty where it holds: its subject's current hash differs from the one it
    pinned, or — for `validated` — the source it verified against now records another content hash. Stale downgrades
    and is reported; it never blocks."""
    why = []
    if composed_hash(att, entities) != att.get("subject_hash"):
        why.append("the content it covers changed since it was given")
    if att.get("source_hash"):
        subject = entities.get(att.get("subject"), {})
        src = att["subject"] if subject.get("type") == "source" else source_of_claim(subject) if subject.get("type") == "claim" else None
        if src and entities.get(src, {}).get("content_hash") != att["source_hash"]:
            why.append(f"{src} records another content hash than the one it was verified against")
    return why
