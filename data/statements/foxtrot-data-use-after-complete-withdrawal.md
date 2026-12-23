---
id: statements/foxtrot-data-use-after-complete-withdrawal
type: statement
lang: en
label: After complete withdrawal, only data collected prior to the withdrawal of consent can be used in the final analysis.
short_label: 'Complete withdrawal: only earlier data can be used'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/use-of-data-collected-before-the-withdrawal
  condition:
  - concepts/complete-withdrawal
source: modelling
---

# After complete withdrawal, only data collected prior to the withdrawal of consent can be used in the final analysis.

statement `statements/foxtrot-data-use-after-complete-withdrawal`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [use of data collected before the withdrawal](../concepts/use-of-data-collected-before-the-withdrawal.md)
- slots.condition: [complete withdrawal](../concepts/complete-withdrawal.md)
