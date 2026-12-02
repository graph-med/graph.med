---
id: statements/spezialisierte-fachkraft-nicht-kolorektal-mpom
type: statement
lang: de
label: Für Patienten, die sich einer nicht-kolorektalen viszeralonkologischen Resektion im Kontext eines mPOM unterziehen,
  kann die Betreuung durch eine auf perioperative Interventionen spezialisierte Fachkraft erwogen werden.
short_label: "Spezialisierte Fachkraft erwägbar (nicht kolorektal, mPOM)"
slots:
  population: concepts/nicht-kolorektale-viszeralonkologische-resektion
  action: concepts/begleitung-spezialisierte-fachkraft
  condition: [concepts/mpom]
source: modelling
---

# Für Patienten, die sich einer nicht-kolorektalen viszeralonkologischen Resektion im Kontext eines mPOM unterziehen, kann die Betreuung durch eine auf perioperative Interventionen spezialisierte Fachkraft erwogen werden.

statement `statements/spezialisierte-fachkraft-nicht-kolorektal-mpom`

- slots.population: [Ösophagus-, Magen-, Pankreas-, Leberresektion](../concepts/nicht-kolorektale-viszeralonkologische-resektion.md)
- slots.action: [Begleitung durch spezialisierte Fachkraft](../concepts/begleitung-spezialisierte-fachkraft.md)
- slots.condition: [mPOM](../concepts/mpom.md)
