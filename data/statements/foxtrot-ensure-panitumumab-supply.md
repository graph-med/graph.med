---
id: statements/foxtrot-ensure-panitumumab-supply
type: statement
lang: en
label: Once a patient has been randomised to receive panitumumab, the site ensures adequate supplies of the drug.
short_label: Site ensures adequate panitumumab supplies
slots:
  population: concepts/foxtrot-patients-in-arm-b
  action: concepts/ensuring-the-panitumumab-supply
source: modelling
---

# Once a patient has been randomised to receive panitumumab, the site ensures adequate supplies of the drug.

statement `statements/foxtrot-ensure-panitumumab-supply`

- slots.population: [Arm B: pre- plus post-operative, with panitumumab](../concepts/foxtrot-patients-in-arm-b.md)
- slots.action: [ensuring the panitumumab supply](../concepts/ensuring-the-panitumumab-supply.md)
