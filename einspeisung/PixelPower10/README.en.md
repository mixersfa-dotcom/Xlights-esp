[Deutsch](README.md) | **English**

# PixelPower10 – power injection board

Splits one power supply into 10 individually fused outputs to feed long pixel strings along the way. Positive and GND only, no data line. All parts are through-hole and can be soldered by hand.

**Status: rev 1.0. Checked by software, not built yet and not electrically tested.**

- Board 150 × 98 mm, 2 layers, **2 oz copper**, 4× M3
- Input: screw terminal, 30 A main fuse
- At most **24 A continuous in total and 5 A per output**
- Green LED per output: lit as long as the fuse is intact

## Assembly: 5 V or 12 V

| Part | 12 V | 5 V |
|---|---|---|
| D1 (band to +V) | 1.5KE18A | 1.5KE6.8A |
| R1, R11–R20 | 2.2 kΩ | 1 kΩ |
| F11–F20 | 7.5 A | 5 A |

Then tick the matching "5V" or "12V" box on the board. A board always belongs to **one** voltage. Key the plugs differently for 5 V and 12 V.

## Connecting a string (500 pixels, 80 % white, 48 mA per pixel assumed)

| | 12 V | 5 V |
|---|---|---|
| Fed by the controller | first 100 pixels | first 50 pixels |
| Then inject every | 100 pixels | 50 pixels |
| Outputs used | 4 at 4.8 A each | 9 at 2.4 A each |
| Total current | 19.2 A | 21.6 A |

```
Controller ─ DATA ───────────────────────────────── continuous ──►
Controller ─ GND ────────●───────────●───────────●─ continuous ──►
Controller ─ +V ── 100 px ╳ ── 100 px ╳ ── 100 px ╳ ── …
                          └ OUT 1     └ OUT 2     └ OUT 3
```

- **Cut the positive line** at every ╳: each output feeds only its own section. Do not connect outputs in parallel and never join the positive lines of two power supplies.
- **Connect GND everywhere**, including the controller's GND.
- Cable: 1.5 mm² for 7.5 A. Feed from the power supply 6 mm², kept short. Calculate the voltage drop for long runs.

## Protection

- Reverse polarity: D1 conducts and blows F1. Check F1 and D1 afterwards. Current-limited supplies may only cycle without blowing F1.
- D1 only limits short voltage spikes. **It does not protect a 5 V assembly against permanent 12 V.**

## Verification status

- DRC: 0 unconnected items, no clearance or short-circuit errors, library notes only (`fab/DRC_Report.txt`)
- `generator/verify_pwr.py`: 47 circuit rules met
- Regenerate: `generator/build_pwr.sh`
- Ordering: as in the [main README](../../README.en.md), Gerbers from `fab/PixelPower10_Gerber_JLCPCB.zip`
