---
id: statements/foxtrot-report-susars-to-the-authorities
type: statement
lang: en
label: The BCTU reports all SUSARs to the MHRA, DMEC and the main REC, within 7 days if fatal or life-threatening and otherwise
  within 15 days.
short_label: 'SUSAR: BCTU reports within 7 days (fatal) or 15 days'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/reporting-a-susar-to-the-authorities
  condition:
  - concepts/suspected-unexpected-serious-adverse-reaction
source: modelling
---

# The BCTU reports all SUSARs to the MHRA, DMEC and the main REC, within 7 days if fatal or life-threatening and otherwise within 15 days.

statement `statements/foxtrot-report-susars-to-the-authorities`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [reporting a SUSAR to the MHRA, DMEC and main REC](../concepts/reporting-a-susar-to-the-authorities.md)
- slots.condition: [SUSAR](../concepts/suspected-unexpected-serious-adverse-reaction.md)
