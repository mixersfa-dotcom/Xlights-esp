[Deutsch](README.md) | **English**

# Firmware with OLED display for PixelCtl8 V5 (rev 2.2 and later)

WLED v16.1.0 with a usermod for the display, menu button and voltage measurement. The language can be switched (German/English).

![Display pages](display_en.png)

| Page | Content |
|---|---|
| Network | name, IP address, LAN/Wi-Fi |
| Show | data source (DDP, E1.31, Art-Net …), sender, frames per second, pixel count |
| Power | voltage at input A and B behind the fuse and protection circuit |
| System | uptime, brightness, free memory, WLED version |

Alerts appear inverted in the bottom line, for example "Input B is off", "A and B differ!" or "No network". A new alert switches the display back on.

## Operation

- **MENU button, short press:** next page. If the display is dark, the first press only wakes it.
- **MENU button, longer than 1.5 s:** change language
- Settings in WLED under *Config → Usermods → PixelCtl8*: language, display type, rotation, page change, switch-off time (default 10 minutes, protects the OLED), power input warnings, measurement calibration

If you only use one power input, switch off `feed-warnings` there.

## Wiring

| Signal | WT32-ETH01 | Note |
|---|---|---|
| SDA | IO17 | |
| SCL | IO1 (TXD0) | also the transmit line of the USB interface |
| Button | IO35 | to GND, pull-up on the board |
| Voltage A / B | IO36 / IO39 | divider 47 kΩ / 10 kΩ |

- Suitable are 128×64 I2C modules: SSD1306 (0.96") or SH1106 (1.3"). **Check the pin order GND – VCC – SCL – SDA**, some modules have GND and VCC swapped. Those would be destroyed.
- J3 carries the same signals, for example for a display in the enclosure lid. Keep the cable below 30 cm.
- Flashing over USB works as usual. During operation there is no text output and no Adalight over USB, because the display uses that line.

## Installing

1. On GitHub open the latest successful run under *Actions → Firmware PixelCtl8 V5* and download `PixelCtl8_V5_Firmware`.
2. **First installation:** write `PixelCtl8_V5_Erstinstallation_0x0.bin` over USB to address `0x0`, for example with `esptool --chip esp32 write_flash 0x0 PixelCtl8_V5_Erstinstallation_0x0.bin`. Existing settings are lost.
3. **Update:** upload `PixelCtl8_V5_Update_OTA.bin` in WLED under *Config → Security & Updates*.
4. Enter the pixel count per port in the LED settings. The 8 outputs and Ethernet are preset, with 100 pixels per port.

## Status

- Display pages rendered on a PC with the real u8g2 library (`firmware/sim/run.sh`)
- **Not yet tested on real hardware**
