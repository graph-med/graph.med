---
id: statements/foxtrot-standard-follow-up-after-withdrawal-from-follow-up
type: statement
lang: en
label: After withdrawal from trial-specific follow-up, the patient is followed up according to standard practice.
short_label: 'Withdrawn from follow-up: standard practice'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/follow-up-according-to-standard-practice
  condition:
  - concepts/withdrawal-from-trial-specific-follow-up
source: modelling
---

# After withdrawal from trial-specific follow-up, the patient is followed up according to standard practice.

statement `statements/foxtrot-standard-follow-up-after-withdrawal-from-follow-up`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [follow-up according to standard practice](../concepts/follow-up-according-to-standard-practice.md)
- slots.condition: [withdrawal from trial-specific follow-up](../concepts/withdrawal-from-trial-specific-follow-up.md)
