---
id: statements/foxtrot-no-oral-contrast-in-obstructed-patients
type: statement
lang: en
label: Oral contrast is not required in obstructed patients.
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/oral-contrast-for-the-staging-ct
  condition:
  - concepts/colonic-obstruction
source: modelling
---

# Oral contrast is not required in obstructed patients.

statement `statements/foxtrot-no-oral-contrast-in-obstructed-patients`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [oral contrast for the staging CT](../concepts/oral-contrast-for-the-staging-ct.md)
- slots.condition: [colonic obstruction](../concepts/colonic-obstruction.md)
