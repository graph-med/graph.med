---
name: trial-protocol-reading
description: A clinical trial protocol is read by the guideline model with binding places in place of boxes: in each chapter chosen, every instructing sentence, criteria bullet, footnote and schedule cell is a claim; a directive is an ungraded recommendation with its verb as printed; criteria define the eligible population through `none_of` and support no statement; the view is the trial population's scope tree with arms by `in_scope_of`, visits and roles as dimension axes, dose modification as `follows`; a delegation is no gap: its wording is `open` in the scheme, so it reads abwägen, a gap Lücke (2026-11-27, 2026-12-01, 2026-12-15, #443, #445).
metadata:
  type: project
---

A trial protocol (`studienprotokoll`) has no boxes, grades or votes. Spec §5.2
reads it with the model the guidelines use, and the differences are these.
Chapters that say what is done with a patient are chosen for extraction;
background, rationale, statistics and organisation stay on the page, the outline
recording them. In a chosen chapter every **binding place** is a claim: a
sentence that instructs, permits, forbids or delegates an action, each bullet of
a criteria list, each footnote, each schedule cell that prints a mark (by row and
column, #463). A directive is a `recommendation` without a grade, its `verb` the
wording as printed, from a grading scheme of wordings only (#446); no scale of
ours, no mapping, no evidence zone. Eligibility bullets are `criterion` claims;
the inclusion list combines as printed (`not_stated` where no connective is
printed), the exclusion list by `none_of`, and the eligible population reaches
the top claim by `defined_by`; a criterion supports no statement. The view's
scope root is that population; arms hang by `in_scope_of`; visits and roles are
dimension axes; dose modification and delays are `follows` chains; no
`pathways/` entity. A delegation ("at the discretion of …") names who decides and
is never a gap: the scheme marks the delegating wordings `open`, so a delegation
reads *abwägen* with its lean and a gap *Lücke*; no other wording is open. Time
rules are data on the claim (#450); a precedence clause the source prints designates the valid printing, and a protocol without one has its
main text prevail (#453). Printed errors are recorded as printed. A protocol's
concepts are minted new in its language, and no edge joins it to a guideline yet.

**Why:** The maintainer reviewed the concept on 2026-11-26/27 (card #443,
decisions 1–11) and, after the extraction test on FOxTROT (#449), decided on
2026-12-01 what a protocol's claims are (card #445, decisions 1–6). Without boxes,
§5.1's gate has nothing to measure body text against, so "binding" replaces
"marked". The maintainer chose *abwägen* for a delegation on 2026-12-15: it
hands the weighing to a named role as an open grade hands it to the reader, so
it is neither *für* (an overstatement) nor *Lücke* (the protocol does answer).
Calling a directive a recommendation keeps one kind for "instructs an
action" and validates today. The judge found that a criterion supporting a
statement mixes the rule with its use, and that the pool could not say "none of
the exclusions", so `none_of` was added rather than negated concepts. A patient
path as a grouping, not a view kind, keeps one code path for every source
([[generic-over-guidelines]]).

**How to apply:** Read a protocol by spec §5.2, never by one trial's layout.
Choose chapters per card, and make every binding place in them a claim, nothing
else. Never give a protocol claim a grade, a consensus or `evidence`, and never
map its verbs. Put exclusion polarity on the combination, never on a concept.
Place arms by `in_scope_of`, never `broader`. Mark only delegating wordings
`open`, never "may", and never colour a delegation as a gap. Related:
[[sequences-are-edges]], [[derived-concepts-defined-by]],
[[direction-legend]], [[source-disagreements-shown]],
[[view-page-is-a-decision-tree]].
