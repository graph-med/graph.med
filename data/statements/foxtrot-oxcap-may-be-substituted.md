---
id: statements/foxtrot-oxcap-may-be-substituted
type: statement
lang: en
label: For patients not entered in the panitumumab randomisation, OxCap may be substituted for OxMdG.
short_label: 'Not in the panitumumab randomisation: OxCap may be used'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/oxcap
  condition:
  - concepts/not-entered-in-the-panitumumab-randomisation
source: modelling
---

# For patients not entered in the panitumumab randomisation, OxCap may be substituted for OxMdG.

statement `statements/foxtrot-oxcap-may-be-substituted`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [OxCap](../concepts/oxcap.md)
- slots.condition: [not entered in the panitumumab randomisation](../concepts/not-entered-in-the-panitumumab-randomisation.md)
