---
id: statements/foxtrot-investigator-assigns-causality-before-reporting
type: statement
lang: en
label: The local Principal Investigator assigns seriousness and causality to an adverse event before it is reported.
short_label: 'SAE: the investigator assigns causality before reporting'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/causality-assessment
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# The local Principal Investigator assigns seriousness and causality to an adverse event before it is reported.

statement `statements/foxtrot-investigator-assigns-causality-before-reporting`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [assessment of causality](../concepts/causality-assessment.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
