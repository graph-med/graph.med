---
id: statements/foxtrot-document-a-withdrawal-in-the-notes
type: statement
lang: en
label: If a patient decides to withdraw, the details should be documented in the medical notes.
short_label: 'Withdrawal: document the details in the notes'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/documentation-of-a-withdrawal
  condition:
  - concepts/decision-to-withdraw-from-the-trial
source: modelling
---

# If a patient decides to withdraw, the details should be documented in the medical notes.

statement `statements/foxtrot-document-a-withdrawal-in-the-notes`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [documentation of a withdrawal in the medical notes](../concepts/documentation-of-a-withdrawal.md)
- slots.condition: [decision of the patient to withdraw from the trial](../concepts/decision-to-withdraw-from-the-trial.md)
