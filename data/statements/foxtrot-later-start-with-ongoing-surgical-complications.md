---
id: statements/foxtrot-later-start-with-ongoing-surgical-complications
type: statement
lang: en
label: Patients with ongoing surgical complications requiring a longer recovery period may start postoperative chemotherapy
  later at the discretion of the treating oncologist.
short_label: 'Ongoing complications: the oncologist may start later'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/later-start-of-postoperative-chemotherapy
  condition:
  - concepts/ongoing-surgical-complications
source: modelling
---

# Patients with ongoing surgical complications requiring a longer recovery period may start postoperative chemotherapy later at the discretion of the treating oncologist.

statement `statements/foxtrot-later-start-with-ongoing-surgical-complications`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [later start of postoperative chemotherapy](../concepts/later-start-of-postoperative-chemotherapy.md)
- slots.condition: [ongoing surgical complications](../concepts/ongoing-surgical-complications.md)
