---
id: statements/foxtrot-report-saes-to-the-host-institution
type: statement
lang: en
label: Local Investigators are responsible for reporting SAEs to their host institution, according to local regulations.
short_label: 'SAE: report to the host institution'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/reporting-saes-to-the-host-institution
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# Local Investigators are responsible for reporting SAEs to their host institution, according to local regulations.

statement `statements/foxtrot-report-saes-to-the-host-institution`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [reporting SAEs to the host institution](../concepts/reporting-saes-to-the-host-institution.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
