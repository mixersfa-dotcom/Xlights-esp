[Deutsch](README.md) | **English**

# PixelCtl8: 8-port 12 V pixel controller (WT32-ETH01, USB-C)

Own re-design of an 8-port pixel controller based on a photo: same function, own layout, without third-party logo or labelling. For WLED, ESPixelStick and xLights.

**Status: rev 1.2, designed for JLCPCB with 2 oz copper.** Independently reviewed, but not yet built and not electrically tested.

## 3D view

![Base angled](3d/renders/Basis_schraeg.png)

- Still images of all boards (angled and top view): `3d/renders/`
- Interactive viewer: `3d/viewer/index.html`. It loads three.js from a CDN and its data via `fetch`, so it must be opened through a web server (e.g. `python3 -m http.server` in the `3d/viewer` folder or GitHub Pages), not by double-clicking
- Components: original KiCad 3D models. WT32-ETH01, ATO fuse holder, power terminal and USB-C socket are simplified re-creations because the KiCad library has no model for them

## Variants with reverse polarity protection

Besides the base (rev 1.2, without reverse polarity protection) there are three variants. V1 and V4 differ only in the power input (terminal at the top right). V5 is a larger redesign that runs entirely on 5 V or entirely on 12 V, selected by jumpers:

| Folder | Protection | Advantage | Disadvantage |
|---|---|---|---|
| `varianten/V1_Sicherung_TVS/` | Main fuse 30 A + TVS diode across | simple, cheap, no loss, additional overvoltage protection | total current max. 30 A, replace the fuse after reverse polarity |
| `varianten/V4_Ideal-Diode/` | LM74700-Q1 + 2 N-FETs | no wear, approx. 1 W loss at 40 A, also blocks reverse current | more parts, SMD controller |
| `varianten/V5_5V-oder-12V/` | LM74800-Q1 + 2 N-FETs + 25 A per input | 5 V or 12 V by jumper, 2 × 20 A, also protects against excessive voltage | larger (194 × 125 mm), more parts, SMD controller |

Each variant folder contains a complete KiCad project, the manufacturing data and its own README ([V1](varianten/V1_Sicherung_TVS/README.en.md), [V4](varianten/V4_Ideal-Diode/README.en.md), [V5](varianten/V5_5V-oder-12V/README.en.md)). They are generated with `VARIANT=V1 OUT=out_V1 generator/build.sh` (or `V4`).

## Display

V5 from rev 2.2 has a socket for an OLED showing the network address, show status and voltages. The matching WLED firmware is in [firmware/](firmware/README.en.md).

## Power injection

Long strings need power injection. The [PixelPower10](einspeisung/PixelPower10/README.en.md) board does this: one power supply, 10 individually fused outputs, assembled for 5 V or 12 V.

For use in the middle of a string there is the [PixelPower4](einspeisung/PixelPower4/README.en.md) injector: 4 channels, data and GND run through, the positive line is fed in fresh and fused per channel.

## Contents

| Folder/file | What |
|---|---|
| `PixelCtl8/` | KiCad project (schematic, PCB, own library for the WT32-ETH01). Created with KiCad 7, also opens in 8/9 |
| `fab/PixelCtl8_Gerber_JLCPCB.zip` | Manufacturing data (Gerber + drill data) |
| `fab/PixelCtl8_BOM.csv` | Bill of materials (semicolon-separated) |
| `PixelCtl8_Stuecklisten.xlsx` | All BOMs (base, V1, V4, V5) as Excel, one sheet per variant, with quantity calculator for several boards |
| `fab/PixelCtl8_Bestueckung_SMD.csv` | Placement file (positions) of the SMD parts in KiCad format |
| `fab/JLCPCB_BOM.csv`, `fab/JLCPCB_CPL.csv` | SMD BOM and placement file in JLCPCB format |
| `fab/*.pdf`, `fab/Vorschau_*.png`, `fab/DRC_Report.txt` | Schematic, assembly drawing, preview images, DRC report |
| `generator/` | Python scripts that generate the project, including a simple grid router. `build.sh` rebuilds everything |

## Key data

- PCB: 194 × 100 mm, 2 layers, 4× M3 mounting hole
- 8 outputs, each 3-pin (Phoenix MSTB 5.08 pluggable): **pin 1 = +12 V (fused), pin 2 = DATA (5 V), pin 3 = GND**
- Per port one ATO blade fuse (5 A) and a green "OK" LED. The LED is lit as long as the fuse is intact
- Level shifter 74HCT245 (3.3 V → 5 V) with 10 kΩ pull-downs on all inputs so the pixels do not flicker while booting. 33 Ω series resistors in every data line
- +12 V runs as a wide copper pour on the top side, GND as a pour on both layers. Power terminal and port GND are fully connected (without thermal reliefs), with additional vias at the GND terminal
- 5 V via a 7805-compatible switching regulator (R-78E5.0-1.0)

### USB-C for programming

- CH340C (USB serial, runs at 3.3 V from the module) on UART0
- Auto-reset via DTR/RTS with 2× MMBT3904: Arduino, PlatformIO, esptool and the WLED web installer flash without pressing buttons. BOOT and RESET remain as a fallback
- The transistors sit directly at the IO0 pin. On the WT32-ETH01 IO0 is also the 50 MHz clock input for Ethernet; the IO0 trace is about 17 mm long in total
- Power: the module gets 5 V via two Schottky diodes (SS14), either from the regulator or from USB. The **74HCT245 is only powered from the regulator**. With USB only (without 12 V) ESP and CH340C run, but the ports output nothing. This way connected strips are not powered from USB via the data lines
- 1 µF at EN (more stable start, more reliable auto-reset), 4.7 µF at VBUS, 22 µF at +5 V

## GPIO assignment (for WLED / ESPixelStick)

| Port | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GPIO | 15 | 14 | 12 | 4 | 2 | 5 | 33 | 32 |

In WLED select "WT32-ETH01" under *Ethernet Type* and set up the 8 outputs with the GPIOs above. The order is chosen so that the traces run without crossings.

## Ordering at JLCPCB

All four boards (base, V1, V4, V5) are designed to the JLCPCB rules for 2 layers with 2 oz copper. The rules are also stored in the KiCad project so that KiCad's DRC checks against them:

| Rule (JLCPCB, 2 oz) | Board |
|---|---|
| Track / clearance ≥ 0.2 mm | smallest track 0.2 mm, smallest clearance 0.2 mm (USB-C) |
| Annular ring ≥ 0.2 mm | vias 0.7/0.3 mm and 0.8/0.4 mm, all THT pads ≥ 0.2 mm |
| Drill ≥ 0.3 mm, hole–hole ≥ 0.5 mm | met |
| Copper–edge ≥ 0.3 mm | met |
| Silkscreen line width ≥ 0.153 mm | 0.16 mm |

**Order options in the JLCPCB form:**

- Gerber: `fab/PixelCtl8_Gerber_JLCPCB.zip` (or from the variant folder)
- Layers 2, Thickness 1.6 mm, **Outer Copper Weight 2 oz**
- Surface Finish: HASL (lead free)
- Solder Mask: Black (like the original) or Green; Silkscreen: White
- Mark on PCB: **Order Number (Specify Position)**. The placeholder `JLCJLCJLCJLC` is on the bottom side for this, so the order number does not appear visibly on the top
- With black solder mask the mask web between the USB-C pads is omitted (clearance 0.2 mm, JLCPCB needs 0.254 mm for non-green). This is common for this socket and not critical

**SMD assembly at JLCPCB (optional):**

- `fab/JLCPCB_BOM.csv` and `fab/JLCPCB_CPL.csv` contain only the SMD parts in JLC format. You solder the THT parts yourself
- The column "LCSC Part #" is empty: select the parts in the JLCPCB parts catalogue and enter the numbers (or assign them in the order form)
- After uploading, check the part rotation in the JLC preview, especially for USB-C, CH340C, SOT-23 and the diodes. Depending on the catalogue part the zero orientation sometimes differs

## Assembly notes

- The WT32-ETH01 sits on 2× socket strip 1×13. The RJ45 socket points to the left board edge, the antenna towards the 74HCT245. There is no copper pour under the antenna end
- Be sure to use **74HCT245** (not 74HC245)
- The resistor network RN1 (SIP-9) has a common pin (pin 1, marked) to GND
- Programming: plug in USB-C, 12 V does not need to be connected. If auto-reset does not work, hold BOOT and briefly press RESET
- **No reverse polarity protection and no overvoltage/ESD protection** (like the original). Watch +12 V / GND when connecting; reverse polarity destroys regulator and electrolytics. Fuse the feed from the power supply as well; the individual ports are protected by the 5 A fuses
- Regulator: the footprint is that of the R-78E-0.5 package (same pinout and pitch). For another pin-compatible 1 A type check the package dimensions

## Review status

- The netlist from the schematic matches the PCB 1:1
- DRC: 0 unconnected items, no clearance or short-circuit errors. Remaining are:
  - notes about library paths that are only missing in the generating environment,
  - a few silkscreen overlaps,
  - some GND pads with only one thermal spoke ("starved thermal"). They are electrically connected; KiCad still classifies this as an error
- Independent review: no critical errors. The pinouts of WT32-ETH01, 74HCT245, CH340C, USB-C, auto-reset and transistors as well as all polarities were confirmed. The points found (among others GND connection of the power input, pull-downs, capacitors, supply of the 245, trace under the USB housing) are implemented in rev 1.2
- Before ordering: open the project in KiCad, refill zones (key B) and run the DRC
