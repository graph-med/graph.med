---
id: statements/foxtrot-oxmdg-also-without-panitumumab
type: statement
lang: en
label: OxMdG must be used even for patients who are randomised to no panitumumab.
short_label: OxMdG even if randomised to no panitumumab
slots:
  population: concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation
  action: concepts/oxmdg
  condition:
  - concepts/randomised-to-no-panitumumab
source: modelling
---

# OxMdG must be used even for patients who are randomised to no panitumumab.

statement `statements/foxtrot-oxmdg-also-without-panitumumab`

- slots.population: [patients eligible for the FOxTROT panitumumab randomisation](../concepts/patients-eligible-for-the-foxtrot-panitumumab-randomisation.md)
- slots.action: [OxMdG](../concepts/oxmdg.md)
- slots.condition: [randomised to no panitumumab](../concepts/randomised-to-no-panitumumab.md)
