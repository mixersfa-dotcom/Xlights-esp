"""Drop power nets (done by zones / hand tracks) from DSN and add a wide class for +5V/+3V3."""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src).read()
DROP = {"+12V", "GND"} | {f"V{k}" for k in range(1, 9)}
WIDE = ["+5V", "+3V3"]

out, i = [], 0
for m in re.finditer(r"\(net (\S+)\s", t):
    pass
# remove (net NAME ...) blocks inside (network
def drop_block(text, name):
    m = re.search(r"\n\s*\(net %s\n" % re.escape(name), text)
    if not m:
        return text
    s = m.start() + 1
    d, j = 0, s
    while True:
        c = text[j]
        if c == "(":
            d += 1
        elif c == ")":
            d -= 1
            if d == 0:
                break
        j += 1
    return text[:s] + text[j + 1:]

for n in DROP:
    t = drop_block(t, n)
m = re.search(r"\(class kicad_default \"\"(.*?)\(circuit", t, re.S)
names = [n for n in m.group(1).split() if n not in DROP and n not in WIDE]
newcls = ('(class kicad_default "" ' + " ".join(names) + "\n      (circuit")
t = t[:m.start()] + newcls + t[m.end():]
wide = ('    (class power "" ' + " ".join(WIDE) +
        "\n      (circuit (use_via Via[0-1]_800:400_um))\n      (rule (width 800) (clearance 300))\n    )\n")
k = t.index("    (class kicad_default")
t = t[:k] + wide + t[k:]
open(dst, "w").write(t)
print("ok", len(names))
