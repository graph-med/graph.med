---
# A statement of card #377 (C6), chapter 7 of sources/vorhofflimmern-lf-1.1.
# Box 7.2 (p. 72), its second action, the check its „wobei“ clause instructs (spec §3.1; card #377 Decision 3), „insbesondere“
# kept (Decision 10). Anchor and condition as for the first. It follows 7.1, as the lower rate does: the same words
# trigger both (the judge, 2026-10-12; card #377 reading 5).
id: statements/pruefung-rhythmuserhaltender-therapie-bei-fortbestehender-symptomatik
type: statement
lang: de
label: "Bei fortbestehender AF-induzierter Symptomatik unter frequenzkontrollierender Therapie insbesondere prüfen, ob eine rhythmuserhaltende Therapie in Frage kommt."
short_label: "Insbesondere prüfen: rhythmuserhaltende Therapie in Frage?"
slots:
  population: concepts/patientinnen-mit-af-unter-frequenzkontrollierender-therapie
  action: concepts/pruefung-ob-eine-rhythmuserhaltende-therapie-in-frage-kommt
  condition: [concepts/fortbestehende-af-induzierte-symptomatik]
source: modelling
---

# Bei fortbestehender AF-induzierter Symptomatik unter frequenzkontrollierender Therapie insbesondere prüfen, ob eine rhythmuserhaltende Therapie in Frage kommt.

statement `statements/pruefung-rhythmuserhaltender-therapie-bei-fortbestehender-symptomatik`

- slots.population: [Patient\*innen unter frequenzkontrollierender Therapie](../concepts/patientinnen-mit-af-unter-frequenzkontrollierender-therapie.md)
- slots.action: [Prüfung, ob rhythmuserhaltende Therapie in Frage kommt](../concepts/pruefung-ob-eine-rhythmuserhaltende-therapie-in-frage-kommt.md)
- slots.condition: [fortbestehende AF-induzierte Symptomatik](../concepts/fortbestehende-af-induzierte-symptomatik.md)
