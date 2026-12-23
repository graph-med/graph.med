---
id: statements/foxtrot-staging-ct-of-abdomen-and-pelvis
type: statement
lang: en
label: All patients require a spiral/multidetector CT of abdomen and pelvis with IV contrast and ideally oral contrast.
short_label: Staging CT, abdomen and pelvis, with IV contrast
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/ct-of-abdomen-and-pelvis-with-iv-contrast
source: modelling
---

# All patients require a spiral/multidetector CT of abdomen and pelvis with IV contrast and ideally oral contrast.

statement `statements/foxtrot-staging-ct-of-abdomen-and-pelvis`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [CT of abdomen and pelvis with IV contrast](../concepts/ct-of-abdomen-and-pelvis-with-iv-contrast.md)
