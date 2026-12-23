---
id: statements/foxtrot-inform-the-trial-office-of-a-withdrawal
type: statement
lang: en
label: If a patient decides to withdraw, the FOxTROT Trial Office should be informed.
short_label: 'Withdrawal: inform the Trial Office'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/informing-the-trial-office-of-a-withdrawal
  condition:
  - concepts/decision-to-withdraw-from-the-trial
source: modelling
---

# If a patient decides to withdraw, the FOxTROT Trial Office should be informed.

statement `statements/foxtrot-inform-the-trial-office-of-a-withdrawal`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [informing the FOxTROT Trial Office of a withdrawal](../concepts/informing-the-trial-office-of-a-withdrawal.md)
- slots.condition: [decision of the patient to withdraw from the trial](../concepts/decision-to-withdraw-from-the-trial.md)
