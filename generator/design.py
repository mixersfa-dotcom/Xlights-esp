"""Single source of truth: parts, nets, footprints for the 8-port 12V pixel controller."""

import os
VARIANT = os.environ.get("VARIANT", "base")
PROJECT = {"PWR": "PixelPower10", "PWR4": "PixelPower4"}.get(VARIANT, "PixelCtl8")
# VARIANT: PWR (Einspeiseplatine 10-fach) | PWR4 (Injektor 4 Kanaele mit Daten) | base | V1 (Sicherung+TVS) | V4 (Ideal-Diode) | V5 (5V oder 12V, Steckbruecken)

# GPIO -> port mapping (3.3V side), WT32-ETH01 physical pin numbers
#   port: (gpio label, module pin)
PORT_GPIO = {
    1: ("IO15", 20), 2: ("IO14", 19), 3: ("IO12", 18), 4: ("IO4", 16),
    5: ("IO2", 15), 6: ("IO5", 7), 7: ("IO33", 6), 8: ("IO32", 5),
}

FP = {
    "R": "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
    "LED3": "LED_THT:LED_D3.0mm",
    "LED5": "LED_THT:LED_D5.0mm",
    "PORT": "Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_3-G-5,08_1x03_P5.08mm_Horizontal",
    "FUSE": "Fuse:Fuseholder_Blade_ATO_Littelfuse_Pudenz_2_Pin",
    "VIN": "TerminalBlock_Dinkle:TerminalBlock_Dinkle_DT-55-B01X-02_P10.00mm",
    "DIP20": "Package_DIP:DIP-20_W7.62mm_Socket",
    "REG": "Converter_DCDC:Converter_DCDC_RECOM_R-78E-0.5_THT",
    "CP10": "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
    "CP5": "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
    "C": "Capacitor_THT:C_Disc_D3.0mm_W1.6mm_P2.50mm",
    "SW": "Button_Switch_THT:SW_PUSH_6mm",
    "H5": "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical",
    "MH": "MountingHole:MountingHole_3.2mm_M3",
    "WT32": "pixelctl:WT32-ETH01_Socket",
    "USBC": "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    "SOIC16": "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
    "SOT23": "Package_TO_SOT_SMD:SOT-23",
    "R0805": "Resistor_SMD:R_0805_2012Metric",
    "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "SMA": "Diode_SMD:D_SMA",
}

# WT32-ETH01 physical pinout (module pin -> (name, ERC type))
WT32_PINS = {
    1: ("CLK_EN", "passive"), 2: ("GND", "power_in"), 3: ("3V3", "power_out"),
    4: ("EN", "input"), 5: ("IO32", "bidirectional"), 6: ("IO33", "bidirectional"),
    7: ("IO5", "bidirectional"), 8: ("IO17", "bidirectional"), 9: ("GND", "power_in"),
    10: ("3V3", "power_in"), 11: ("GND", "power_in"), 12: ("5V", "power_in"),
    13: ("LINK", "output"), 14: ("GND", "power_in"), 15: ("IO2", "bidirectional"),
    16: ("IO4", "bidirectional"), 17: ("IO35", "input"), 18: ("IO12", "bidirectional"),
    19: ("IO14", "bidirectional"), 20: ("IO15", "bidirectional"), 21: ("IO36", "input"),
    22: ("IO39", "input"), 23: ("GND", "power_in"), 24: ("IO0", "bidirectional"),
    25: ("IO3_RXD0", "bidirectional"), 26: ("IO1_TXD0", "bidirectional"),
}


def parts():
    if VARIANT == "PWR4":
        from design_pwr4 import parts_pwr4
        return parts_pwr4(FP)
    if VARIANT == "PWR":
        from design_pwr import parts_pwr
        return parts_pwr(FP)
    if VARIANT == "V5":
        from design_v5 import parts_v5
        return parts_v5(FP, PORT_GPIO)
    P = []

    def add(ref, lib, sym, value, fp, pins, pos, rot=0):
        P.append(dict(ref=ref, lib=lib, sym=sym, value=value, fp=fp, pins=pins, pos=pos, rot=rot))

    # --- MCU module
    u1 = {1: None, 2: "GND", 3: "+3V3", 4: "EN", 8: "IO17", 9: "GND", 10: "+3V3", 11: "GND",
          12: "+5V", 13: None, 14: "GND", 17: None, 21: "IO36", 22: "IO39", 23: "GND",
          24: "IO0", 25: "RXD0", 26: "TXD0"}
    for port, (g, pin) in PORT_GPIO.items():
        u1[pin] = f"DIN{port}"
    add("U1", "pixelctl", "WT32-ETH01", "WT32-ETH01", FP["WT32"], u1, (63.5, 81.28))

    # --- level shifter 74HCT245 (A0..A7 = pins 2..9, B0..B7 = pins 18..11)
    u2 = {1: "+5V_REG", 10: "GND", 19: "GND", 20: "+5V_REG"}   # 245 only from regulator: full 5V, no USB back-feed into strips
    for p in range(1, 9):            # port p uses A(8-p) / B(8-p): planar layout
        u2[10 - p] = f"DIN{p}"
        u2[10 + p] = f"DSH{p}"
    add("U2", "74xx", "74LS245", "74HCT245", FP["DIP20"], u2, (165.1, 81.28))

    # --- power
    add("J1", "Connector", "Screw_Terminal_01x02", "12V IN", FP["VIN"], {1: "+12V" if VARIANT == "base" else "+12V_IN", 2: "GND"}, (25.4, 40.64))
    add("C1", "Device", "C_Polarized", "1000uF/25V", FP["CP10"], {1: "+12V", 2: "GND"}, (45.72, 40.64))
    add("U3", "Regulator_Switching", "R-78E5.0-0.5", "R-78E5.0-1.0", FP["REG"], {1: "+12V", 2: "GND", 3: "+5V_REG"}, (101.6, 38.1))
    add("C2", "Device", "C_Polarized", "10uF/25V", FP["CP5"], {1: "+12V", 2: "GND"}, (83.82, 40.64))
    add("C3", "Device", "C_Polarized", "22uF/16V", FP["CP5"], {1: "+5V_REG", 2: "GND"}, (124.46, 40.64))
    add("C4", "Device", "C", "100nF", FP["C"], {1: "+5V_REG", 2: "GND"}, (137.16, 40.64))
    add("R9", "Device", "R", "2k2", FP["R"], {1: "+12V", 2: "PWRLED"}, (157.48, 40.64))
    add("D9", "Device", "LED", "PWR rot", FP["LED3"], {2: "PWRLED", 1: "GND"}, (172.72, 48.26))
    add("#FLG01", "power", "PWR_FLAG", "PWR_FLAG", "", {1: "+12V"}, (190.5, 33.02))
    add("#FLG02", "power", "PWR_FLAG", "PWR_FLAG", "", {1: "GND"}, (205.74, 33.02))

    # --- buttons + headers
    add("SW1", "Switch", "SW_Push", "BOOT", FP["SW"], {1: "IO0", 2: "GND"}, (226.06, 40.64))
    add("SW2", "Switch", "SW_Push", "RESET", FP["SW"], {1: "EN", 2: "GND"}, (226.06, 53.34))
    rn = {1: "GND"}
    for n in range(2, 10):
        rn[n] = f"DIN{10 - n}"          # RN pin n sits next to 245 pin n (A{n-2})
    add("RN1", "Device", "R_Network08", "10k", "Resistor_THT:R_Array_SIP9", rn, (165.1, 119.38))
    add("C5", "Device", "C_Polarized", "22uF/16V", FP["CP5"], {1: "+5V", 2: "GND"}, (147.32, 40.64))
    add("C6", "Device", "C", "4.7uF", FP["C0805"], {1: "VBUS", 2: "GND"}, (345.44, 50.8))
    add("C7", "Device", "C", "1uF", FP["C0805"], {1: "EN", 2: "GND"}, (406.4, 53.34))
    add("D12", "Device", "D_Schottky", "SS14", FP["SMA"], {1: "+5V", 2: "+5V_REG"}, (116.84, 55.88))

    # --- USB-C programming: CH340C + auto-reset (DTR/RTS -> EN/IO0)
    usb = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "S1": "GND",
           "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
           "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM",
           "A8": None, "B8": None}
    add("J4", "Connector", "USB_C_Receptacle_USB2.0_16P", "USB-C", FP["USBC"], usb, (302.26, 83.82))
    add("R21", "Device", "R", "5k1", FP["R0805"], {1: "CC1", 2: "GND"}, (330.2, 66.04))
    add("R22", "Device", "R", "5k1", FP["R0805"], {1: "CC2", 2: "GND"}, (337.82, 66.04))
    add("D11", "Device", "D_Schottky", "SS14", FP["SMA"], {1: "+5V", 2: "VBUS"}, (330.2, 50.8))
    add("U4", "Interface_USB", "CH340C", "CH340C", FP["SOIC16"],
        {1: "GND", 2: "RXD0", 3: "TXD0", 4: "+3V3", 5: "USB_DP", 6: "USB_DM", 7: None, 8: None,
         9: None, 10: None, 11: None, 12: None, 13: "DTR", 14: "RTS", 15: None, 16: "+3V3"}, (365.76, 88.9))
    add("C21", "Device", "C", "100nF", FP["C0805"], {1: "+3V3", 2: "GND"}, (388.62, 53.34))
    add("Q1", "Transistor_BJT", "BC817", "MMBT3904", FP["SOT23"], {1: "QB1", 2: "RTS", 3: "EN"}, (396.24, 81.28))
    add("Q2", "Transistor_BJT", "BC817", "MMBT3904", FP["SOT23"], {1: "QB2", 2: "DTR", 3: "IO0"}, (396.24, 104.14))
    add("R23", "Device", "R", "10k", FP["R0805"], {1: "DTR", 2: "QB1"}, (381.0, 73.66), 90)
    add("R24", "Device", "R", "10k", FP["R0805"], {1: "RTS", 2: "QB2"}, (381.0, 96.52), 90)
    add("J3", "Connector_Generic", "Conn_01x05", "EXP", FP["H5"],
        {1: "+3V3", 2: "GND", 3: "IO17", 4: "IO36", 5: "IO39"}, (254.0, 104.14))

    # --- 8 output channels, one column each
    for k in range(1, 9):
        x = 27.94 + (k - 1) * 48.26
        add(f"R{k}", "Device", "R", "33R", FP["R"], {1: f"DSH{k}", 2: f"DATA{k}"}, (x, 137.16))
        add(f"F{k}", "Device", "Fuse", "5A ATO", FP["FUSE"], {1: "+12V", 2: f"V{k}"}, (x + 15.24, 137.16))
        add(f"R{10+k}", "Device", "R", "2k2", FP["R"], {1: f"V{k}", 2: f"LED{k}"}, (x + 15.24, 165.1))
        add(f"D{k}", "Device", "LED", "OK gruen", FP["LED3"], {2: f"LED{k}", 1: "GND"}, (x + 15.24, 187.96), 90)
        add(f"J{10+k}", "Connector", "Screw_Terminal_01x03", f"PORT{k}", FP["PORT"],
            {1: f"V{k}", 2: f"DATA{k}", 3: "GND"}, (x + 5.08, 213.36))

    # --- reverse-polarity protection variants
    if VARIANT != "base":
        add("#FLG03", "power", "PWR_FLAG", "PWR_FLAG", "", {1: "+12V_IN"}, (20.32, 248.92))
        add("D13", "Device", "D_Zener", "SMCJ15A", "Diode_SMD:D_SMC", {1: "+12V", 2: "GND"}, (152.4, 256.54))
    if VARIANT == "V1":
        add("F9", "Device", "Fuse", "30A ATO", FP["FUSE"], {1: "+12V_IN", 2: "+12V"}, (40.64, 256.54))
    if VARIANT == "V4":
        add("U5", "Power_Management", "LM74700", "LM74700-Q1 DBV", "Package_TO_SOT_SMD:SOT-23-6",
            {1: "VCAP", 2: "GND", 3: "+12V_IN", 4: "+12V", 5: "GATE", 6: "+12V_IN"}, (66.04, 256.54))
        add("C8", "Device", "C", "100nF", FP["C0805"], {1: "VCAP", 2: "+12V_IN"}, (35.56, 256.54))
        add("Q3", "Device", "Q_NMOS_GDS", "IRFB7430", "Package_TO_SOT_THT:TO-220-3_Vertical",
            {1: "GATE", 2: "+12V", 3: "+12V_IN"}, (101.6, 256.54))
        add("Q4", "Device", "Q_NMOS_GDS", "IRFB7430", "Package_TO_SOT_THT:TO-220-3_Vertical",
            {1: "GATE", 2: "+12V", 3: "+12V_IN"}, (124.46, 256.54))
    for i in range(1, 5):
        add(f"H{i}", "Mechanical", "MountingHole", "M3", FP["MH"], {}, (284.48 + i * 12.7, 33.02))
    return P
