---
id: statements/foxtrot-delegate-the-consent-process
type: statement
lang: en
label: The process of obtaining informed consent may be delegated to another medically qualified doctor.
short_label: Consent process may be delegated to another doctor
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/delegation-of-the-consent-process
  condition:
  - concepts/eligibility-assessed-and-documented-by-a-doctor
source: modelling
---

# The process of obtaining informed consent may be delegated to another medically qualified doctor.

statement `statements/foxtrot-delegate-the-consent-process`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [delegation of the consent process](../concepts/delegation-of-the-consent-process.md)
- slots.condition: [eligibility assessed and documented by a doctor](../concepts/eligibility-assessed-and-documented-by-a-doctor.md)
