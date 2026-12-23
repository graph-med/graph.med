---
id: statements/foxtrot-randomise-just-between-arms-a-and-c
type: statement
lang: en
label: Patients with RAS-mutant tumours, at centres not taking part in the panitumumab randomisation or opting out are randomised
  just between arms A and C.
short_label: 'No panitumumab randomisation: randomise between A and C'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/randomisation-between-arms-a-and-c
  condition:
  - concepts/ras-mutant-tumour-non-participating-centre-or-opting-out
source: modelling
---

# Patients with RAS-mutant tumours, at centres not taking part in the panitumumab randomisation or opting out are randomised just between arms A and C.

statement `statements/foxtrot-randomise-just-between-arms-a-and-c`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [randomisation between arms A and C](../concepts/randomisation-between-arms-a-and-c.md)
- slots.condition: [RAS-mutant tumour, non-participating centre or opting out](../concepts/ras-mutant-tumour-non-participating-centre-or-opting-out.md)
