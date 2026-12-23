---
id: statements/foxtrot-no-panitumumab-in-arm-c
type: statement
lang: en
label: Patients allocated surgery first (Arm C) will not receive panitumumab, regardless of RAS status.
short_label: 'Arm C: no panitumumab, regardless of RAS status'
slots:
  population: concepts/foxtrot-patients-in-arm-c
  action: concepts/panitumumab
source: modelling
---

# Patients allocated surgery first (Arm C) will not receive panitumumab, regardless of RAS status.

statement `statements/foxtrot-no-panitumumab-in-arm-c`

- slots.population: [Arm C: surgery, then post-operative chemotherapy](../concepts/foxtrot-patients-in-arm-c.md)
- slots.action: [panitumumab](../concepts/panitumumab.md)
