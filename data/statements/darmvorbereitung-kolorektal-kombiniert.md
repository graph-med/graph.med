---
id: statements/darmvorbereitung-kolorektal-kombiniert
type: statement
lang: de
label: Wird vor kolorektalen Operationen eine präoperative Darmvorbereitung durchgeführt, sollte sie als kombinierte mechanische
  und oral-antibiotische Darmvorbereitung erfolgen.
short_label: "Wenn Darmvorbereitung: mechanisch + oral-antibiotisch"
slots:
  population: concepts/kolorektale-resektion
  action: concepts/kombinierte-mechanische-oral-antibiotische-darmvorbereitung
  condition: [concepts/praeoperative-darmvorbereitung]
source: modelling
---

# Wird vor kolorektalen Operationen eine präoperative Darmvorbereitung durchgeführt, sollte sie als kombinierte mechanische und oral-antibiotische Darmvorbereitung erfolgen.

statement `statements/darmvorbereitung-kolorektal-kombiniert`

- slots.population: [elektive kolorektale Resektion](../concepts/kolorektale-resektion.md)
- slots.action: [mechanisch + oral-antibiotisch](../concepts/kombinierte-mechanische-oral-antibiotische-darmvorbereitung.md)
- slots.condition: [präoperative Darmvorbereitung](../concepts/praeoperative-darmvorbereitung.md)
