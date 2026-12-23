---
id: statements/foxtrot-follow-up-pregnancies-for-outcome
type: statement
lang: en
label: All pregnancies are followed up for outcome.
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/follow-up-of-pregnancies
  condition:
  - concepts/pregnancy-during-trial-participation
source: modelling
---

# All pregnancies are followed up for outcome.

statement `statements/foxtrot-follow-up-pregnancies-for-outcome`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [follow-up of pregnancies for outcome](../concepts/follow-up-of-pregnancies.md)
- slots.condition: [pregnancy during trial participation](../concepts/pregnancy-during-trial-participation.md)
