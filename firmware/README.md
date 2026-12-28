**Deutsch** | [English](README.en.md)

# Firmware mit OLED-Anzeige für PixelCtl8 V5 (ab rev 2.2)

WLED v16.1.0 mit einem Usermod für Display, Menütaste und Spannungsmessung. Die Sprache ist umschaltbar (Deutsch/Englisch).

![Display-Seiten](display_de.png)

| Seite | Inhalt |
|---|---|
| Netzwerk | Name, IP-Adresse, LAN/WLAN |
| Show | Datenquelle (DDP, E1.31, Art-Net …), Absender, Bilder pro Sekunde, Pixelzahl |
| Strom | Spannung an Einspeisung A und B hinter Sicherung und Schutzschaltung |
| System | Laufzeit, Helligkeit, freier Speicher, WLED-Version |

Meldungen erscheinen invertiert in der untersten Zeile, zum Beispiel „Einspeisung B aus“, „A und B ungleich!“ oder „Kein Netzwerk“. Eine neue Meldung schaltet das Display wieder ein.

## Bedienung

- **Taste MENU kurz:** nächste Seite. Ist das Display dunkel, weckt der erste Druck es nur auf.
- **Taste MENU länger als 1,5 s:** Sprache wechseln
- Einstellungen in WLED unter *Config → Usermods → PixelCtl8*: Sprache, Displaytyp, Drehung, Seitenwechsel, Abschaltzeit (Vorgabe 10 Minuten, schont das OLED), Warnungen zur Einspeisung, Abgleich der Messung

Wer nur eine Einspeisung benutzt, schaltet dort `feed-warnings` aus.

## Anschluss

| Signal | WT32-ETH01 | Hinweis |
|---|---|---|
| SDA | IO17 | |
| SCL | IO1 (TXD0) | auch Sendeleitung der USB-Schnittstelle |
| Taste | IO35 | gegen GND, Pull-up auf der Platine |
| Spannung A / B | IO36 / IO39 | Teiler 47 kΩ / 10 kΩ |

- Passend sind 128×64-Module mit I2C: SSD1306 (0,96") oder SH1106 (1,3"). **Pinfolge GND – VCC – SCL – SDA prüfen**, es gibt Module mit vertauschtem GND und VCC. Diese würden zerstört.
- J3 führt dieselben Signale heraus, zum Beispiel für ein Display im Gehäusedeckel. Kabel unter 30 cm halten.
- Flashen über USB funktioniert normal. Im Betrieb gibt es über USB keine Textausgabe und kein Adalight, weil das Display die Leitung benutzt.

## Installieren

1. Auf GitHub unter *Actions → Firmware PixelCtl8 V5* den letzten erfolgreichen Lauf öffnen und `PixelCtl8_V5_Firmware` herunterladen.
2. **Erstinstallation:** `PixelCtl8_V5_Erstinstallation_0x0.bin` über USB an Adresse `0x0` schreiben, zum Beispiel mit `esptool --chip esp32 write_flash 0x0 PixelCtl8_V5_Erstinstallation_0x0.bin`. Dabei gehen vorhandene Einstellungen verloren.
3. **Update:** `PixelCtl8_V5_Update_OTA.bin` in WLED unter *Config → Security & Updates* hochladen.
4. In den LED-Einstellungen die Pixelzahl je Port eintragen. Die 8 Ausgänge und Ethernet sind voreingestellt, je Port 100 Pixel.

## Stand

- Anzeigeseiten mit der echten u8g2-Bibliothek am PC gerendert (`firmware/sim/run.sh`)
- **Noch nicht auf echter Hardware getestet**
