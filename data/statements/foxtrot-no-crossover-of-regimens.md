---
id: statements/foxtrot-no-crossover-of-regimens
type: statement
lang: en
label: Crossing over chemotherapy regimens is not recommended unless there is a compelling clinical reason.
short_label: No crossover of regimens without a compelling reason
slots:
  population: concepts/foxtrot-arms-a-and-b
  action: concepts/crossing-over-chemotherapy-regimens
source: modelling
---

# Crossing over chemotherapy regimens is not recommended unless there is a compelling clinical reason.

statement `statements/foxtrot-no-crossover-of-regimens`

- slots.population: [patients allocated pre- plus post-operative chemotherapy (Arms A and B)](../concepts/foxtrot-arms-a-and-b.md)
- slots.action: [crossing over chemotherapy regimens](../concepts/crossing-over-chemotherapy-regimens.md)
