---
id: statements/foxtrot-no-site-report-to-mhra-or-main-rec
type: statement
lang: en
label: Local Investigators do not need to inform MHRA or main REC of SAEs.
short_label: 'SAE: no report by the site to MHRA or main REC'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/report-by-the-site-to-mhra-or-main-rec
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# Local Investigators do not need to inform MHRA or main REC of SAEs.

statement `statements/foxtrot-no-site-report-to-mhra-or-main-rec`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [report by the site to MHRA or main REC](../concepts/report-by-the-site-to-mhra-or-main-rec.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
