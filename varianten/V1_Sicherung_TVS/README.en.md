[Deutsch](README.md) | **English**

# PixelCtl8 – variant V1: reverse polarity protection with main fuse + TVS

Based on rev 1.2 (USB-C, review corrections), designed for JLCPCB with 2 oz copper. Only the power input is changed. For order options see the [main README](../../README.en.md).

## Principle

```
J1 (+) ── F9 main fuse 30A ──┬── +12V (ports, regulator, ...)
                             │
                         D13 SMCJ15A (cathode to +12V)
                             │
J1 (−) ──────────────────────┴── GND
```

- **Correct polarity:** D13 blocks. Up to about 15 V nothing happens; above that D13 clamps voltage spikes (overvoltage protection).
- **Reverse polarity:** D13 conducts in the forward direction and short-circuits the supply. F9 blows before regulator, electrolytics, ESP and strips see reversed voltage.
- In normal operation there is no significant loss, only the resistance of the fuse.

## Important

- **Total current limited to 30 A** by F9. Use an ATO holder rated ≥ 30 A and check this in the holder's datasheet.
- Replace F9 after reverse polarity. Then also check D13: if it has failed short (short circuit between +12V and GND), it must be replaced.
- Power supplies with hiccup current limiting may not blow the fuse but cycle instead. This is not critical for the circuit; the power supply then indicates a short circuit.
- Protected: everything behind F9, i.e. regulator, electrolytics, electronics and all 8 ports.

## Position on the PCB

The power terminal J1 now sits at the top right. F9 stands vertically to the left of it, D13 below at the 12 V pour. +12V_IN (before the fuse) is a separate copper pour on both layers.

## Review status

- DRC: 0 unconnected items, no clearance or short-circuit errors (see `fab/DRC_Report.txt`)
- Schematic and PCB generated from the same source
- This variant has not been independently reviewed and not built
