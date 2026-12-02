---
# Box 3.5 (p. 42). Card #219.
id: statements/keine-routinemaessige-double-gram-negative-coverage
type: statement
lang: de
label: "Bei Patienten mit Sepsis oder septischem Schock ohne erhöhtes Risiko für multiresistente Erreger KEINE routinemäßige, initiale Therapie mit zwei verschiedenen gegen gramnegative Erreger wirksamen Substanzen durchführen."
short_label: "Ohne erhöhtes MRE-Risiko keine routinemäßige double coverage"
slots:
  population: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  action: concepts/double-gram-negative-coverage
  condition: [concepts/ohne-erhoehtes-risiko-fuer-multiresistente-erreger]
source: modelling
---

# Bei Patienten mit Sepsis oder septischem Schock ohne erhöhtes Risiko für multiresistente Erreger KEINE routinemäßige, initiale Therapie mit zwei verschiedenen gegen gramnegative Erreger wirksamen Substanzen durchführen.

statement `statements/keine-routinemaessige-double-gram-negative-coverage`

- slots.population: [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- slots.action: [double gram-negative coverage](../concepts/double-gram-negative-coverage.md)
- slots.condition: [ohne erhöhtes Risiko für MRE](../concepts/ohne-erhoehtes-risiko-fuer-multiresistente-erreger.md)
