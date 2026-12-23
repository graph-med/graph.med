---
id: statements/foxtrot-urgent-review-of-susars
type: statement
lang: en
label: The Chief Investigator or nominated individual undertakes urgent review of SUSARs within 24 hours of reporting.
short_label: 'SUSAR: Chief Investigator reviews within 24 hours'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/urgent-review-of-a-susar
  condition:
  - concepts/suspected-unexpected-serious-adverse-reaction
source: modelling
---

# The Chief Investigator or nominated individual undertakes urgent review of SUSARs within 24 hours of reporting.

statement `statements/foxtrot-urgent-review-of-susars`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [urgent review of a SUSAR](../concepts/urgent-review-of-a-susar.md)
- slots.condition: [SUSAR](../concepts/suspected-unexpected-serious-adverse-reaction.md)
