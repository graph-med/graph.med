"""The ruled tables of a PDF page, read from its geometry, for a claim anchored on one cell (spec §6.2, "A cell").

`pdftotext -layout` lays a table out as text, and a cell's mark, its row's head and its column's head fall apart
there. So a cell is read where it stands: the rules the page draws bound the cells (`pdftocairo -svg`), and the words
lie in them (`pdftotext -bbox`). Both are poppler's, as the rest of --verify-quotes is. A table drawn without rules
is not read, and a reference to one is refused; nothing is guessed from spacing. No table, column or source is named.
"""

from __future__ import annotations

import html
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

THIN = 3.0        # points: a filled box thinner than this is a rule, and rules nearer than this are one
SHORT = 0.6       # the share of a border a rule covers where it parts two cells
BREAK = "\x00"    # a line break after a hyphen, as validate.py's `page_reading` marks it


@dataclass(frozen=True)
class Word:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str


@dataclass
class Cell:
    x0: float
    y0: float
    x1: float
    y1: float
    lines: list[list[tuple[Word, bool, bool]]] = field(default_factory=list)   # per word: glued to the one before, raised

    def reading(self, notes: list[str]) -> str:
        """The cell's words as a quote reads them, line breaks as `page_reading` gives them, without the raised
        words `notes` records, each dropped once, from the end: a footnote mark follows what it marks."""
        left, dropped = list(notes), set()
        flat = [(i, k) for i, line in enumerate(self.lines) for k in range(len(line))]
        for i, k in reversed(flat):
            word, _, raised = self.lines[i][k]
            if raised and word.text in left:
                left.remove(word.text)
                dropped.add((i, k))
        if left:
            return ""   # a mark recorded that the cell does not print raised
        text = ""
        for i, line in enumerate(self.lines):
            for k, (word, glued, _) in enumerate(line):
                if (i, k) in dropped:
                    continue
                first = not any((i, j) not in dropped for j in range(k))
                text += ("" if not text or (glued and not first) else BREAK if first and text.endswith("-") else " ") + word.text
        return text

    @property
    def raised(self) -> list[str]:
        return [w.text for line in self.lines for w, _, up in line if up]


@dataclass
class Table:
    x0: float
    y0: float
    x1: float
    y1: float
    cells: list[Cell]


def page_words(pdf: Path, page: int) -> list[Word]:
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    return [Word(*map(float, m.groups()[:4]), html.unescape(m.group(5))) for m in
            re.finditer(r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>', out)]


def page_rules(pdf: Path, page: int) -> tuple[list[tuple], list[tuple]]:
    """The page's horizontal rules (y, x0, x1) and vertical ones (x, y0, y1): straight strokes, and filled boxes
    thinner than THIN, as word processors draw a table's borders. A clipping path draws nothing."""
    svg = subprocess.run(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    svg = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)
    across, down = [], []

    def add(x0, y0, x1, y1):
        x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
        if y1 - y0 <= THIN and x1 - x0 > y1 - y0:
            across.append(((y0 + y1) / 2, x0, x1))
        if x1 - x0 <= THIN and y1 - y0 > x1 - x0:
            down.append(((x0 + x1) / 2, y0, y1))

    for tag in re.findall(r"<path\b[^>]*>", svg):
        d = re.search(r'\bd="([^"]*)"', tag)
        if not d or re.search(r"[CcQqSsAa]", d.group(1)):
            continue
        a, b, c, e, tx, ty = 1.0, 0.0, 0.0, 1.0, 0.0, 0.0
        if m := re.search(r'transform="matrix\(([^)]*)\)"', tag):
            a, b, c, e, tx, ty = map(float, re.split(r"[ ,]+", m.group(1).strip()))
        for sub in re.split(r"(?=M)", d.group(1)):
            pts = [(a * float(x) + c * float(y) + tx, b * float(x) + e * float(y) + ty)
                   for x, y in re.findall(r"[ML] (-?[\d.]+) (-?[\d.]+)", sub)]
            if len(pts) < 2:
                continue
            if re.search(r'\bfill="(?!none)', tag) and len(pts) >= 4:
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                add(min(xs), min(ys), max(xs), max(ys))
            if re.search(r'\bstroke="(?!none)', tag):
                for p, q in zip(pts, pts[1:] + (pts[:1] if "Z" in sub else [])):
                    add(*p, *q)
    return across, down


def _places(values: list[float]) -> list[float]:
    """Coordinates nearer than THIN are one, each run by its mean."""
    runs: list[list[float]] = []
    for v in sorted(values):
        if runs and v - runs[-1][-1] <= THIN:
            runs[-1].append(v)
        else:
            runs.append([v])
    return [sum(r) / len(r) for r in runs]


def _covers(rules: list[tuple], at: float, lo: float, hi: float) -> bool:
    """Whether the rules at one coordinate cover most of the way from `lo` to `hi`, their overlaps counted once."""
    parts = sorted((max(a, lo), min(b, hi)) for pos, a, b in rules if abs(pos - at) <= THIN and a < hi and b > lo)
    total, end = 0.0, lo
    for a, b in parts:
        total += max(0.0, b - max(a, end))
        end = max(end, b)
    return total >= SHORT * (hi - lo)


def _lines(words: list[Word]) -> list[list[tuple[Word, bool, bool]]]:
    """A cell's words in lines, top to bottom and left to right, each with whether it is glued to the word before it
    and whether it is raised: smaller than the line's tallest word and standing above its foot."""
    if not words:
        return []
    lines: list[list[Word]] = []
    for w in sorted(words, key=lambda w: (-(w.y1 - w.y0), w.y0)):   # the tall words make the lines, a raised one joins
        for line in lines:
            lead = line[0]
            if min(w.y1, lead.y1) - max(w.y0, lead.y0) > 0.4 * (w.y1 - w.y0):
                line.append(w)
                break
        else:
            lines.append([w])
    out = []
    for line in sorted(lines, key=lambda ln: ln[0].y0):
        lead = line[0]
        height = lead.y1 - lead.y0
        line = sorted(line, key=lambda w: w.x0)
        out.append([(w, k > 0 and w.x0 - line[k - 1].x1 < 0.1 * height,
                     w.y1 - w.y0 < 0.85 * height and lead.y1 - w.y1 > 0.15 * height) for k, w in enumerate(line)])
    return out


def page_tables(words: list[Word], across: list[tuple], down: list[tuple]) -> list[Table]:
    """Every ruled table of a page: rules that touch are one table's; where no rule parts two fields of its grid they
    are one cell, so a merged cell is one."""
    rules = [("h", r) for r in across] + [("v", r) for r in down]
    boxes = [(r[1], r[0], r[2], r[0]) if k == "h" else (r[0], r[1], r[0], r[2]) for k, r in rules]
    group = list(range(len(rules)))

    def find(i, up):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for i, a in enumerate(boxes):
        for j in range(i):
            b = boxes[j]
            if a[0] - THIN <= b[2] and b[0] - THIN <= a[2] and a[1] - THIN <= b[3] and b[1] - THIN <= a[3]:
                group[find(i, group)] = find(j, group)
    tables = []
    for root in {find(i, group) for i in range(len(rules))}:
        hs = [r for i, (k, r) in enumerate(rules) if k == "h" and find(i, group) == root]
        vs = [r for i, (k, r) in enumerate(rules) if k == "v" and find(i, group) == root]
        xs, ys = _places([r[0] for r in vs]), _places([r[0] for r in hs])
        if len(xs) < 3 or len(ys) < 3:
            continue   # a frame or an underline: nothing with rows and columns
        n, m = len(xs) - 1, len(ys) - 1
        up = list(range(n * m))
        for r in range(m):
            for c in range(n):
                if c + 1 < n and not _covers(vs, xs[c + 1], ys[r], ys[r + 1]):
                    up[find(r * n + c, up)] = find(r * n + c + 1, up)
                if r + 1 < m and not _covers(hs, ys[r + 1], xs[c], xs[c + 1]):
                    up[find(r * n + c, up)] = find((r + 1) * n + c, up)
        fields: dict[int, list[tuple[int, int]]] = {}
        for r in range(m):
            for c in range(n):
                fields.setdefault(find(r * n + c, up), []).append((r, c))
        cells = []
        for members in fields.values():
            rs, cs = [r for r, _ in members], [c for _, c in members]
            cell = Cell(xs[min(cs)], ys[min(rs)], xs[max(cs) + 1], ys[max(rs) + 1])
            cell.lines = _lines([w for w in words if cell.x0 <= (w.x0 + w.x1) / 2 < cell.x1
                                 and cell.y0 <= (w.y0 + w.y1) / 2 < cell.y1])
            cells.append(cell)
        tables.append(Table(xs[0], ys[0], xs[-1], ys[-1], sorted(cells, key=lambda c: (c.y0, c.x0))))
    return sorted(tables, key=lambda t: (t.y0, t.x0))


def tables_named(name: str, words: list[Word], tables: list[Table]) -> list[Table]:
    """The tables a passage names: for each place it lies on the page, in whole words, the table it stands in, or else
    the first one below it."""
    want, found = name.split(), []
    for i in range(len(words) - len(want) + 1):
        run = words[i:i + len(want)]
        if [w.text for w in run] != want:
            continue
        x, y = (run[0].x0 + run[0].x1) / 2, (run[-1].y0 + run[-1].y1) / 2
        at = next((t for t in tables if t.x0 <= x <= t.x1 and t.y0 <= y <= t.y1), None) \
            or next((t for t in tables if t.y0 >= y), None)
        if at is not None and at not in found:
            found.append(at)
    return found


def as_path(value) -> list[str]:
    """A head as printed, or the heads one above the other that name a row or a column, outermost first."""
    return [value] if isinstance(value, str) else list(value or [])


def check_cell(ref: dict, words: list[Word], tables: list[Table], reads) -> str | None:
    """What is wrong with a reference to a cell, or None: its table named once, each head once in it, the cell where
    they cross — up to `to_column` or `to_row`, where it spans several — holding the mark, and every footnote mark
    they print recorded in `notes`. `reads(text, reading)` says whether a text is a cell's reading, whole."""
    named = tables_named(str(ref["table"]), words, tables)
    if not named:
        return f"no ruled table is named by the passage {ref['table']!r} on the page (its table stands under it)"
    if len(named) > 1:
        return f"the passage {ref['table']!r} names {len(named)} tables of the page; name one by a longer passage"
    table, notes = named[0], ref.get("notes") or {}

    def head(which: str, path: list[str], marks: list[str], across: bool) -> Cell | str:
        inside = lambda a, b: (b.x0 - 1 <= a.x0 and a.x1 <= b.x1 + 1 and b.y1 <= a.y0 + 1) if across \
            else (b.y0 - 1 <= a.y0 and a.y1 <= b.y1 + 1 and b.x1 <= a.x0 + 1)
        holding: list[Cell | None] = [None]
        for depth, text in enumerate(path):
            last = depth == len(path) - 1
            cells = [c for c in table.cells if reads(text, c.reading(marks if last else [])) and
                     any(h is None or inside(c, h) for h in holding)]
            if not cells:
                near = [c for c in table.cells if c.raised and reads(text, c.reading(c.raised))]
                return (f"the {which} {text!r} prints the raised mark(s) {near[0].raised}, not the ones recorded "
                        f"({marks})") if near else f"no cell of the table reads {text!r}, given as its {which}"
            holding = list(cells)
        if len(holding) > 1:
            return f"{len(holding)} cells of the table read {path[-1]!r}; a head names one {which}, under the head above it where it recurs"
        return holding[0]

    heads = {}
    for key, across in (("row", False), ("to_row", False), ("column", True), ("to_column", True)):
        if key in ref:
            h = head(key.removeprefix("to_"), as_path(ref[key]), notes.get(key) or [], across)
            if isinstance(h, str):
                return h
            heads[key] = h
    row, col = heads["row"], heads["column"]
    x1, y1 = heads.get("to_column", col).x1, heads.get("to_row", row).y1
    where = f"{as_path(ref['row'])[-1]!r} × {as_path(ref['column'])[-1]!r}"
    cell = next((c for c in table.cells if c.x0 <= (col.x0 + col.x1) / 2 < c.x1 and c.y0 <= (row.y0 + row.y1) / 2 < c.y1), None)
    if cell is None or cell.x0 < row.x1 - 1 or cell.y0 < col.y1 - 1:
        return f"{where} is no cell of the table: a row's head stands left of it, a column's above it"
    if not cell.lines:
        return f"the cell {where} is empty"
    if max(abs(cell.x0 - col.x0), abs(cell.x1 - x1), abs(cell.y0 - row.y0), abs(cell.y1 - y1)) > 1:
        return (f"the cell {where} is not as wide or as high as the heads named: a cell spanning several names the last "
                f"as `to_column` or `to_row`, a head over several is followed by the one under it")
    if not reads(str(ref["mark"]), cell.reading(notes.get("mark") or [])):
        return (f"the cell {where} holds {cell.reading([]).replace(BREAK, '')!r}, not the mark {ref['mark']!r}"
                f" with the raised mark(s) recorded ({notes.get('mark') or []})")
    return None
