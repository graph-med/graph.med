---
id: statements/foxtrot-ras-mutant-tumours-are-allocated-arm-a
type: statement
lang: en
label: Patients allocated neoadjuvant therapy whose tumour is RAS-mutant are allocated Arm A.
short_label: 'RAS-mutant: Arm A'
slots:
  population: concepts/foxtrot-patients-in-arms-a-and-b
  action: concepts/allocation-to-arm-a
  condition:
  - concepts/ras-mutant-tumour
source: modelling
---

# Patients allocated neoadjuvant therapy whose tumour is RAS-mutant are allocated Arm A.

statement `statements/foxtrot-ras-mutant-tumours-are-allocated-arm-a`

- slots.population: [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md)
- slots.action: [allocation to Arm A](../concepts/allocation-to-arm-a.md)
- slots.condition: [RAS-mutant tumour](../concepts/ras-mutant-tumour.md)
