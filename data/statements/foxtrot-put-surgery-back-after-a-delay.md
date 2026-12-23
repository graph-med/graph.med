---
id: statements/foxtrot-put-surgery-back-after-a-delay
type: statement
lang: en
label: If a delay occurs during chemotherapy, the timing of surgery should be put back by the appropriate number of days.
short_label: 'Delay during chemotherapy: put surgery back'
slots:
  population: concepts/foxtrot-patients-in-arms-a-and-b
  action: concepts/putting-back-the-timing-of-surgery
  condition:
  - concepts/delay-during-chemotherapy
source: modelling
---

# If a delay occurs during chemotherapy, the timing of surgery should be put back by the appropriate number of days.

statement `statements/foxtrot-put-surgery-back-after-a-delay`

- slots.population: [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md)
- slots.action: [putting back the timing of surgery](../concepts/putting-back-the-timing-of-surgery.md)
- slots.condition: [delay during chemotherapy](../concepts/delay-during-chemotherapy.md)
