---
id: statements/foxtrot-refer-to-the-oncology-clinic
type: statement
lang: en
label: Patients who meet the radiological selection criteria and are considered potentially suitable are referred to the
  oncology clinic.
short_label: 'Potentially suitable: refer to the oncology clinic'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/referral-to-the-oncology-clinic
  condition:
  - concepts/potentially-suitable-for-foxtrot
source: modelling
---

# Patients who meet the radiological selection criteria and are considered potentially suitable are referred to the oncology clinic.

statement `statements/foxtrot-refer-to-the-oncology-clinic`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [referral to the oncology clinic](../concepts/referral-to-the-oncology-clinic.md)
- slots.condition: [considered potentially suitable for FOxTROT](../concepts/potentially-suitable-for-foxtrot.md)
