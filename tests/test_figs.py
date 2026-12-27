"""Free-body diagrams in the book's figures: python3 tests/test_figs.py
Every arrow is long enough to read on a phone, none is dwarfed by the others, and F_net is the sum of its diagram's
arrows (kit.Fig.fnet draws it so; no figure may draw one with a length of its own). A force that is not along the axes
has its two components, dashed, which add up to it. Writes nothing."""
import glob, os, re, sys
from math import cos, sin, radians, hypot
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(os.path.dirname(HERE), 'tools', 'figs'); sys.path.insert(0, D)
import importlib, kit
MIN_ARROW, MIN_RATIO = 25, 0.2          # units (a figure 440 wide is about 350 px on a phone); shortest against longest
figs, bad = [], []
kit.Fig.save = lambda self, *a, **k: figs.append(self) or self.name
for f in sorted(glob.glob(D + '/*figs*.py')):
    src = open(f, encoding='utf8').read(); m = importlib.import_module(os.path.basename(f)[:-3])
    if re.search(r"\.net\([^\n]*F\}_net", src): bad.append(os.path.basename(f) + ": draws F_net with a length of its own: use fnet()")
    for n in re.findall(r'^def (hw\w+)\(\)', src, re.M): getattr(m, n)()
count = split = 0
off = lambda ang, axis: min((ang - axis) % 90, 90 - (ang - axis) % 90) > 0.5
for g in figs:
    for i, F in enumerate(g.fbds):
        axes = [0] + [d['ang'] % 90 for d in F]; axis = min(axes, key=lambda a: (sum(off(d['ang'], a) for d in F), a != 0))
        tilted = [d for d in F if off(d['ang'], axis)]; P = [p[2:] for p in getattr(g, 'comps', [])]; split += len(tilted)
        for d in tilted:
            v = (d['len'] * cos(radians(d['ang'])), d['len'] * sin(radians(d['ang'])))
            pairs = [(p, q) for p in P for q in P if p is not q and hypot(p[0] + q[0] - v[0], p[1] + q[1] - v[1]) < 1 and abs(p[0] * q[0] + p[1] * q[1]) < 1]
            if not pairs: bad.append(f"{g.name}, diagram {i + 1}: a force at {d['ang']} degrees without its two components")
            elif min(hypot(*p) for p in pairs[0]) < MIN_ARROW: bad.append(f'{g.name}, diagram {i + 1}: a component too short to read')
        L = [d['len'] for d in F] + [n for j, n in g.nets if j == i]; count += 1
        if min(L) < MIN_ARROW or min(L) < MIN_RATIO * max(L): bad.append(f'{g.name}, diagram {i + 1}: lengths {[round(x, 1) for x in L]}')
print(len(figs), 'figures,', count, 'free-body diagrams,', split, 'forces split,', len(bad), 'wrong')
for b in bad: print('  ' + b)
sys.exit(1 if bad or not count else 0)
