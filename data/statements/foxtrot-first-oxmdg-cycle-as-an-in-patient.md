---
id: statements/foxtrot-first-oxmdg-cycle-as-an-in-patient
type: statement
lang: en
label: If insertion of a line will incur a delay, it is better to administer the first cycle of OxMdG as an in-patient.
short_label: 'Line would delay OxMdG: first cycle as an in-patient'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/first-cycle-as-an-in-patient
  condition:
  - concepts/insertion-of-a-line-incurring-a-delay
source: modelling
---

# If insertion of a line will incur a delay, it is better to administer the first cycle of OxMdG as an in-patient.

statement `statements/foxtrot-first-oxmdg-cycle-as-an-in-patient`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [first cycle of OxMdG as an in-patient](../concepts/first-cycle-as-an-in-patient.md)
- slots.condition: [insertion of a line incurring a delay](../concepts/insertion-of-a-line-incurring-a-delay.md)
