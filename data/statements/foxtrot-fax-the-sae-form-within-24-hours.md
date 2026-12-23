---
id: statements/foxtrot-fax-the-sae-form-within-24-hours
type: statement
lang: en
label: All SAEs must be recorded on the SAE Form and faxed to the BCTU within 24 hours of the research staff becoming aware
  of the event.
short_label: 'SAE: fax the SAE Form to the BCTU within 24 hours'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/recording-an-sae-and-faxing-the-form
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# All SAEs must be recorded on the SAE Form and faxed to the BCTU within 24 hours of the research staff becoming aware of the event.

statement `statements/foxtrot-fax-the-sae-form-within-24-hours`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [recording an SAE and faxing the SAE Form](../concepts/recording-an-sae-and-faxing-the-form.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
