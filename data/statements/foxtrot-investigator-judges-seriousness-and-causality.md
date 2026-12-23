---
id: statements/foxtrot-investigator-judges-seriousness-and-causality
type: statement
lang: en
label: The local Principal Investigator judges the seriousness and causality of adverse events.
short_label: 'AE: the investigator judges seriousness and causality'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/judgement-of-seriousness-and-causality
  condition:
  - concepts/adverse-event
source: modelling
---

# The local Principal Investigator judges the seriousness and causality of adverse events.

statement `statements/foxtrot-investigator-judges-seriousness-and-causality`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [medical judgement of seriousness and causality](../concepts/judgement-of-seriousness-and-causality.md)
- slots.condition: [adverse event (AE)](../concepts/adverse-event.md)
