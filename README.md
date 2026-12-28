**Deutsch** | [English](README.en.md)

# Pixel Control 8: Pixel-Controller und Einspeiseplatinen

Eigene Platinen für große LED-Pixel-Installationen mit WLED, FPP und xLights. Jede Platine hat einen eigenen Ordner mit KiCad-Projekt, Fertigungsdaten, Stückliste und README.

**Stand: am Rechner geprüft, noch nicht gebaut und nicht elektrisch getestet.**

![V5](3d/renders/V5_schraeg.png)

## Controller (8 Ports, WT32-ETH01, USB-C)

| Ordner | Spannung | Schutz | Besonderheit |
|---|---|---|---|
| [Basis](Basis/README.md) | 12 V | Sicherung je Port | einfachste Version, ohne Verpolungsschutz |
| [V1_Sicherung_TVS](V1_Sicherung_TVS/README.md) | 12 V | + Hauptsicherung 30 A und TVS-Diode | einfach und billig, nach Verpolung Sicherung tauschen |
| [V4_Ideal-Diode](V4_Ideal-Diode/README.md) | 12 V | + ideale Diode LM74700 | kein Verschleiß bei Verpolung, ca. 1 W Verlust bei 40 A |
| [V5_5V-oder-12V](V5_5V-oder-12V/README.md) | 5 V oder 12 V, per Steckbrücke | + LM74800 je Einspeisung, auch gegen zu hohe Spannung | 2 × 20 A, OLED, Menütaste, eigene [Firmware](V5_5V-oder-12V/firmware/README.md) |

## Einspeiseplatinen (Power Injection)

| Ordner | Aufgabe |
|---|---|
| [PixelPower10](PixelPower10/README.md) | ein Netzteil auf 10 einzeln abgesicherte Ausgänge |
| [PixelPower4](PixelPower4/README.md) | Injektor mitten im Strang: 4 Kanäle, Daten und GND laufen durch, Plus wird neu eingespeist |

## Gemeinsame Dateien

| Ordner/Datei | Was |
|---|---|
| `PixelCtl8_Stuecklisten.xlsx` | alle Stücklisten als Excel, ein Blatt je Platine, mit Mengenrechner |
| `3d/` | Standbilder (`renders/`) und interaktiver 3D-Viewer (`viewer/`) |
| `generator/` | Python-Skripte, die alle Platinen erzeugen, z. B. `VARIANT=V5 OUT=out_V5 generator/build.sh` |

In jedem Platinenordner liegt das KiCad-Projekt in einem Unterordner. Die Fertigungsdaten stehen in `fab/`: Gerber-ZIP, Stückliste, Schaltplan und Bestückungsplan als PDF, Vorschaubilder und DRC-Bericht. Bei den Controllern kommen `JLCPCB_BOM.csv` und `JLCPCB_CPL.csv` für die SMD-Bestückung dazu.

## 3D-Ansicht

- Standbilder aller Platinen (schräg und von oben): `3d/renders/`
- Interaktiver Viewer: `3d/viewer/index.html`. Er lädt three.js vom CDN und seine Daten per `fetch`, muss also über einen Webserver geöffnet werden (z. B. `python3 -m http.server` im Ordner `3d/viewer` oder GitHub Pages), nicht per Doppelklick
- Bauteile: Original-KiCad-3D-Modelle. Vereinfacht nachgebaut sind WT32-ETH01, ATO-Sicherungshalter, Einspeiseklemme und USB-C-Buchse, weil die KiCad-Bibliothek für diese kein Modell hat

## GPIO-Zuordnung (für WLED / ESPixelStick)

| Port | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GPIO | 15 | 14 | 12 | 4 | 2 | 5 | 33 | 32 |

In WLED unter *Ethernet Type* „WT32-ETH01“ wählen und die 8 Ausgänge mit den GPIOs oben anlegen. Die Reihenfolge ist so gewählt, dass die Leiterbahnen kreuzungsfrei laufen.

## Bestellung bei JLCPCB

Alle Platinen sind auf die JLCPCB-Regeln für 2 Lagen mit 2 oz Kupfer ausgelegt. Die Regeln sind auch im KiCad-Projekt hinterlegt, damit der DRC in KiCad dagegen prüft:

| Regel (JLCPCB, 2 oz) | Platine |
|---|---|
| Leiterbahn / Abstand ≥ 0,2 mm | kleinste Leiterbahn 0,2 mm, kleinster Abstand 0,2 mm (USB-C) |
| Restring ≥ 0,2 mm | Vias 0,7/0,3 mm und 0,8/0,4 mm, alle THT-Pads ≥ 0,2 mm |
| Bohrung ≥ 0,3 mm, Loch–Loch ≥ 0,5 mm | erfüllt |
| Kupfer–Rand ≥ 0,3 mm | erfüllt |
| Druck-Strichstärke ≥ 0,153 mm | 0,16 mm |

**Bestelloptionen im JLCPCB-Formular:**

- Gerber: die ZIP-Datei `…_Gerber_JLCPCB.zip` aus dem Ordner `fab/` der gewünschten Platine
- Layers 2, Thickness 1.6 mm, **Outer Copper Weight 2 oz**
- Surface Finish: HASL (lead free)
- Solder Mask: Black (wie das Vorbild) oder Green; Silkscreen: White
- Mark on PCB: **Order Number (Specify Position)**. Auf der Unterseite steht dafür der Platzhalter `JLCJLCJLCJLC`, so landet die Bestellnummer nicht sichtbar auf der Oberseite
- Bei schwarzem Lack entfällt der Lackstreifen zwischen den USB-C-Pads (Abstand 0,2 mm, JLCPCB braucht bei Nicht-Grün 0,254 mm). Das ist bei dieser Buchse üblich und unkritisch

**SMD-Bestückung bei JLCPCB (optional):**

- `fab/JLCPCB_BOM.csv` und `fab/JLCPCB_CPL.csv` enthalten nur die SMD-Teile im JLC-Format. THT-Teile lötest du selbst
- Die Spalte „LCSC Part #“ ist leer: Die Teile im JLCPCB-Teilekatalog auswählen und die Nummern eintragen (oder im Bestellformular zuordnen)
- Nach dem Hochladen die Bauteildrehung in der JLC-Vorschau prüfen, besonders bei USB-C, CH340C, SOT-23 und den Dioden. Je nach Katalogteil weicht die Nullrichtung manchmal ab
