---
# body text, p. 29 (section 2.4): refines 2.5; a part of the rule above, itself joining its parts (spec §3.1: operators nest through claims)
id: claims/sepsis-lf-4.0/10bd8fdf
type: claim
order: 3
lang: de
kind: criterion
section: "2.4"
label: "Eine Sepsis-induzierte Hypoperfusion kann sich durch eine akute Organdysfunktion und/oder eine Verringerung des Blutdrucks sowie eine Erhöhung des Serumlaktats manifestieren."
combination:
  operator: all_of
  of: [claims/sepsis-lf-4.0/72c17e32, claims/sepsis-lf-4.0/28142480]
  connective: "sowie"
  source:
    - {at: "sources/sepsis-lf-4.0#page=29", quote: "akute Organdysfunktion und/oder eine Verringerung des Blutdrucks sowie eine Erhöhung des"}
  rationale: "„… eine akute Organdysfunktion und/oder eine Verringerung des Blutdrucks sowie eine Erhöhung des Serumlaktats“: „sowie“ verbindet eine Ebene über dem „und/oder“: die Gruppe aus Organdysfunktion und/oder Blutdruckabfall mit der Erhöhung des Serumlaktats, die dazu vorliegt (UND). „kann sich … manifestieren“ sagt, wie sich die Hypoperfusion zeigen kann."
source:
  at: sources/sepsis-lf-4.0#page=29
  quote: "akute Organdysfunktion und/oder eine Verringerung des Blutdrucks sowie eine Erhöhung des"
---

# Eine Sepsis-induzierte Hypoperfusion kann sich durch eine akute Organdysfunktion und/oder eine Verringerung des Blutdrucks sowie eine Erhöhung des Serumlaktats manifestieren.

claim `claims/sepsis-lf-4.0/10bd8fdf`

- combination.of: [eine akute Organdysfunktion und/oder eine Verringerung des Blutdrucks](72c17e32.md), [Erhöhung des Serumlaktats](28142480.md)
- combination.source: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
- source: [S3 Sepsis 2025](../../sources/sepsis-lf-4.0.md)
