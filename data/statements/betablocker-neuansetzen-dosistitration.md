---
id: statements/betablocker-neuansetzen-dosistitration
type: statement
lang: de
label: Beim präoperativen Neuansetzen einer Betablockade soll ein ausreichender Zeitabstand zur Dosistitration nach Herzfrequenz
  und Blutdruck vor der Operation gewährleistet sein.
short_label: "Betablocker-Neuansetzen: Zeit zur Dosistitration"
slots:
  population: concepts/kardiovaskulaerer-hochrisikopatient
  action: concepts/dosistitration-betablocker-praeoperativ
  condition: [concepts/praeoperatives-neuansetzen-betablocker]
source: modelling
---

# Beim präoperativen Neuansetzen einer Betablockade soll ein ausreichender Zeitabstand zur Dosistitration nach Herzfrequenz und Blutdruck vor der Operation gewährleistet sein.

statement `statements/betablocker-neuansetzen-dosistitration`

- slots.population: [kardiovaskulärer Hochrisikopatient](../concepts/kardiovaskulaerer-hochrisikopatient.md)
- slots.action: [präoperative Betablocker-Dosistitration](../concepts/dosistitration-betablocker-praeoperativ.md)
- slots.condition: [Betablocker-Neuansetzen](../concepts/praeoperatives-neuansetzen-betablocker.md)
