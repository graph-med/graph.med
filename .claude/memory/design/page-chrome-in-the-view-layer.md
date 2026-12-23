---
name: page-chrome-in-the-view-layer
description: A graph's pages and an entity's speak their document's language, chrome and content alike; the index and the about page exist per site language (German at the root, English under en/), chosen in the header, nothing remembered (2026-12-23, replacing the German chrome around every source of #447). The words live in per-language tables under tools/site/words/ (and WORDS, CARD_WORDS in the build), same keys in each, a missing one failing the build; JSON keys stay English; the legend is collapsed at every load.
metadata:
  type: project
---

**Since 2026-12-23 the page language is the document's** (`language_of`), and the index and
the about page are the reader's choice, `DE | EN` in the header, each an address of its own.
A box on the index says the document's country and language first, so that a reader knows what
language its graph speaks. Where the paragraphs below say the chrome is German around every
source, they record what held before (#155 to #447).

The page's own chrome was German at first, and its words live in the **view layer**:
one table per language under `tools/site/words/` (`de.json`), a sibling of
`templates/` and `static/`, read by `tools/build.py` and never copied into
`site/assets/`. The build, the schema, the data and every identifier, key,
function name and code comment behind the page stay English; the build decides
*which* keys a page shows (for the legend: `legend_of`, from the view) and the
table says them. The legend is the first chrome to follow this rule, with the
sheet's one hint. The maintainer decided it on 2026-09-21 (card #155) and
settled the legend's default on 2026-09-24 (open on a wide screen, collapsed
on a phone) and changed it on 2026-10-03 (card #303): **collapsed at every
load, on every screen; only its pill in the corner opens and closes it; nothing
is remembered** — the site keeps no client state. A legend that opened by
itself on a wide screen read as a pop-up over the graph.

**Why:** A German and an English site come in a later phase. With the words in
a table beside the templates, that switch is a second file, not a second
template and not an edit to the build. An earlier draft of #155 put the words
in `tools/build.py` beside `WORDS` and `CARD_WORDS`; the maintainer corrected
it: only the viewer is German. `WORDS` and `CARD_WORDS` were then chosen by the
*source's* language, which a first English source (a study protocol, #443)
showed to stop the build ("no words for language 'en'"). The maintainer
decided (#447): German chrome around English content — the page chrome and the
card's own words stay German, a source's content (labels, quotes, concept
names) stays in its language and is never translated (2026-11-27); and a
missing table or key fails the build, naming the missing words, with no
fallback, so that a gap is seen at once (2026-12-01). The users are
German-speaking teams. Remembering the legend's state would have given the site
its first client state (`localStorage`) for a small convenience.

**How to apply:** A word the viewer reads outside the graph and the card goes
into `tools/site/words/<lang>.json`, keyed structurally in English; no German
string enters `tools/build.py`, the schema or `data/`. The same holds for every
key of the published JSON, a statement's `card` included — `judgement`,
`wording`, `evidence`, `applies`, `body_text`, `contested`, `citation`, `more`
(card #292; the maintainer: "the backbone is english … in the view layer,
however, a graph can have another language"): a graph's language reaches the
JSON only as values — labels, quotes, direction words, the card's
`questions` —, never as a key, and a placeholder in a word (`{value}`, `{no}`)
is English like a key. Keep `static/` the only
directory copied into `assets/`. Since #254 (2026-10-11) every page follows it —
`<html lang>`, the controls, what the script writes (read from the page's data
attributes), the sheet's home, the footer, the note beside a licence line —
and the hint's verb follows the reader's pointer by CSS alone, no script and no
state. `WORDS` (the tree's questions, the conjunction) and `CARD_WORDS` (the
card and the detail sections) stay in `tools/build.py` but are read in the page
language (then one constant, now each page's own); the sheet's hint and a statement's
steps are page chrome like every word around them. A card declares the page
language and every part in another language carries its own `lang` — a node of
the tree likewise: a question carries the page language, a label its own. Related: [[direction-legend]],
[[generic-over-guidelines]] — which keys a legend shows is computed from the
pool, never declared.
