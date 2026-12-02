---
# ── box 3.10, p. 55, section 3.5: one sentence and its Bemerkung ────────────
id: claims/sepsis-lf-4.0/ea4f6e8e
type: claim
order: 1
lang: de
kind: recommendation
recommendation_no: '3.10'
section: '3.5'
label: Wir empfehlen bei Patienten mit Sepsis oder septischem Schock die Messung von Serum-Procalcitonin, um die Dauer der
  antiinfektiven Therapie zu begrenzen, sofern eine adäquate Fokuskontrolle erreicht wurde.
grade: Stark
verb: empfehlen
direction: for
consensus: starker_konsens
consensus_share: 100 %
evidence:   # spec §3.1, one row as printed; only the box's own rating (p. 55's "niedrig" of one meta-analysis is body text, N2)
  - {outcome: concepts/therapiedauer-tage, value: Moderat, system: grade}
source:
  at: sources/sepsis-lf-4.0#page=55
  quote: Wir empfehlen bei Patienten mit Sepsis oder septischem Schock
provenance:
  grade: {at: sources/sepsis-lf-4.0#page=55, quote: Stark}
  consensus:
    - {at: sources/sepsis-lf-4.0#page=55, quote: 'Konsensstärke: 100 %'}
    - {at: sources/sepsis-lf-4.0#page=148, quote: '> 95 % der Stimmberechtigten'}
  consensus_share: {at: sources/sepsis-lf-4.0#page=55, quote: 'Konsensstärke: 100 %'}
  evidence:
    - {at: sources/sepsis-lf-4.0#page=55, quote: 'Therapiedauer (Tage):'}
---

# Wir empfehlen bei Patienten mit Sepsis oder septischem Schock die Messung von Serum-Procalcitonin, um die Dauer der antiinfektiven Therapie zu begrenzen, sofern eine adäquate Fokuskontrolle erreicht wurde.

claim `claims/sepsis-lf-4.0/ea4f6e8e`

- evidence.outcome: [Therapiedauer (Tage)](../../concepts/therapiedauer-tage.md)
- source: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- provenance.grade: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- provenance.consensus: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- provenance.consensus_share: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- provenance.evidence: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
