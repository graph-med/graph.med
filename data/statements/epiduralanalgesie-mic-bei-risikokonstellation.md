---
id: statements/epiduralanalgesie-mic-bei-risikokonstellation
type: statement
lang: de
label: Bei minimalinvasiven Eingriffen kann eine Epiduralanalgesie eingesetzt werden, wenn ihr Einsatz aufgrund von Risiko-Konstellationen
  (lange OP-Zeiten, zu erwartender hoher postoperativer Opioidverbrauch) Erfolg verspricht.
short_label: "Epiduralanalgesie bei MIC in Risikokonstellation möglich"
slots:
  population: concepts/gastrointestinale-tumoroperation
  action: concepts/epiduralanalgesie
  condition: [concepts/risikokonstellation-lange-op-hoher-opioidbedarf]
source: modelling
---

# Bei minimalinvasiven Eingriffen kann eine Epiduralanalgesie eingesetzt werden, wenn ihr Einsatz aufgrund von Risiko-Konstellationen (lange OP-Zeiten, zu erwartender hoher postoperativer Opioidverbrauch) Erfolg verspricht.

statement `statements/epiduralanalgesie-mic-bei-risikokonstellation`

- slots.population: [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- slots.action: [Epiduralanalgesie (EA)](../concepts/epiduralanalgesie.md)
- slots.condition: [lange OP, hoher Opioidbedarf erwartet](../concepts/risikokonstellation-lange-op-hoher-opioidbedarf.md)
