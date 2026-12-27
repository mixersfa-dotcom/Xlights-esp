"""Layout PixelPower4, komplett von Hand (kein Autorouter). usage: gen_pcb_pwr4.py <projdir> <netlist.xml>"""
import json, math, sys, xml.etree.ElementTree as ET, pcbnew as P
from design import PROJECT, parts
from design_pwr4 import N
D, NX = sys.argv[1:3]
mm = P.FromMM; V = lambda x, y: P.VECTOR2I(mm(x), mm(y))
W, H, PIT, X0 = 128.0, 64.0, 22.5, 36.0
X = lambda k: X0 + PIT * (k - 1)
b = P.BOARD(); ds = b.GetDesignSettings(); b.SetCopperLayerCount(2)
ds.m_TrackMinWidth = ds.m_MinClearance = ds.m_ViasMinAnnularWidth = mm(.2); ds.m_ViasMinSize = mm(.7)
ds.m_MinThroughDrill = mm(.3); ds.m_HoleToHoleMin = mm(.5); ds.m_CopperEdgeClearance = mm(.3)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(.2)); nc.SetTrackWidth(mm(.3)); nc.SetViaDiameter(mm(.8)); nc.SetViaDrill(mm(.4))
nets, pin = {}, {}
for n in ET.parse(NX).getroot().iter("net"):
    nm = n.get("name").lstrip("/"); ni = P.NETINFO_ITEM(b, nm); b.Add(ni); nets[nm] = ni
    for nd in n.iter("node"): pin[(nd.get("ref"), nd.get("pin"))] = ni
uu = json.load(open(f"{D}/.uuids.json"))
pl = {"J1": (10, 15, 270), "F1": (25, 10, 270), "C1": (22, 36, 0), "D1": (27, 45.5, 180), "R1": (27, 51, 180), "D2": (11.5, 51, 0),
      "H1": (4, 4, 0), "H2": (W - 4, 4, 0), "H3": (4, H - 4, 0), "H4": (W - 4, H - 4, 0)}
for k in range(1, N + 1):
    x = X(k)                                       # DATA von IN und OUT liegt in derselben Spalte (x + 5.08)
    pl[f"J{20+k}"] = (x + 10.16, 14, 180); pl[f"F{10+k}"] = (x + 9.2, 35, 180); pl[f"R{10+k}"] = (x, 43, 0)
    pl[f"D{10+k}"] = (x + 17, 43, 180); pl[f"J{10+k}"] = (x, 50, 0)


def text(s, x, y, size=1.2, rot=0, bold=False, layer=P.F_SilkS):
    t = P.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(max(.16, size * (.2 if bold else .16)))); t.SetTextAngleDegrees(rot); t.SetMirrored(layer == P.B_SilkS); b.Add(t)


def track(net, pts, w, layer=P.F_Cu):
    for a, c in zip(pts, pts[1:]):
        t = P.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); b.Add(t)


KEEP = []
def zone(net, pts, layer, prio):
    z = P.ZONE(b); z.SetLayer(layer); ol = P.SHAPE_POLY_SET(); ol.NewOutline()
    for p in pts: ol.Append(mm(p[0]), mm(p[1]))
    KEEP.append(ol); z.SetOutline(ol); z.SetNetCode(nets[net].GetNetCode()); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(.4)); z.SetMinThickness(mm(.3)); z.SetThermalReliefGap(mm(.4)); z.SetThermalReliefSpokeWidth(mm(.8))
    z.SetPadConnection(P.ZONE_CONNECTION_THERMAL if net == "GND" else P.ZONE_CONNECTION_FULL); z.SetZoneName(net); b.Add(z)


REFPOS = {"J1": (14.5, 7.4, 0), "F1": (25, 26.3, 0), "C1": (25, 30, 0), "D1": (19.4, 41.9, 0), "R1": (22, 53.6, 0)}
for p in parts():
    if p["ref"][0] == "#": continue
    lib, name = p["fp"].split(":"); ref = p["ref"]
    fp = P.FootprintLoad(f"/usr/share/kicad/footprints/{lib}.pretty", name)
    fp.SetFPID(P.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(p["value"])
    x, y, r = pl[ref]; fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r); fp.SetPath(P.KIID_PATH("/" + uu[ref]))
    for pad in fp.Pads():
        ni = pin.get((ref, pad.GetNumber()))
        if ni: pad.SetNet(ni)
        if ref == "J1" or (ref[0] == "J" and pad.GetNumber() == "3" and ref[1] == "1"): pad.SetZoneConnection(P.ZONE_CONNECTION_FULL)
    b.Add(fp); R = fp.Reference(); R.SetTextSize(V(.9, .9)); R.SetTextThickness(mm(.16)); R.SetKeepUpright(True)
    k = int(ref[2:]) if ref[0] in "FRDJ" and len(ref) == 3 else 0
    pos = REFPOS.get(ref) or ({"F": (X(k) + 4.6, 38.6, 0), "R": (X(k) + 5.08, 40.9, 0), "D": (X(k) + 15.7, 46.1, 0)}.get(ref[0]) if k else None)
    if pos: R.SetPosition(V(*pos[:2])); R.SetTextAngleDegrees((pos[2] - r) % 360)
    if ref[0] == "H" or ref == "D2" or (k and ref[0] == "J"): R.SetVisible(False)
for a, c in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
    s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
for k in range(1, N + 1):
    x = X(k)
    track(f"O{k}", [(x, 35), (x, 50)], 3.0)
    track(f"LED{k}", [(x + 10.16, 43), (x + 14.46, 43)], .4)
    track(f"DATA{k}", [(x + 5.08, 14), (x + 12.3, 21.22), (x + 12.3, 42.78), (x + 5.08, 50)], .5, P.B_Cu)
    text(f"IN {k}", x + 5.08, 2.3, 1.3, bold=True); text(f"OUT {k}", x + 5.08, 62, 1.3, bold=True)
    for i, (t, u) in enumerate(zip("-D+", "+D-")):
        text(t, x + 5.08 * i, 18.4, 1.2); text(u, x + 5.08 * i, 46.4 if i else 45.9, 1.2)
track("PWRLED", [(16.84, 51), (14.04, 51)], .4)
b.Save(f"{D}/{PROJECT}.kicad_pcb"); placed = b                 # Flaechen auf der neu geladenen Platine fuellen
b = P.LoadBoard(f"{D}/{PROJECT}.kicad_pcb"); nets = {n: b.FindNet(n) for n in nets}
IN = [(3, 8), (3, 5), (29.5, 5), (29.5, 14.4), (16, 14.4), (16, 19.8), (3, 19.8)]
IN = [(3, 9)] + [(8.5, 9), (8.5, 5)] + IN[2:]
BUS = [(17.5, 15.2), (31, 15.2), (31, 21), (W - 4, 21), (W - 4, 38.5), (31, 38.5), (31, 53), (24.5, 53), (24.5, 41), (17.5, 41)]
for l in (P.F_Cu, P.B_Cu): zone("IN", IN, l, 5)
zone("+V", BUS, P.F_Cu, 4)
zone("+V", [(17.5, 15.2), (31, 15.2), (31, 30), (17.5, 30)], P.B_Cu, 4)      # Verstaerkung am Sicherungsausgang
for i in range(7):
    for j in range(3):
        v = P.PCB_VIA(b); v.SetPosition(V(19 + 1.7 * i, 25.6 + 1.6 * j)); v.SetWidth(mm(.8)); v.SetDrill(mm(.4)); v.SetNet(nets["+V"]); b.Add(v)
E = [(.5, .5), (W - .5, .5), (W - .5, H - .5), (.5, H - .5)]
for l in (P.F_Cu, P.B_Cu): zone("GND", E, l, 0)
text("PIXELPOWER4", 52, 24.2, 2.2, bold=True); text("4-CH INJECTOR + DATA LOOP", 79, 23.4, 1.1); text("MAX 20A / 5A PER CH", 79, 25.4, 1.1)
text("[  ] 5V   [  ] 12V", 105, 24.4, 1.6, bold=True); text("IN +  NOT CONNECTED", 52, 27.8, 1.0); text("rev 1.0", 105, 27.6, 1.0)
text("DC IN", 14, 3.4, 1.5, bold=True); text("+", 19.2, 16.2, 2.0, bold=True); text("GND", 15.4, 30.2, 1.3, bold=True); text("25A", 29.1, 7, 1.0, rot=90)
text("PWR", 12.8, 54.4, 1.0)
text("JLCJLCJLCJLC", 60, 57, 1.0, layer=P.B_SilkS)
fl = P.ZONE_FILLER(b); b.BuildConnectivity(); fl.Fill(b.Zones())
gz = {z.GetLayer(): z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname() == "GND"}
holes = [(P.ToMM(q.GetPosition().x), P.ToMM(q.GetPosition().y), P.ToMM(q.GetDrillSize().x) / 2) for f in b.GetFootprints() for q in f.Pads() if q.GetDrillSize().x]
holes += [(P.ToMM(t.GetPosition().x), P.ToMM(t.GetPosition().y), .2) for t in b.GetTracks() if t.Type() == P.PCB_VIA_T]
ring = lambda x, y: [(x, y)] + [(x + .75 * math.cos(a * math.pi / 4), y + .75 * math.sin(a * math.pi / 4)) for a in range(8)]
y = 2.5; n = 0
while y < H - 2:
    x = 2.5
    while x < W - 2:
        if all(math.hypot(x - a, y - c) > r + .65 for a, c, r in holes) and all(g.Contains(V(*q)) for g in gz.values() for q in ring(x, y)):
            v = P.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(.7)); v.SetDrill(mm(.3)); v.SetNet(nets["GND"]); b.Add(v); n += 1
        x += 3.3
    y += 4
fl.Fill(b.Zones()); b.Save(f"{D}/{PROJECT}.kicad_pcb"); print("vias", n)
final = P.LoadBoard(f"{D}/{PROJECT}.kicad_pcb")
P.WriteDRCReport(final, "/tmp/drc_pwr.rpt", P.EDA_UNITS_MILLIMETRES, True)
