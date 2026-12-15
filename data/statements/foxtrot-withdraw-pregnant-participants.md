---
id: statements/foxtrot-withdraw-pregnant-participants
type: statement
lang: en
label: Female participants who become pregnant are immediately withdrawn from trial treatment.
short_label: 'Pregnancy: withdraw from trial treatment'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/withdrawal-from-trial-treatment
  condition:
  - concepts/pregnancy-during-the-trial
source: modelling
---

# Female participants who become pregnant are immediately withdrawn from trial treatment.

statement `statements/foxtrot-withdraw-pregnant-participants`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [withdrawal from trial treatment](../concepts/withdrawal-from-trial-treatment.md)
- slots.condition: [female participant who becomes pregnant](../concepts/pregnancy-during-the-trial.md)
