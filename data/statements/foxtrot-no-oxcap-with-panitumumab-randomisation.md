---
id: statements/foxtrot-no-oxcap-with-panitumumab-randomisation
type: statement
lang: en
label: OxCap should not be used in patients randomised for panitumumab.
short_label: No OxCap if randomised for panitumumab
slots:
  population: concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation
  action: concepts/oxcap
  condition:
  - concepts/randomised-for-panitumumab
source: modelling
---

# OxCap should not be used in patients randomised for panitumumab.

statement `statements/foxtrot-no-oxcap-with-panitumumab-randomisation`

- slots.population: [patients eligible for the FOxTROT panitumumab randomisation](../concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation.md)
- slots.action: [OxCap](../concepts/oxcap.md)
- slots.condition: [randomised for panitumumab](../concepts/randomised-for-panitumumab.md)
