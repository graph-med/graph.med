---
id: statements/foxtrot-notify-office-of-contraindication
type: statement
lang: en
label: If a clear contraindication to completing neoadjuvant treatment develops, the FOxTROT office should be notified.
short_label: 'Contraindication: notify the FOxTROT office'
slots:
  population: concepts/foxtrot-arms-a-and-b
  action: concepts/notifying-the-foxtrot-office
  condition:
  - concepts/clear-contraindication-to-neoadjuvant-treatment
source: modelling
---

# If a clear contraindication to completing neoadjuvant treatment develops, the FOxTROT office should be notified.

statement `statements/foxtrot-notify-office-of-contraindication`

- slots.population: [patients allocated pre- plus post-operative chemotherapy (Arms A and B)](../concepts/foxtrot-arms-a-and-b.md)
- slots.action: [notifying the FOxTROT office](../concepts/notifying-the-foxtrot-office.md)
- slots.condition: [a clear contraindication to completing neoadjuvant treatment](../concepts/clear-contraindication-to-neoadjuvant-treatment.md)
