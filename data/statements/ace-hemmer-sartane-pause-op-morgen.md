---
id: statements/ace-hemmer-sartane-pause-op-morgen
type: statement
lang: de
label: Am Morgen der Operation (bzw. in den 24h davor) sollte auf die Einnahme von ACE-Hemmern oder Sartanen verzichtet werden,
  um intraoperative Blutdruckabfälle zu vermeiden.
short_label: "ACE-Hemmer/Sartane am OP-Morgen pausieren"
slots:
  population: concepts/dauertherapie-ace-hemmer-sartane
  action: concepts/pausieren-am-op-morgen
  outcome: concepts/intraoperative-hypotension
source: modelling
---

# Am Morgen der Operation (bzw. in den 24h davor) sollte auf die Einnahme von ACE-Hemmern oder Sartanen verzichtet werden, um intraoperative Blutdruckabfälle zu vermeiden.

statement `statements/ace-hemmer-sartane-pause-op-morgen`

- slots.population: [Dauertherapie ACE-Hemmer/Sartane](../concepts/dauertherapie-ace-hemmer-sartane.md)
- slots.action: [Pausieren am OP-Morgen](../concepts/pausieren-am-op-morgen.md)
- slots.outcome: [intraoperativer Blutdruckabfall](../concepts/intraoperative-hypotension.md)
