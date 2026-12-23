---
id: statements/foxtrot-collect-the-research-blood-sample
type: statement
lang: en
label: A 20 ml EDTA blood sample is collected prior to treatment if the patient has consented for this at trial entry.
short_label: Research blood sample (20 ml EDTA) prior to treatment
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/research-blood-sample
  condition:
  - concepts/consent-to-the-research-blood-sample
source: modelling
---

# A 20 ml EDTA blood sample is collected prior to treatment if the patient has consented for this at trial entry.

statement `statements/foxtrot-collect-the-research-blood-sample`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [20 ml EDTA blood sample for translational research](../concepts/research-blood-sample.md)
- slots.condition: [consent to the research blood sample](../concepts/consent-to-the-research-blood-sample.md)
