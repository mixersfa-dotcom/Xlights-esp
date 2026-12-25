**Deutsch** | [English](README.en.md)

# PixelCtl8 – Variante V4: Verpolungsschutz mit Ideal-Diode (LM74700-Q1)

Basiert auf rev 1.2 (USB-C, Review-Korrekturen), ausgelegt für JLCPCB mit 2 oz Kupfer. Geändert ist nur die Einspeisung. Bestelloptionen siehe Haupt-README.

## Prinzip

```
J1 (+) ── +12V_IN ──[ Q3 ‖ Q4  N-FET, Source an IN, Drain an +12V ]── +12V ──┬── Ports, Regler, ...
              │                     │ Gate                                │
              └── U5 LM74700-Q1 ────┘ (ANODE=IN, CATHODE=+12V, EN=IN)    D13 SMCJ15A
                    C8 100nF an VCAP                                      │
J1 (−) ───────────────────────────────────────────────────────────────────┴── GND
```

- **Richtig gepolt:** U5 pumpt das Gate über die Source und schaltet beide FETs voll ein. Verlust bei 40 A: mit 2× ca. 1,3 mΩ parallel etwa 1 W, also rund 0,5 W pro FET.
- **Verpolt:** U5 hält die FETs gesperrt, die Body-Dioden sperren ebenfalls. Es fließt praktisch kein Strom, nichts geht kaputt, keine Sicherung muss getauscht werden.
- Zusätzlich sperrt U5 Rückstrom von der Platine ins Netzteil, z. B. wenn die Eingangsspannung kurz einbricht.
- D13 am Ausgang begrenzt Überspannungsspitzen. Bei Verpolung bekommt sie nichts ab, weil die FETs sperren.

## Wichtig

- U5 ist SMD (SOT-23-6, 0,95-mm-Raster). Q3/Q4 sind TO-220 stehend und brauchen bei bis zu 40 A keinen Kühlkörper.
- FETs: 40 V, Rds(on) ≤ 2 mΩ, Gate-Schwelle passend zum Gate-Treiber des LM74700 (Standard-FETs funktionieren). IRFB7430 ist ein Beispiel, gleichwertige Typen gehen auch.
- Die Drains der FETs gehen über eine Kupferfläche auf der Unterseite und ein Raster aus 0,8/0,4-mm-Vias auf die 12-V-Fläche oben.
- Gesamtstrom: durch die FETs nicht begrenzt. Die Engstellen bleiben Klemme und Kupfer, deshalb 2 oz empfohlen. Eine Absicherung der Zuleitung bleibt sinnvoll.

## Lage auf der Platine

Die Einspeiseklemme J1 sitzt oben rechts. Links daneben stehen Q3/Q4 nebeneinander, darüber U5 mit C8, und D13 sitzt unten an der 12-V-Fläche.

## Prüfstatus

- DRC: 0 offene Verbindungen, keine Abstands- oder Kurzschlussfehler (siehe `fab/DRC_Report.txt`)
- Schaltplan und Platine aus derselben Quelle erzeugt
- Diese Variante ist nicht unabhängig geprüft und nicht gebaut
