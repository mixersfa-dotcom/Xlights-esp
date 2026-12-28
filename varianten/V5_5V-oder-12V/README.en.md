[Deutsch](README.md) | **English**

# PixelCtl8 (Pixel Control 8) – variant V5: 5 V or 12 V selectable

The whole board runs on either 5 V or 12 V. Two jumpers select the voltage, the assembly is always the same. Based on rev 1.2, designed for JLCPCB with 2 oz copper. For order options see the [main README](../../README.en.md).

**Status: rev 2.2-V5. Checked by software, not built yet and not electrically tested.**

## Selecting the voltage (J5)

| | 5 V | 12 V |
|---|---|---|
| Jumpers on J5 | **both open** | **both set** (pair 1–2 and pair 3–4) |
| Overvoltage cut-off | approx. 6.2 V (6.0–6.4 V) | approx. 14.7 V (14.3–15.2 V) |
| Switches back on below | approx. 5.7 V | approx. 13.5 V |

- Without jumpers the board is set to 5 V. If 12 V is applied then, it stays off and nothing is damaged.
- **With the jumpers set, 5 V pixels are not protected against 12 V.** Change jumpers only with power removed and tick the selected voltage on the board.

## Two inputs, same voltage

| | DC IN A | DC IN B |
|---|---|---|
| Terminal | J1, left edge (+ at the top) | J2, top edge (+ on the left) |
| Feeds | ports 1–4 | ports 5–8 |
| Main fuse | F9, 25 A | F10, 25 A |
| Continuous current | 20 A | 20 A |

Both terminals get **the same voltage**, from one shared supply or from two. The positive sides are not connected on the board, GND is shared. At most 5 A continuous per port; inject power into longer strings, see [PixelPower10](../../einspeisung/PixelPower10/README.en.md).

Board: 194 × 125 mm, 2 layers, 4× M3.

![V5 angled view](../../3d/renders/V5_schraeg.png)

## Display, button and voltage measurement (new in rev 2.2)

- **J6:** socket for a 128×64 I2C OLED, pin order **GND – VCC – SCL – SDA**. Check the module before plugging it in; swapped GND and VCC destroys it.
- **SW3 (MENU):** changes the page, a long press changes the language
- **Voltage measurement** for both inputs via IO36 and IO39
- **J3** carries 3.3 V, GND, SDA, SCL and the button (IO35), for example for a display in the enclosure lid
- The display does not use any of the 8 ports. It needs the firmware from [firmware/](../../firmware/README.en.md); with standard WLED it stays dark.

## Protection (per input)

```
Terminal (+) ── 25 A ──┬──[ Q3 ]── MID ──[ Q4 ]──┬── 4 ports, 7.5 A each
                       │    └─ U5 LM74800 ──┘    │
                  SMCJ24CA  (threshold via J5)  SMCJ15A + 1000 µF
Terminal (−) ──────────┴─────────────────────────┴── GND
```

- **Reverse polarity:** Q3 (Q5) blocks, no fuse blows.
- **Voltage too high:** Q4 (Q6) switches the ports off.
- **Logic:** supplied from input A or B, one alone is enough.
- **Driver enable:** without input power the data outputs of the related ports are disabled.

## Assembly

- **U5/U6 (LM74800-Q1)** are 3 × 3 mm, best assembled by JLCPCB. According to the datasheet the pad under the IC (RTN) is left open and must not be connected to GND.
- **PS1 (Pololu S13V10F5):** before ordering, check that the module's pin order matches the board (VIN – GND – 5V). It could not be confirmed from a drawing.
- **D18/D19 = SMCJ24CA** (bidirectional), **D13/D14 = SMCJ15A** (cathode to +V).

## First power-up

1. Start without pixels and without the WT32-ETH01, bench supply limited to 0.5 A.
2. J5 open, 5 V to DC IN A: measure the voltage at F1–F4 and 5 V at PS1.
3. Slowly raise to 7 V: the ports must switch off at about 6.2 V.
4. Remove power, set both jumpers, apply 12 V, then raise to 15.5 V. Cut-off at about 14.7 V.
5. Repeat the same on DC IN B.
6. Briefly apply both inputs with reversed polarity: no significant current may flow.
7. Only now plug in the WT32-ETH01 and connect a short test string.

## Verification status

- DRC: 0 unconnected items, no clearance or short-circuit errors (`fab/DRC_Report.txt`). What remains are library notes and 13 notes about GND pads with only one thermal spoke.
- `generator/verify_v5.py`: all 380 pins identical between schematic and board, 93 circuit rules met.
- Pinout, thresholds and capacitor values of the LM74800-Q1 are from TI datasheet SNOSD95.
- Not reviewed by a second person. Build a small batch first.

Regenerate: `VARIANT=V5 OUT=out_V5 generator/build.sh`
