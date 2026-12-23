---
id: statements/foxtrot-yellow-card-for-other-licensed-drugs
type: statement
lang: en
label: Adverse drug reactions suspected to be related to other licensed drugs should be reported by the local investigator
  using the yellow card system.
short_label: 'Reaction to another licensed drug: yellow card'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/yellow-card-report
  condition:
  - concepts/adverse-reaction-to-another-licensed-drug
source: modelling
---

# Adverse drug reactions suspected to be related to other licensed drugs should be reported by the local investigator using the yellow card system.

statement `statements/foxtrot-yellow-card-for-other-licensed-drugs`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [report by the yellow card system](../concepts/yellow-card-report.md)
- slots.condition: [adverse reaction to another licensed drug](../concepts/adverse-reaction-to-another-licensed-drug.md)
