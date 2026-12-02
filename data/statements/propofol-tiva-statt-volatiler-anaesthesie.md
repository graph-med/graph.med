---
id: statements/propofol-tiva-statt-volatiler-anaesthesie
type: statement
lang: de
label: Bei abdominalchirurgischen Tumoroperationen sollte eine Propofol-basierte TIVA anstelle einer volatilen Anästhesie
  durchgeführt werden, sofern keine zusätzlichen Antiemetika verabreicht werden.
short_label: "Propofol-TIVA statt volatil, wenn keine Antiemetika"
slots:
  population: concepts/elektiver-abdominalchirurgischer-tumoreingriff
  action: concepts/propofol-tiva
  condition: [concepts/keine-zusaetzlichen-antiemetika]
  outcome: concepts/ponv-risiko
source: modelling
---

# Bei abdominalchirurgischen Tumoroperationen sollte eine Propofol-basierte TIVA anstelle einer volatilen Anästhesie durchgeführt werden, sofern keine zusätzlichen Antiemetika verabreicht werden.

statement `statements/propofol-tiva-statt-volatiler-anaesthesie`

- slots.population: [elektiver abdominaler Tumoreingriff](../concepts/elektiver-abdominalchirurgischer-tumoreingriff.md)
- slots.action: [Propofol-TIVA](../concepts/propofol-tiva.md)
- slots.condition: [keine zusätzliche Gabe von Antiemetika](../concepts/keine-zusaetzlichen-antiemetika.md)
- slots.outcome: [PONV-Risiko](../concepts/ponv-risiko.md)
