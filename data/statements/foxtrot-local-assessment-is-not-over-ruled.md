---
id: statements/foxtrot-local-assessment-is-not-over-ruled
type: statement
lang: en
label: If the Chief Investigator disagrees with the local assessment of an SAE, the local assessment is not over-ruled.
short_label: 'Disagreement on an SAE: local assessment stands'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/over-ruling-of-the-local-assessment
  condition:
  - concepts/disagreement-between-local-assessment-and-chief-investigator
source: modelling
---

# If the Chief Investigator disagrees with the local assessment of an SAE, the local assessment is not over-ruled.

statement `statements/foxtrot-local-assessment-is-not-over-ruled`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [over-ruling of the local assessment](../concepts/over-ruling-of-the-local-assessment.md)
- slots.condition: [disagreement with the local assessment](../concepts/disagreement-between-local-assessment-and-chief-investigator.md)
