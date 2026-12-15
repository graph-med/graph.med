---
id: statements/foxtrot-put-back-surgery-after-delay
type: statement
lang: en
label: If a delay occurs during chemotherapy, the timing of surgery should be put back by the appropriate number of days.
short_label: 'Delay in chemotherapy: put surgery back'
slots:
  population: concepts/foxtrot-arms-a-and-b
  action: concepts/putting-back-the-timing-of-surgery
  condition:
  - concepts/delay-during-chemotherapy
source: modelling
---

# If a delay occurs during chemotherapy, the timing of surgery should be put back by the appropriate number of days.

statement `statements/foxtrot-put-back-surgery-after-delay`

- slots.population: [patients allocated pre- plus post-operative chemotherapy (Arms A and B)](../concepts/foxtrot-arms-a-and-b.md)
- slots.action: [putting back the timing of surgery](../concepts/putting-back-the-timing-of-surgery.md)
- slots.condition: [a delay during chemotherapy](../concepts/delay-during-chemotherapy.md)
