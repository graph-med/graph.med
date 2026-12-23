---
id: statements/foxtrot-provide-post-mortem-findings
type: statement
lang: en
label: If a patient dies, any post-mortem findings including histopathology must be provided to the BCTU.
short_label: 'Death: provide post-mortem findings to the BCTU'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/providing-post-mortem-findings
  condition:
  - concepts/death-of-the-patient
source: modelling
---

# If a patient dies, any post-mortem findings including histopathology must be provided to the BCTU.

statement `statements/foxtrot-provide-post-mortem-findings`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [providing post-mortem findings to the BCTU](../concepts/providing-post-mortem-findings.md)
- slots.condition: [death of the patient](../concepts/death-of-the-patient.md)
