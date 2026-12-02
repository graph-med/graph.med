---
# The perioperative phase as a statement dimension (spec §4.1), proposed by the physician for
# views/pomgat-lv-1.0 and applied by WP-0009. Each statement's value is its placement below, under the
# key `phase`; the statements hold no such slot (card #202: an axis is an overlay). The 90 values were
# the statements' `phase` slots until then, moved unchanged; their reasons are in WP-0009's pull request.
id: axes/phase
type: axis
lang: de
label: Perioperative Phase
short_label: Phase
carrier: dimension
slot: phase
values: [concepts/praeoperativ, concepts/intraoperativ, concepts/postoperativ, concepts/perioperativ]
rule: >-
  Der Wert ist die Phase, die der Satz der Empfehlung der empfohlenen Maßnahme zuordnet: als
  Adverb („intraoperativ wiederholt“, „perioperativ fortgesetzt“), als Adjektiv des Substantivs
  der Maßnahme („präoperative Rasur“, „perioperative Glukokortikoidgabe“, auch als deren Zweck:
  „zur perioperativen Analgesie“) oder als Zeitpunkt im Operationsablauf — vor der Operation,
  vor dem Hautschnitt, am Morgen der Operation, vor Narkoseeinleitung: präoperativ; während der
  Operation, am Ende der Operation, vor Narkoseausleitung: intraoperativ; im Aufwachraum, in den
  ersten Stunden oder Tagen, am n. postoperativen Tag: postoperativ. Adverb und Zeitpunkt gehen
  dem Adjektiv vor („präoperativ … perioperative Antibiotikaprophylaxe“: präoperativ). Ein
  Phasenwort, das eine Komplikation („postoperativer Ileus“) oder den Fall bestimmt
  („intraoperativ eingelegte Magensonde“, „präoperativ begonnene Statintherapie“, „nach
  Gastrektomie“), nennt keine Phase. Nennt der Satz keine Phase, gilt die Phase, die der Titel
  des obersten Kapitels nennt, in dem die stützende Aussage steht (POMGAT: Kapitel 4 und 5
  präoperativ, 6 intraoperativ, 7 postoperativ, 8 perioperativ). Nennt der Satz der Maßnahme
  mehrere Phasen („prä-, peri- und postoperativ“, „präoperativ begonnen und postoperativ
  fortgesetzt“), führen die Platzierungen sie alle auf, und bei der Zusicherung gilt
  perioperativ; die Aussage wird nicht geteilt.
proposed_by: physician
views:
  - {view: views/pomgat-lv-1.0, status: asserted, since: "2026-09-13"}
placements:   # each statement's value (spec §4.1): the axis is an overlay, the statement has no such slot
  statements/ace-hemmer-sartane-pause-op-morgen: concepts/praeoperativ
  statements/betablocker-neuansetzen-dosistitration: concepts/praeoperativ
  statements/betablocker-neuansetzen-hochrisiko: concepts/praeoperativ
  statements/darmvorbereitung-kolorektal-kombiniert: concepts/praeoperativ
  statements/haarentfernung-mit-clipper: concepts/praeoperativ
  statements/hautdesinfektion-chlorhexidin-alkoholisch: concepts/praeoperativ
  statements/hautdesinfektion-povidon-iod-bei-unvertraeglichkeit: concepts/praeoperativ
  statements/intravenoese-antibiotikaprophylaxe-praeoperativ: concepts/praeoperativ
  statements/kein-generelles-betablocker-neuansetzen: concepts/praeoperativ
  statements/keine-mechanische-darmvorbereitung-leberresektion-hcc: concepts/praeoperativ
  statements/keine-mechanische-darmvorbereitung-oberer-gi-trakt-pankreas: concepts/praeoperativ
  statements/keine-praeoperative-haarentfernung: concepts/praeoperativ
  statements/keine-praeoperative-rasur: concepts/praeoperativ
  statements/keine-rein-mechanische-darmvorbereitung-kolorektal: concepts/praeoperativ
  statements/keine-selektive-darmdekontamination-kolorektal: concepts/praeoperativ
  statements/keine-strukturierte-praehabilitation: concepts/praeoperativ
  statements/op-verschiebung-eindosierung-ace-hemmer-sartane: concepts/praeoperativ
  statements/oral-antibiotische-darmvorbereitung-kolorektal-optional: concepts/praeoperativ
  statements/ponv-prophylaxe-bei-risikofaktoren: concepts/praeoperativ
  statements/ponv-prophylaxe-kombinationstherapie: concepts/praeoperativ
  statements/praeoperative-lebensstilmassnahmen-standard: concepts/praeoperativ
  statements/praeoperative-patientenschulung-multimodales-konzept: concepts/praeoperativ
  statements/propofol-tiva-statt-volatiler-anaesthesie: concepts/praeoperativ
  statements/risikostratifizierung-mit-patient-besprechen: concepts/praeoperativ
  statements/risikostratifizierungsinstrument-verwenden: concepts/praeoperativ
  statements/selektive-darmdekontamination-oberer-gi-trakt-optional: concepts/praeoperativ
  statements/statin-neubeginn-hochrisiko: concepts/praeoperativ
  statements/volatile-anaesthesie-mit-antiemetikum-gleichwertig-tiva: concepts/praeoperativ
  statements/antibiotikaprophylaxe-intraoperativ-wiederholen: concepts/intraoperativ
  statements/dichtigkeitspruefung-rektumanastomose: concepts/intraoperativ
  statements/doppellumige-magensonde-oesophagektomie: concepts/intraoperativ
  statements/drainage-komplexe-leberresektion-optional: concepts/intraoperativ
  statements/drainage-pankreasresektion-optional: concepts/intraoperativ
  statements/drainage-transthorakale-oesophagektomie: concepts/intraoperativ
  statements/externe-pankreasgangdrainage-pankreaskopfresektion: concepts/intraoperativ
  statements/icg-pruefung-kolorektale-anastomose: concepts/intraoperativ
  statements/icg-pruefung-magenschlauch: concepts/intraoperativ
  statements/keine-abdominelle-drainage-gastrektomie: concepts/intraoperativ
  statements/keine-abdominelle-drainage-oesophagektomie: concepts/intraoperativ
  statements/keine-drainage-kolorektale-resektion: concepts/intraoperativ
  statements/keine-drainage-unkomplizierte-leberresektion: concepts/intraoperativ
  statements/keine-transanale-drainage-rektumresektion: concepts/intraoperativ
  statements/keine-zervikale-drainage-oesophagektomie: concepts/intraoperativ
  statements/magensonde-entfernung-op-ende-whipple: concepts/intraoperativ
  statements/magensonde-entfernung-vor-narkoseausleitung-kolorektal: concepts/intraoperativ
  statements/magensonde-entfernung-vor-narkoseausleitung-leberresektion: concepts/intraoperativ
  statements/magensonde-entfernung-vor-narkoseausleitung-magenresektion: concepts/intraoperativ
  statements/perfusionspruefung-kolorektale-anastomose: concepts/intraoperativ
  statements/akupunktur-nach-abdominalchirurgie: concepts/postoperativ
  statements/akupunkturpunkte-zusanli-shangjuxu: concepts/postoperativ
  statements/bauchbinde-nach-medianer-laparotomie: concepts/postoperativ
  statements/dauerkatheter-entfernung-24h-kolorektal: concepts/postoperativ
  statements/dauerkatheter-verlaengert-bei-harnverhaltrisiko: concepts/postoperativ
  statements/epiduralanalgesie-mic-bei-risikokonstellation: concepts/postoperativ
  statements/epiduralanalgesie-ueberlegen-peripherer-regionalanalgesie: concepts/postoperativ
  statements/fruehe-drainageentfernung-pankreasresektion: concepts/postoperativ
  statements/kaffee-nach-abdominalchirurgie: concepts/postoperativ
  statements/kaffeekonsum-ab-aufwachraum: concepts/postoperativ
  statements/kaugummi-kolorektal: concepts/postoperativ
  statements/kaugummi-offene-leberresektion: concepts/postoperativ
  statements/kein-daikenchuto-prophylaxe-poi: concepts/postoperativ
  statements/kein-erythromycin-prophylaxe-poi: concepts/postoperativ
  statements/kein-metoclopramid-prophylaxe-poi: concepts/postoperativ
  statements/kein-propranolol-prophylaxe-poi-kolorektal: concepts/postoperativ
  statements/kein-prucaloprid-prophylaxe-poi: concepts/postoperativ
  statements/kein-simethicon-prophylaxe-poi: concepts/postoperativ
  statements/keine-methylnaltrexon-prophylaxe-poi-kolorektal: concepts/postoperativ
  statements/keine-osmotischen-kontrastmittel-therapie-poi: concepts/postoperativ
  statements/keine-postoperative-antibiotikaprophylaxe: concepts/postoperativ
  statements/laxantien-fruehzeitig-poi-kolorektal: concepts/postoperativ
  statements/magensonde-fruehe-entfernung-oesophagektomie: concepts/postoperativ
  statements/neostigmin-ultima-ratio-manifester-poi: concepts/postoperativ
  statements/postoperative-fruehmobilisation: concepts/postoperativ
  statements/verzicht-incentive-spirometrie-alleinig: concepts/postoperativ
  statements/ace-hemmer-sartane-fortfuehrung: concepts/perioperativ
  statements/betablocker-fortfuehrung: concepts/perioperativ
  statements/epiduralanalgesie-offene-viszeralchirurgie: concepts/perioperativ
  statements/glukokortikoid-pankreas-leberchirurgie: concepts/perioperativ
  statements/mpom-kolorektale-resektion: concepts/perioperativ
  statements/mpom-leberresektion: concepts/perioperativ
  statements/mpom-magenresektion: concepts/perioperativ
  statements/mpom-oesophagusresektion: concepts/perioperativ
  statements/mpom-pankreasresektion: concepts/perioperativ
  statements/nitrate-fortfuehrung: concepts/perioperativ
  statements/nsar-perioperativ-prophylaxe-poi-kolorektal: concepts/perioperativ
  statements/periphere-regionalanalgesie-viszeralchirurgie: concepts/perioperativ
  statements/spezialisierte-fachkraft-kolorektal-mpom: concepts/perioperativ
  statements/spezialisierte-fachkraft-nicht-kolorektal-mpom: concepts/perioperativ
  statements/statin-fortfuehrung: concepts/perioperativ
  statements/tap-block-mic-kolorektal: concepts/perioperativ
---

# Perioperative Phase

axis `axes/phase`

- values: [präoperativ](../concepts/praeoperativ.md), [intraoperativ](../concepts/intraoperativ.md), [postoperativ](../concepts/postoperativ.md), [perioperativ](../concepts/perioperativ.md)
- views.view: [views/pomgat-lv-1.0](../views/pomgat-lv-1.0.md)
- placements: [ACE-Hemmer/Sartane am OP-Morgen pausieren](../statements/ace-hemmer-sartane-pause-op-morgen.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Betablocker-Neuansetzen: Zeit zur Dosistitration](../statements/betablocker-neuansetzen-dosistitration.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Betablocker-Neuansetzen bei Hochrisiko erwägbar](../statements/betablocker-neuansetzen-hochrisiko.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Wenn Darmvorbereitung: mechanisch + oral-antibiotisch](../statements/darmvorbereitung-kolorektal-kombiniert.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Haarentfernung nur mit Clipper (Einwegkopf)](../statements/haarentfernung-mit-clipper.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Hautdesinfektion: Chlorhexidin, alkoholisch](../statements/hautdesinfektion-chlorhexidin-alkoholisch.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Povidon-Iod bei Chlorhexidin-Unverträglichkeit](../statements/hautdesinfektion-povidon-iod-bei-unvertraeglichkeit.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [i.v. Antibiotikaprophylaxe 60 min vor Inzision](../statements/intravenoese-antibiotikaprophylaxe-praeoperativ.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Kein generelles Betablocker-Neuansetzen](../statements/kein-generelles-betablocker-neuansetzen.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Keine mechanische Darmvorbereitung (Leber, HCC)](../statements/keine-mechanische-darmvorbereitung-leberresektion-hcc.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Keine mechanische Darmvorbereitung (oberer GI, Pankreas)](../statements/keine-mechanische-darmvorbereitung-oberer-gi-trakt-pankreas.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Keine präoperative Haarentfernung](../statements/keine-praeoperative-haarentfernung.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Keine präoperative Rasur](../statements/keine-praeoperative-rasur.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Keine rein mechanische Darmvorbereitung (kolorektal)](../statements/keine-rein-mechanische-darmvorbereitung-kolorektal.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Keine selektive Darmdekontamination (kolorektal)](../statements/keine-selektive-darmdekontamination-kolorektal.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Strukturierte Prähabilitation verzichtbar](../statements/keine-strukturierte-praehabilitation.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [OP ≥1 Woche verschieben: ACE-Hemmer/Sartane eindosieren](../statements/op-verschiebung-eindosierung-ace-hemmer-sartane.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Rein oral-antibiotische Darmvorbereitung möglich](../statements/oral-antibiotische-darmvorbereitung-kolorektal-optional.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [PONV-Prophylaxe bei Risikofaktoren](../statements/ponv-prophylaxe-bei-risikofaktoren.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [PONV-Prophylaxe als Kombinationstherapie](../statements/ponv-prophylaxe-kombinationstherapie.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Aktivität, Ernährung, kein Nikotin/Alkohol: Standard](../statements/praeoperative-lebensstilmassnahmen-standard.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Präoperative Schulung zum multimodalen Konzept](../statements/praeoperative-patientenschulung-multimodales-konzept.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Propofol-TIVA statt volatil, wenn keine Antiemetika](../statements/propofol-tiva-statt-volatiler-anaesthesie.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Risikostratifizierung mit Patienten besprechen](../statements/risikostratifizierung-mit-patient-besprechen.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Validiertes Risikoinstrument ergänzend nutzen](../statements/risikostratifizierungsinstrument-verwenden.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Selektive Darmdekontamination erwägbar (oberer GI)](../statements/selektive-darmdekontamination-oberer-gi-trakt-optional.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Statinbeginn 2 Wochen präoperativ erwägbar](../statements/statin-neubeginn-hochrisiko.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Volatil + Antiemetikum gleichwertig zu TIVA (PONV)](../statements/volatile-anaesthesie-mit-antiemetikum-gleichwertig-tiva.md) → [präoperativ](../concepts/praeoperativ.md)
- placements: [Antibiotikaprophylaxe intraoperativ wiederholen](../statements/antibiotikaprophylaxe-intraoperativ-wiederholen.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Dichtigkeitsprüfung der Rektumanastomose](../statements/dichtigkeitspruefung-rektumanastomose.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Doppellumige Magensonde intraoperativ (Ösophagektomie)](../statements/doppellumige-magensonde-oesophagektomie.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Drainage bei komplexer Leberresektion möglich](../statements/drainage-komplexe-leberresektion-optional.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Drainage nach Pankreasresektion erwägbar](../statements/drainage-pankreasresektion-optional.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Eine interkostale Drainage (mit/ohne Sog)](../statements/drainage-transthorakale-oesophagektomie.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Externe Pankreasgangdrainage erwägbar](../statements/externe-pankreasgangdrainage-pankreaskopfresektion.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [ICG-Angiographie der Anastomose erwägbar](../statements/icg-pruefung-kolorektale-anastomose.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [ICG-Angiographie des Magenschlauchs erwägbar](../statements/icg-pruefung-magenschlauch.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Keine abdominelle Drainage (Gastrektomie)](../statements/keine-abdominelle-drainage-gastrektomie.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Keine abdominelle Drainage (Ösophagektomie)](../statements/keine-abdominelle-drainage-oesophagektomie.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Keine intraabdominelle Drainage (kolorektal)](../statements/keine-drainage-kolorektale-resektion.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Keine prophylaktische Drainage (Leber, unkompliziert)](../statements/keine-drainage-unkomplizierte-leberresektion.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Keine transanale Drainage (tiefe Rektumresektion)](../statements/keine-transanale-drainage-rektumresektion.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Keine zervikale Drainage (zervikale Rekonstruktion)](../statements/keine-zervikale-drainage-oesophagektomie.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Magensonde am OP-Ende entfernbar (Whipple)](../statements/magensonde-entfernung-op-ende-whipple.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Magensonde vor Narkoseausleitung ziehen (kolorektal)](../statements/magensonde-entfernung-vor-narkoseausleitung-kolorektal.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Magensonde vor Narkoseausleitung ziehen (Leber)](../statements/magensonde-entfernung-vor-narkoseausleitung-leberresektion.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Magensonde vor Narkoseausleitung ziehen (Magen)](../statements/magensonde-entfernung-vor-narkoseausleitung-magenresektion.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Perfusion der Anastomose prüfen](../statements/perfusionspruefung-kolorektale-anastomose.md) → [intraoperativ](../concepts/intraoperativ.md)
- placements: [Akupunktur postoperativ möglich](../statements/akupunktur-nach-abdominalchirurgie.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Akupunktur: Punkte ZuSanLi und ShangJuXu](../statements/akupunkturpunkte-zusanli-shangjuxu.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Bauchbinde zur Schmerzreduktion möglich](../statements/bauchbinde-nach-medianer-laparotomie.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Dauerkatheter binnen 24 h entfernen (kolorektal)](../statements/dauerkatheter-entfernung-24h-kolorektal.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Bei Harnverhaltrisiko: Katheter bis Tag 3 möglich](../statements/dauerkatheter-verlaengert-bei-harnverhaltrisiko.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Epiduralanalgesie bei MIC in Risikokonstellation möglich](../statements/epiduralanalgesie-mic-bei-risikokonstellation.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Epiduralanalgesie peripherer Regionalanalgesie überlegen](../statements/epiduralanalgesie-ueberlegen-peripherer-regionalanalgesie.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Frühe Drainageentfernung bei geringem Fistelrisiko](../statements/fruehe-drainageentfernung-pankreasresektion.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kaffee anbieten (bis 3 × 150 ml)](../statements/kaffee-nach-abdominalchirurgie.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kaffee schon im Aufwachraum möglich](../statements/kaffeekonsum-ab-aufwachraum.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kaugummi 3–4 × täglich, 5 Tage (kolorektal)](../statements/kaugummi-kolorektal.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kaugummi anbieten möglich (offene Leberresektion)](../statements/kaugummi-offene-leberresektion.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Daikenchuto zur POI-Prophylaxe](../statements/kein-daikenchuto-prophylaxe-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Erythromycin zur POI-Prophylaxe](../statements/kein-erythromycin-prophylaxe-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Metoclopramid zur POI-Prophylaxe](../statements/kein-metoclopramid-prophylaxe-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Propranolol zur POI-Prophylaxe (kolorektal)](../statements/kein-propranolol-prophylaxe-poi-kolorektal.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Prucaloprid zur POI-Prophylaxe](../statements/kein-prucaloprid-prophylaxe-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Simethicon zur POI-Prophylaxe](../statements/kein-simethicon-prophylaxe-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Kein Methylnaltrexon zur POI-Prophylaxe (kolorektal)](../statements/keine-methylnaltrexon-prophylaxe-poi-kolorektal.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Keine osmotischen Kontrastmittel zur POI-Therapie](../statements/keine-osmotischen-kontrastmittel-therapie-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Keine postoperative Antibiotikaprophylaxe](../statements/keine-postoperative-antibiotikaprophylaxe.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Laxantien frühzeitig gegen POI (kolorektal)](../statements/laxantien-fruehzeitig-poi-kolorektal.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Magensonde binnen 48 h entfernbar (Ösophagektomie)](../statements/magensonde-fruehe-entfernung-oesophagektomie.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Neostigmin als Ultima ratio bei manifestem POI](../statements/neostigmin-ultima-ratio-manifester-poi.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Postoperative Frühmobilisation](../statements/postoperative-fruehmobilisation.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [Incentive-Spirometrie allein verzichtbar](../statements/verzicht-incentive-spirometrie-alleinig.md) → [postoperativ](../concepts/postoperativ.md)
- placements: [ACE-Hemmer/Sartane perioperativ fortführen](../statements/ace-hemmer-sartane-fortfuehrung.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Betablocker perioperativ weiterführen](../statements/betablocker-fortfuehrung.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Kontinuierliche Epiduralanalgesie (offene Eingriffe)](../statements/epiduralanalgesie-offene-viszeralchirurgie.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Perioperative Glukokortikoidgabe erwägbar](../statements/glukokortikoid-pankreas-leberchirurgie.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Kolorektale Resektion im mPOM](../statements/mpom-kolorektale-resektion.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Leberresektion im mPOM](../statements/mpom-leberresektion.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Magenresektion im mPOM](../statements/mpom-magenresektion.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Ösophagusresektion im mPOM](../statements/mpom-oesophagusresektion.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Pankreasresektion im mPOM](../statements/mpom-pankreasresektion.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Nitrate perioperativ fortführen](../statements/nitrate-fortfuehrung.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [NSAR perioperativ gegen POI möglich (kolorektal)](../statements/nsar-perioperativ-prophylaxe-poi-kolorektal.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Periphere Regionalanalgesie möglich](../statements/periphere-regionalanalgesie-viszeralchirurgie.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Spezialisierte Fachkraft im mPOM möglich (kolorektal)](../statements/spezialisierte-fachkraft-kolorektal-mpom.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Spezialisierte Fachkraft erwägbar (nicht kolorektal, mPOM)](../statements/spezialisierte-fachkraft-nicht-kolorektal-mpom.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [Bestehende Statintherapie fortführen](../statements/statin-fortfuehrung.md) → [perioperativ](../concepts/perioperativ.md)
- placements: [TAP-Block statt EA möglich (MIC Kolon/ant. Rektum)](../statements/tap-block-mic-kolorektal.md) → [perioperativ](../concepts/perioperativ.md)
