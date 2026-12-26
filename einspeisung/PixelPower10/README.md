**Deutsch** | [English](README.en.md)

# PixelPower10 – Einspeiseplatine (Power Injection)

Verteilt ein Netzteil auf 10 einzeln abgesicherte Ausgänge, um lange Pixelstränge unterwegs nachzuspeisen. Nur Plus und GND, keine Datenleitung. Alle Bauteile sind bedrahtet und von Hand lötbar.

**Stand: rev 1.0. Am Rechner geprüft, noch nicht gebaut und nicht elektrisch getestet.**

- Platine 150 × 98 mm, 2 Lagen, **2 oz Kupfer**, 4× M3
- Eingang: Schraubklemme, Hauptsicherung 30 A
- Höchstens **24 A Dauerstrom gesamt und 5 A je Ausgang**
- Grüne LED je Ausgang: leuchtet, solange die Sicherung intakt ist

## Bestückung: 5 V oder 12 V

| Bauteil | 12 V | 5 V |
|---|---|---|
| D1 (Ring an +V) | 1.5KE18A | 1.5KE6.8A |
| R1, R11–R20 | 2,2 kΩ | 1 kΩ |
| F11–F20 | 7,5 A | 5 A |

Danach das passende Kästchen „5V“ oder „12V“ auf der Platine ankreuzen. Eine Platine gehört immer zu **einer** Spannung. Stecker für 5 V und 12 V unterschiedlich kodieren.

## Anschluss am Strang (500 Pixel, 80 % Weiß, 48 mA je Pixel angenommen)

| | 12 V | 5 V |
|---|---|---|
| Vom Controller versorgt | erste 100 Pixel | erste 50 Pixel |
| Einspeisung danach alle | 100 Pixel | 50 Pixel |
| Benutzte Ausgänge | 4 zu je 4,8 A | 9 zu je 2,4 A |
| Gesamtstrom | 19,2 A | 21,6 A |

```
Controller ─ DATA ───────────────────────────────── durchgehend ──►
Controller ─ GND ────────●───────────●───────────●─ durchgehend ──►
Controller ─ +V ── 100 Px ╳ ── 100 Px ╳ ── 100 Px ╳ ── …
                          └ OUT 1     └ OUT 2     └ OUT 3
```

- An jedem ╳ das **Plus auftrennen**: Jeder Ausgang versorgt nur seinen eigenen Abschnitt. Ausgänge nicht parallel schalten und nie Plus zweier Netzteile verbinden.
- **GND überall verbinden**, auch mit dem GND des Controllers.
- Kabel: 1,5 mm² bei 7,5 A. Zuleitung vom Netzteil 6 mm², kurz halten. Bei langen Leitungen den Spannungsabfall nachrechnen.

## Schutz

- Verpolung: D1 leitet und löst F1 aus. Danach F1 und D1 prüfen. Strombegrenzte Netzteile takten unter Umständen nur, ohne dass F1 auslöst.
- D1 begrenzt nur kurze Spannungsspitzen. **Sie schützt eine 5-V-Bestückung nicht vor dauerhaft 12 V.**

## Prüfstatus

- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler, nur Bibliothekshinweise (`fab/DRC_Report.txt`)
- `generator/verify_pwr.py`: 47 Schaltungsregeln erfüllt
- Neu erzeugen: `generator/build_pwr.sh`
- Bestellung: wie in der [Haupt-README](../../README.md), Gerber aus `fab/PixelPower10_Gerber_JLCPCB.zip`
