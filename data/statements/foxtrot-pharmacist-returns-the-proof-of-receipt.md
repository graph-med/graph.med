---
id: statements/foxtrot-pharmacist-returns-the-proof-of-receipt
type: statement
lang: en
label: The pharmacist enters the data into the Proof of Receipt form and faxes it to Amgen.
short_label: 'Pharmacist: return the Proof of Receipt form'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/proof-of-receipt-form
source: modelling
---

# The pharmacist enters the data into the Proof of Receipt form and faxes it to Amgen.

statement `statements/foxtrot-pharmacist-returns-the-proof-of-receipt`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [completion and return of the Proof of Receipt form](../concepts/proof-of-receipt-form.md)
