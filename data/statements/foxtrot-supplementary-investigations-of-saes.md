---
id: statements/foxtrot-supplementary-investigations-of-saes
type: statement
lang: en
label: The local investigator and others responsible for patient care should institute any supplementary investigations
  of SAEs based on their clinical judgement.
short_label: 'SAE: supplementary investigations as judged clinically'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/supplementary-investigations-of-an-sae
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# The local investigator and others responsible for patient care should institute any supplementary investigations of SAEs based on their clinical judgement.

statement `statements/foxtrot-supplementary-investigations-of-saes`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [supplementary investigations of an SAE](../concepts/supplementary-investigations-of-an-sae.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
