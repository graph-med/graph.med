---
id: statements/foxtrot-same-regimen-before-and-after-surgery
type: statement
lang: en
label: The same chemotherapy regimen is used in the neoadjuvant and postoperative phases.
short_label: Same regimen before and after surgery
slots:
  population: concepts/foxtrot-patients-in-arms-a-and-b
  action: concepts/same-chemotherapy-regimen-in-both-phases
source: modelling
---

# The same chemotherapy regimen is used in the neoadjuvant and postoperative phases.

statement `statements/foxtrot-same-regimen-before-and-after-surgery`

- slots.population: [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md)
- slots.action: [same regimen in both phases](../concepts/same-chemotherapy-regimen-in-both-phases.md)
