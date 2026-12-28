**Deutsch** | [English](README.en.md)

# PixelCtl8 (Pixel Control 8) – Variante V5: 5 V oder 12 V wählbar

Die ganze Platine läuft entweder mit 5 V oder mit 12 V. Die Spannung wird über zwei Steckbrücken gewählt, die Bestückung ist immer gleich. Basiert auf rev 1.2, ausgelegt für JLCPCB mit 2 oz Kupfer. Bestelloptionen siehe [Haupt-README](../../README.md).

**Stand: rev 2.2-V5. Am Rechner geprüft, noch nicht gebaut und nicht elektrisch getestet.**

## Spannung wählen (J5)

| | 5 V | 12 V |
|---|---|---|
| Steckbrücken an J5 | **beide offen** | **beide gesteckt** (Paar 1–2 und Paar 3–4) |
| Abschaltung bei Überspannung | ca. 6,2 V (6,0–6,4 V) | ca. 14,7 V (14,3–15,2 V) |
| Wiedereinschalten unter | ca. 5,7 V | ca. 13,5 V |

- Ohne Steckbrücken steht die Platine auf 5 V. Liegen dann 12 V an, bleibt sie aus und nichts geht kaputt.
- **Mit gesteckten Brücken sind 5-V-Pixel nicht vor 12 V geschützt.** Brücken nur im spannungslosen Zustand umstecken und die gewählte Spannung auf der Platine ankreuzen.

## Zwei Einspeisungen, gleiche Spannung

| | DC IN A | DC IN B |
|---|---|---|
| Klemme | J1, linke Kante (+ oben) | J2, obere Kante (+ links) |
| Versorgt | Ports 1–4 | Ports 5–8 |
| Hauptsicherung | F9, 25 A | F10, 25 A |
| Dauerstrom | 20 A | 20 A |

Beide Klemmen bekommen **dieselbe Spannung**, von einem gemeinsamen oder von zwei Netzteilen. Die Plusseiten sind auf der Platine nicht verbunden, GND ist gemeinsam. Je Port höchstens 5 A Dauerstrom, längere Stränge zusätzlich einspeisen, siehe [PixelPower10](../../einspeisung/PixelPower10/README.md).

Platine: 194 × 125 mm, 2 Lagen, 4× M3.

![V5 schräg](../../3d/renders/V5_schraeg.png)

## Display, Taste und Spannungsmessung (neu in rev 2.2)

- **J6:** Steckplatz für ein OLED 128×64 mit I2C, Pinfolge **GND – VCC – SCL – SDA**. Vor dem Stecken am Modul prüfen, bei vertauschtem GND und VCC geht es kaputt.
- **SW3 (MENU):** Seite wechseln, lange drücken wechselt die Sprache
- **Spannungsmessung** für beide Einspeisungen über IO36 und IO39
- **J3** führt 3,3 V, GND, SDA, SCL und die Taste (IO35) heraus, zum Beispiel für ein Display im Gehäusedeckel
- Das Display belegt keinen der 8 Ports. Es braucht die Firmware aus [firmware/](../../firmware/README.md), mit normalem WLED bleibt es dunkel.

## Schutz (je Einspeisung)

```
Klemme (+) ── 25 A ──┬──[ Q3 ]── MID ──[ Q4 ]──┬── 4 Ports, je 7,5 A
                     │    └─ U5 LM74800 ──┘    │
                SMCJ24CA  (Schwelle über J5)  SMCJ15A + 1000 µF
Klemme (−) ──────────┴─────────────────────────┴── GND
```

- **Verpolt:** Q3 (Q5) sperrt, keine Sicherung löst aus.
- **Zu hohe Spannung:** Q4 (Q6) schaltet die Ports ab.
- **Logik:** kommt aus Einspeisung A oder B, eine allein reicht.
- **Treiberfreigabe:** Ohne Einspeisung sind die Datenausgänge der zugehörigen Ports abgeschaltet.

## Aufbau

- **U5/U6 (LM74800-Q1)** sind 3 × 3 mm groß, am besten von JLCPCB bestücken lassen. Das Massepad unter dem IC (RTN) ist laut Datenblatt offen und darf nicht mit GND verbunden werden.
- **PS1 (Pololu S13V10F5):** Vor der Bestellung prüfen, ob die Pinfolge des Moduls zur Platine passt (VIN – GND – 5V). Sie konnte nicht aus einer Zeichnung bestätigt werden.
- **D18/D19 = SMCJ24CA** (bidirektional), **D13/D14 = SMCJ15A** (Kathode an +V).

## Erste Inbetriebnahme

1. Ohne Pixel und ohne WT32-ETH01 beginnen, Labornetzteil auf 0,5 A begrenzen.
2. J5 offen, 5 V an DC IN A: Spannung an F1–F4 und 5 V an PS1 messen.
3. Langsam bis 7 V hochdrehen: Die Ports müssen bei etwa 6,2 V abschalten.
4. Spannungsfrei machen, beide Brücken stecken, 12 V anlegen, dann bis 15,5 V hochdrehen. Abschaltung bei etwa 14,7 V.
5. Dasselbe an DC IN B wiederholen.
6. Beide Eingänge kurz verpolt anlegen: Es darf kein nennenswerter Strom fließen.
7. Erst jetzt das WT32-ETH01 stecken und einen kurzen Teststrang anschließen.

## Prüfstatus

- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler (`fab/DRC_Report.txt`). Übrig sind Bibliothekshinweise und 13 Meldungen zu GND-Pads mit nur einem Wärmefallen-Steg.
- `generator/verify_v5.py`: alle 380 Pins von Schaltplan und Platine identisch, 93 Schaltungsregeln erfüllt.
- Pinbelegung, Schwellen und Kondensatorwerte des LM74800-Q1 aus dem TI-Datenblatt SNOSD95.
- Nicht von einer zweiten Person geprüft. Zuerst eine kleine Serie bauen.

Neu erzeugen: `VARIANT=V5 OUT=out_V5 generator/build.sh`
