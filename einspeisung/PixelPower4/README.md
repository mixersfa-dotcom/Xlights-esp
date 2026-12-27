**Deutsch** | [English](README.en.md)

# PixelPower4 – Injektor für 4 Kanäle mit durchgeschleiftem Datenkanal

Wird mitten in bis zu vier Pixelstränge gesetzt. Daten und GND laufen je Kanal vom Eingang zum Ausgang durch, Plus wird am Ausgang neu und einzeln abgesichert eingespeist. Alle Bauteile sind bedrahtet und von Hand lötbar.

**Stand: rev 1.0. Am Rechner geprüft, noch nicht gebaut und nicht elektrisch getestet.**

![PixelPower4](../../3d/renders/PixelPower4_schraeg.png)

- Platine 128 × 64 mm, 2 Lagen, **2 oz Kupfer**, 4× M3
- **5 V oder 12 V** mit denselben Bauteilen, immer nur eine Spannung je Platine. Spannung auf der Platine ankreuzen.
- Höchstens **5 A Dauerstrom je Kanal, 20 A gesamt**. Sicherungen: 7,5 A je Kanal, 25 A am Eingang
- Grüne LED je Kanal: leuchtet, solange die Sicherung intakt ist

## Anschluss je Kanal

```
Strang davor ── +    ──► IN  +     (endet hier, nicht verbunden)
Strang davor ── DATA ──► IN  D ═════════► OUT D ──► Strang danach
Strang davor ── GND  ──► IN  − ═════════► OUT − ──► Strang danach
Netzteil ── 25 A ──────── 7,5 A ────────► OUT + ──► Strang danach
```

- **IN und OUT nicht vertauschen.** Nur bei IN ist Plus aufgetrennt. Am OUT würden sonst zwei Netzteile verbunden.
- Die Reihenfolge der Pins ist an beiden Steckern gleich: + / D / −.
- Die Platine verstärkt das Datensignal nicht. Das macht jeder Pixel selbst. Die Leitung vom letzten Pixel vor IN bis zum ersten Pixel nach OUT kurz halten.
- Die Netzteilspannung muss zu den Pixeln und zum Rest des Strangs passen.

Richtwerte bei 80 % Weiß und angenommenen 48 mA je Pixel: bei 12 V etwa alle 100 Pixel einspeisen (4,8 A), bei 5 V etwa alle 50 Pixel (2,4 A).

## Schutz

- Verpolung: D1 leitet und löst F1 aus. Danach F1 und D1 prüfen. Strombegrenzte Netzteile takten unter Umständen nur, ohne dass F1 auslöst.
- D1 begrenzt nur kurze Spannungsspitzen. **5-V-Pixel sind nicht gegen 12 V geschützt.**

## Prüfstatus

- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler, nur Bibliothekshinweise (`fab/DRC_Report.txt`)
- `generator/verify_pwr4.py`: 35 Schaltungsregeln erfüllt
- Neu erzeugen: `VARIANT=PWR4 generator/build_pwr.sh`
- Bestellung: wie in der [Haupt-README](../../README.md), Gerber aus `fab/PixelPower4_Gerber_JLCPCB.zip`
