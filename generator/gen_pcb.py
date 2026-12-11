"""Build PCB (placement, power tracks, routing keepouts) and export Specctra DSN.
usage: gen_pcb.py <projdir> <netlist.xml> stage   (stage = place | finish)"""
import json, os, sys
import xml.etree.ElementTree as ET
import pcbnew as P
sys.path.insert(0, os.path.dirname(__file__))
from design import PROJECT, parts

D, NETXML, STAGE = sys.argv[1], sys.argv[2], sys.argv[3]
PCBF = f"{D}/{PROJECT}.kicad_pcb"
mm = P.FromMM
V = lambda x, y: P.VECTOR2I(mm(x), mm(y))
W, H = 194.0, 100.0
PX = lambda k: 12 + 22.5 * (k - 1)          # port k pad1 x
BAND = [(4, 56), (112, 56), (112, 44), (191, 44), (191, 74.5), (4, 74.5)]   # +12V copper area (top)
ANT = [(59.5, 14.5), (66.5, 14.5), (66.5, 41.5), (59.5, 41.5)]          # module antenna end


_KEEP = []


def zone(b, pts, layer, net=None, prio=0, rule=False, name=""):
    z = P.ZONE(b)
    z.SetLayer(layer)
    ol = P.SHAPE_POLY_SET()
    ol.NewOutline()
    for x, y in pts:
        ol.Append(mm(x), mm(y))
    z.SetOutline(ol)
    _KEEP.append(ol)
    if rule:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowCopperPour(name == "ant")
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetZoneName(name)
    else:
        z.SetNetCode(NETCODE[net])
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(mm(0.4))
        z.SetMinThickness(mm(0.3))
        z.SetThermalReliefGap(mm(0.4))
        z.SetThermalReliefSpokeWidth(mm(0.8))
        z.SetPadConnection(P.ZONE_CONNECTION_FULL if net == "+12V" else P.ZONE_CONNECTION_THERMAL)
        z.SetZoneName(name)
    b.Add(z)
    return z


def text(b, s, x, y, size=1.5, layer=P.F_SilkS, rot=0, bold=False):
    t = P.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(rot)
    b.Add(t)


def track(b, net, pts, w, layer=P.F_Cu):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = P.PCB_TRACK(b)
        t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2))
        t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(net); t.SetLocked(True)
        b.Add(t)


def strip_zone(path, zname):
    t = open(path).read()
    i = t.find('(name "%s")' % zname)
    if i < 0:
        return
    s = t.rfind("\n  (zone", 0, i)
    d, j = 0, s + 3
    while True:
        if t[j] == "(": d += 1
        elif t[j] == ")":
            d -= 1
            if d == 0: break
        j += 1
    open(path, "w").write(t[:s] + t[j + 1:])


if STAGE == "place":
    b = P.BOARD()
    ds = b.GetDesignSettings()
    b.SetCopperLayerCount(2)
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_MinClearance = mm(0.15)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_MinThroughDrill = mm(0.3)
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(mm(0.15)); nc.SetTrackWidth(mm(0.3)); nc.SetViaDiameter(mm(0.8)); nc.SetViaDrill(mm(0.4))

    # nets from schematic netlist
    pinnet = {}
    nets = {}
    for n in ET.parse(NETXML).getroot().iter("net"):
        name = n.get("name").lstrip("/")
        if name.startswith("unconnected"):
            continue
        ni = P.NETINFO_ITEM(b, name)
        b.Add(ni)
        nets[name] = ni
        for nd in n.iter("node"):
            pinnet[(nd.get("ref"), nd.get("pin"))] = ni
    uu = json.load(open(f"{D}/.uuids.json"))

    # placement: ref -> (x, y, rot)
    pl = {"U1": (38, 28, 270), "U2": (78, 20, 0), "C4": (81.5, 15.5, 0),
          "J3": (28, 7.5, 90),
          "SW1": (42.5, 48.5, 0), "SW2": (54.5, 48.5, 0),
          "J4": (125, 3.65, 180), "U4": (125, 21, 270), "C21": (132.6, 21, 90),
          "R21": (126.75, 12.4, 270), "R22": (123.25, 12.4, 270), "D11": (135, 12, 180),
          "Q1": (57.5, 43.9, 0), "Q2": (51.5, 43.9, 0), "R23": (61.5, 44, 90), "R24": (46.5, 44, 90),
          "D12": (158, 41.5, 0),
          "J1": (184, 51, 90), "C1": (163, 51, 0), "C2": (128, 51, 0), "U3": (138, 51, 0),
          "C3": (150, 38, 0), "C1x": None,
          "R9": (120, 50, 270), "D9": (122.54, 37, 180),
          "H1": (4, 4, 0), "H2": (190, 4, 0), "H3": (4, 96, 0), "H4": (190, 96, 0)}
    pl["R9"] = (120, 50, 90)          # pad1 (+12V) in band, pad2 up at y=39.84
    pl["D9"] = (122.54, 36, 180)      # A (pad2) at 120,36
    for k in range(1, 9):
        x = PX(k)
        pl[f"R{k}"] = (91, 19 + 4.2 * (8 - k), 0)
        pl[f"J{10+k}"] = (x, 86, 0)
        pl[f"F{k}"] = (x + 9.2, 71, 180)
        pl[f"R{10+k}"] = (x, 79, 0)
        pl[f"D{k}"] = (x + 15.5, 79, 180)

    for p in parts():
        if p["ref"].startswith("#"):
            continue
        lib, name = p["fp"].split(":")
        lp = f"{D}/pixelctl.pretty" if lib == "pixelctl" else f"/usr/share/kicad/footprints/{lib}.pretty"
        fp = P.FootprintLoad(lp, name)
        fp.SetFPID(P.LIB_ID(lib, name))
        fp.SetReference(p["ref"]); fp.SetValue(p["value"])
        x, y, r = pl[p["ref"]]
        fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r)
        fp.SetPath(P.KIID_PATH("/" + uu[p["ref"]]))
        for pad in fp.Pads():
            ni = pinnet.get((p["ref"], pad.GetNumber()))
            if ni:
                pad.SetNet(ni)
        b.Add(fp)
        fp.Reference().SetTextSize(V(1.0, 1.0)); fp.Reference().SetTextThickness(mm(0.15))
        ref = p["ref"]
        if ref[0] == "H" or ref == "D9" or (ref.startswith("J") and len(ref) == 3):
            fp.Reference().SetVisible(False)
        if ref[0] == "R" and len(ref) == 2 and ref != "R9":
            fp.Reference().SetPosition(V(x + 13.2, y)); fp.Reference().SetTextAngleDegrees(0)

    # board outline with rounded look (simple rectangle)
    for (x1, y1), (x2, y2) in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
        s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT)
        s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)

    # hand-routed fused outputs: fuse pad2 -> LED resistor -> port pin 1 (3 mm, top)
    for k in range(1, 9):
        x = PX(k)
        track(b, nets[f"V{k}"], [(x, 71), (x, 79), (x, 86)], 3.0)

    # USB-C fan-out (fine pitch, hand-routed): D- joined in front of the pads, D+ behind
    def via(net, x, y):
        v = P.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
        v.SetNet(nets[net]); v.SetLocked(True); b.Add(v)
    Y = 7.695
    # D-: A7+B7 joined in front of the pads, exits at x=125.75, crosses D+ on B.Cu
    track(b, nets["USB_DM"], [(124.75, Y), (124.75, 6.4), (125.75, 6.4), (125.75, Y), (125.75, 15.0)], 0.2)
    via("USB_DM", 125.75, 15.0)
    track(b, nets["USB_DM"], [(125.75, 15.0), (124.75, 16.0), (123.095, 16.0)], 0.2, P.B_Cu)
    via("USB_DM", 123.095, 16.0)
    track(b, nets["USB_DM"], [(123.095, 16.0), (123.095, 18.525)], 0.2)
    # D+: A6+B6 joined behind the pads, straight down to CH340C UD+
    track(b, nets["USB_DP"], [(125.25, Y), (125.25, 9.3), (124.25, 9.3)], 0.2)
    track(b, nets["USB_DP"], [(124.25, Y), (124.25, 16.5), (124.365, 16.8), (124.365, 18.525)], 0.2)
    # CC pull-downs right behind the connector
    track(b, nets["CC1"], [(126.25, Y), (126.25, 9.0), (126.75, 9.5), (126.75, 11.4875)], 0.2)
    track(b, nets["CC2"], [(123.25, Y), (123.25, 11.4875)], 0.2)
    track(b, nets["GND"], [(126.75, 13.3125), (127.9, 14.1)], 0.3); via("GND", 128.0, 14.1)
    track(b, nets["GND"], [(123.25, 13.3125), (122.1, 14.1)], 0.3); via("GND", 122.0, 14.1)
    # VBUS: both pad groups via B.Cu to D11 anode
    track(b, nets["VBUS"], [(122.55, Y), (122.55, 9.6)], 0.5); via("VBUS", 122.55, 9.6)
    track(b, nets["VBUS"], [(127.45, Y), (127.45, 9.6)], 0.5); via("VBUS", 127.45, 9.6)
    track(b, nets["VBUS"], [(122.55, 9.6), (127.45, 9.6), (129.05, 11.2), (131.0, 11.2)], 0.5, P.B_Cu)
    via("VBUS", 131.0, 11.2)
    track(b, nets["VBUS"], [(131.0, 11.2), (133.0, 12.0)], 0.6)
    # GND pins of the receptacle
    track(b, nets["GND"], [(128.25, Y), (128.25, 8.6), (129.6, 9.3)], 0.3); via("GND", 129.6, 9.3)
    track(b, nets["GND"], [(121.75, Y), (121.75, 8.6), (120.9, 9.4)], 0.3); via("GND", 120.9, 9.4)

    # regulator GND pad sits between two pads: give the bottom pour a solid tap
    track(b, nets["GND"], [(140.54, 51), (140.54, 54.5)], 0.8, P.B_Cu)
    track(b, nets["GND"], [(130, 51), (130, 54.5)], 0.8, P.B_Cu)
    track(b, nets["GND"], [(168, 51), (168, 56)], 1.0, P.B_Cu)

    # routing keepouts (removed again after autorouting)
    zone(b, BAND, P.F_Cu, rule=True, name="route_keepout")
    za = zone(b, ANT, P.F_Cu, rule=True, name="ant")
    za.SetLayerSet(P.LSET(P.F_Cu).AddLayer(P.B_Cu))

    # silkscreen
    text(b, "8-PORT 12V PIXEL CONTROLLER", 165, 14, 2.0, bold=True)
    text(b, "WT32-ETH01  |  WLED / ESPixelStick  |  rev 1.1", 165, 18, 1.2)
    text(b, "USB-C", 117, 6, 1.0)
    text(b, "Ethernet", 7, 28, 1.2, rot=90)
    text(b, "+12V", 178, 51, 1.5, rot=90, bold=True)
    text(b, "GND", 178, 41, 1.5, rot=90, bold=True)
    text(b, "12V IN", 184, 31, 1.5, bold=True)
    text(b, "EXP: 3V3 GND IO17 IO36 IO39", 33, 11, 1.0)
    text(b, "BOOT", 45.75, 55.2, 1.0); text(b, "RESET", 57.75, 55.2, 1.0)
    text(b, "PWR", 126, 36, 1.0)
    for k in range(1, 9):
        x = PX(k)
        text(b, f"PORT {k}", x + 5.08, 98, 1.3, bold=True)
        text(b, "+", x, 82.2, 1.2); text(b, "D", x + 5.08, 82.2, 1.2); text(b, "-", x + 10.16, 82.2, 1.2)
        text(b, "5A", x + 4.6, 66, 1.0)
        text(b, "OK", x + 18.6, 79, 1.0)
    b.Save(PCBF)
    P.ExportSpecctraDSN(b, f"{D}/../route.dsn")
    print("placed, footprints:", len(b.GetFootprints()))

elif STAGE == "finish":
    strip_zone(PCBF, "route_keepout")
    b = P.LoadBoard(PCBF)
    NETCODE = {}
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            NETCODE[pad.GetNetname()] = pad.GetNetCode()
    nets = {n: n for n in ("+12V", "GND")}
    zone(b, BAND, P.F_Cu, nets["+12V"], prio=2, name="12V_bus")
    edge = [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]
    zone(b, edge, P.F_Cu, nets["GND"], prio=0, name="GND_top")
    zone(b, edge, P.B_Cu, nets["GND"], prio=0, name="GND_bot")
    b.BuildConnectivity()
    filler = P.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    b.Save(PCBF)
    print("zones filled")
