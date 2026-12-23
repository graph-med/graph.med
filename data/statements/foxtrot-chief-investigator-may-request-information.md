---
id: statements/foxtrot-chief-investigator-may-request-information
type: statement
lang: en
label: The Chief Investigator may request further information immediately from the patient’s clinical team.
short_label: 'SUSAR: Chief Investigator may ask the clinical team'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/request-for-further-information-on-a-susar
  condition:
  - concepts/suspected-unexpected-serious-adverse-reaction
source: modelling
---

# The Chief Investigator may request further information immediately from the patient’s clinical team.

statement `statements/foxtrot-chief-investigator-may-request-information`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [request for further information on a SUSAR](../concepts/request-for-further-information-on-a-susar.md)
- slots.condition: [SUSAR](../concepts/suspected-unexpected-serious-adverse-reaction.md)
