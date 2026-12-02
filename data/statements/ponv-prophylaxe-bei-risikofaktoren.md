---
id: statements/ponv-prophylaxe-bei-risikofaktoren
type: statement
lang: de
label: Bei abdominalchirurgischen Tumoroperationen soll bei Patienten mit Risikofaktoren eine PONV-Prophylaxe erfolgen.
short_label: "PONV-Prophylaxe bei Risikofaktoren"
slots:
  population: concepts/elektiver-abdominalchirurgischer-tumoreingriff
  action: concepts/ponv-prophylaxe
  condition: [concepts/ponv-risikofaktoren]
source: modelling
---

# Bei abdominalchirurgischen Tumoroperationen soll bei Patienten mit Risikofaktoren eine PONV-Prophylaxe erfolgen.

statement `statements/ponv-prophylaxe-bei-risikofaktoren`

- slots.population: [elektiver abdominaler Tumoreingriff](../concepts/elektiver-abdominalchirurgischer-tumoreingriff.md)
- slots.action: [PONV-Prophylaxe](../concepts/ponv-prophylaxe.md)
- slots.condition: [Patienten mit Risikofaktoren für PONV](../concepts/ponv-risikofaktoren.md)
