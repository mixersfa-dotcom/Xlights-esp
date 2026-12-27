"""PixelPower4: Injektor fuer 4 Kanaele. DATA und GND laufen durch, Plus wird je Kanal neu und abgesichert eingespeist. Nur THT."""
N = 4


def parts_pwr4(FP):
    P = []

    def add(ref, lib, sym, value, fp, pins, pos, rot=0):
        P.append(dict(ref=ref, lib=lib, sym=sym, value=value, fp=fp, pins=pins, pos=pos, rot=rot))
    add("J1", "Connector", "Screw_Terminal_01x02", "DC IN", FP["VIN"], {1: "IN", 2: "GND"}, (30.48, 50.8))
    add("F1", "Device", "Fuse", "25A MAIN", FP["FUSE"], {1: "IN", 2: "+V"}, (58.42, 50.8))
    add("C1", "Device", "C_Polarized", "1000uF/25V", FP["CP10"], {1: "+V", 2: "GND"}, (83.82, 50.8))
    add("D1", "Device", "D_Zener", "1.5KE18A", "Diode_THT:D_DO-201AE_P15.24mm_Horizontal", {1: "+V", 2: "GND"}, (106.68, 50.8), 90)
    add("R1", "Device", "R", "1k5", FP["R"], {1: "+V", 2: "PWRLED"}, (129.54, 50.8))
    add("D2", "Device", "LED", "PWR rot", FP["LED3"], {2: "PWRLED", 1: "GND"}, (152.4, 50.8), 90)
    add("#FLG01", "power", "PWR_FLAG", "PWR_FLAG", "", {1: "IN"}, (180.34, 50.8))
    add("#FLG02", "power", "PWR_FLAG", "PWR_FLAG", "", {1: "GND"}, (195.58, 50.8))
    for k in range(1, N + 1):
        x = 40.64 + (k - 1) * 63.5
        # IN Pin 1 (Plus des vorherigen Abschnitts) bleibt absichtlich offen
        add(f"J{20+k}", "Connector", "Screw_Terminal_01x03", f"CH{k} IN", FP["PORT"], {1: None, 2: f"DATA{k}", 3: "GND"}, (x, 106.68))
        add(f"F{10+k}", "Device", "Fuse", "7,5A ATO", FP["FUSE"], {1: "+V", 2: f"O{k}"}, (x + 25.4, 106.68))
        add(f"R{10+k}", "Device", "R", "1k5", FP["R"], {1: f"O{k}", 2: f"LED{k}"}, (x + 25.4, 134.62))
        add(f"D{10+k}", "Device", "LED", "OK gruen", FP["LED3"], {2: f"LED{k}", 1: "GND"}, (x + 25.4, 160.02), 90)
        add(f"J{10+k}", "Connector", "Screw_Terminal_01x03", f"CH{k} OUT", FP["PORT"], {1: f"O{k}", 2: f"DATA{k}", 3: "GND"}, (x, 160.02))
    for i in range(1, 5):
        add(f"H{i}", "Mechanical", "MountingHole", "M3", FP["MH"], {}, (228.6 + i * 12.7, 50.8))
    return P
