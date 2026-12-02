---
id: statements/thrombozytengabe-vor-eingriffen-nach-querschnitts-leitlinien
type: statement
lang: de
label: "Bei Patienten mit Sepsis oder septischem Schock vor operativen Eingriffen, zentralvenösen Punktionen bzw. Zugängen oder Liquorpunktion die Gabe von Thrombozyten nach Vorgaben der Querschnitts-Leitlinien der BÄK."
short_label: "Thrombozyten vor Eingriffen nach BÄK-Vorgaben"
slots:
  population: concepts/erwachsene-mit-sepsis-oder-septischem-schock
  action: concepts/thrombozytengabe-nach-querschnitts-leitlinien-der-baek
  condition: [concepts/vor-operativen-eingriffen-zentralvenoesen-punktionen-oder-liquorpunktion]
source: modelling
---

# Bei Patienten mit Sepsis oder septischem Schock vor operativen Eingriffen, zentralvenösen Punktionen bzw. Zugängen oder Liquorpunktion die Gabe von Thrombozyten nach Vorgaben der Querschnitts-Leitlinien der BÄK.

statement `statements/thrombozytengabe-vor-eingriffen-nach-querschnitts-leitlinien`

- slots.population: [Erwachsene mit Sepsis oder septischem Schock](../concepts/erwachsene-mit-sepsis-oder-septischem-schock.md)
- slots.action: [Thrombozytengabe nach Querschnitts-Leitlinien der BÄK](../concepts/thrombozytengabe-nach-querschnitts-leitlinien-der-baek.md)
- slots.condition: [vor OP, zentralvenöser Punktion oder Liquorpunktion](../concepts/vor-operativen-eingriffen-zentralvenoesen-punktionen-oder-liquorpunktion.md)
