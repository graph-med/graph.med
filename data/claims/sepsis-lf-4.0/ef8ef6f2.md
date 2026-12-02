---
# 8.13, the rule printed inside the sentence above (spec §3.1, #328; #355): the top of the rule of
# concepts/oberer-blutzuckerspiegel-ab-180-mg-dl, reached by its defined_by. One value printed in two units, two claims
# (spec §3.1), joined by a parenthesis and no word. Quoted with the words before it: „≥ 180 mg/dl (≥ 10 mmol/l)“ recurs
# on p. 120, in the SCCM paragraph (§6.2). No grade, no evidence rows.
id: claims/sepsis-lf-4.0/ef8ef6f2
type: claim
order: 2
lang: de
kind: criterion
recommendation_no: '8.13'
section: '8.7'
label: "oberen Blutzuckerspiegel von ≥ 180 mg/dl (≥ 10 mmol/l)"
consensus: starker_konsens
consensus_share: 100 %
combination:
  operator: not_stated
  of: [claims/sepsis-lf-4.0/94a90bfb, claims/sepsis-lf-4.0/1901e68d]
  rationale: "„≥ 180 mg/dl (≥ 10 mmol/l)“: die Klammer nennt die Grenze ein zweites Mal, in mmol/l; ein Bindewort druckt die Seite nicht. Beide Werte stehen wie gedruckt, nichts wird umgerechnet."
source:
  at: sources/sepsis-lf-4.0#page=120
  quote: "oberen Blutzuckerspiegel von ≥ 180 mg/dl (≥ 10 mmol/l)"
provenance:
  consensus:
    - {at: sources/sepsis-lf-4.0#page=120, quote: "Konsensstärke: 100 %"}
    - {at: sources/sepsis-lf-4.0#page=148, quote: "> 95 % der Stimmberechtigten"}
  consensus_share: {at: sources/sepsis-lf-4.0#page=120, quote: "Konsensstärke: 100 %"}
---

# oberen Blutzuckerspiegel von ≥ 180 mg/dl (≥ 10 mmol/l)

claim `claims/sepsis-lf-4.0/ef8ef6f2`

- combination.of: [Blutzuckerspiegel von ≥ 180 mg/dl](94a90bfb.md), [≥ 10 mmol/l](1901e68d.md)
- source: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- provenance.consensus: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- provenance.consensus_share: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
