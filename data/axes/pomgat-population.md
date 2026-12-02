---
# The tree of patient groups views/pomgat-lv-1.0 opens with, as a hierarchy axis over its anchor slot
# (spec §4.1 "4. Shown", card #202): it chooses, for each population concept and each family above one,
# the one edge of the pool it hangs by — a broader edge where it is a special case, a scope edge
# (in_scope_of) where the guideline places it in its own scope — up to the view's scope_root, which has
# no place of its own. Written from the scope tree the linking passes of WP-0031 (card #190) built; every
# placement is an edge in data/edges/pomgat-lv-1.0/ (broader-edges.yaml, scope-edges.yaml).
id: axes/pomgat-population
type: axis
lang: de
label: Population
short_label: Population
carrier: hierarchy
slot: population
several: false
rule: >-
  Jedes Konzept, das in einer Empfehlung der Sicht die Population nennt, und jede Familie über einem
  solchen steht unter dem einen Konzept, zu dem die Kante des Pools führt, an der es zur Wurzel der
  Sicht hin hängt — der Zielgruppe der Leitlinie (2.1.2, S. 17): unter dem breiteren Konzept, dessen
  Sonderfall es ist (broader), und wo es kein Sonderfall ist, sondern die Leitlinie es ihrem
  Geltungsbereich zuordnet, unter dem Konzept, dem sie es zuordnet (in_scope_of). Ein Konzept hängt an
  genau einer solchen Kante; die Wurzel selbst hat keinen Platz. Fehlt einem Konzept die Kante, wird
  zuerst sie in den Pool geschrieben, mit eigener Begründung, und dann der Platz.
proposed_by: maintainer
views:
  - {view: views/pomgat-lv-1.0, status: asserted, since: "2026-09-24"}
placements:   # concept: parent — each an edge of the pool, grouped by the kind of that edge
  # along broader (19)
  concepts/gastrektomie: concepts/gastrektomie-oder-magenteilresektion
  concepts/antianginoese-nitrattherapie: concepts/kardiale-dauermedikation
  concepts/bestehende-betablockertherapie: concepts/kardiale-dauermedikation
  concepts/bestehende-statintherapie: concepts/kardiale-dauermedikation
  concepts/dauertherapie-ace-hemmer-sartane: concepts/kardiale-dauermedikation
  concepts/rektumanastomose: concepts/kolorektale-anastomose
  concepts/kolorektale-resektion: concepts/kolorektale-chirurgie
  concepts/elektive-leberresektion: concepts/leberresektion
  concepts/leberresektion-hcc: concepts/leberresektion
  concepts/leberresektion-komplex: concepts/leberresektion
  concepts/leberresektion-unkompliziert: concepts/leberresektion
  concepts/oesophagektomie-zervikale-rekonstruktion: concepts/oesophagusresektion
  concepts/onkologische-oesophagusresektion: concepts/oesophagusresektion
  concepts/transthorakale-oesophagektomie: concepts/oesophagusresektion
  concepts/klassische-whipple-operation: concepts/pankreaskopfresektion
  concepts/pankreaskopfresektion: concepts/pankreasresektion
  concepts/kardiovaskulaerer-hochrisikopatient: concepts/perioperatives-risikoprofil
  concepts/neu-diagnostizierte-linksventrikulaere-herzinsuffizienz: concepts/perioperatives-risikoprofil
  concepts/ponv-risikofaktoren: concepts/perioperatives-risikoprofil
  # along in_scope_of (19)
  concepts/abdomineller-oder-thorakaler-eingriff: concepts/elektive-operation-gi-oder-hpb-malignom
  concepts/gastrointestinale-tumoroperation: concepts/elektive-operation-gi-oder-hpb-malignom
  concepts/kardiale-dauermedikation: concepts/elektive-operation-gi-oder-hpb-malignom
  concepts/mediane-laparotomie: concepts/elektive-operation-gi-oder-hpb-malignom
  concepts/perioperatives-risikoprofil: concepts/elektive-operation-gi-oder-hpb-malignom
  concepts/elektiver-abdominalchirurgischer-tumoreingriff: concepts/gastrointestinale-tumoroperation
  concepts/gastrektomie-oder-magenteilresektion: concepts/gastrointestinale-tumoroperation
  concepts/kolorektale-chirurgie: concepts/gastrointestinale-tumoroperation
  concepts/leberresektion: concepts/gastrointestinale-tumoroperation
  concepts/nicht-kolorektale-viszeralonkologische-resektion: concepts/gastrointestinale-tumoroperation
  concepts/oesophagusresektion: concepts/gastrointestinale-tumoroperation
  concepts/operation-oberer-gastrointestinaltrakt: concepts/gastrointestinale-tumoroperation
  concepts/pankreas-und-leberchirurgie: concepts/gastrointestinale-tumoroperation
  concepts/pankreasresektion: concepts/gastrointestinale-tumoroperation
  concepts/tumorresektion-oberer-gi-trakt-und-pankreas: concepts/gastrointestinale-tumoroperation
  concepts/kolonresektion-oder-anteriore-rektumresektion: concepts/kolorektale-resektion
  concepts/kolorektale-anastomose: concepts/kolorektale-resektion
  concepts/tiefe-anteriore-rektumresektion: concepts/kolorektale-resektion
  concepts/magenschlauch-rekonstruktion: concepts/oesophagusresektion
---

# Population

axis `axes/pomgat-population`

- views.view: [views/pomgat-lv-1.0](../views/pomgat-lv-1.0.md)
- placements: [Gastrektomie](../concepts/gastrektomie.md) → [Gastrektomie oder Magenteilresektion](../concepts/gastrektomie-oder-magenteilresektion.md)
- placements: [antianginöse Therapie mit Nitraten](../concepts/antianginoese-nitrattherapie.md) → [kardiale Dauermedikation](../concepts/kardiale-dauermedikation.md)
- placements: [bestehende Betablockertherapie](../concepts/bestehende-betablockertherapie.md) → [kardiale Dauermedikation](../concepts/kardiale-dauermedikation.md)
- placements: [bestehende Statintherapie](../concepts/bestehende-statintherapie.md) → [kardiale Dauermedikation](../concepts/kardiale-dauermedikation.md)
- placements: [Dauertherapie ACE-Hemmer/Sartane](../concepts/dauertherapie-ace-hemmer-sartane.md) → [kardiale Dauermedikation](../concepts/kardiale-dauermedikation.md)
- placements: [Anastomose zum Rektum](../concepts/rektumanastomose.md) → [Anastomose nach Rektum- oder Kolonresektion](../concepts/kolorektale-anastomose.md)
- placements: [elektive kolorektale Resektion](../concepts/kolorektale-resektion.md) → [kolorektale Chirurgie](../concepts/kolorektale-chirurgie.md)
- placements: [elektive Leberresektion](../concepts/elektive-leberresektion.md) → [Leberresektion](../concepts/leberresektion.md)
- placements: [Leberresektion bei hepatozellulärem Karzinom](../concepts/leberresektion-hcc.md) → [Leberresektion](../concepts/leberresektion.md)
- placements: [komplexe Leberresektion](../concepts/leberresektion-komplex.md) → [Leberresektion](../concepts/leberresektion.md)
- placements: [unkomplizierte Leberresektion](../concepts/leberresektion-unkompliziert.md) → [Leberresektion](../concepts/leberresektion.md)
- placements: [Ösophagektomie, zervikale Rekonstruktion](../concepts/oesophagektomie-zervikale-rekonstruktion.md) → [Ösophagusresektion](../concepts/oesophagusresektion.md)
- placements: [onkologische Ösophagusresektion](../concepts/onkologische-oesophagusresektion.md) → [Ösophagusresektion](../concepts/oesophagusresektion.md)
- placements: [transthorakale Ösophagektomie](../concepts/transthorakale-oesophagektomie.md) → [Ösophagusresektion](../concepts/oesophagusresektion.md)
- placements: [klassische Whipple-Operation](../concepts/klassische-whipple-operation.md) → [Pankreaskopfresektion](../concepts/pankreaskopfresektion.md)
- placements: [Pankreaskopfresektion](../concepts/pankreaskopfresektion.md) → [Pankreasresektion](../concepts/pankreasresektion.md)
- placements: [kardiovaskulärer Hochrisikopatient](../concepts/kardiovaskulaerer-hochrisikopatient.md) → [perioperatives Risikoprofil](../concepts/perioperatives-risikoprofil.md)
- placements: [frisch diagnostizierte LV-Herzinsuffizienz](../concepts/neu-diagnostizierte-linksventrikulaere-herzinsuffizienz.md) → [perioperatives Risikoprofil](../concepts/perioperatives-risikoprofil.md)
- placements: [Patienten mit Risikofaktoren für PONV](../concepts/ponv-risikofaktoren.md) → [perioperatives Risikoprofil](../concepts/perioperatives-risikoprofil.md)
- placements: [abdomineller oder thorakaler Eingriff](../concepts/abdomineller-oder-thorakaler-eingriff.md) → [elektive OP Erwachsener wegen GI- oder HPB-Malignom](../concepts/elektive-operation-gi-oder-hpb-malignom.md)
- placements: [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md) → [elektive OP Erwachsener wegen GI- oder HPB-Malignom](../concepts/elektive-operation-gi-oder-hpb-malignom.md)
- placements: [kardiale Dauermedikation](../concepts/kardiale-dauermedikation.md) → [elektive OP Erwachsener wegen GI- oder HPB-Malignom](../concepts/elektive-operation-gi-oder-hpb-malignom.md)
- placements: [mediane Laparotomie](../concepts/mediane-laparotomie.md) → [elektive OP Erwachsener wegen GI- oder HPB-Malignom](../concepts/elektive-operation-gi-oder-hpb-malignom.md)
- placements: [perioperatives Risikoprofil](../concepts/perioperatives-risikoprofil.md) → [elektive OP Erwachsener wegen GI- oder HPB-Malignom](../concepts/elektive-operation-gi-oder-hpb-malignom.md)
- placements: [elektiver abdominaler Tumoreingriff](../concepts/elektiver-abdominalchirurgischer-tumoreingriff.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Gastrektomie oder Magenteilresektion](../concepts/gastrektomie-oder-magenteilresektion.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [kolorektale Chirurgie](../concepts/kolorektale-chirurgie.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Leberresektion](../concepts/leberresektion.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Ösophagus-, Magen-, Pankreas-, Leberresektion](../concepts/nicht-kolorektale-viszeralonkologische-resektion.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Ösophagusresektion](../concepts/oesophagusresektion.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Operation am oberen Gastrointestinaltrakt](../concepts/operation-oberer-gastrointestinaltrakt.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Pankreas- und Leberchirurgie](../concepts/pankreas-und-leberchirurgie.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Pankreasresektion](../concepts/pankreasresektion.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Tumorresektion oberer GI-Trakt/Pankreas](../concepts/tumorresektion-oberer-gi-trakt-und-pankreas.md) → [Operation eines gastrointestinalen Tumors](../concepts/gastrointestinale-tumoroperation.md)
- placements: [Kolon- oder anteriore Rektumresektion](../concepts/kolonresektion-oder-anteriore-rektumresektion.md) → [elektive kolorektale Resektion](../concepts/kolorektale-resektion.md)
- placements: [Anastomose nach Rektum- oder Kolonresektion](../concepts/kolorektale-anastomose.md) → [elektive kolorektale Resektion](../concepts/kolorektale-resektion.md)
- placements: [tiefe anteriore Rektumresektion](../concepts/tiefe-anteriore-rektumresektion.md) → [elektive kolorektale Resektion](../concepts/kolorektale-resektion.md)
- placements: [Magenschlauch nach Ösophagektomie](../concepts/magenschlauch-rekonstruktion.md) → [Ösophagusresektion](../concepts/oesophagusresektion.md)
