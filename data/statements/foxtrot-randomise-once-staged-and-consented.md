---
id: statements/foxtrot-randomise-once-staged-and-consented
type: statement
lang: en
label: Patients can be randomised as soon as radiological staging is available and the patient has consented.
short_label: Randomise once staging and consent are there
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/randomisation-between-pre-plus-post-and-post-operative-chemotherapy
  condition:
  - concepts/radiological-staging-available
  - concepts/patient-has-consented-to-participate-in-foxtrot
source: modelling
---

# Patients can be randomised as soon as radiological staging is available and the patient has consented.

statement `statements/foxtrot-randomise-once-staged-and-consented`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [2:1 randomisation, pre- plus post- or post-operative](../concepts/randomisation-between-pre-plus-post-and-post-operative-chemotherapy.md)
- slots.condition: [radiological staging available](../concepts/radiological-staging-available.md), [patient has consented to participate in FOxTROT](../concepts/patient-has-consented-to-participate-in-foxtrot.md)
