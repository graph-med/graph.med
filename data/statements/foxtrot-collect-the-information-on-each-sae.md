---
id: statements/foxtrot-collect-the-information-on-each-sae
type: statement
lang: en
label: For each SAE, details with a diagnosis, duration, action taken, outcome and causality are collected.
short_label: 'SAE: diagnosis, duration, action, outcome, causality'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/information-on-an-sae
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# For each SAE, details with a diagnosis, duration, action taken, outcome and causality are collected.

statement `statements/foxtrot-collect-the-information-on-each-sae`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [information on an SAE](../concepts/information-on-an-sae.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
