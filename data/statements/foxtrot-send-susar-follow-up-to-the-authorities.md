---
id: statements/foxtrot-send-susar-follow-up-to-the-authorities
type: statement
lang: en
label: The BCTU sends the follow-up information on a SUSAR to the MHRA and main REC, within an additional 8 days if fatal
  or life-threatening.
short_label: 'SUSAR follow-up: BCTU sends it to MHRA and main REC'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/sending-susar-follow-up-information
  condition:
  - concepts/suspected-unexpected-serious-adverse-reaction
  - concepts/incomplete-initial-report-or-ongoing-event
source: modelling
---

# The BCTU sends the follow-up information on a SUSAR to the MHRA and main REC, within an additional 8 days if fatal or life-threatening.

statement `statements/foxtrot-send-susar-follow-up-to-the-authorities`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [sending SUSAR follow-up information to the authorities](../concepts/sending-susar-follow-up-information.md)
- slots.condition: [SUSAR](../concepts/suspected-unexpected-serious-adverse-reaction.md), [incomplete initial report or ongoing event](../concepts/incomplete-initial-report-or-ongoing-event.md)
