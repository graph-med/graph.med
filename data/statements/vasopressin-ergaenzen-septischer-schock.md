---
id: statements/vasopressin-ergaenzen-septischer-schock
type: statement
lang: de
label: Bei Patienten mit septischem Schock wird vorgeschlagen, Vasopressin zu ergänzen, wenn mit Noradrenalin alleine kein
  ausreichender Blutdruck erzielt werden kann.
short_label: "Vasopressin ergänzen, wenn Noradrenalin nicht ausreicht"
slots:
  population: concepts/septischer-schock
  action: concepts/vasopressin
  condition: [concepts/mit-noradrenalin-alleine-kein-ausreichender-blutdruck]
source: modelling
---

# Bei Patienten mit septischem Schock wird vorgeschlagen, Vasopressin zu ergänzen, wenn mit Noradrenalin alleine kein ausreichender Blutdruck erzielt werden kann.

statement `statements/vasopressin-ergaenzen-septischer-schock`

- slots.population: [septischer Schock](../concepts/septischer-schock.md)
- slots.action: [Vasopressin](../concepts/vasopressin.md)
- slots.condition: [Blutdruck mit Noradrenalin alleine unzureichend](../concepts/mit-noradrenalin-alleine-kein-ausreichender-blutdruck.md)
