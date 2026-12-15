---
id: statements/foxtrot-surgery-and-chemotherapy-despite-low-hb
type: statement
lang: en
label: If Hb remains low despite transfusions, surgery and chemotherapy can be given at the decision of the surgical and oncology
  teams.
short_label: 'Low Hb despite transfusion: the teams decide'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/surgery-and-chemotherapy-at-the-teams-decision
  condition:
  - concepts/hb-remaining-low-despite-transfusions
source: modelling
---

# If Hb remains low despite transfusions, surgery and chemotherapy can be given at the decision of the surgical and oncology teams.

statement `statements/foxtrot-surgery-and-chemotherapy-despite-low-hb`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [surgery and chemotherapy at the decision of the surgical and oncology teams](../concepts/surgery-and-chemotherapy-at-the-teams-decision.md)
- slots.condition: [Hb remaining low despite transfusions](../concepts/hb-remaining-low-despite-transfusions.md)
