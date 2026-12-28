**Deutsch** | [English](README.en.md)

# PixelCtl8 – Basis: 8-Port-12-V-Pixel-Controller (WT32-ETH01, USB-C)

Eigener Nachbau eines 8-Port-Pixel-Controllers nach Foto: gleiche Funktion, eigenes Layout, ohne fremdes Logo und fremde Beschriftung. Für WLED, ESPixelStick und xLights.

**Stand: rev 1.2, ausgelegt für JLCPCB mit 2 oz Kupfer.** Unabhängig geprüft, aber noch nicht gebaut und nicht elektrisch getestet.

![Basis schräg](../3d/renders/Basis_schraeg.png)

## Dateien

- `PixelCtl8/`: KiCad-Projekt (erstellt mit KiCad 7, lässt sich auch in 8/9 öffnen)
- `fab/`: Fertigungsdaten, Stücklisten, PDFs, Vorschaubilder, DRC-Bericht
- Bestelloptionen: siehe [Haupt-README](../README.md)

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
