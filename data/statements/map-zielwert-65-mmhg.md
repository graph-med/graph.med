---
# Sepsis S3, 2.6: convention row 9 (card #218).
id: statements/map-zielwert-65-mmhg
type: statement
lang: de
label: "Bei Patienten mit septischem Schock, die Vasopressoren benötigen, wird für den mittleren arteriellen Druck (MAP) ein anfänglicher Zielwert in Höhe von 65 mmHg empfohlen (im Vergleich zu höheren Werten)."
short_label: "Anfänglicher MAP-Zielwert 65 mmHg bei Vasopressorbedarf"
slots:
  population: concepts/septischer-schock
  action: concepts/anfaenglicher-map-zielwert-65-mmhg
  condition: [concepts/vasopressorbedarf]
source: modelling
---

# Bei Patienten mit septischem Schock, die Vasopressoren benötigen, wird für den mittleren arteriellen Druck (MAP) ein anfänglicher Zielwert in Höhe von 65 mmHg empfohlen (im Vergleich zu höheren Werten).

statement `statements/map-zielwert-65-mmhg`

- slots.population: [septischer Schock](../concepts/septischer-schock.md)
- slots.action: [anfänglicher MAP-Zielwert 65 mmHg](../concepts/anfaenglicher-map-zielwert-65-mmhg.md)
- slots.condition: [Vasopressorbedarf](../concepts/vasopressorbedarf.md)
