---
id: statements/foxtrot-causality-is-assessed-by-a-doctor
type: statement
lang: en
label: Assessment of causality must be made by a doctor.
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/causality-assessment-by-a-doctor
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# Assessment of causality must be made by a doctor.

statement `statements/foxtrot-causality-is-assessed-by-a-doctor`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [assessment of causality by a doctor](../concepts/causality-assessment-by-a-doctor.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
