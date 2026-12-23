---
id: statements/foxtrot-obtain-ffpe-tumour-blocks
type: statement
lang: en
label: One block from the biopsy and three blocks from the resection are obtained for the biomarker analyses.
short_label: 'FFPE blocks: one from biopsy, three from resection'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/ffpe-tumour-blocks
  condition:
  - concepts/consent-for-research-on-tissue-not-withheld
source: modelling
---

# One block from the biopsy and three blocks from the resection are obtained for the biomarker analyses.

statement `statements/foxtrot-obtain-ffpe-tumour-blocks`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [FFPE tumour blocks](../concepts/ffpe-tumour-blocks.md)
- slots.condition: [consent for research on tissue not withheld](../concepts/consent-for-research-on-tissue-not-withheld.md)
