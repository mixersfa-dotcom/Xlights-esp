[Deutsch](README.md) | **English**

# PixelPower4 – 4-channel injector with data loop-through

Placed in the middle of up to four pixel strings. For each channel, data and GND run through from input to output, while the positive line is fed in fresh at the output with its own fuse. All parts are through-hole and can be soldered by hand.

**Status: rev 1.0. Checked by software, not built yet and not electrically tested.**

![PixelPower4](../../3d/renders/PixelPower4_schraeg.png)

- Board 128 × 64 mm, 2 layers, **2 oz copper**, 4× M3
- **5 V or 12 V** with the same parts, always a single voltage per board. Tick the voltage on the board.
- At most **5 A continuous per channel, 20 A in total**. Fuses: 7.5 A per channel, 25 A at the input
- Green LED per channel: lit as long as the fuse is intact

## Connection per channel

```
Previous string ── +    ──► IN  +     (ends here, not connected)
Previous string ── DATA ──► IN  D ═════════► OUT D ──► next string
Previous string ── GND  ──► IN  − ═════════► OUT − ──► next string
Power supply ── 25 A ──────── 7.5 A ───────► OUT + ──► next string
```

- **Do not swap IN and OUT.** The positive line is only cut at IN. At OUT, two power supplies would otherwise be joined.
- The pin order is the same on both plugs: + / D / −.
- The board does not amplify the data signal. Every pixel does that itself. Keep the cable from the last pixel before IN to the first pixel after OUT short.
- The supply voltage must match the pixels and the rest of the string.

Guide values at 80 % white and an assumed 48 mA per pixel: inject about every 100 pixels at 12 V (4.8 A) and about every 50 pixels at 5 V (2.4 A).

## Protection

- Reverse polarity: D1 conducts and blows F1. Check F1 and D1 afterwards. Current-limited supplies may only cycle without blowing F1.
- D1 only limits short voltage spikes. **5 V pixels are not protected against 12 V.**

## Verification status

- DRC: 0 unconnected items, no clearance or short-circuit errors, library notes only (`fab/DRC_Report.txt`)
- `generator/verify_pwr4.py`: 35 circuit rules met
- Regenerate: `VARIANT=PWR4 generator/build_pwr.sh`
- Ordering: as in the [main README](../../README.en.md), Gerbers from `fab/PixelPower4_Gerber_JLCPCB.zip`
