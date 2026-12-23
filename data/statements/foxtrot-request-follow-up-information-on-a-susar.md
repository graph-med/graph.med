---
id: statements/foxtrot-request-follow-up-information-on-a-susar
type: statement
lang: en
label: If information is incomplete or the event is ongoing, the BCTU requests follow-up information from the local investigator
  and sends it on.
short_label: 'SUSAR incomplete: BCTU asks the local investigator'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/request-for-follow-up-information-on-a-susar
  condition:
  - concepts/suspected-unexpected-serious-adverse-reaction
  - concepts/incomplete-initial-report-or-ongoing-event
source: modelling
---

# If information is incomplete or the event is ongoing, the BCTU requests follow-up information from the local investigator and sends it on.

statement `statements/foxtrot-request-follow-up-information-on-a-susar`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [request for follow-up information on a SUSAR](../concepts/request-for-follow-up-information-on-a-susar.md)
- slots.condition: [SUSAR](../concepts/suspected-unexpected-serious-adverse-reaction.md), [incomplete initial report or ongoing event](../concepts/incomplete-initial-report-or-ongoing-event.md)
