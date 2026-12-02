---
id: statements/keine-thrombozytentransfusion-ohne-blutung-oder-schwere-thrombozytopenie
type: statement
lang: de
label: "Bei Patienten mit Sepsis oder septischem Schock keine Thrombozytentransfusion, es sei denn, es liegt eine relevante Blutung oder eine schwere Thrombozytopenie vor (< 10.000/µl)."
short_label: "Keine Thrombozyten ohne relevante Blutung oder < 10.000/µl"
slots:
  population: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  action: concepts/thrombozytentransfusion
  condition: [concepts/ohne-relevante-blutung-oder-schwere-thrombozytopenie]
source: modelling
---

# Bei Patienten mit Sepsis oder septischem Schock keine Thrombozytentransfusion, es sei denn, es liegt eine relevante Blutung oder eine schwere Thrombozytopenie vor (\< 10.000/µl).

statement `statements/keine-thrombozytentransfusion-ohne-blutung-oder-schwere-thrombozytopenie`

- slots.population: [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- slots.action: [Thrombozytentransfusion](../concepts/thrombozytentransfusion.md)
- slots.condition: [ohne relevante Blutung oder Thrombozytopenie \< 10.000/µl](../concepts/ohne-relevante-blutung-oder-schwere-thrombozytopenie.md)
