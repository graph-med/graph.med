---
id: statements/foxtrot-option-of-a-12-week-course
type: statement
lang: en
label: Clinicians can opt to use a shorter 12-week course of chemotherapy (‘FOxTROT lite’) for patients for whom 24 weeks
  is considered excessive.
short_label: Clinicians can opt for a 12-week course (FOxTROT lite)
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/12-week-course-of-chemotherapy
  condition:
  - concepts/24-weeks-of-chemotherapy-considered-excessive
source: modelling
---

# Clinicians can opt to use a shorter 12-week course of chemotherapy (‘FOxTROT lite’) for patients for whom 24 weeks is considered excessive.

statement `statements/foxtrot-option-of-a-12-week-course`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [12-week course of chemotherapy (‘FOxTROT lite’)](../concepts/12-week-course-of-chemotherapy.md)
- slots.condition: [24 weeks of chemotherapy considered excessive](../concepts/24-weeks-of-chemotherapy-considered-excessive.md)
