---
id: statements/foxtrot-notify-the-office-of-a-contraindication
type: statement
lang: en
label: If a clear contraindication to neoadjuvant treatment develops, the FOxTROT office should be notified.
short_label: 'Contraindication develops: notify the FOxTROT office'
slots:
  population: concepts/foxtrot-patients-in-arms-a-and-b
  action: concepts/notification-of-the-foxtrot-office
  condition:
  - concepts/clear-contraindication-to-neoadjuvant-treatment
source: modelling
---

# If a clear contraindication to neoadjuvant treatment develops, the FOxTROT office should be notified.

statement `statements/foxtrot-notify-the-office-of-a-contraindication`

- slots.population: [Arms A and B: pre- plus post-operative chemotherapy](../concepts/foxtrot-patients-in-arms-a-and-b.md)
- slots.action: [notification of the FOxTROT office](../concepts/notification-of-the-foxtrot-office.md)
- slots.condition: [clear contraindication to neoadjuvant treatment](../concepts/clear-contraindication-to-neoadjuvant-treatment.md)
