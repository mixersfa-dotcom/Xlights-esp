[Deutsch](README.md) | **English**

# PixelCtl8 – variant V4: reverse polarity protection with ideal diode (LM74700-Q1)

Based on rev 1.2 (USB-C, review corrections), designed for JLCPCB with 2 oz copper. Only the power input is changed. For order options see the [main README](../../README.en.md).

## Principle

```
J1 (+) ── +12V_IN ──[ Q3 ‖ Q4  N-FET, source to IN, drain to +12V ]── +12V ──┬── ports, regulator, ...
              │                     │ gate                                │
              └── U5 LM74700-Q1 ────┘ (ANODE=IN, CATHODE=+12V, EN=IN)    D13 SMCJ15A
                    C8 100nF at VCAP                                      │
J1 (−) ───────────────────────────────────────────────────────────────────┴── GND
```

- **Correct polarity:** U5 pumps the gate above the source and turns both FETs fully on. Loss at 40 A: with 2× approx. 1.3 mΩ in parallel about 1 W, i.e. around 0.5 W per FET.
- **Reverse polarity:** U5 keeps the FETs off, the body diodes block as well. Practically no current flows, nothing breaks, no fuse needs replacing.
- In addition U5 blocks reverse current from the board into the power supply, e.g. when the input voltage dips briefly.
- D13 at the output clamps overvoltage spikes. With reverse polarity it is not stressed because the FETs block.

## Important

- U5 is SMD (SOT-23-6, 0.95 mm pitch). Q3/Q4 are TO-220 standing and need no heatsink up to 40 A.
- FETs: 40 V, Rds(on) ≤ 2 mΩ, gate threshold matching the LM74700 gate driver (standard FETs work). IRFB7430 is an example; equivalent types work too.
- The FET drains go via a copper pour on the bottom side and a grid of 0.8/0.4 mm vias to the 12 V pour on top.
- Total current: not limited by the FETs. The bottlenecks remain terminal and copper, hence 2 oz recommended. Fusing the feed remains sensible.

## Position on the PCB

The power terminal J1 sits at the top right. To the left Q3/Q4 stand side by side, above them U5 with C8, and D13 sits at the bottom at the 12 V pour.

## Review status

- DRC: 0 unconnected items, no clearance or short-circuit errors (see `fab/DRC_Report.txt`)
- Schematic and PCB generated from the same source
- This variant has not been independently reviewed and not built
