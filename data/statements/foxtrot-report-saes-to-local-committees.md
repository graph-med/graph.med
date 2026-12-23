---
id: statements/foxtrot-report-saes-to-local-committees
type: statement
lang: en
label: The local Principal Investigator reports SAEs to local committees if required, in line with local arrangements.
short_label: 'SAE: report to local committees if required'
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/reporting-saes-to-local-committees
  condition:
  - concepts/serious-adverse-event
source: modelling
---

# The local Principal Investigator reports SAEs to local committees if required, in line with local arrangements.

statement `statements/foxtrot-report-saes-to-local-committees`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [reporting SAEs to local committees](../concepts/reporting-saes-to-local-committees.md)
- slots.condition: [serious adverse event (SAE)](../concepts/serious-adverse-event.md)
