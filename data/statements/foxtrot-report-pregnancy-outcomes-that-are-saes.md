---
id: statements/foxtrot-report-pregnancy-outcomes-that-are-saes
type: statement
lang: en
label: Any pregnancy outcome meeting the definition of an SAE is reported to the FOxTROT Trial Office on the relevant CRF.
short_label: 'Pregnancy outcome that is an SAE: report on the CRF'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/report-to-the-foxtrot-trial-office
  condition:
  - concepts/pregnancy-outcome-meeting-the-definition-of-an-sae
source: modelling
---

# Any pregnancy outcome meeting the definition of an SAE is reported to the FOxTROT Trial Office on the relevant CRF.

statement `statements/foxtrot-report-pregnancy-outcomes-that-are-saes`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [report to the FOxTROT Trial Office](../concepts/report-to-the-foxtrot-trial-office.md)
- slots.condition: [pregnancy outcome meeting the definition of an SAE](../concepts/pregnancy-outcome-meeting-the-definition-of-an-sae.md)
