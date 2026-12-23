---
id: statements/foxtrot-collect-saes-until-60-days-after-treatment
type: statement
lang: en
label: SAEs are collected from the first trial treatment to 60 days after the last trial treatment.
short_label: Collect SAEs until 60 days after the last treatment
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/collection-of-saes
source: modelling
---

# SAEs are collected from the first trial treatment to 60 days after the last trial treatment.

statement `statements/foxtrot-collect-saes-until-60-days-after-treatment`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [collection of SAEs](../concepts/collection-of-saes.md)
