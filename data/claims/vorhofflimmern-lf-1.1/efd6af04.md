---
# Box 3.1 (p. 24, l. 36–57), in section 3.1: one sentence whose two items print „•“ (l. 40–41), ⇑ on its third line,
# „Konsensstärke: 100%“. The verb is the finite modal of „sollte … empfohlen werden“ (spec §3.1, step 1; #325 Decision
# 10). Its evidence block, four rows in printed order (spec §3.1; #326 Decision 8): „Vermeidung ischämischer
# Schlaganfälle: gering“ rates the endpoint ischämische Schlaganfälle, the aim word „Vermeidung“ left out (card #364,
# reading 8); „Detektion von Vorhofflimmern“ and „Initiierung Antikoagulation“ are endpoints of their own, as printed
# (reading 11); „Blutungen“ is concepts/blutungsrate (card #364, reading 9). The literature cell stays on the page. The
# Begründung rates the evidence in other words (p. 25): disagrees_with.
id: claims/vorhofflimmern-lf-1.1/efd6af04
type: claim
order: 1
lang: de
kind: recommendation
recommendation_no: "3.1"
section: "3.1"
label: "Um bislang unerkanntes Vorhofflimmern mit hoher Vorhofflimmern-Last zu erkennen, sollte Menschen im Alter ≥75 Jahren und/oder mit erhöhtem Schlaganfallrisiko (siehe Tabelle 6) ein mindestens einmaliges EKG empfohlen werden."
grade: "⇑"
verb: sollte
direction: for
consensus_share: "100%"
evidence:
  - {outcome: concepts/ischaemische-schlaganfaelle, value: "gering", system: grade}
  - {outcome: concepts/detektion-von-vorhofflimmern, value: "hoch", system: grade}
  - {outcome: concepts/initiierung-antikoagulation, value: "hoch", system: grade}
  - {outcome: concepts/blutungsrate, value: "hoch", system: grade}
source:
  at: sources/vorhofflimmern-lf-1.1#page=24
  quote: "Um bislang unerkanntes Vorhofflimmern mit hoher Vorhofflimmern-Last zu"
provenance:
  grade: {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "⇑"}
  consensus_share: {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "Konsensstärke: 100%"}
  verb: {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "erkennen, sollte Menschen"}
  evidence:
    - {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "Vermeidung ischämischer Schlaganfälle:"}
    - {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "Detektion von Vorhofflimmern:"}
    - {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "Initiierung Antikoagulation:"}
    - {at: sources/vorhofflimmern-lf-1.1#page=24, quote: "Blutungen:"}
---

# Um bislang unerkanntes Vorhofflimmern mit hoher Vorhofflimmern-Last zu erkennen, sollte Menschen im Alter ≥75 Jahren und/oder mit erhöhtem Schlaganfallrisiko (siehe Tabelle 6) ein mindestens einmaliges EKG empfohlen werden.

claim `claims/vorhofflimmern-lf-1.1/efd6af04`

- evidence.outcome: [ischämische Schlaganfälle](../../concepts/ischaemische-schlaganfaelle.md), [Detektion von Vorhofflimmern](../../concepts/detektion-von-vorhofflimmern.md), [Initiierung Antikoagulation](../../concepts/initiierung-antikoagulation.md), [Blutungsrate](../../concepts/blutungsrate.md)
- source: [S3 Vorhofflimmern 2025](../../sources/vorhofflimmern-lf-1.1.md)
- provenance.grade: [S3 Vorhofflimmern 2025](../../sources/vorhofflimmern-lf-1.1.md)
- provenance.consensus_share: [S3 Vorhofflimmern 2025](../../sources/vorhofflimmern-lf-1.1.md)
- provenance.verb: [S3 Vorhofflimmern 2025](../../sources/vorhofflimmern-lf-1.1.md)
- provenance.evidence: [S3 Vorhofflimmern 2025](../../sources/vorhofflimmern-lf-1.1.md)
