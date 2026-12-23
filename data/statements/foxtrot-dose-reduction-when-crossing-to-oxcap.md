---
id: statements/foxtrot-dose-reduction-when-crossing-to-oxcap
type: statement
lang: en
label: If crossing from OxMdG to OxCap, a dose-reduction of capecitabine is required.
short_label: 'Crossing from OxMdG to OxCap: reduce the dose'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/dose-reduction-of-capecitabine
  condition:
  - concepts/crossing-from-oxmdg-to-oxcap
source: modelling
---

# If crossing from OxMdG to OxCap, a dose-reduction of capecitabine is required.

statement `statements/foxtrot-dose-reduction-when-crossing-to-oxcap`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [dose-reduction of capecitabine](../concepts/dose-reduction-of-capecitabine.md)
- slots.condition: [crossing from OxMdG to OxCap](../concepts/crossing-from-oxmdg-to-oxcap.md)
