---
id: claims/foxtrot-8.0/8f4cb0dd
type: claim
order: 9
lang: en
kind: criterion
section: '3'
label: radiological intermediate risk (rT3 tumour with < 5 mm extramural extension) and younger age/good general health
combination:
  operator: all_of
  of:
  - claims/foxtrot-8.0/039be27a
  - claims/foxtrot-8.0/372e839c
  connective: and
  source:
  - at: sources/foxtrot-8.0#page=12
    quote: extramural extension) and younger age/good general health
  rationale: '"and" joins the intermediate radiological risk to the patient''s age or health: both are needed.'
source:
  at: sources/foxtrot-8.0#page=12
  quote: Or radiological intermediate risk (rT3 tumour with <5mm extramural extension) and younger age/good general health
---

# radiological intermediate risk (rT3 tumour with \< 5 mm extramural extension) and younger age/good general health

claim `claims/foxtrot-8.0/8f4cb0dd`

- combination.of: [radiological intermediate risk (rT3 tumour with \< 5 mm extramural extension)](039be27a.md), [younger age/good general health](372e839c.md)
- combination.source: [FOxTROT protocol 8.0](../../sources/foxtrot-8.0.md)
- source: [FOxTROT protocol 8.0](../../sources/foxtrot-8.0.md)
