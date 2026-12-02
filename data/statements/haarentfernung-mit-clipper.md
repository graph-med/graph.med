---
id: statements/haarentfernung-mit-clipper
type: statement
lang: de
label: Bei operationsbedingter Notwendigkeit zur (Teil-)Haarentfernung sollten elektrische Haarschneidemaschinen (Clipper)
  mit Einwegköpfen genutzt werden.
short_label: "Haarentfernung nur mit Clipper (Einwegkopf)"
slots:
  population: concepts/gastrointestinale-tumoroperation
  action: concepts/haarentfernung-clipper-einwegkopf
  condition: [concepts/operationsbedingte-notwendigkeit-haarentfernung]
source: modelling
---

# Bei operationsbedingter Notwendigkeit zur (Teil-)Haarentfernung sollten elektrische Haarschneidemaschinen (Clipper) mit Einwegköpfen genutzt werden.

statement `statements/haarentfernung-mit-clipper`

- slots.population: [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- slots.action: [Haarentfernung mit Clipper](../concepts/haarentfernung-clipper-einwegkopf.md)
- slots.condition: [Haarentfernung operativ nötig](../concepts/operationsbedingte-notwendigkeit-haarentfernung.md)
