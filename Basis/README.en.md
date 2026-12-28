[Deutsch](README.md) | **English**

# PixelCtl8 – base version: 8-port 12 V pixel controller (WT32-ETH01, USB-C)

Own re-design of an 8-port pixel controller based on a photo: same function, own layout, without third-party logo or labelling. For WLED, ESPixelStick and xLights.

**Status: rev 1.2, designed for JLCPCB with 2 oz copper.** Independently reviewed, but not yet built and not electrically tested.

![Base angled](../3d/renders/Basis_schraeg.png)

## Files

- `PixelCtl8/`: KiCad project (created with KiCad 7, also opens in 8/9)
- `fab/`: manufacturing data, bills of materials, PDFs, preview images, DRC report
- Order options: see the [main README](../README.en.md)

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
