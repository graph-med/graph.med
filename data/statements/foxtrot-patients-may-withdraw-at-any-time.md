---
id: statements/foxtrot-patients-may-withdraw-at-any-time
type: statement
lang: en
label: Patients may withdraw at any time if they choose not to continue or if their clinical team feel that continued participation
  is inappropriate.
short_label: Patients may withdraw at any time
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/withdrawal-from-the-trial
  condition:
  - concepts/patient-or-clinical-team-against-continuing
source: modelling
---

# Patients may withdraw at any time if they choose not to continue or if their clinical team feel that continued participation is inappropriate.

statement `statements/foxtrot-patients-may-withdraw-at-any-time`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [withdrawal from the trial](../concepts/withdrawal-from-the-trial.md)
- slots.condition: [patient or clinical team against continuing](../concepts/patient-or-clinical-team-against-continuing.md)
