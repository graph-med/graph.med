---
id: statements/keine-va-ecmo-ohne-kardiogenen-schock
type: statement
lang: de
label: Der Einsatz einer veno-arteriellen ECMO bei Patienten mit einem therapierefraktären septischen Schock ohne einen
  zusätzlichen kardiogenen Schock kann nicht empfohlen werden.
short_label: "Keine veno-arterielle ECMO ohne kardiogenen Schock"
slots:
  population: concepts/therapierefraktaerer-septischer-schock
  action: concepts/veno-arterielle-ecmo
  condition: [concepts/ohne-einen-zusaetzlichen-kardiogenen-schock]
source: modelling
---

# Der Einsatz einer veno-arteriellen ECMO bei Patienten mit einem therapierefraktären septischen Schock ohne einen zusätzlichen kardiogenen Schock kann nicht empfohlen werden.

statement `statements/keine-va-ecmo-ohne-kardiogenen-schock`

- slots.population: [therapierefraktärer septischer Schock](../concepts/therapierefraktaerer-septischer-schock.md)
- slots.action: [veno-arterielle ECMO](../concepts/veno-arterielle-ecmo.md)
- slots.condition: [ohne einen zusätzlichen kardiogenen Schock](../concepts/ohne-einen-zusaetzlichen-kardiogenen-schock.md)
