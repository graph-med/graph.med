---
id: statements/foxtrot-sae-form-for-death-from-disease-progression
type: statement
lang: en
label: For death as a result of disease progression, an SAE form should be completed and returned to BCTU.
short_label: 'Death from disease progression: return an SAE form'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/completing-and-returning-an-sae-form
  condition:
  - concepts/death-as-a-result-of-disease-progression
source: modelling
---

# For death as a result of disease progression, an SAE form should be completed and returned to BCTU.

statement `statements/foxtrot-sae-form-for-death-from-disease-progression`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [completing and returning an SAE form](../concepts/completing-and-returning-an-sae-form.md)
- slots.condition: [death as a result of disease progression](../concepts/death-as-a-result-of-disease-progression.md)
