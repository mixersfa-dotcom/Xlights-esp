# PixelCtl8: 8-Port-12-V-Pixel-Controller (WT32-ETH01)

Eigener Nachbau des Controllers aus dem Foto (rev 1.1 mit USB-C): gleiche Funktion, eigenes Layout, ohne fremdes Logo und fremde Beschriftung.

## Inhalt

| Ordner/Datei | Was |
|---|---|
| `PixelCtl8/` | KiCad-Projekt (Schaltplan, Platine, eigene Bibliothek für das WT32-ETH01). Getestet mit KiCad 7, lässt sich auch in 8/9 öffnen |
| `fab/PixelCtl8_Gerber_JLCPCB.zip` | Fertigungsdaten (Gerber + Bohrdaten), direkt bei JLCPCB/PCBWay hochladbar |
| `fab/PixelCtl8_BOM.csv` | Stückliste (Semikolon-getrennt) |
| `fab/*.pdf`, `fab/Vorschau_*.png` | Schaltplan, Bestückungsplan, Vorschaubilder |
| `generator/` | Python-Skripte, die das Projekt erzeugt haben (zum Nachvollziehen/Ändern) |

## Eckdaten

- Platine: 194 × 100 mm, 2 Lagen, 4× M3-Befestigungsloch
- **Bestellung: 2 oz Kupfer (70 µm) empfohlen**, 1,6 mm FR4
- Einspeisung 12 V über die Hochstrom-Klemme (RM 10 mm). +12 V läuft als breite Kupferfläche auf der Oberseite zu den Sicherungen, GND als Fläche auf beiden Lagen
- 8 Ausgänge, je 3-polig (Phoenix MSTB 5,08 steckbar): **Pin 1 = +12 V (abgesichert), Pin 2 = DATA (5 V), Pin 3 = GND**
- Pro Port eine ATO-Flachsicherung (5 A) und eine grüne „OK“-LED. Die LED leuchtet, solange die Sicherung intakt ist
- Pegelwandler 74HCT245 (3,3 V → 5 V), 33-Ω-Serienwiderstände in jeder Datenleitung
- 5 V für ESP und 245 über einen 7805-kompatiblen Schaltregler (R-78E5.0-1.0)
- **USB-C zum Programmieren:** CH340C (USB-Seriell, 3,3 V) an UART0, Auto-Reset über DTR/RTS (2× MMBT3904). Arduino, PlatformIO, esptool und der WLED-Web-Installer flashen ohne Tastendrücken
- 5 V kommt wahlweise vom Regler (12 V) oder von USB. Beide Quellen sind über Schottky-Dioden (SS14) ODER-verknüpft, sodass sich USB-5 V und Regler-5 V nicht gegenseitig speisen. Nur über USB laufen ESP und Pegelwandler, die LED-Ports bleiben ohne 12 V aus
- BOOT- und RESET-Taster (manueller Fallback), Erweiterungs-Header (3V3, GND, IO17, IO36, IO39)

## GPIO-Zuordnung (für WLED / ESPixelStick)

| Port | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GPIO | 15 | 14 | 12 | 4 | 2 | 5 | 33 | 32 |

In WLED unter *Ethernet Type* „WT32-ETH01“ wählen und die 8 Ausgänge mit den GPIOs oben anlegen. Die Reihenfolge ist so gewählt, dass die Leiterbahnen kreuzungsfrei laufen.

## Hinweise zum Aufbau

- Das WT32-ETH01 sitzt auf 2× Buchsenleiste 1×13. Die RJ45-Buchse zeigt zur linken Platinenkante, die Antenne Richtung 74HCT245. Unter dem Antennen-Ende ist keine Kupferfläche
- Unbedingt **74HCT245** verwenden (nicht 74HC245), sonst erkennt er die 3,3-V-Pegel nicht sicher
- Programmieren: USB-C-Kabel anstecken (12 V muss nicht anliegen), Flashen startet automatisch. Klappt der Auto-Reset nicht, BOOT halten und RESET kurz drücken
- Die Auto-Reset-Transistoren sitzen direkt am IO0-Pin. IO0 ist beim WT32-ETH01 auch der 50-MHz-Takteingang für Ethernet, deshalb muss diese Leitung kurz bleiben
- Der USB-Block ist SMD (USB-C-Buchse mit 0,5 mm Raster, SOIC-16, SOT-23, 0805). Mit feiner Spitze und Flussmittel lötbar, sonst bei JLCPCB bestücken lassen
- Gesamtstrom: Engstelle sind Klemme und Kupfer. Die Versorgung im Netzteil-Zweig zusätzlich absichern. Die Einzelports sind durch die 5-A-Sicherungen geschützt
- Kein Verpolungsschutz (wie beim Original). Beim Anklemmen auf +12 V / GND achten

## Prüfstatus

- Die Netzliste aus dem Schaltplan stimmt 1:1 mit der Platine überein
- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler. Übrig sind nur Hinweise: Bibliothekspfade, die auf deinem PC aufgelöst werden, eng gesetzte Pin-Beschriftung am Modul und einige reduzierte Wärmefallen-Stege an GND-Pads
- Nicht gebaut und nicht elektrisch getestet. Vor der Bestellung bitte einmal in KiCad öffnen, Zonen neu füllen (Taste B) und den DRC laufen lassen
