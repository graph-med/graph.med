---
id: statements/foxtrot-provide-follow-up-information-on-saes
type: statement
lang: en
label: Further follow-up information on an SAE should be provided as soon as available.
short_label: 'SAE: provide follow-up information when available'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/providing-follow-up-information-on-an-sae
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# Further follow-up information on an SAE should be provided as soon as available.

statement `statements/foxtrot-provide-follow-up-information-on-saes`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [providing further follow-up information on an SAE](../concepts/providing-follow-up-information-on-an-sae.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
