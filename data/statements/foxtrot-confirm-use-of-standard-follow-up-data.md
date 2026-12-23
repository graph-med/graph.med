---
id: statements/foxtrot-confirm-use-of-standard-follow-up-data
type: statement
lang: en
label: After withdrawal from trial-specific follow-up, it must be confirmed that the patient agrees to the use of standard
  follow-up data.
short_label: 'Withdrawn from follow-up: confirm use of routine data'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/confirmation-of-agreement-to-the-use-of-follow-up-data
  condition:
  - concepts/withdrawal-from-trial-specific-follow-up
source: modelling
---

# After withdrawal from trial-specific follow-up, it must be confirmed that the patient agrees to the use of standard follow-up data.

statement `statements/foxtrot-confirm-use-of-standard-follow-up-data`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [confirming agreement to the use of follow-up data](../concepts/confirmation-of-agreement-to-the-use-of-follow-up-data.md)
- slots.condition: [withdrawal from trial-specific follow-up](../concepts/withdrawal-from-trial-specific-follow-up.md)
