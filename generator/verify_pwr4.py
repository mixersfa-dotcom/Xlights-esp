"""Unabhaengige Pruefung PixelPower4: Soll-Netze gegen Platine."""
import sys, pcbnew as P
b = P.LoadBoard(sys.argv[1]); n = {(f.GetReference(), p.GetNumber()): p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
I = n["J1", "1"]; G = n["J1", "2"]; V = n["F1", "2"]
ok = [G == "GND", n["F1", "1"] == I, len({G, I, V}) == 3, n["C1", "1"] == n["D1", "1"] == n["R1", "1"] == V, n["C1", "2"] == n["D1", "2"] == n["D2", "1"] == G, n["R1", "2"] == n["D2", "2"]]
for k in "1234":
    i, o = f"J2{k}", f"J1{k}"
    ok += [n[i, "2"] == n[o, "2"] != "", n[i, "3"] == n[o, "3"] == G, n["F1" + k, "1"] == V, n["F1" + k, "2"] == n[o, "1"] == n["R1" + k, "1"],
           n["R1" + k, "2"] == n["D1" + k, "2"], n["D1" + k, "1"] == G,
           n[i, "1"] == "" or n[i, "1"].startswith("unconnected")]
ok.append(len({n[f"J1{k}", p] for k in "1234" for p in "12"} | {V, I, G}) == 11)
print("ALLES OK" if all(ok) else "FEHLER %s" % ok, len(ok), "Regeln")
