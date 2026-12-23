---
id: statements/foxtrot-ask-about-registry-data
type: statement
lang: en
label: After withdrawal from trial-specific follow-up, patients should be asked if data held by central registries can still
  be collected.
short_label: 'Withdrawn from follow-up: ask about registry data'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/question-about-central-registry-data
  condition:
  - concepts/withdrawal-from-trial-specific-follow-up
source: modelling
---

# After withdrawal from trial-specific follow-up, patients should be asked if data held by central registries can still be collected.

statement `statements/foxtrot-ask-about-registry-data`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [question about central registry data](../concepts/question-about-central-registry-data.md)
- slots.condition: [withdrawal from trial-specific follow-up](../concepts/withdrawal-from-trial-specific-follow-up.md)
