---
# The tree of patient groups views/sepsis-lf-4.0 opens with, as a hierarchy axis over its anchor slot (spec §4.1
# "4. Shown"): it chooses, for each population concept and each family above one, the one edge of the pool it
# hangs by, up to the view's scope_root, the guideline's patient target group
# (concepts/erwachsene-mit-sepsis-oder-septischem-schock, 1.3, p. 20), which has no place of its own. Proposed by
# card #217 on the maintainer's answers to its questions 2 and 3, the anchor slot being the agent's proposal
# (question 1); placed, tested (tools/axes.py) and asserted for the view by card #228, whose pull request carries
# the report. Every placement is an edge in data/edges/sepsis-lf-4.0/ (scope-edges.yaml, broader-edges.yaml, and
# the ARDS family of ch05.yaml).
id: axes/sepsis-population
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
  Sicht hin hängt — der Patient*innenzielgruppe der Leitlinie, erwachsenen Patienten mit Sepsis oder
  septischem Schock (1.3, S. 20): unter dem breiteren Konzept, dessen Sonderfall es ist (broader), wo
  der Satz „X ist ein Y“ in jeder Leitlinie gilt, sonst unter dem Konzept, dem die Leitlinie es in
  ihrem Geltungsbereich zuordnet (in_scope_of). Die Kante, die zur Wurzel führt, ist immer eine
  Geltungskante, weil die Patienten nur im Geltungsbereich der Leitlinie Erwachsene sind: ohne
  Bedingung für eine Gruppe, deren Patienten alle eine Sepsis oder einen septischen Schock haben
  (Sepsis, septischer Schock, jede Gruppe, die eine Empfehlung als „Patienten mit Sepsis oder
  septischem Schock und <X>“ nennt, X ein Zustand des Patienten: ARDS, AKI, …); mit der Bedingung
  „Bei Sepsis oder septischem Schock“ für eine Gruppe, deren Patienten nicht alle eine Sepsis oder
  einen septischen Schock haben (Verdacht auf eine Infektion, Verdacht auf Sepsis, Sepsis-Überlebende,
  Asplenie, die Gruppe der Prävention der Sepsis). Ein Schweregrad oder eine Form hängt an dem
  Krankheitsbild, dessen Sonderfall sie ist (mildes ARDS unter ARDS, therapierefraktärer septischer
  Schock unter septischem Schock), und hat ein Konzept mehrere solche Kanten, an der zum engsten. Ein Konzept hängt an genau
  einer Kante; die Wurzel selbst hat keinen Platz. Fehlt einem Konzept die Kante, wird zuerst sie in
  den Pool geschrieben, mit eigener Begründung, und dann der Platz.
proposed_by: agent
views:
  - {view: views/sepsis-lf-4.0, status: asserted, since: "2026-09-25"}
placements:   # concept: parent — each an edge of the pool, grouped by the kind of that edge
  # along broader (6)
  concepts/ards: concepts/akute-respiratorische-insuffizienz
  concepts/milde-bis-moderate-akute-hypoxaemische-respiratorische-insuffizienz: concepts/akute-respiratorische-insuffizienz
  concepts/mildes-ards: concepts/ards
  concepts/moderates-oder-schweres-ards: concepts/ards
  concepts/schweres-ards: concepts/moderates-oder-schweres-ards
  concepts/therapierefraktaerer-septischer-schock: concepts/septischer-schock
  # along in_scope_of, without a condition (6)
  concepts/akute-nierenschaedigung: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/akute-respiratorische-insuffizienz: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/lebensbedrohliche-veraenderungen-fluessigkeits-saeure-basen-elektrolythaushalt: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/sepsis: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/sepsis-induzierte-hypoperfusion-oder-septischer-schock: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/septischer-schock: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  # along in_scope_of, with the condition concepts/bei-sepsis-oder-septischem-schock (5)
  concepts/asplenie: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/praevention-der-sepsis: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/sepsis-ueberlebende: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/verdacht-auf-eine-infektion: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  concepts/verdacht-auf-sepsis: concepts/erwachsene-mit-sepsis-oder-septischem-schock
---

# Population

axis `axes/sepsis-population`

- views.view: [views/sepsis-lf-4.0](../views/sepsis-lf-4.0.md)
- placements: [ARDS](../concepts/ards.md) → [akute respiratorische Insuffizienz](../concepts/akute-respiratorische-insuffizienz.md)
- placements: [milde bis moderate akute hypoxämische Insuffizienz](../concepts/milde-bis-moderate-akute-hypoxaemische-respiratorische-insuffizienz.md) → [akute respiratorische Insuffizienz](../concepts/akute-respiratorische-insuffizienz.md)
- placements: [mildes ARDS](../concepts/mildes-ards.md) → [ARDS](../concepts/ards.md)
- placements: [moderates oder schweres ARDS](../concepts/moderates-oder-schweres-ards.md) → [ARDS](../concepts/ards.md)
- placements: [schweres ARDS](../concepts/schweres-ards.md) → [moderates oder schweres ARDS](../concepts/moderates-oder-schweres-ards.md)
- placements: [therapierefraktärer septischer Schock](../concepts/therapierefraktaerer-septischer-schock.md) → [septischer Schock](../concepts/septischer-schock.md)
- placements: [akute Nierenschädigung (AKI)](../concepts/akute-nierenschaedigung.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [akute respiratorische Insuffizienz](../concepts/akute-respiratorische-insuffizienz.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [lebensbedrohlich: Flüssigkeit, Säure-Basen, Elektrolyte](../concepts/lebensbedrohliche-veraenderungen-fluessigkeits-saeure-basen-elektrolythaushalt.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Sepsis](../concepts/sepsis.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Sepsis-induzierte Hypoperfusion oder septischer Schock](../concepts/sepsis-induzierte-hypoperfusion-oder-septischer-schock.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [septischer Schock](../concepts/septischer-schock.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Asplenie](../concepts/asplenie.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Prävention der Sepsis](../concepts/praevention-der-sepsis.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Sepsis-Überlebende](../concepts/sepsis-ueberlebende.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Verdacht auf eine Infektion](../concepts/verdacht-auf-eine-infektion.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- placements: [Verdacht auf Sepsis](../concepts/verdacht-auf-sepsis.md) → [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
