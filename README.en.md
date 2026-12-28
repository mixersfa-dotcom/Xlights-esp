[Deutsch](README.md) | **English**

# Pixel Control 8: pixel controllers and power injection boards

Custom boards for large LED pixel installations with WLED, FPP and xLights. Every board has its own folder with KiCad project, manufacturing data, bill of materials and README.

**Status: checked by software, not built yet and not electrically tested.**

![V5](3d/renders/V5_schraeg.png)

## Controllers (8 ports, WT32-ETH01, USB-C)

| Folder | Voltage | Protection | Notes |
|---|---|---|---|
| [Basis](Basis/README.en.md) | 12 V | fuse per port | simplest version, no reverse polarity protection |
| [V1_Sicherung_TVS](V1_Sicherung_TVS/README.en.md) | 12 V | + 30 A main fuse and TVS diode | simple and cheap, replace the fuse after reverse polarity |
| [V4_Ideal-Diode](V4_Ideal-Diode/README.en.md) | 12 V | + ideal diode LM74700 | no wear on reverse polarity, approx. 1 W loss at 40 A |
| [V5_5V-oder-12V](V5_5V-oder-12V/README.en.md) | 5 V or 12 V, by jumper | + LM74800 per input, also against excessive voltage | 2 × 20 A, OLED, menu button, own [firmware](V5_5V-oder-12V/firmware/README.en.md) |

## Power injection boards

| Folder | Purpose |
|---|---|
| [PixelPower10](PixelPower10/README.en.md) | one power supply to 10 individually fused outputs |
| [PixelPower4](PixelPower4/README.en.md) | injector in the middle of a string: 4 channels, data and GND run through, the positive line is fed in fresh |

## Shared files

| Folder/file | What |
|---|---|
| `PixelCtl8_Stuecklisten.xlsx` | all bills of materials as Excel, one sheet per board, with quantity calculator |
| `3d/` | still images (`renders/`) and interactive 3D viewer (`viewer/`) |
| `generator/` | Python scripts that generate all boards, e.g. `VARIANT=V5 OUT=out_V5 generator/build.sh` |

In every board folder the KiCad project is in a subfolder. The manufacturing data is in `fab/`: Gerber ZIP, bill of materials, schematic and assembly drawing as PDF, preview images and DRC report. The controllers also have `JLCPCB_BOM.csv` and `JLCPCB_CPL.csv` for SMD assembly.

## 3D view

- Still images of all boards (angled and top view): `3d/renders/`
- Interactive viewer: `3d/viewer/index.html`. It loads three.js from a CDN and its data via `fetch`, so it must be opened through a web server (e.g. `python3 -m http.server` in the `3d/viewer` folder or GitHub Pages), not by double-clicking
- Components: original KiCad 3D models. WT32-ETH01, ATO fuse holder, power terminal and USB-C socket are simplified re-creations because the KiCad library has no model for them

## GPIO assignment (for WLED / ESPixelStick)

| Port | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GPIO | 15 | 14 | 12 | 4 | 2 | 5 | 33 | 32 |

In WLED select "WT32-ETH01" under *Ethernet Type* and set up the 8 outputs with the GPIOs above. The order is chosen so that the traces run without crossings.

## Ordering at JLCPCB

All boards are designed to the JLCPCB rules for 2 layers with 2 oz copper. The rules are also stored in the KiCad project so that KiCad's DRC checks against them:

| Rule (JLCPCB, 2 oz) | Board |
|---|---|
| Track / clearance ≥ 0.2 mm | smallest track 0.2 mm, smallest clearance 0.2 mm (USB-C) |
| Annular ring ≥ 0.2 mm | vias 0.7/0.3 mm and 0.8/0.4 mm, all THT pads ≥ 0.2 mm |
| Drill ≥ 0.3 mm, hole–hole ≥ 0.5 mm | met |
| Copper–edge ≥ 0.3 mm | met |
| Silkscreen line width ≥ 0.153 mm | 0.16 mm |

**Order options in the JLCPCB form:**

- Gerber: the ZIP file `…_Gerber_JLCPCB.zip` from the `fab/` folder of the board you want
- Layers 2, Thickness 1.6 mm, **Outer Copper Weight 2 oz**
- Surface Finish: HASL (lead free)
- Solder Mask: Black (like the original) or Green; Silkscreen: White
- Mark on PCB: **Order Number (Specify Position)**. The placeholder `JLCJLCJLCJLC` is on the bottom side for this, so the order number does not appear visibly on the top
- With black solder mask the mask web between the USB-C pads is omitted (clearance 0.2 mm, JLCPCB needs 0.254 mm for non-green). This is common for this socket and not critical

**SMD assembly at JLCPCB (optional):**

- `fab/JLCPCB_BOM.csv` and `fab/JLCPCB_CPL.csv` contain only the SMD parts in JLC format. You solder the THT parts yourself
- The column "LCSC Part #" is empty: select the parts in the JLCPCB parts catalogue and enter the numbers (or assign them in the order form)
- After uploading, check the part rotation in the JLC preview, especially for USB-C, CH340C, SOT-23 and the diodes. Depending on the catalogue part the zero orientation sometimes differs
