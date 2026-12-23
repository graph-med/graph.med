---
id: statements/foxtrot-oxcap-only-if-not-eligible-for-the-panitumumab-randomisation
type: statement
lang: en
label: OxCap only for patients not eligible for the panitumumab randomisation
short_label: OxCap only if not eligible for panitumumab randomisation
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/oxcap
  condition:
  - concepts/not-eligible-for-the-panitumumab-randomisation
source: modelling
---

# OxCap only for patients not eligible for the panitumumab randomisation

statement `statements/foxtrot-oxcap-only-if-not-eligible-for-the-panitumumab-randomisation`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [OxCap](../concepts/oxcap.md)
- slots.condition: [not eligible for the panitumumab randomisation](../concepts/not-eligible-for-the-panitumumab-randomisation.md)
