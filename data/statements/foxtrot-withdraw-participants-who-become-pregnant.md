---
id: statements/foxtrot-withdraw-participants-who-become-pregnant
type: statement
lang: en
label: Female participants who become pregnant are immediately withdrawn from trial treatment.
short_label: 'Pregnancy: immediate withdrawal from trial treatment'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/immediate-withdrawal-from-trial-treatment
  condition:
  - concepts/female-participant-who-becomes-pregnant
source: modelling
---

# Female participants who become pregnant are immediately withdrawn from trial treatment.

statement `statements/foxtrot-withdraw-participants-who-become-pregnant`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [immediate withdrawal from trial treatment](../concepts/immediate-withdrawal-from-trial-treatment.md)
- slots.condition: [female participant who becomes pregnant](../concepts/female-participant-who-becomes-pregnant.md)
