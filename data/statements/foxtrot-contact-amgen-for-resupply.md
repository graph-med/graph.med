---
id: statements/foxtrot-contact-amgen-for-resupply
type: statement
lang: en
label: If quantities of panitumumab are not adequate, the site should contact Amgen to initiate additional supply.
short_label: 'Supply not adequate: site contacts Amgen'
slots:
  population: concepts/foxtrot-patients-in-arm-b
  action: concepts/request-for-additional-panitumumab
  condition:
  - concepts/inadequate-quantities-of-panitumumab
source: modelling
---

# If quantities of panitumumab are not adequate, the site should contact Amgen to initiate additional supply.

statement `statements/foxtrot-contact-amgen-for-resupply`

- slots.population: [Arm B: pre- plus post-operative, with panitumumab](../concepts/foxtrot-patients-in-arm-b.md)
- slots.action: [request for additional panitumumab](../concepts/request-for-additional-panitumumab.md)
- slots.condition: [inadequate quantities of panitumumab](../concepts/inadequate-quantities-of-panitumumab.md)
