---
id: statements/foxtrot-follow-up-saes-until-the-final-outcome
type: statement
lang: en
label: SAEs still present at the end of the study must be followed up at least until the final outcome is determined.
short_label: 'SAE at the end of the study: follow up to the outcome'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/follow-up-of-an-sae-until-the-final-outcome
  condition:
  - concepts/sae-still-present-at-the-end-of-the-study
source: modelling
---

# SAEs still present at the end of the study must be followed up at least until the final outcome is determined.

statement `statements/foxtrot-follow-up-saes-until-the-final-outcome`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [follow-up of an SAE until the final outcome](../concepts/follow-up-of-an-sae-until-the-final-outcome.md)
- slots.condition: [SAE still present at the end of the study](../concepts/sae-still-present-at-the-end-of-the-study.md)
