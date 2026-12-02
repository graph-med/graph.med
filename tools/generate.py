#!/usr/bin/env python3
"""Write what the pool's files derive from their frontmatter: every body and every index file (ADR-0011).

The pool under data/ is an Open Knowledge Format v0.3 bundle. An entity is a file's frontmatter
(`tools/bundle.py` reads it); what an OKF consumer reads besides is generated here, never authored,
and never part of an entity's canonical form or any hash (spec §2):

  - **a body** (OKF §4.2, §6.1) under each entity's frontmatter. An edge's body is a heading, one
    sentence that links its two ends and names its kind, then a line per property that refers to an
    entity. Every other entity's body is its label as a heading, its type and id, then a line per key
    of its frontmatter that refers to entities, each entity linked once (a line per pair where a
    mapping takes an entity to an entity, as an axis's placements do). So the bundle graph (OKF §6.4) carries every reference the
    frontmatter makes, and an edge file's two ends;
  - **an index file** `index.md` in every directory (OKF §8): its subdirectories, then its entities
    under their type, each by its label. The bundle root's `index.md` keeps its frontmatter, the
    bundle's metadata (OKF §8.1), and is otherwise generated like the others.

`okf index` writes index files too, but titles an entry by the concept's `title` or its file name;
the pool's entities carry a `label`, so the generator writes them itself, in the same shape.

A reference is a string value — or a mapping key, as in an axis's placements — that names an entity
of the pool, a `#fragment` (a page) aside. The generator changes nothing above a file's closing
`---`. `tools/validate.py` checks that every body and index file equals what it writes here.

  uv run tools/generate.py           # rewrite bodies and index files where they differ
  uv run tools/generate.py --check   # list the files that differ, write nothing; exit 1 if any
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bundle  # noqa: E402

DATA = bundle.DATA
NOT_ENTITIES = {"README.md", "index.md", "log.md"}   # in the bundle, but no entity (OKF §3.1, §3.2)
_MD_SPECIAL = re.compile(r"([\\`*_\[\]<>|])")


def entity_files(root: Path = DATA) -> list[Path]:
    """Every entity file of the bundle, in a fixed order; directories whose names start with `.` are no part of it."""
    return sorted(p for p in root.rglob("*.md")
                  if p.name not in NOT_ENTITIES
                  and not any(part.startswith(".") for part in p.relative_to(root).parts))


def load(root: Path = DATA) -> dict[str, tuple[Path, dict]]:
    """id → (file, entity) for every entity of the bundle."""
    return {p.relative_to(root).with_suffix("").as_posix(): (p, bundle.read(p)) for p in entity_files(root)}


def escape(text: str) -> str:
    """Text as Markdown prints it literally: `Patient*innen` stays a word, a `]` does not close a link."""
    return _MD_SPECIAL.sub(r"\\\1", " ".join(str(text).split()))


def name(eid: str, entities: dict) -> str:
    """How a link names an entity: its short label, its label or its title — its id where it has none."""
    doc = entities.get(eid, (None, {}))[1]
    for key in ("short_label", "label", "title"):
        if isinstance(doc.get(key), str) and doc[key].strip():
            return doc[key]
    return eid


def heading(eid: str, doc: dict) -> str:
    """A body's heading: the entity's full label or title — its id where it has none."""
    for key in ("label", "title", "short_label"):
        if isinstance(doc.get(key), str) and doc[key].strip():
            return doc[key]
    return eid


def link(src: Path, eid: str, entities: dict) -> str:
    """A Markdown link from the file `src` to the entity `eid`, relative to `src`'s directory (OKF §6, rule 3)."""
    target = os.path.relpath(entities[eid][0], src.parent).replace(os.sep, "/")
    return f"[{escape(name(eid, entities))}]({target})"


def references(value, entities: dict, path: tuple[str, ...] = ()) -> list[tuple[str, tuple[str, ...]]]:
    """(key, ids) for every reference in a frontmatter value, in the order the frontmatter gives them: ids is
    one entity, or two where a mapping takes an entity to an entity (an axis's placements: the statement and its
    value, the concept and its parent). The key is the path of mapping keys to it, without list positions,
    without a final `at` (a locator's field) and without keys that are themselves references."""
    def ref(v) -> str | None:
        return v.split("#")[0] if isinstance(v, str) and v.split("#")[0] in entities else None

    found: list[tuple[str, tuple[str, ...]]] = []
    if isinstance(value, dict):
        for k, v in value.items():
            if ref(str(k)) and ref(v):
                found.append((".".join(path), (ref(str(k)), ref(v))))
            elif ref(str(k)):
                found.append((".".join(path), (ref(str(k)),)))
                found += references(v, entities, path)
            else:
                found += references(v, entities, path + (str(k),))
    elif isinstance(value, list):
        for v in value:
            found += references(v, entities, path)
    elif ref(value):
        key = path[:-1] if path and path[-1] == "at" else path
        found.append((".".join(key), (ref(value),)))
    return found


def reference_lines(src: Path, eid: str, refs: list[tuple[str, tuple[str, ...]]], entities: dict) -> list[str]:
    """A line per key: its entities, each linked once — a line per pair where the key takes an entity to an
    entity. A file does not link to itself."""
    lines: list[str] = []
    single: dict[str, list[str]] = {}
    order: list[tuple[str, str | tuple[str, str]]] = []
    for key, ids in refs:
        key = key or "refers to"
        if len(ids) == 2:
            order.append((key, ids))
        elif ids[0] != eid:
            if key not in single:
                single[key] = []
                order.append((key, key))
            if ids[0] not in single[key]:
                single[key].append(ids[0])
    for key, item in order:
        if isinstance(item, tuple):
            lines.append(f"- {key}: {link(src, item[0], entities)} → {link(src, item[1], entities)}")
        elif single[key]:
            lines.append(f"- {key}: " + ", ".join(link(src, e, entities) for e in single[key]))
    return lines


def body(eid: str, entities: dict) -> str:
    """The body the file of `eid` carries, generated from its frontmatter (and the names of what it refers to):
    a heading — an edge's two ends and kind, any other entity's label — a line with its type and id or, for an
    edge, the sentence that links its two ends, then a line per key that refers to entities."""
    src, doc = entities[eid]
    if doc.get("type") == "edge":
        frm, kind, to, props = bundle.as_tuple(doc)
        ends = [link(src, e, entities) if e in entities else f"`{e}`" for e in (frm, to)]
        lines = [f"# {escape(entry_name(eid, entities))}", "", f"{ends[0]} {escape(kind.replace('_', ' '))} {ends[1]}."]
        refs = reference_lines(src, eid, references(props, entities), entities)
    else:
        lines = [f"# {escape(heading(eid, doc))}", "", f"{escape(doc.get('type', ''))} `{eid}`"]
        refs = reference_lines(src, eid, references({k: v for k, v in doc.items() if k not in ("id", "type")},
                                                    entities), entities)
    return "\n".join(lines + ([""] + refs if refs else [])) + "\n"


def with_body(text: str, new_body: str) -> str:
    """A file's text with its body replaced; nothing above the closing `---` changes."""
    lines = text.split("\n")
    end = next(i for i, line in enumerate(lines[1:], start=1) if line.rstrip("\r") == "---")
    return "\n".join(lines[:end + 1]) + "\n\n" + new_body


def entry_name(eid: str, entities: dict) -> str:
    """An index entry's words: an edge as its sentence without links, any other entity by its name."""
    doc = entities[eid][1]
    if doc.get("type") == "edge":
        frm, kind, to, _ = bundle.as_tuple(doc)
        return f"{name(frm, entities)} — {kind.replace('_', ' ')} → {name(to, entities)}"
    return name(eid, entities)


def index(directory: Path, entities: dict, root: Path = DATA, existing: str | None = None) -> str:
    """The index file of `directory` (OKF §8): its subdirectories, then its entities by type. At the bundle
    root, the frontmatter of the existing index file is kept (OKF §8.1)."""
    out: list[str] = []
    if directory == root and existing and existing.startswith("---\n"):
        front, _ = bundle.split(existing)
        out += ["---", front.rstrip("\n"), "---", ""]
    subdirs = sorted(d for d in directory.iterdir() if d.is_dir() and not d.name.startswith("."))
    here = sorted((eid for eid, (p, _) in entities.items() if p.parent == directory),
                  key=lambda e: entities[e][0].name)
    if subdirs:
        out.append("# Subdirectories")
        out.append("")
        for d in subdirs:
            count = sum(1 for p, _ in entities.values() if d in p.parents)
            out.append(f"* [{escape(d.name)}]({d.name}/index.md) - {count} {'entity' if count == 1 else 'entities'}")
        out.append("")
    by_type: dict[str, list[str]] = {}
    for eid in here:
        by_type.setdefault(str(entities[eid][1].get("type", "")), []).append(eid)
    for typ in sorted(by_type):
        out.append(f"# {escape(typ)}")
        out.append("")
        for eid in by_type[typ]:
            out.append(f"* [{escape(entry_name(eid, entities))}]({entities[eid][0].name})")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def directories(root: Path = DATA) -> list[Path]:
    """Every directory of the bundle that holds an entity, at any depth below it, and the root."""
    dirs = {root}
    for p in entity_files(root):
        for d in p.parents:
            if d == root or root not in d.parents:
                break
            dirs.add(d)
    return sorted(dirs)


def expected(root: Path = DATA) -> dict[Path, str]:
    """Every generated file's text as the generator writes it: each entity file, each index file."""
    entities = load(root)
    out: dict[Path, str] = {}
    for eid, (path, _) in entities.items():
        out[path] = with_body(path.read_text(encoding="utf-8"), body(eid, entities))
    for d in directories(root):
        f = d / "index.md"
        out[f] = index(d, entities, root, f.read_text(encoding="utf-8") if f.exists() else None)
    return out


def stale(root: Path = DATA) -> list[Path]:
    """The files whose text is not what the generator writes, an index file that is missing included."""
    return [p for p, text in expected(root).items()
            if not p.exists() or p.read_text(encoding="utf-8") != text]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="list the files that differ and write nothing")
    args = ap.parse_args(argv)
    want = expected()
    differ = [p for p, text in want.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    for p in differ:
        rel = p.relative_to(bundle.ROOT)
        if args.check:
            print(f"{rel}: not as tools/generate.py writes it")
        else:
            p.write_text(want[p], encoding="utf-8")
    if args.check:
        return 1 if differ else 0
    print(f"{len(differ)} file(s) written, {len(want) - len(differ)} already as generated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
