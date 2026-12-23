---
id: statements/foxtrot-medical-assessment-after-an-initial-sae-report
type: statement
lang: en
label: An initial report without causality assessment must be followed up by medical assessment as soon as possible.
short_label: 'Initial SAE report: medical assessment to follow'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/medical-assessment-of-an-sae
  condition:
  - concepts/serious-adverse-event
  - concepts/no-doctor-available
source: modelling
---

# An initial report without causality assessment must be followed up by medical assessment as soon as possible.

statement `statements/foxtrot-medical-assessment-after-an-initial-sae-report`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [medical assessment of an SAE](../concepts/medical-assessment-of-an-sae.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md), [no doctor available](../concepts/no-doctor-available.md)
