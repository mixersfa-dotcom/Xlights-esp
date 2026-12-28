**Deutsch** | [English](README.en.md)

# PixelCtl8: 8-Port-12-V-Pixel-Controller (WT32-ETH01, USB-C)

Eigener Nachbau eines 8-Port-Pixel-Controllers nach Foto: gleiche Funktion, eigenes Layout, ohne fremdes Logo und fremde Beschriftung. Für WLED, ESPixelStick und xLights.

**Stand: rev 1.2, ausgelegt für JLCPCB mit 2 oz Kupfer.** Unabhängig geprüft, aber noch nicht gebaut und nicht elektrisch getestet.

## 3D-Ansicht

![Basis schräg](3d/renders/Basis_schraeg.png)

- Standbilder aller Platinen (schräg und von oben): `3d/renders/`
- Interaktiver Viewer: `3d/viewer/index.html`. Er lädt three.js vom CDN und seine Daten per `fetch`, muss also über einen Webserver geöffnet werden (z. B. `python3 -m http.server` im Ordner `3d/viewer` oder GitHub Pages), nicht per Doppelklick
- Bauteile: Original-KiCad-3D-Modelle. Vereinfacht nachgebaut sind WT32-ETH01, ATO-Sicherungshalter, Einspeiseklemme und USB-C-Buchse, weil die KiCad-Bibliothek für diese kein Modell hat

## Varianten mit Verpolungsschutz

Neben der Basis (rev 1.2, ohne Verpolungsschutz) gibt es drei Varianten. V1 und V4 unterscheiden sich nur in der Einspeisung (Klemme oben rechts). V5 ist umfangreicher umgebaut und läuft komplett mit 5 V oder komplett mit 12 V, wählbar per Steckbrücke:

| Ordner | Schutz | Vorteil | Nachteil |
|---|---|---|---|
| `varianten/V1_Sicherung_TVS/` | Hauptsicherung 30 A + TVS-Diode quer | einfach, billig, kein Verlust, zusätzlich Überspannungsschutz | Gesamtstrom max. 30 A, nach Verpolung Sicherung tauschen |
| `varianten/V4_Ideal-Diode/` | LM74700-Q1 + 2 N-FETs | kein Verschleiß, ca. 1 W Verlust bei 40 A, sperrt auch Rückstrom | mehr Bauteile, SMD-Controller |
| `varianten/V5_5V-oder-12V/` | je Einspeisung LM74800-Q1 + 2 N-FETs + 25 A | 5 V oder 12 V per Steckbrücke, 2 × 20 A, schützt auch gegen zu hohe Spannung | größer (194 × 125 mm), mehr Bauteile, SMD-Controller |

Jeder Variantenordner enthält ein vollständiges KiCad-Projekt, die Fertigungsdaten und eine eigene README. Erzeugt werden sie mit `VARIANT=V1 OUT=out_V1 generator/build.sh` (bzw. `V4`, `V5`).

## Display

V5 ab rev 2.2 hat einen Steckplatz für ein OLED mit Netzwerkadresse, Show-Status und Spannungen. Die passende WLED-Firmware liegt in [firmware/](firmware/README.md).

## Power Injection

Lange Stränge brauchen Zwischeneinspeisung. Dafür gibt es die Einspeiseplatine [PixelPower10](einspeisung/PixelPower10/README.md): ein Netzteil, 10 einzeln abgesicherte Ausgänge, bestückbar für 5 V oder 12 V.

Mitten im Strang passt der Injektor [PixelPower4](einspeisung/PixelPower4/README.md): 4 Kanäle, Daten und GND laufen durch, Plus wird je Kanal neu und abgesichert eingespeist.

## Inhalt

| Ordner/Datei | Was |
|---|---|
| `PixelCtl8/` | KiCad-Projekt (Schaltplan, Platine, eigene Bibliothek für das WT32-ETH01). Erstellt mit KiCad 7, lässt sich auch in 8/9 öffnen |
| `fab/PixelCtl8_Gerber_JLCPCB.zip` | Fertigungsdaten (Gerber + Bohrdaten) |
| `fab/PixelCtl8_BOM.csv` | Stückliste (Semikolon-getrennt) |
| `PixelCtl8_Stuecklisten.xlsx` | Alle Stücklisten (Basis, V1, V4, V5) als Excel, ein Blatt je Variante, mit Mengenrechner für mehrere Platinen |
| `fab/PixelCtl8_Bestueckung_SMD.csv` | Bestückungsdatei (Positionen) der SMD-Teile im KiCad-Format |
| `fab/JLCPCB_BOM.csv`, `fab/JLCPCB_CPL.csv` | SMD-Stückliste und Positionsdatei im JLCPCB-Format |
| `fab/*.pdf`, `fab/Vorschau_*.png`, `fab/DRC_Report.txt` | Schaltplan, Bestückungsplan, Vorschaubilder, DRC-Bericht |
| `generator/` | Python-Skripte, die das Projekt erzeugen, inklusive eines einfachen Grid-Routers. `build.sh` baut alles neu |

## Eckdaten

- Platine: 194 × 100 mm, 2 Lagen, 4× M3-Befestigungsloch
- 8 Ausgänge, je 3-polig (Phoenix MSTB 5,08 steckbar): **Pin 1 = +12 V (abgesichert), Pin 2 = DATA (5 V), Pin 3 = GND**
- Pro Port eine ATO-Flachsicherung (5 A) und eine grüne „OK“-LED. Die LED leuchtet, solange die Sicherung intakt ist
- Pegelwandler 74HCT245 (3,3 V → 5 V) mit 10-kΩ-Pull-downs an allen Eingängen, damit die Pixel beim Booten nicht flackern. 33-Ω-Serienwiderstände in jeder Datenleitung
- +12 V läuft als breite Kupferfläche auf der Oberseite, GND als Fläche auf beiden Lagen. Einspeiseklemme und Port-GND sind voll angebunden (ohne Wärmefallen), an der GND-Klemme sitzen zusätzliche Vias
- 5 V über einen 7805-kompatiblen Schaltregler (R-78E5.0-1.0)

### USB-C zum Programmieren

- CH340C (USB-Seriell, läuft mit 3,3 V vom Modul) an UART0
- Auto-Reset über DTR/RTS mit 2× MMBT3904: Arduino, PlatformIO, esptool und der WLED-Web-Installer flashen ohne Tastendrücken. BOOT und RESET bleiben als Fallback
- Die Transistoren sitzen direkt am IO0-Pin. IO0 ist beim WT32-ETH01 auch der 50-MHz-Takteingang für Ethernet; die IO0-Leitung ist insgesamt etwa 17 mm lang
- Stromversorgung: Das Modul bekommt 5 V über zwei Schottky-Dioden (SS14), entweder vom Regler oder von USB. Der **74HCT245 hängt nur am Regler**. Bei reinem USB-Betrieb (ohne 12 V) laufen ESP und CH340C, die Ports geben aber nichts aus. So werden angeschlossene Strips nicht über die Datenleitungen aus USB mitversorgt
- 1 µF an EN (stabilerer Start, zuverlässigerer Auto-Reset), 4,7 µF an VBUS, 22 µF an +5 V

## GPIO-Zuordnung (für WLED / ESPixelStick)

| Port | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GPIO | 15 | 14 | 12 | 4 | 2 | 5 | 33 | 32 |

In WLED unter *Ethernet Type* „WT32-ETH01“ wählen und die 8 Ausgänge mit den GPIOs oben anlegen. Die Reihenfolge ist so gewählt, dass die Leiterbahnen kreuzungsfrei laufen.

## Bestellung bei JLCPCB

Alle vier Platinen (Basis, V1, V4, V5) sind auf die JLCPCB-Regeln für 2 Lagen mit 2 oz Kupfer ausgelegt. Die Regeln sind auch im KiCad-Projekt hinterlegt, damit der DRC in KiCad dagegen prüft:

| Regel (JLCPCB, 2 oz) | Platine |
|---|---|
| Leiterbahn / Abstand ≥ 0,2 mm | kleinste Leiterbahn 0,2 mm, kleinster Abstand 0,2 mm (USB-C) |
| Restring ≥ 0,2 mm | Vias 0,7/0,3 mm und 0,8/0,4 mm, alle THT-Pads ≥ 0,2 mm |
| Bohrung ≥ 0,3 mm, Loch–Loch ≥ 0,5 mm | erfüllt |
| Kupfer–Rand ≥ 0,3 mm | erfüllt |
| Druck-Strichstärke ≥ 0,153 mm | 0,16 mm |

**Bestelloptionen im JLCPCB-Formular:**

- Gerber: `fab/PixelCtl8_Gerber_JLCPCB.zip` (bzw. aus dem Variantenordner)
- Layers 2, Thickness 1.6 mm, **Outer Copper Weight 2 oz**
- Surface Finish: HASL (lead free)
- Solder Mask: Black (wie das Vorbild) oder Green; Silkscreen: White
- Mark on PCB: **Order Number (Specify Position)**. Auf der Unterseite steht dafür der Platzhalter `JLCJLCJLCJLC`, so landet die Bestellnummer nicht sichtbar auf der Oberseite
- Bei schwarzem Lack entfällt der Lackstreifen zwischen den USB-C-Pads (Abstand 0,2 mm, JLCPCB braucht bei Nicht-Grün 0,254 mm). Das ist bei dieser Buchse üblich und unkritisch

**SMD-Bestückung bei JLCPCB (optional):**

- `fab/JLCPCB_BOM.csv` und `fab/JLCPCB_CPL.csv` enthalten nur die SMD-Teile im JLC-Format. THT-Teile lötest du selbst
- Die Spalte „LCSC Part #“ ist leer: Die Teile im JLCPCB-Teilekatalog auswählen und die Nummern eintragen (oder im Bestellformular zuordnen)
- Nach dem Hochladen die Bauteildrehung in der JLC-Vorschau prüfen, besonders bei USB-C, CH340C, SOT-23 und den Dioden. Je nach Katalogteil weicht die Nullrichtung manchmal ab

## Hinweise zum Aufbau

- Das WT32-ETH01 sitzt auf 2× Buchsenleiste 1×13. Die RJ45-Buchse zeigt zur linken Platinenkante, die Antenne Richtung 74HCT245. Unter dem Antennen-Ende ist keine Kupferfläche
- Unbedingt **74HCT245** verwenden (nicht 74HC245)
- Das Widerstandsnetzwerk RN1 (SIP-9) hat einen gemeinsamen Pin (Pin 1, Markierung) an GND
- Programmieren: USB-C anstecken, 12 V muss nicht anliegen. Klappt der Auto-Reset nicht, BOOT halten und RESET kurz drücken
- **Kein Verpolungsschutz und kein Überspannungs-/ESD-Schutz** (wie beim Original). Beim Anklemmen auf +12 V / GND achten, eine Verpolung zerstört Regler und Elkos. Die Zuleitung vom Netzteil zusätzlich absichern; die Einzelports sind durch die 5-A-Sicherungen geschützt
- Regler: Das Footprint ist das der R-78E-0.5-Bauform (gleiche Pinbelegung und gleiches Raster). Bei einem anderen pinkompatiblen 1-A-Typ das Gehäusemaß prüfen

## Prüfstatus

- Die Netzliste aus dem Schaltplan stimmt 1:1 mit der Platine überein
- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler. Übrig sind:
  - Hinweise auf Bibliothekspfade, die nur in der Erzeugungsumgebung fehlen,
  - ein paar Bestückungsdruck-Überlappungen,
  - einige GND-Pads mit nur einem Wärmefallen-Steg („starved thermal“). Elektrisch sind sie verbunden; KiCad stuft das trotzdem als Fehler ein
- Unabhängiger Review: keine kritischen Fehler. Die Pinbelegungen von WT32-ETH01, 74HCT245, CH340C, USB-C, Auto-Reset und Transistoren sowie alle Polaritäten wurden bestätigt. Die gefundenen Punkte (unter anderem GND-Anbindung der Einspeisung, Pull-downs, Kondensatoren, Versorgung des 245, Leitung unter dem USB-Gehäuse) sind in rev 1.2 umgesetzt
- Vor der Bestellung: Projekt in KiCad öffnen, Zonen neu füllen (Taste B) und den DRC laufen lassen
