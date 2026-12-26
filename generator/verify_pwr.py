"""Unabhaengige Pruefung PixelPower10: Soll-Netze gegen Platine."""
import sys, pcbnew as P
b = P.LoadBoard(sys.argv[1]); n = {(f.GetReference(), p.GetNumber()): p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
G = n["J1", "1"]; I = n["J1", "2"]; V = n["F1", "2"]
ok = [G == "GND", n["F1", "1"] == I, len({G, I, V}) == 3, n["C1", "1"] == n["D1", "1"] == n["R1", "1"] == V, n["C1", "2"] == n["D1", "2"] == n["D2", "1"] == G, n["R1", "2"] == n["D2", "2"]]
for k in range(11, 21):
    ok += [n[f"F{k}", "1"] == V, n[f"F{k}", "2"] == n[f"J{k}", "1"] == n[f"R{k}", "1"], n[f"R{k}", "2"] == n[f"D{k}", "2"], n[f"D{k}", "1"] == n[f"J{k}", "2"] == G]
ok.append(len({n[f"J{k}", "1"] for k in range(11, 21)} | {V, I, G}) == 13)
print("ALLES OK" if all(ok) else "FEHLER", len(ok), "Regeln")
