---
id: statements/foxtrot-record-saes-on-the-sae-form
type: statement
lang: en
label: All SAEs must be recorded on the SAE Form.
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/recording-an-sae-on-the-sae-form
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# All SAEs must be recorded on the SAE Form.

statement `statements/foxtrot-record-saes-on-the-sae-form`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [recording an SAE on the SAE Form](../concepts/recording-an-sae-on-the-sae-form.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
