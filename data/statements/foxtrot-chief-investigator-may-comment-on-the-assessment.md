---
id: statements/foxtrot-chief-investigator-may-comment-on-the-assessment
type: statement
lang: en
label: If assessments disagree, the Chief Investigator may comment on the local assessment prior to reporting to MHRA.
short_label: 'Disagreement: Chief Investigator may comment'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/comment-on-the-local-assessment
  condition:
  - concepts/disagreement-between-local-assessment-and-chief-investigator
source: modelling
---

# If assessments disagree, the Chief Investigator may comment on the local assessment prior to reporting to MHRA.

statement `statements/foxtrot-chief-investigator-may-comment-on-the-assessment`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [comment on the local assessment](../concepts/comment-on-the-local-assessment.md)
- slots.condition: [disagreement with the local assessment](../concepts/disagreement-between-local-assessment-and-chief-investigator.md)
