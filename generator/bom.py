"""Grouped BOM from design.py."""
import sys, csv, collections, os
sys.path.insert(0, os.path.dirname(__file__))
from design import parts
desc = {
 "WT32-ETH01": "ESP32-Ethernet-Modul WT32-ETH01 (nicht EVO!) + 2x Buchsenleiste 1x13 RM2,54",
 "74HCT245": "74HCT245 DIP-20 (HCT!) + IC-Sockel DIP-20",
 "R-78E5.0-1.0": "Schaltregler 5V/1A, 7805-Bauform (Recom R-78E5.0-1.0 oder pinkompatibel; Gehaeusemass pruefen)",
 "1000uF/25V": "Elko 1000uF 25V, D10 RM5", "10uF/25V": "Elko 10uF 25V, D5 RM2", "22uF/16V": "Elko 22uF 16V, D5 RM2",
 "33R": "Widerstand 33 Ohm 1/4W axial", "2k2": "Widerstand 2,2 kOhm 1/4W axial",
 "OK gruen": "LED 3mm gruen", "PWR rot": "LED 3mm rot",
 "5A ATO": "ATO-Sicherungshalter Print, 2-polig (Littelfuse/Pudenz-Raster 9,2mm) + ATO-Sicherung 5A",
 "12V IN": "Hochstrom-Schraubklemme 2-polig RM10 (Dinkle DT-55 o.ae.)",
 "BOOT": "Taster 6x6mm THT", "RESET": "Taster 6x6mm THT", "EXP": "Stiftleiste 1x5 RM2,54",
 "USB-C": "USB-C Buchse 16-pol. SMD, HRO TYPE-C-31-M-12",
 "CH340C": "USB-UART CH340C, SOIC-16 (interner Takt, kein Quarz noetig)",
 "MMBT3904": "NPN MMBT3904, SOT-23", "5k1": "Widerstand 5,1k 0805",
 "SS14": "Schottky-Diode SS14 (1A 40V), SMA", "4.7uF": "Keramik 4,7uF 10V 0805", "1uF": "Keramik 1uF 0805",
 "30A ATO": "ATO-Sicherungshalter Print 2-polig, Nennstrom >= 30A pruefen (Littelfuse/Pudenz-Raster 9,2mm) + ATO-Sicherung 30A",
 "SMCJ15A": "TVS-Diode unidirektional 15V, 1500W, SMC (DO-214AB), Kathode an +12V",
 "LM74700-Q1 DBV": "Ideal-Diode-Controller TI LM74700-Q1, SOT-23-6 (DBV)",
 "IRFB7430": "N-MOSFET 40V, ~1,3 mOhm, TO-220 (IRFB7430 oder aehnlich, <= 2 mOhm)",
 "PORT": "Phoenix MSTBA 2,5/3-G-5,08 Stiftleiste + Stecker MSTB 2,5/3-ST-5,08 (oder 2EDG 5,08 3-pol.)",
}
g = collections.OrderedDict()
for p in parts():
    if p["ref"].startswith("#") or p["value"] == "M3": continue
    v = "PORT" if p["value"].startswith("PORT") else p["value"]
    g.setdefault((v, p["fp"].split(":")[1]), []).append(p["ref"])
with open(sys.argv[1], 'w', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(["Anzahl", "Referenzen", "Wert", "Beschreibung", "Footprint"])
    for (v, fp), refs in g.items():
        d = desc.get(v, "")
        if v == "100nF": d = "Kondensator 100nF " + ("0805" if "0805" in fp else "Keramik RM2,5")
        if v == "10k": d = "Widerstandsnetzwerk 8x10k SIP-9, gemeinsamer Pin 1 (bussed)" if "SIP" in fp else "Widerstand 10k 0805"
        w.writerow([len(refs), " ".join(refs), v, d, fp])
