---
id: statements/foxtrot-protocol-follow-up-after-withdrawal-from-treatment
type: statement
lang: en
label: After withdrawal from trial-specific treatment, follow-up according to the protocol is still requested.
short_label: 'Withdrawn from treatment: protocol follow-up continues'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/follow-up-according-to-the-protocol
  condition:
  - concepts/withdrawal-from-trial-specific-treatment
source: modelling
---

# After withdrawal from trial-specific treatment, follow-up according to the protocol is still requested.

statement `statements/foxtrot-protocol-follow-up-after-withdrawal-from-treatment`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [follow-up according to the protocol](../concepts/follow-up-according-to-the-protocol.md)
- slots.condition: [withdrawal from trial-specific treatment](../concepts/withdrawal-from-trial-specific-treatment.md)
