---
id: statements/foxtrot-document-the-delegation-of-consent
type: statement
lang: en
label: The delegation of the consent process is documented on the FOxTROT Delegation and Signature Log.
short_label: Document the delegation on the Signature Log
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/documentation-on-the-delegation-and-signature-log
  condition:
  - concepts/eligibility-assessed-and-documented-by-a-doctor
source: modelling
---

# The delegation of the consent process is documented on the FOxTROT Delegation and Signature Log.

statement `statements/foxtrot-document-the-delegation-of-consent`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [documentation on the FOxTROT Delegation and Signature Log](../concepts/documentation-on-the-delegation-and-signature-log.md)
- slots.condition: [eligibility assessed and documented by a doctor](../concepts/eligibility-assessed-and-documented-by-a-doctor.md)
