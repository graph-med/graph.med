---
id: statements/foxtrot-correct-anaemia-by-transfusion
type: statement
lang: en
label: Anaemia (Hb < 10.0 g/dl) should be corrected by transfusion prior to surgery and chemotherapy.
short_label: Correct anaemia by transfusion before treatment
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/correction-of-anaemia-by-transfusion
  condition:
  - concepts/anaemia-hb-below-10-g-dl
source: modelling
---

# Anaemia (Hb \< 10.0 g/dl) should be corrected by transfusion prior to surgery and chemotherapy.

statement `statements/foxtrot-correct-anaemia-by-transfusion`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [correction of anaemia by transfusion prior to surgery and chemotherapy](../concepts/correction-of-anaemia-by-transfusion.md)
- slots.condition: [anaemia (Hb \< 10.0 g/dl)](../concepts/anaemia-hb-below-10-g-dl.md)
