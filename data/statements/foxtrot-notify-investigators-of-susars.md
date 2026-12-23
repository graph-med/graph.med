---
id: statements/foxtrot-notify-investigators-of-susars
type: statement
lang: en
label: The BCTU notifies Investigators of SUSARs which compromise patient safety.
short_label: 'SUSAR compromising safety: BCTU notifies Investigators'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/notification-of-investigators
  condition:
  - concepts/susar-compromising-patient-safety
source: modelling
---

# The BCTU notifies Investigators of SUSARs which compromise patient safety.

statement `statements/foxtrot-notify-investigators-of-susars`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [notification of Investigators](../concepts/notification-of-investigators.md)
- slots.condition: [SUSAR which compromises patient safety](../concepts/susar-compromising-patient-safety.md)
