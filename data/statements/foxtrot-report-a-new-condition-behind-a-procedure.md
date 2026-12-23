---
id: statements/foxtrot-report-a-new-condition-behind-a-procedure
type: statement
lang: en
label: The medical condition for which a procedure was performed must be reported if new.
short_label: New condition behind a procedure must be reported
slots:
  population: concepts/patients-eligible-for-foxtrot
  action: concepts/report-of-the-condition-behind-a-procedure
  condition:
  - concepts/new-medical-condition-behind-a-procedure
source: modelling
---

# The medical condition for which a procedure was performed must be reported if new.

statement `statements/foxtrot-report-a-new-condition-behind-a-procedure`

- slots.population: [patients eligible for FOxTROT](../concepts/patients-eligible-for-foxtrot.md)
- slots.action: [report of the condition behind a procedure](../concepts/report-of-the-condition-behind-a-procedure.md)
- slots.condition: [new medical condition behind a procedure](../concepts/new-medical-condition-behind-a-procedure.md)
