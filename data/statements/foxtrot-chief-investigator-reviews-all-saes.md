---
id: statements/foxtrot-chief-investigator-reviews-all-saes
type: statement
lang: en
label: The Chief Investigator reviews all events assessed as SAEs in the opinion of the local investigator.
short_label: 'SAE: Chief Investigator reviews every one'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/review-of-all-saes
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# The Chief Investigator reviews all events assessed as SAEs in the opinion of the local investigator.

statement `statements/foxtrot-chief-investigator-reviews-all-saes`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [review of all events assessed as SAEs](../concepts/review-of-all-saes.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
