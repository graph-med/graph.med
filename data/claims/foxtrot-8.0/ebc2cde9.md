---
# The parenthesis gives the cases "Anaemia" covers (spec §3.1, §5.2 'Eligibility'): a narrower criterion claim of its
# own, carrying the threshold; the anaemia concept reaches it by defined_by (judge).
id: claims/foxtrot-8.0/ebc2cde9
type: claim
order: 17
lang: en
kind: criterion
section: '3'
label: Hb < 10.0 g/dl
threshold:
  quantity: concepts/haemoglobin
  comparator: <
  value: '10.0'
  unit: g/dl
source:
  at: sources/foxtrot-8.0#page=12
  quote: '(Hb < 10.0 g/dl)'
---

# Hb \< 10.0 g/dl

claim `claims/foxtrot-8.0/ebc2cde9`

- threshold.quantity: [Hb](../../concepts/haemoglobin.md)
- source: [FOxTROT protocol 8.0](../../sources/foxtrot-8.0.md)
