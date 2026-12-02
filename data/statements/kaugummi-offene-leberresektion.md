---
id: statements/kaugummi-offene-leberresektion
type: statement
lang: de
label: Nach offenen Leberresektionen kann den Patienten Kaugummi angeboten werden.
short_label: "Kaugummi anbieten möglich (offene Leberresektion)"
slots:
  population: concepts/leberresektion
  action: concepts/kaugummikauen-postoperativ
  outcome: concepts/postoperativer-paralytischer-ileus
source: modelling
---

# Nach offenen Leberresektionen kann den Patienten Kaugummi angeboten werden.

statement `statements/kaugummi-offene-leberresektion`

- slots.population: [Leberresektion](../concepts/leberresektion.md)
- slots.action: [postoperatives Kaugummikauen](../concepts/kaugummikauen-postoperativ.md)
- slots.outcome: [postoperativer (paralytischer) Ileus (POI)](../concepts/postoperativer-paralytischer-ileus.md)
