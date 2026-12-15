---
id: statements/foxtrot-colonoscopy-optional-after-full-bowel-examination
type: statement
lang: en
label: Colonoscopy for metachronous disease at 2 years is optional where full bowel examination was performed prior to surgery.
short_label: Colonoscopy optional after full bowel examination
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/colonoscopy-for-metachronous-disease
  condition:
  - concepts/full-bowel-examination-before-surgery
source: modelling
---

# Colonoscopy for metachronous disease at 2 years is optional where full bowel examination was performed prior to surgery.

statement `statements/foxtrot-colonoscopy-optional-after-full-bowel-examination`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [colonoscopy for metachronous disease](../concepts/colonoscopy-for-metachronous-disease.md)
- slots.condition: [full bowel examination performed prior to surgery](../concepts/full-bowel-examination-before-surgery.md)
