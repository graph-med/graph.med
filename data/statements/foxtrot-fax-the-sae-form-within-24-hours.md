---
id: statements/foxtrot-fax-the-sae-form-within-24-hours
type: statement
lang: en
label: The SAE Form must be faxed to the BCTU within 24 hours of the research staff becoming aware of the event.
short_label: 'SAE: fax the SAE Form to the BCTU within 24 hours'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/faxing-the-sae-form
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# The SAE Form must be faxed to the BCTU within 24 hours of the research staff becoming aware of the event.

statement `statements/foxtrot-fax-the-sae-form-within-24-hours`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [faxing the SAE Form to the BCTU](../concepts/faxing-the-sae-form.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
