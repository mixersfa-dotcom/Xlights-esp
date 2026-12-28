"""Build PCB (placement, power tracks, routing keepouts) and export Specctra DSN.
usage: gen_pcb.py <projdir> <netlist.xml> stage   (stage = place | finish)"""
import json, os, sys
import xml.etree.ElementTree as ET
import pcbnew as P
sys.path.insert(0, os.path.dirname(__file__))
from design import PROJECT, parts, VARIANT

D, NETXML, STAGE = sys.argv[1], sys.argv[2], sys.argv[3]
PCBF = f"{D}/{PROJECT}.kicad_pcb"
mm = P.FromMM
V = lambda x, y: P.VECTOR2I(mm(x), mm(y))
W, H, DY = 194.0, 100.0, 0.0
V5 = None
if VARIANT == "V5":
    import gen_pcb_v5 as V5
    W, H, DY = V5.W, V5.H, V5.DY
PX = lambda k: 12 + 22.5 * (k - 1)          # port k pad1 x
BAND = [(4, 56), (112, 56), (112, 44), (191, 44), (191, 74.5), (4, 74.5)]   # +12V copper area (top)
if VARIANT == "V1":   # main zone reaches up to the fuse output pad
    BAND = [(4, 56), (112, 56), (112, 44), (165.4, 44), (165.4, 40.2), (174.4, 40.2), (174.4, 44),
            (191, 44), (191, 74.5), (4, 74.5)]
VIN = {"V1": [(163, 27.6), (191, 27.6), (191, 43.4), (175, 43.4), (175, 39.6), (163, 39.6)],
       "V4": [(160, 24.8), (175, 24.8), (175, 27.6), (191, 27.6), (191, 43.4), (160, 43.4)]}.get(VARIANT)
DRAIN = [(160.6, 37.3), (178, 37.3), (178, 56), (160.6, 56)]   # V4: B.Cu +12V under the FET drains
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
        z.SetPadConnection(P.ZONE_CONNECTION_FULL if net != "GND" else P.ZONE_CONNECTION_THERMAL)
        z.SetZoneName(name)
    b.Add(z)
    return z


def text(b, s, x, y, size=1.5, layer=P.F_SilkS, rot=0, bold=False):
    t = P.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(max(0.16, size * (0.2 if bold else 0.16))))   # JLC: >= 0.153 mm
    t.SetTextAngleDegrees(rot)
    b.Add(t)


def track(b, net, pts, w, layer=P.F_Cu):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = P.PCB_TRACK(b)
        t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2))
        t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(net); t.SetLocked(True)
        b.Add(t)


def strip_zone(path, zname):
    while open(path).read().find('(name "%s")' % zname) >= 0:
        strip_one(path, zname)


def strip_one(path, zname):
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
    # JLCPCB 2-layer, 2 oz outer copper
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_MinClearance = mm(0.2)
    ds.m_ViasMinSize = mm(0.7)
    ds.m_ViasMinAnnularWidth = mm(0.2)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_HoleToHoleMin = mm(0.5)
    ds.m_CopperEdgeClearance = mm(0.3)
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.3)); nc.SetViaDiameter(mm(0.8)); nc.SetViaDrill(mm(0.4))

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
          "D12": (158, 41.5, 0) if VARIANT == "base" else (156, 42.5, 0),
          "F9": (170, 34, 270), "D13": (178.5, 47.5, 0),
          "U5": (168, 30, 0), "C8": (168, 26.6, 0), "Q3": (164, 41, 90), "Q4": (171, 41, 90), "RN1": (73, 20, 270), "C5": (14, 9, 0),
          "C6": (133, 15.6, 270), "C7": (64.6, 50.2, 90),
          "J1": (184, 51, 90) if VARIANT == "base" else (184, 33, 90),
          "C1": (163, 51, 0) if VARIANT == "base" else (155, 51, 0), "C2": (128, 51, 0), "U3": (138, 51, 0),
          "C3": (150, 38, 0), "C1x": None,
          "R9": (120, 50, 270), "D9": (122.54, 37, 180),
          "H1": (4, 4, 0), "H2": (190, 4, 0), "H3": (4, H - 4, 0), "H4": (190, H - 4, 0)}
    pl["R9"] = (120, 50, 90)          # pad1 (+12V) in band, pad2 up at y=39.84
    pl["D9"] = (122.54, 36, 180)      # A (pad2) at 120,36
    for k in range(1, 9):
        x = PX(k)
        pl[f"R{k}"] = (91, 19 + 4.2 * (8 - k), 0)
        pl[f"J{10+k}"] = (x, 86 + DY, 0)
        pl[f"F{k}"] = (x + 9.2, 71 + DY, 180)
        pl[f"R{10+k}"] = (x, 79 + DY, 0)
        pl[f"D{k}"] = (x + 15.5, 79 + DY, 180)
    if V5:
        pl.update(V5.PL)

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
        fp.Reference().SetTextSize(V(1.0, 1.0)); fp.Reference().SetTextThickness(mm(0.16))
        ref = p["ref"]
        if ref[0] == "H" or ref in ("D9", "D10") or (ref.startswith("J") and len(ref) == 3):
            fp.Reference().SetVisible(False)
        if V5 and ref in V5.REF:
            rx, ry, ra = V5.REF[ref]
            fp.Reference().SetPosition(V(rx, ry)); fp.Reference().SetTextAngleDegrees((ra - fp.GetOrientationDegrees()) % 360); fp.Reference().SetKeepUpright(True)
            if ref[0] in "RCQUD" and p["fp"].split(":")[0] != "Capacitor_THT":
                fp.Reference().SetTextSize(V(0.9, 0.9))
        if ref == "U5" and not V5:
            fp.Reference().SetPosition(V(172.2, 30.0))
        if ref == "C8":
            fp.Reference().SetPosition(V(164.2, 26.6))
        if ref == "D11" and not V5:
            fp.Reference().SetPosition(V(138.6, 10.2))
        if ref in ("Q1", "Q2") and not V5:
            fp.Reference().SetPosition(V(x, y + 2.6))
        if ref == "J4":
            for it in list(fp.GraphicalItems()):
                if it.GetLayer() == P.F_SilkS and P.ToMM(it.GetBoundingBox().GetTop()) < 0.4:
                    fp.Remove(it)
        for pad in fp.Pads():
            nn = pad.GetNetname()
            if (ref in ("J1", "J2")) or (ref.startswith("J1") and len(ref) == 3 and pad.GetNumber() == "3") \
                    or (nn == "GND" and pad.GetAttribute() == P.PAD_ATTRIB_SMD):
                pad.SetZoneConnection(P.ZONE_CONNECTION_FULL)
        if ref[0] == "R" and len(ref) == 2 and ref not in (("R9", "R1", "R2", "R3", "R4") if V5 else ("R9",)):
            fp.Reference().SetPosition(V(x + 13.2, y)); fp.Reference().SetTextAngleDegrees(0)

    # board outline with rounded look (simple rectangle)
    for (x1, y1), (x2, y2) in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
        s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT)
        s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)

    # hand-routed fused outputs: fuse pad2 -> LED resistor -> port pin 1 (3 mm, top)
    for k in range(1, 9):
        x = PX(k)
        track(b, nets[f"V{k}"], [(x, 71 + DY), (x, 79 + DY), (x, 86 + DY)], 3.0)

    # USB-C fan-out (fine pitch, hand-routed): D- joined in front of the pads, D+ behind
    def via(net, x, y):
        v = P.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(0.7)); v.SetDrill(mm(0.3))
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
    track(b, nets["VBUS"], [(133.0, 12.0), (133.0, 14.65)], 0.6)
    track(b, nets["GND"], [(133.0, 16.55), (133.0, 17.7)], 0.4); via("GND", 133.0, 17.7)
    track(b, nets["GND"], [(129.445, 18.525), (129.445, 16.7)], 0.4); via("GND", 129.445, 16.7)   # CH340C GND
    track(b, nets["GND"], [(132.6, 20.05), (133.0, 17.7)], 0.4)                                     # C21 GND
    # GND pins of the receptacle
    track(b, nets["GND"], [(128.25, Y), (128.25, 8.6), (129.6, 9.3)], 0.3); via("GND", 129.6, 9.3)
    track(b, nets["GND"], [(121.75, Y), (121.75, 8.6), (120.9, 9.4)], 0.3); via("GND", 120.9, 9.4)

    jy = 41 if VARIANT == "base" else 23          # J1 GND pad y
    for vx, dy in [] if V5 else [(180.5, -2.5), (182, -2.5), (186, -2.5), (187.5, -2.5), (180.5, 2.2), (187.5, 2.2)]:
        via("GND", vx, jy + dy)
    # both GND legs of each push button tied together (internally connected, keeps pours happy)
    for sx in (42.5, 54.5):
        track(b, nets["GND"], [(sx, 53), (sx + 6.5, 53)], 0.5, P.B_Cu)
    # module GND pins: short B.Cu taps so the pour always reaches them
    for gx, y0, y1 in [(36.73, 16.57, 14.3), (31.65, 16.57, 14.3),
                       (26.57, 39.43, 41.7), (49.43, 39.43, 41.7)]:
        track(b, nets["GND"], [(gx, y0), (gx, y1)], 0.6, P.B_Cu)
    if V5:
        V5.hand(b, P, nets, track, via)
    else:
        # regulator GND pad sits between two pads: give the bottom pour a solid tap
        track(b, nets["GND"], [(140.54, 51), (140.54, 54.5)], 0.8, P.B_Cu)
        track(b, nets["GND"], [(130, 51), (130, 54.5)], 0.8, P.B_Cu)
        cx1 = 168 if VARIANT == "base" else 160
        track(b, nets["GND"], [(cx1, 51), (cx1, 56)], 1.0, P.B_Cu)
        if VARIANT != "base":   # TVS anode to the GND pour
            track(b, nets["GND"], [(181.9, 47.5), (184.4, 47.5)], 1.0)
            for vy in (46.3, 47.5, 48.7):
                via("GND", 184.4, vy)
        if VARIANT == "V4":
            track(b, nets["+12V"], [(169.1375, 30.95), (169.1375, 38.46), (171, 38.46)], 0.3)   # CATHODE sense at Q4 drain
            track(b, nets["GND"], [(166.8625, 30.0), (165.2, 30.0)], 0.3); via("GND", 165.2, 30.0)
            track(b, nets["VCAP"], [(166.8625, 29.05), (166.8625, 27.6), (167.05, 26.6)], 0.3)
            for i in range(10):                                   # B.Cu drain copper -> top +12V zone
                for j in range(8):
                    vx, vy = 162.6 + 1.6 * i, 45.2 + 1.5 * j
                    if vx > 172.6 and vy < 50.5:                  # keep clear of D13 cathode pad
                        continue
                    v = P.PCB_VIA(b); v.SetPosition(V(vx, vy)); v.SetWidth(mm(0.8)); v.SetDrill(mm(0.4))
                    v.SetNet(nets["+12V"]); v.SetLocked(True); b.Add(v)

    # routing keepouts (removed again after autorouting)
    if V5:
        for pts, lay in V5.KEEP:
            for c in lay:
                zone(b, pts, P.F_Cu if c == "F" else P.B_Cu, rule=True, name="route_keepout")
    else:
        zone(b, BAND, P.F_Cu, rule=True, name="route_keepout")
    zone(b, [(119.6, 0.5), (130.4, 0.5), (130.4, 8.7), (119.6, 8.7)], P.F_Cu, rule=True, name="route_keepout_usb")
    za = zone(b, ANT, P.F_Cu, rule=True, name="ant")
    za.SetLayerSet(P.LSET(P.F_Cu).AddLayer(P.B_Cu))

    # silkscreen
    if V5:
        V5.silk(b, text, PX)
    else:
        ty = (14, 18) if VARIANT == "base" else (12, 15.5)
        rev = {"base": "rev 1.2", "V1": "rev 1.3-V1 (Fuse+TVS)", "V4": "rev 1.3-V4 (Ideal-Diode)"}[VARIANT]
        text(b, "8-PORT 12V PIXEL CONTROLLER", 165, ty[0], 2.0, bold=True)
        text(b, ("WT32-ETH01  |  WLED / ESPixelStick  |  " if VARIANT == "base" else "WT32-ETH01  |  WLED  |  ") + rev, 165, ty[1], 1.2)
    text(b, "USB-C", 117, 6, 1.0)
    text(b, "Ethernet", 7, 28, 1.2, rot=90)
    jl = P.PCB_TEXT(b); jl.SetText("JLCJLCJLCJLC"); jl.SetPosition(V(40, 63)); jl.SetLayer(P.B_SilkS)
    jl.SetTextSize(V(1.0, 1.0)); jl.SetTextThickness(mm(0.16)); jl.SetMirrored(True); b.Add(jl)
    if not V5:
        jy1 = 51 if VARIANT == "base" else 33
        text(b, "+12V", 178, jy1, 1.5, rot=90, bold=True)
        text(b, "GND", 178, jy1 - 10, 1.5, rot=90, bold=True)
        text(b, "12V IN", 184, 31, 1.5, bold=True) if VARIANT == "base" else text(b, "12V IN", 170.5, 22.5, 1.5, bold=True)
        if VARIANT == "V1":
            text(b, "30A", 166, 38.5, 1.2, rot=90)
    text(b, "I2C: 3V3 GND SDA SCL IO35" if V5 else "EXP: 3V3 GND IO17 IO36 IO39", 33, 11, 1.0)
    text(b, "BOOT", 45.75, 55.2, 1.0); text(b, "RESET", 57.75, 55.2, 1.0)
    text(b, "PWR", 126, 36, 1.0) if not V5 else (text(b, "PWR A", 65.6, 58.9, 1.0), text(b, "PWR B", 122, 62.7, 1.0))
    for k in range(1, 9):
        x = PX(k)
        text(b, f"PORT {k}", x + 5.08, 98 + DY, 1.3, bold=True)
        text(b, "+", x, 82.2 + DY, 1.2); text(b, "D", x + 5.08, 82.2 + DY, 1.2); text(b, "-", x + 10.16, 82.2 + DY, 1.2)
        text(b, "7.5A" if V5 else "5A", x + 4.6, 66 + DY, 1.0)
        text(b, "OK", x + 18.6, 79 + DY, 1.0)
    b.Save(PCBF)
    P.ExportSpecctraDSN(b, f"{D}/../route.dsn")
    print("placed, footprints:", len(b.GetFootprints()))

elif STAGE == "finish":
    strip_zone(PCBF, "route_keepout_usb")
    strip_zone(PCBF, "route_keepout")
    b = P.LoadBoard(PCBF)
    NETCODE = {}
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            NETCODE[pad.GetNetname()] = pad.GetNetCode()
    nets = {n: n for n in ("+12V", "GND", "+12V_IN")}
    if V5:
        for i, (net, pts, lay) in enumerate(V5.ZONES):
            for c in lay:
                zone(b, pts, P.F_Cu if c == "F" else P.B_Cu, net, prio=5 + i, name=f"{net}_{c}")
    else:
        zone(b, BAND, P.F_Cu, nets["+12V"], prio=2, name="12V_bus")
        if VIN:
            zone(b, VIN, P.F_Cu, "+12V_IN", prio=3, name="12V_IN_top")
            if VARIANT == "V1":
                zone(b, VIN, P.B_Cu, "+12V_IN", prio=3, name="12V_IN_bot")
        if VARIANT == "V4":
            zone(b, DRAIN, P.B_Cu, "+12V", prio=3, name="12V_drain_bot")
    edge = [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]
    zone(b, edge, P.F_Cu, nets["GND"], prio=0, name="GND_top")
    zone(b, edge, P.B_Cu, nets["GND"], prio=0, name="GND_bot")
    b.BuildConnectivity()
    filler = P.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    # GND stitching: a via wherever it fits inside the GND fill on both layers
    import math
    gnd = [z for z in b.Zones() if z.GetNetname() == "GND"]
    gcode = NETCODE["GND"]
    def inside(x, y, layer, r):
        for z in gnd:
            if z.IsOnLayer(layer):
                ps = z.GetFilledPolysList(layer)
                pts = [(x, y)] + [(x + r * math.cos(a * math.pi / 4), y + r * math.sin(a * math.pi / 4)) for a in range(8)]
                if all(ps.Contains(V(px, py)) for px, py in pts):
                    return True
        return False
    holes = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetDrillSize().x > 0:
                c = pd.GetPosition(); holes.append((P.ToMM(c.x), P.ToMM(c.y), P.ToMM(max(pd.GetDrillSize().x, pd.GetDrillSize().y)) / 2))
    for t in b.GetTracks():
        if t.Type() == P.PCB_VIA_T:
            c = t.GetPosition(); holes.append((P.ToMM(c.x), P.ToMM(c.y), 0.15 if t.GetDrillValue() <= P.FromMM(0.3) else 0.2))
    smdb = []
    if V5:
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                if pd.GetAttribute() == P.PAD_ATTRIB_SMD:
                    bb = pd.GetBoundingBox()
                    smdb.append((P.ToMM(bb.GetLeft()) - .4, P.ToMM(bb.GetRight()) + .4, P.ToMM(bb.GetTop()) - .4, P.ToMM(bb.GetBottom()) + .4))
    def far(x, y):
        if any(l < x < r and t < y < u for l, r, t, u in smdb):
            return False
        return all(math.hypot(x - hx, y - hy) > hr + 0.15 + 0.5 for hx, hy, hr in holes)
    nvia = 0
    yy = 3.0
    while yy < H - 2:
        xx = 3.0
        while xx < W - 2:
            if not (59 < xx < 67 and 14 < yy < 42) and far(xx, yy) and inside(xx, yy, P.F_Cu, 0.75) and inside(xx, yy, P.B_Cu, 0.75):
                v = P.PCB_VIA(b); v.SetPosition(V(xx, yy)); v.SetWidth(mm(0.7)); v.SetDrill(mm(0.3))
                v.SetNetCode(gcode); b.Add(v); nvia += 1
                holes.append((xx, yy, 0.15))
            xx += 6.0
        yy += 6.0
    filler.Fill(b.Zones())
    # targeted: every GND fragment gets a via to the other layer if one fits
    for rnd in range(3):
        added = 0
        for z in gnd:
            for L, O in ((P.F_Cu, P.B_Cu), (P.B_Cu, P.F_Cu)):
                if not z.IsOnLayer(L): continue
                ps = z.GetFilledPolysList(L)
                for i in range(ps.OutlineCount()):
                    bb = ps.Outline(i).BBox()
                    x0, y0, x1, y1 = P.ToMM(bb.GetX()), P.ToMM(bb.GetY()), P.ToMM(bb.GetRight()), P.ToMM(bb.GetBottom())
                    one = P.SHAPE_POLY_SET(); one.AddOutline(ps.Outline(i))
                    done = False
                    yy = y0 + 0.5
                    while yy < y1 and not done:
                        xx = x0 + 0.5
                        while xx < x1 and not done:
                            pts = [(xx, yy)] + [(xx + 0.7 * math.cos(a * math.pi / 4), yy + 0.7 * math.sin(a * math.pi / 4)) for a in range(8)]
                            if (not (59 < xx < 67 and 14 < yy < 42)) and far(xx, yy) \
                                    and all(one.Contains(V(px, py)) for px, py in pts) and inside(xx, yy, O, 0.7):
                                v = P.PCB_VIA(b); v.SetPosition(V(xx, yy)); v.SetWidth(mm(0.7)); v.SetDrill(mm(0.3))
                                v.SetNetCode(gcode); b.Add(v); holes.append((xx, yy, 0.15)); nvia += 1; added += 1
                                done = True
                            xx += 0.5
                        yy += 0.5
        filler.Fill(b.Zones())
        if not added:
            break
    print("stitching vias:", nvia)
    b.Save(PCBF)
    print("zones filled")
