**Deutsch** | [English](README.en.md)

# PixelCtl8 – Variante V1: Verpolungsschutz mit Hauptsicherung + TVS

Basiert auf rev 1.2 (USB-C, Review-Korrekturen), ausgelegt für JLCPCB mit 2 oz Kupfer. Geändert ist nur die Einspeisung. Bestelloptionen siehe Haupt-README.

## Prinzip

```
J1 (+) ── F9 Hauptsicherung 30A ──┬── +12V (Ports, Regler, ...)
                                  │
                              D13 SMCJ15A (Kathode an +12V)
                                  │
J1 (−) ───────────────────────────┴── GND
```

- **Richtig gepolt:** D13 sperrt. Bis etwa 15 V passiert nichts, darüber begrenzt D13 Spannungsspitzen (Überspannungsschutz).
- **Verpolt:** D13 leitet in Durchlassrichtung und schließt die Versorgung kurz. F9 löst aus, bevor Regler, Elkos, ESP und Strips verpolte Spannung sehen.
- Im Normalbetrieb gibt es keinen nennenswerten Verlust, nur den Widerstand der Sicherung.

## Wichtig

- **Gesamtstrom auf 30 A begrenzt** durch F9. Nimm einen ATO-Halter, dessen Nennstrom ≥ 30 A ist, und prüfe das im Datenblatt des Halters.
- Nach einer Verpolung F9 tauschen. Prüfe dann auch D13: Ist sie durchlegiert (Kurzschluss zwischen +12V und GND), muss sie ersetzt werden.
- Netzteile mit Hiccup-Strombegrenzung lassen die Sicherung unter Umständen nicht auslösen, sondern takten. Das ist für die Schaltung unkritisch; das Netzteil zeigt dann einen Kurzschluss an.
- Schutzwirkung: alles hinter F9, also Regler, Elkos, Elektronik und alle 8 Ports.

## Lage auf der Platine

Die Einspeiseklemme J1 sitzt jetzt oben rechts. F9 steht senkrecht links daneben, D13 darunter an der 12-V-Fläche. +12V_IN (vor der Sicherung) ist eine eigene Kupferfläche auf beiden Lagen.

## Prüfstatus

- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler (siehe `fab/DRC_Report.txt`)
- Schaltplan und Platine aus derselben Quelle erzeugt
- Diese Variante ist nicht unabhängig geprüft und nicht gebaut
