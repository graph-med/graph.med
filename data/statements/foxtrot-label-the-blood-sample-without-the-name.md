---
id: statements/foxtrot-label-the-blood-sample-without-the-name
type: statement
lang: en
label: The blood sample should be labelled with initials, trial number and date of birth but not with the name.
short_label: 'Blood sample: initials, number, birth date, no name'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/labelling-of-the-blood-sample
source: modelling
---

# The blood sample should be labelled with initials, trial number and date of birth but not with the name.

statement `statements/foxtrot-label-the-blood-sample-without-the-name`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [labelling of the blood sample](../concepts/labelling-of-the-blood-sample.md)
