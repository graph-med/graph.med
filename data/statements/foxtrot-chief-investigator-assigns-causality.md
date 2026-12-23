---
id: statements/foxtrot-chief-investigator-assigns-causality
type: statement
lang: en
label: The Chief Investigator assigns causality and expected nature of SAEs where local assessment could not be obtained.
short_label: 'No local assessment: Chief Investigator assigns causality'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/causality-assessment
  condition:
  - concepts/serious-adverse-event
  - concepts/local-assessment-not-obtainable
source: modelling
---

# The Chief Investigator assigns causality and expected nature of SAEs where local assessment could not be obtained.

statement `statements/foxtrot-chief-investigator-assigns-causality`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [assessment of causality](../concepts/causality-assessment.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md), [local assessment not obtainable](../concepts/local-assessment-not-obtainable.md)
