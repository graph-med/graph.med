---
# The first half of the sentence inside the full-blood-count bullet that "but" joins (spec §3.1): it says which
# cases the criterion does not exclude, so it refines the bullet; its threshold gives the anaemia the next claims name.
id: claims/foxtrot-8.0/cf507cea
type: claim
order: 15
lang: en
kind: criterion
section: '3'
label: Anaemia (Hb < 10.0 g/dl) is not an exclusion
threshold:
  quantity: concepts/haemoglobin
  comparator: <
  value: '10.0'
  unit: g/dl
source:
  at: sources/foxtrot-8.0#page=12
  quote: Anaemia (Hb < 10.0 g/dl) is not an exclusion
---

# Anaemia (Hb \< 10.0 g/dl) is not an exclusion

claim `claims/foxtrot-8.0/cf507cea`

- threshold.quantity: [Hb](../../concepts/haemoglobin.md)
- source: [FOxTROT protocol 8.0](../../sources/foxtrot-8.0.md)
