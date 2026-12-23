---
id: statements/foxtrot-initial-sae-report-without-a-doctor
type: statement
lang: en
label: If a doctor is unavailable, a healthcare professional should submit the initial report without causality assessment
  within 24 hours.
short_label: 'No doctor: initial SAE report within 24 hours'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/initial-sae-report-without-causality-assessment
  condition:
  - concepts/serious-adverse-event
  - concepts/no-doctor-available
source: modelling
---

# If a doctor is unavailable, a healthcare professional should submit the initial report without causality assessment within 24 hours.

statement `statements/foxtrot-initial-sae-report-without-a-doctor`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [initial SAE report without causality assessment](../concepts/initial-sae-report-without-causality-assessment.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md), [no doctor available](../concepts/no-doctor-available.md)
