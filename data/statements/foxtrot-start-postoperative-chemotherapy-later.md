---
id: statements/foxtrot-start-postoperative-chemotherapy-later
type: statement
lang: en
label: Patients with ongoing surgical complications requiring a longer recovery period may start postoperative chemotherapy
  later, at the discretion of the treating oncologist.
short_label: 'Surgical complications: later start, oncologist decides'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/starting-postoperative-chemotherapy
  condition:
  - concepts/ongoing-surgical-complications-requiring-longer-recovery
source: modelling
---

# Patients with ongoing surgical complications requiring a longer recovery period may start postoperative chemotherapy later, at the discretion of the treating oncologist.

statement `statements/foxtrot-start-postoperative-chemotherapy-later`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [starting postoperative chemotherapy](../concepts/starting-postoperative-chemotherapy.md)
- slots.condition: [ongoing surgical complications requiring a longer recovery period](../concepts/ongoing-surgical-complications-requiring-longer-recovery.md)
