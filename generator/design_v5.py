"""Variante V5: ganze Platine 5 V ODER 12 V (Steckbruecken J5). Zwei Einspeisungen: A = Ports 1-4, B = Ports 5-8, GND gemeinsam."""
SMD_R, SMD_C = "Resistor_SMD:R_0805_2012Metric", "Capacitor_SMD:C_0805_2012Metric"
BANK = {"A": dict(ports=range(1, 5), rtop="110k 1%", tvs="SMCJ15A", led="1k5"),
        "B": dict(ports=range(5, 9), rtop="110k 1%", tvs="SMCJ15A", led="1k5")}
# LM74800-Q1 (TI SNOSD95, Tab. 6-1). Pad 13 (RTN) MUSS offen bleiben.
LM_PINS = {1: ("DGATE", "output"), 2: ("A", "passive"), 3: ("VSNS", "passive"), 4: ("SW", "passive"), 5: ("OV", "input"),
           6: ("EN/UVLO", "input"), 7: ("GND", "power_in"), 8: ("HGATE", "output"), 9: ("OUT", "passive"),
           10: ("VS", "passive"), 11: ("CAP", "passive"), 12: ("C", "passive"), 13: ("RTN", "no_connect")}


def parts_v5(FP, PORT_GPIO):
    P = []

    def add(ref, lib, sym, value, fp, pins, pos, rot=0):
        P.append(dict(ref=ref, lib=lib, sym=sym, value=value, fp=fp, pins=pins, pos=pos, rot=rot))

    u1 = {1: None, 2: "GND", 3: "+3V3", 4: "EN", 8: "IO17", 9: "GND", 10: "+3V3", 11: "GND", 12: "+5V", 13: None, 14: "GND",
          17: "IO35", 21: "IO36", 22: "IO39", 23: "GND", 24: "IO0", 25: "RXD0", 26: "TXD0"}
    for port, (g, pin) in PORT_GPIO.items():
        u1[pin] = f"DIN{port}"
    add("U1", "pixelctl", "WT32-ETH01", "WT32-ETH01", FP["WT32"], u1, (63.5, 81.28))
    for ref, bk, x in (("U2", "A", 134.62), ("U7", "B", 187.96)):
        u = {1: "+5V_REG", 10: "GND", 19: f"OE{bk}", 20: "+5V_REG"}
        for p in range(1, 9):
            on = p in BANK[bk]["ports"]
            u[10 - p] = f"DIN{p}" if on else "GND"      # unbenutzte Eingaenge an GND
            u[10 + p] = f"DSH{p}" if on else None
        add(ref, "74xx", "74LS245", "74HCT245", FP["DIP20"], u, (x, 81.28))
    rn = {1: "GND", **{n: f"DIN{10 - n}" for n in range(2, 10)}}
    add("RN1", "Device", "R_Network08", "10k", "Resistor_THT:R_Array_SIP9", rn, (160.02, 116.84))

    # Logikversorgung: Einspeisung A ODER B (Schottky) -> Hoch-/Tiefsetzsteller -> 5 V
    add("D16", "Device", "D_Schottky", "SS14", FP["SMA"], {1: "VLOGIC", 2: "+VA"}, (30.48, 33.02))
    add("D17", "Device", "D_Schottky", "SS14", FP["SMA"], {1: "VLOGIC", 2: "+VB"}, (30.48, 48.26))
    add("C2", "Device", "C_Polarized", "10uF/35V", FP["CP5"], {1: "VLOGIC", 2: "GND"}, (50.8, 40.64))
    add("PS1", "pixelctl", "S13V10F5", "S13V10F5", "pixelctl:Pololu_S13VxF5", {1: "VLOGIC", 2: "GND", 3: "+5V_REG"}, (76.2, 38.1))
    add("C3", "Device", "C_Polarized", "22uF/16V", FP["CP5"], {1: "+5V_REG", 2: "GND"}, (101.6, 40.64))
    add("D12", "Device", "D_Schottky", "SS14", FP["SMA"], {1: "+5V", 2: "+5V_REG"}, (121.92, 38.1))
    add("C5", "Device", "C_Polarized", "22uF/16V", FP["CP5"], {1: "+5V", 2: "GND"}, (142.24, 40.64))
    add("C4", "Device", "C", "100nF", FP["C"], {1: "+5V_REG", 2: "GND"}, (160.02, 40.64))
    add("C25", "Device", "C", "100nF", FP["C"], {1: "+5V_REG", 2: "GND"}, (177.8, 40.64))

    add("SW1", "Switch", "SW_Push", "BOOT", FP["SW"], {1: "IO0", 2: "GND"}, (226.06, 40.64))
    add("SW2", "Switch", "SW_Push", "RESET", FP["SW"], {1: "EN", 2: "GND"}, (226.06, 58.42))
    add("C6", "Device", "C", "4.7uF", FP["C0805"], {1: "VBUS", 2: "GND"}, (345.44, 50.8))
    add("C7", "Device", "C", "1uF", FP["C0805"], {1: "EN", 2: "GND"}, (406.4, 53.34))
    usb = {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "S1": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
           "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM", "A8": None, "B8": None}
    add("J4", "Connector", "USB_C_Receptacle_USB2.0_16P", "USB-C", FP["USBC"], usb, (302.26, 83.82))
    add("R21", "Device", "R", "5k1", FP["R0805"], {1: "CC1", 2: "GND"}, (330.2, 66.04))
    add("R22", "Device", "R", "5k1", FP["R0805"], {1: "CC2", 2: "GND"}, (337.82, 66.04))
    add("D11", "Device", "D_Schottky", "SS14", FP["SMA"], {1: "+5V", 2: "VBUS"}, (325.12, 45.72))
    add("U4", "Interface_USB", "CH340C", "CH340C", FP["SOIC16"],
        {1: "GND", 2: "RXD0", 3: "TXD0", 4: "+3V3", 5: "USB_DP", 6: "USB_DM", 7: None, 8: None, 9: None, 10: None, 11: None,
         12: None, 13: "DTR", 14: "RTS", 15: None, 16: "+3V3"}, (365.76, 88.9))
    add("C21", "Device", "C", "100nF", FP["C0805"], {1: "+3V3", 2: "GND"}, (388.62, 53.34))
    add("Q1", "Transistor_BJT", "BC817", "MMBT3904", FP["SOT23"], {1: "QB1", 2: "RTS", 3: "EN"}, (396.24, 81.28))
    add("Q2", "Transistor_BJT", "BC817", "MMBT3904", FP["SOT23"], {1: "QB2", 2: "DTR", 3: "IO0"}, (396.24, 104.14))
    add("R23", "Device", "R", "10k", FP["R0805"], {1: "DTR", 2: "QB1"}, (381.0, 73.66), 90)
    add("R24", "Device", "R", "10k", FP["R0805"], {1: "RTS", 2: "QB2"}, (381.0, 96.52), 90)
    add("J3", "Connector_Generic", "Conn_01x05", "EXP", FP["H5"], {1: "+3V3", 2: "GND", 3: "IO17", 4: "TXD0", 5: "IO35"}, (254.0, 104.14))
    # OLED (I2C): SDA = IO17, SCL = IO1/TXD0. Menuetaste an IO35, Spannungsmessung A/B an IO36/IO39 (Teiler 47k/10k = 1:5,7)
    add("J6", "Connector_Generic", "Conn_01x04", "OLED I2C 128x64", "pixelctl:OLED_0.96_I2C_4Pin", {1: "GND", 2: "+3V3", 3: "TXD0", 4: "IO17"}, (287.02, 114.3))
    for r, n, x in (("R41", "IO17", 309.88), ("R42", "TXD0", 320.04)):
        add(r, "Device", "R", "4k7", SMD_R, {1: "+3V3", 2: n}, (x, 114.3))
    add("SW3", "Switch", "SW_Push", "MENU", FP["SW"], {1: "IO35", 2: "GND"}, (226.06, 114.3))
    add("R43", "Device", "R", "10k", SMD_R, {1: "+3V3", 2: "IO35"}, (335.28, 114.3))
    add("C37", "Device", "C", "100nF/50V", SMD_C, {1: "IO35", 2: "GND"}, (350.52, 114.3))
    for r, rb, c, v, n, x in (("R37", "R38", "C35", "+VA", "IO36", 421.64), ("R39", "R40", "C36", "+VB", "IO39", 477.52)):
        add(r, "Device", "R", "47k 1%", SMD_R, {1: v, 2: n}, (x, 114.3))
        add(rb, "Device", "R", "10k 1%", SMD_R, {1: n, 2: "GND"}, (x + 15.24, 114.3))
        add(c, "Device", "C", "100nF/50V", SMD_C, {1: n, 2: "GND"}, (x + 30.48, 114.3))

    for k in range(1, 9):
        bk = "A" if k < 5 else "B"
        x = 27.94 + (k - 1) * 48.26
        add(f"R{k}", "Device", "R", "33R", FP["R"], {1: f"DSH{k}", 2: f"DATA{k}"}, (x, 142.24))
        add(f"F{k}", "Device", "Fuse", "7,5A ATO", FP["FUSE"], {1: f"+V{bk}", 2: f"V{k}"}, (x + 15.24, 142.24))
        add(f"R{10+k}", "Device", "R", BANK[bk]["led"], FP["R"], {1: f"V{k}", 2: f"LED{k}"}, (x + 15.24, 165.1))
        add(f"D{k}", "Device", "LED", "OK gruen", FP["LED3"], {2: f"LED{k}", 1: "GND"}, (x + 15.24, 187.96), 90)
        add(f"J{10+k}", "Connector", "Screw_Terminal_01x03", f"PORT{k}", FP["PORT"], {1: f"V{k}", 2: f"DATA{k}", 3: "GND"}, (x + 5.08, 213.36))

    # Einspeisung je Bank: Klemme -> 25 A -> Q(Verpolung) -> Q(Ueberspannung) -> +VA/+VB
    ref = {"A": dict(J="J1", F="F9", U="U5", Q1="Q3", Q2="Q4", Rt="R31", Rb="R32", Cc="C31", Cv="C32", Di="D18", Do="D13", Cb="C1",
                     Rl="R9", Dl="D9", Ql="Q7", Rs="R25", Rg="R27", Rp="R29", y=259.08),
           "B": dict(J="J2", F="F10", U="U6", Q1="Q5", Q2="Q6", Rt="R33", Rb="R34", Cc="C33", Cv="C34", Di="D19", Do="D14", Cb="C30",
                     Rl="R10", Dl="D10", Ql="Q8", Rs="R26", Rg="R28", Rp="R30", y=342.9)}
    for bk, r in ref.items():
        y, b = r["y"], BANK[bk]
        IN, FU, MID, OUT = f"IN_{bk}", f"FUSED_{bk}", f"MID_{bk}", f"+V{bk}"
        term = {1: IN, 2: "GND"} if bk == "A" else {1: "GND", 2: IN}      # Lage der Klemme: + immer zur Sicherung
        add(r["J"], "Connector", "Screw_Terminal_01x02", f"DC IN {bk}", FP["VIN"], term, (25.4, y))
        add(r["F"], "Device", "Fuse", "25A ATO", FP["FUSE"], {1: IN, 2: FU}, (50.8, y))
        add(r["Di"], "Device", "D_TVS", "SMCJ24CA", "Diode_SMD:D_SMC", {1: "GND", 2: FU}, (68.58, y), 90)
        nm = "Q_NMOS_GDS"
        T = "Package_TO_SOT_THT:TO-220-3_Vertical"
        add(r["Q1"], "Device", nm, "IRFB7430", T, {1: f"DG_{bk}", 2: MID, 3: FU}, (91.44, y))
        add(r["Q2"], "Device", nm, "IRFB7430", T, {1: f"HG_{bk}", 2: MID, 3: OUT}, (114.3, y))
        add(r["U"], "pixelctl", "LM74800", "LM74800-Q1", "pixelctl:TI_WSON-12_DRR0012E",
            {1: f"DG_{bk}", 2: FU, 3: MID, 4: MID, 5: f"OV_{bk}", 6: MID, 7: "GND", 8: f"HG_{bk}", 9: OUT, 10: MID, 11: f"CP_{bk}", 12: MID, 13: None}, (149.86, y))
        add(r["Rt"], "Device", "R", b["rtop"], SMD_R, {1: MID, 2: f"OV_{bk}"}, (182.88, y))
        add(r["Rb"], "Device", "R", "27k4 1%", SMD_R, {1: f"OV_{bk}", 2: "GND"}, (198.12, y))
        # J5 offen = 5 V (sicherer Grundzustand), J5 gesteckt = 12 V: 27,4k || 15,8k = 10,0k
        add("R35" if bk == "A" else "R36", "Device", "R", "15k8 1%", SMD_R, {1: f"OV_{bk}", 2: f"SEL_{bk}"}, (198.12, y + 33.02))
        add(r["Cc"], "Device", "C", "470nF/25V", SMD_C, {1: f"CP_{bk}", 2: MID}, (213.36, y))
        add(r["Cv"], "Device", "C", "100nF/50V", SMD_C, {1: MID, 2: "GND"}, (228.6, y))
        add(r["Do"], "Device", "D_Zener", b["tvs"], "Diode_SMD:D_SMC", {1: OUT, 2: "GND"}, (246.38, y), 90)
        add(r["Cb"], "Device", "C_Polarized", "1000uF/25V", FP["CP10"], {1: OUT, 2: "GND"}, (264.16, y))
        add(r["Rl"], "Device", "R", b["led"], SMD_R, {1: OUT, 2: f"PWRLED{bk}"}, (281.94, y))
        add(r["Dl"], "Device", "LED", "PWR rot", FP["LED3"], {2: f"PWRLED{bk}", 1: "GND"}, (299.72, y), 90)
        # Treiberfreigabe: /OE nur LOW, wenn die Bank Spannung hat (keine Rueckspeisung ueber DATA)
        add(r["Rs"], "Device", "R", "10k", SMD_R, {1: OUT, 2: f"QB{bk}"}, (317.5, y))
        add(r["Rg"], "Device", "R", "10k", SMD_R, {1: f"QB{bk}", 2: "GND"}, (332.74, y))
        add(r["Ql"], "Transistor_BJT", "BC817", "MMBT3904", FP["SOT23"], {1: f"QB{bk}", 2: "GND", 3: f"OE{bk}"}, (355.6, y))
        add(r["Rp"], "Device", "R", "10k", SMD_R, {1: "+5V_REG", 2: f"OE{bk}"}, (373.38, y))
    add("J5", "Connector_Generic", "Conn_02x02_Odd_Even", "12V-WAHL", "Connector_PinHeader_2.54mm:PinHeader_2x02_P2.54mm_Vertical",
        {1: "SEL_A", 2: "GND", 3: "SEL_B", 4: "GND"}, (254.0, 78.74))
    for i, n in enumerate(["GND", "IN_A", "IN_B", "+5V_REG"]):
        add(f"#FLG0{i+1}", "power", "PWR_FLAG", "PWR_FLAG", "", {1: n}, (398.78 + 12.7 * i, 259.08))
    for i in range(1, 5):
        add(f"H{i}", "Mechanical", "MountingHole", "M3", FP["MH"], {}, (284.48 + i * 12.7, 33.02))
    return P
