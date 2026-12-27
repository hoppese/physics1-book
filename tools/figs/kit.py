"""tools/figs/kit.py: the drawing kit for the book's still figures (the standard is tools/figs/FIGURES.md).

A figure is a Fig; every drawing method returns a piece of SVG (a string) and nothing is drawn until fig.add(piece).
Coordinates are the figure's own units (one unit = one CSS pixel on a laptop), y DOWN, angles in degrees with
0 = right and 90 = up (on the screen). Colours are ROLES ('force', 'vel', 'ink', ...; see PALETTE), never hex values:
each SVG carries its own light and dark colours, because a page shows it through <img>.

    import kit
    fig = kit.Fig('hw10-lamp', 300, 220, 'Alt text: what the picture shows.')
    fig.add(fig.fbd(150, 110, [('\\vec{F}_T', 90, 70), ('\\vec{F}_G', 270, 70)]))
    fig.save()                      # -> pages/img/hw10-lamp.svg, and warns about overlapping labels

Labels in maths ("math markup", see math()): 'F_N', '\\vec{F}_\\text{net}' is written '\\vec{F}_net', 'v_0',
'θ = 30°', 'm = 2.0 kg', 'Δx', 'a = 2.5 m/s^2'. Single letters are italic, words and units upright, subscripts
upright except x, y, z.
"""
import math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.normpath(os.path.join(HERE, '..', '..', 'pages', 'img'))

# ---- colours: (light, dark). The page background is --bg in hw.css; figures sit straight on it. -----------------------
PALETTE = {
    # page
    'bg': ('#fbfaf7', '#0f1418'),       # page background: label halos
    'ink': ('#1b2229', '#e6ebef'),      # outlines, the names of things, the FBD dot
    'muted': ('#5c6670', '#9aa6b1'),    # descriptions, axes of an FBD, tick labels, leaders, dimension lines
    'faint': ('#a7aeb5', '#56616b'),    # a ghost (an earlier position), construction lines
    'grid': ('#e8e5de', '#1f2932'),     # graph grid lines
    'rule': ('#d9d5cc', '#2b3641'),     # panel dividers
    # physics roles
    'force': ('#c15c00', '#ffb062'),    # every force (the drills' "given force" orange)
    'vel': ('#1f63a8', '#7fb6e2'),      # velocity (blue = motion, as in the lab handouts)
    'acc': ('#7a3fb5', '#c9a3ff'),      # acceleration
    'disp': ('#2e7d4f', '#7ccf9c'),     # displacement and position; also the area under a v-t graph
    'key': ('#0e7c86', '#5ccbd2'),      # the one angle or quantity the text is about; a resultant
    'plot': ('#1b2229', '#e6ebef'),     # a graph's line when it is not a velocity/position role
    # energy bars (as in Energy Track and the Forces Bench energy graph)
    'K': ('#2f6fb8', '#6cb8ff'), 'Ug': ('#2e8540', '#7fd68f'), 'Us': ('#8a4fb0', '#c99af0'),
    'Eth': ('#c4561b', '#ff9f6b'), 'W': ('#9a6f00', '#f0c860'),
    'lit': ('#f6d77a', '#f0c860'),      # a lit bulb, a flame
    # things
    'obj': ('#e9e5dc', '#2e3842'),      # a block, a box, a lamp shade: plain fill
    'obj2': ('#d2ccbf', '#3d4955'),     # its shaded side
    'edge': ('#4e4a44', '#aab4bd'),     # the outline of a thing
    'surf': ('#e2dccf', '#232c35'),     # ground, ramps, ceilings: fill
    'hatch': ('#a39a8a', '#5d6976'),    # their hatching
    'wood': ('#dcbd8a', '#7b5f3a'), 'wood2': ('#c49e64', '#6a5032'), 'woodline': ('#8a6230', '#c9a46a'),
    'metal': ('#c9ced4', '#5d666f'), 'metal2': ('#8d959d', '#3c444c'),
    'paint': ('#c8463a', '#c65a4f'), 'paint2': ('#9c3128', '#8f3b33'),   # a car's body
    'glass': ('#d3e3f0', '#2e4458'),
    'tire': ('#2c2f33', '#454c54'), 'rim': ('#c3c9cf', '#8a939c'),
    'rope': ('#c8a96e', '#a08756'), 'rope2': ('#7a5f32', '#d9c08f'),
    'cord': ('#3b3f44', '#c3cad1'),
    'person': ('#4d5965', '#b3bfca'), 'person2': ('#9a8670', '#8f7b66'),   # people: two neutral tones
    'tail': ('#ff6f5e', '#ff7a6a'),     # a car's tail lights
}
# what each vector role looks like: shaft width, head length, head half-width
VSTYLE = {'force': (2.6, 13, 5.2), 'vel': (2.4, 12, 4.8), 'acc': (2.4, 12, 4.8), 'disp': (2.2, 11, 4.4),
          'key': (2.4, 12, 4.8)}
VDEF = (2.0, 11, 4.4)
# energy names -> colour role
EROLE = {'K': 'K', 'U_g': 'Ug', 'U_s': 'Us', 'E_th': 'Eth', 'W': 'W', 'W_ext': 'W'}

SANS = 'system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif'
SERIF = '"STIX Two Text","STIX Two Math","Cambria Math",Cambria,Georgia,"Times New Roman",serif'
SIZES = {'nm': 15, 'ds': 14, 'mt': 18, 'tk': 13.5, 'nt': 12.5, 'pt': 14}   # names, descriptions, maths, ticks, note, panel titles

# The same hues for LETTERING on the light page: a shade darker, so words and symbols reach 4.5 to 1 (WCAG AA). Lines and
# arrows keep PALETTE. The same idea and values as the benches' text colors (Intro-physics-sims/docs/CONVENTIONS.md).
TEXT = {'force': '#a84f00', 'disp': '#27704a', 'key': '#0b6d76', 'K': '#2a64a8', 'Ug': '#26713a', 'Eth': '#aa4915', 'W': '#7f5b00'}


def _style():
    lt = ';'.join(f'--{k}:{v[0]}' for k, v in PALETTE.items())
    dk = ';'.join(f'--{k}:{v[1]}' for k, v in PALETTE.items())
    tx = ';'.join(f'--{k}:{v}' for k, v in TEXT.items())
    return ('<style>'
            f'.bf{{{lt}}}'
            f'@media (prefers-color-scheme:dark){{.bf{{{dk}}}}}'
            f'.bf text{{font-family:{SANS};fill:var(--ink);paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round}}'
            '.bf .nh{stroke:none}'
            f'.bf .nm{{font-size:{SIZES["nm"]}px;font-weight:600}}'
            f'.bf .ds{{font-size:{SIZES["ds"]}px;fill:var(--muted)}}'
            f'.bf .mt{{font-family:{SERIF};font-size:{SIZES["mt"]}px}}'
            f'.bf .tk{{font-size:{SIZES["tk"]}px;fill:var(--muted);font-variant-numeric:tabular-nums;stroke-width:3px}}'
            f'.bf .nt{{font-size:{SIZES["nt"]}px;font-style:italic;fill:var(--muted)}}'
            f'.bf .pt{{font-size:{SIZES["pt"]}px;font-weight:600;fill:var(--muted);letter-spacing:.02em}}'
            f'@media not all and (prefers-color-scheme:dark){{.bf text{{{tx}}}}}'
            '</style>')


# ---- small helpers ------------------------------------------------------------------------------------------------
def f(n):
    """A number for SVG: at most one decimal."""
    r = round(n, 1)
    return str(int(r)) if r == int(r) else str(r)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def c(role):
    """A colour role -> CSS value (var(--role)); 'none' stays none."""
    if role is None or role == 'none':
        return 'none'
    if role not in PALETTE:
        raise ValueError(f'unknown colour role {role!r}: use one of {", ".join(PALETTE)}')
    return f'var(--{role})'


def st(stroke=None, fill=None, width=None, dash=None, extra=''):
    """A style="" attribute from roles."""
    s = []
    s.append(f'stroke:{c(stroke)}' if stroke else 'stroke:none')
    s.append(f'fill:{c(fill)}' if fill else 'fill:none')
    if width is not None:
        s.append(f'stroke-width:{f(width) if isinstance(width, (int, float)) else width}')
    if dash:
        s.append(f'stroke-dasharray:{dash}')
    if extra:
        s.append(extra)
    return f' style="{";".join(s)}"'


def pt(x, y, ang, d, up=0):
    """The point at distance d from (x, y) in direction ang (degrees, 90 = up), moved `up` to its left side
    (perpendicular, counterclockwise). Use it for points on an incline: pt(x0, y0, 30, 120, 10)."""
    a = math.radians(ang)
    return (x + d * math.cos(a) - up * math.sin(a), y - d * math.sin(a) - up * math.cos(a))


def unit(ang):
    a = math.radians(ang)
    return math.cos(a), -math.sin(a)


class Part(str):
    """An SVG piece that also carries geometry (e.g. truck().bed, incline().top). Use it like a string."""
    def __new__(cls, s, **geo):
        o = str.__new__(cls, s)
        o.__dict__.update(geo)
        return o


# ---- text widths (average advance widths of STIX Two, Georgia and Times; system sans) -----------------------------------
_CH = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~αβγδεθλμπρστφωΔΘΣΩ°−·²³′×→≈≤≥"
_W_ITAL = [239,312,389,572,535,778,736,205,349,349,454,679,254,341,254,378,536,475,518,516,520,508,520,497,530,520,320,320,673,679,673,460,922,654,619,655,724,626,598,715,765,355,453,672,576,876,716,720,597,720,644,532,595,737,639,907,653,593,588,370,387,370,515,552,352,536,516,435,539,443,299,508,537,285,280,490,279,809,551,507,533,524,411,396,308,544,470,728,466,483,419,380,306,380,579,562,524,456,491,407,518,474,544,563,514,529,401,620,697,629,723,604,765,406,679,269,391,391,275,658,1000,596,596,596]
_W_SERIF = [242,316,385,572,535,781,741,194,350,350,461,642,255,341,255,378,536,475,518,516,520,508,520,499,530,520,278,278,636,642,636,444,918,704,646,660,734,630,581,722,771,360,434,706,600,904,744,734,578,734,676,540,611,744,690,954,699,661,602,352,377,352,531,552,352,476,527,448,538,464,322,498,553,285,278,526,282,837,556,518,536,527,374,405,313,548,493,736,495,492,449,407,281,407,580,561,535,474,496,423,516,493,556,566,524,552,415,625,678,657,735,597,766,408,642,298,391,391,279,621,1000,596,596,596]
_W_SANS = [241,272,379,580,580,849,668,222,328,328,395,594,246,381,246,279,581,500,561,574,580,571,587,552,578,587,246,246,594,594,594,523,945,651,636,704,700,610,569,742,711,251,498,634,540,832,711,755,622,755,661,630,596,709,649,934,651,640,614,300,279,300,537,542,417,529,555,500,555,534,291,552,548,214,214,493,213,818,542,543,553,552,321,483,290,542,491,719,484,493,484,328,238,328,594,579,562,509,541,472,559,514,575,661,557,605,437,663,750,651,758,610,747,400,594,274,318,325,201,594,953,577,577,577]
_WI = dict(zip(_CH, _W_ITAL)); _WS = dict(zip(_CH, _W_SERIF)); _WN = dict(zip(_CH, _W_SANS))


def text_width(s, size, kind='sans', bold=False):
    t = _WN if kind == 'sans' else _WI if kind == 'ital' else _WS
    return sum(t.get(ch, 600) for ch in s) / 1000 * size * (1.05 if bold else 1)


# ---- math markup -> runs ------------------------------------------------------------------------------------------
GREEK_UP = set('ΓΔΘΛΞΠΣΦΨΩ')
# upright words in maths (anything else of 2-3 letters is a product of variables: mg, rF, at, kx, mgh)
WORDS = {'kg', 'km', 'cm', 'mm', 'Hz', 'Pa', 'rad', 'rev', 'min', 'max', 'net', 'cos', 'sin', 'tan', 'kJ', 'kN', 'kW',
         'MJ', 'mph', 'rpm', 'and', 'or', 'for'}
_TALL = set('bdfhklt') | set('ABCDEFGHIJKLMNOPQRSTUVWXYZ') | GREEK_UP | set('βδθλ')
_DESC = set('gjpqyβγμρφ,')


def _runs(s):
    """Parse math markup into runs: dicts t (text), it (italic), lvl (0 base, -1 sub, 1 sup), vec (arrow over).
    Rules: letters are italic (variables; 'mg', 'rF' are products), except words in WORDS and words of four or more
    letters, which are upright (units, 'net', 'cos', 'before');
    lowercase Greek italic, capital Greek upright (Δ); digits upright; the word right after a number is a unit
    (upright); '-' is a minus sign. Subscripts are upright except a lone x, y or z. Markup: _N or _{net} subscript,
    ^2 or ^{2} superscript, \\vec{F} arrow over, `text` forces upright, *mg* forces italic."""
    out = []
    i, n = 0, len(s)
    unit_next = False   # the next word is a unit

    def add(t, it, lvl=0, vec=False):
        if out and out[-1]['it'] == it and out[-1]['lvl'] == lvl and not vec and not out[-1]['vec']:
            out[-1]['t'] += t
        else:
            out.append(dict(t=t, it=it, lvl=lvl, vec=vec))

    def group(j):
        """Return (content, next index) for '{...}' or one character at j."""
        if j < n and s[j] == '{':
            k = s.index('}', j)
            return s[j + 1:k], k + 1
        if s.startswith('\\text{', j):
            k = s.index('}', j)
            return s[j + 6:k], k + 1
        # a subscript word without braces: letters/digits up to a non-alnum (so F_net and v_0 work)
        k = j
        while k < n and (s[k].isalnum()) and k - j < 4:
            k += 1
        return s[j:max(k, j + 1)], max(k, j + 1)

    while i < n:
        ch = s[i]
        if s.startswith('\\vec', i):
            j = i + 4
            while j < n and s[j] == ' ':
                j += 1
            body, i = group(j)
            add(body, not (body in GREEK_UP), 0, True)
            continue
        if ch in '_^':
            body, i = group(i + 1)
            lvl = -1 if ch == '_' else 1
            for m in re.finditer(r'`[^`]*`|\*[^*]*\*|[A-Za-z]+|[Ͱ-Ͽ]|[^A-Za-zͰ-Ͽ`*]+', body):
                t = m.group(0)
                if t[0] == '`':
                    add(t[1:-1], False, lvl)
                elif t[0] == '*':
                    add(t[1:-1], True, lvl)
                elif lvl == -1:
                    add(t, t in ('x', 'y', 'z') or (len(t) == 1 and 'α' <= t <= 'ω'), lvl)
                else:
                    add(t.replace('-', '−'), len(t) == 1 and t.isalpha() and t not in GREEK_UP and not t.isdigit(), lvl)
            continue
        if ch == '`':
            k = s.index('`', i + 1); add(s[i + 1:k], False); i = k + 1; unit_next = False; continue
        if ch == '*':
            k = s.index('*', i + 1); add(s[i + 1:k], True); i = k + 1; unit_next = False; continue
        m = re.match(r'[A-Za-z]+', s[i:])
        if m:
            w = m.group(0)
            add(w, not unit_next and w not in WORDS and len(w) < 4)
            i += len(w)
            # a unit may continue: m/s, kg·m
            if unit_next and i < n and s[i] in '/·':
                add(s[i], False); i += 1
                continue
            unit_next = False
            continue
        m = re.match(r'\d+(?:[.,]\d+)?', s[i:])
        if m:
            add(m.group(0), False); i += len(m.group(0))
            if i < n and s[i] == ' ':
                add(' ', False); i += 1; unit_next = True
            continue
        if 'Ͱ' <= ch <= 'Ͽ':
            add(ch, ch not in GREEK_UP); i += 1; unit_next = False; continue
        if ch == '-':
            add('−', False); i += 1; continue
        add(ch, False)
        if ch not in ' /·':
            unit_next = False
        i += 1
    return out


def _run_size(r, size):
    return size * (0.7 if r['lvl'] else 1)


def math_width(s, size=None):
    size = size or SIZES['mt']
    return sum(text_width(r['t'], _run_size(r, size), 'ital' if r['it'] else 'serif') for r in _runs(s))


# ---- geometry for label placement -----------------------------------------------------------------------------------
def _seg_box_dist(x1, y1, x2, y2, b):
    """Distance from segment to box (x0, y0, x1, y1); 0 if they touch."""
    bx0, by0, bx1, by1 = b
    if _seg_hits_box(x1, y1, x2, y2, b):
        return 0
    best = 1e9
    for (px, py) in ((bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)):
        best = min(best, _pt_seg(px, py, x1, y1, x2, y2))
    for (px, py) in ((x1, y1), (x2, y2)):
        dx = max(bx0 - px, 0, px - bx1); dy = max(by0 - py, 0, py - by1)
        best = min(best, math.hypot(dx, dy))
    return best


def _pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


def _seg_hits_box(x1, y1, x2, y2, b):
    bx0, by0, bx1, by1 = b
    # Liang-Barsky clip
    t0, t1 = 0.0, 1.0
    dx, dy = x2 - x1, y2 - y1
    for p, q in ((-dx, x1 - bx0), (dx, bx1 - x1), (-dy, y1 - by0), (dy, by1 - y1)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def _box_overlap(a, b, pad=0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


# ---- people (pictogram figures) -------------------------------------------------------------------------------------
# A person is drawn the way signage and good textbooks draw one: flat solid shapes, no outline, no face. Every limb is
# a chain of tapered capsules (two circles and their outer tangents); parts nearer the viewer are cut out of the parts
# behind them by a thin gap of page colour (an SVG mask), so the figure reads without outlines. Proportions in heads
# (h = height / 7.5), measured from the soles: knee 2.0, hip 3.9, shoulder top 6.25, head 6.5 to 7.5.

def _hull(circles, n=72):
    """The convex hull of some circles [(x, y, r), ...] as a closed path (points sampled round each circle)."""
    pts = []
    for x, y, r in circles:
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    pts = sorted(set((round(px, 3), round(py, 3)) for px, py in pts))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    hull = lo[:-1] + hi[:-1]
    return 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in hull) + ' Z'


def _dn(a):
    """Unit vector of a limb at angle a (degrees) from straight down, + = forward (toward +x); y is UP here."""
    r = math.radians(a)
    return math.sin(r), -math.cos(r)


def _ik(s, t, l1, l2, bend=1):
    """Two-link reach from s toward t (lengths l1, l2): returns the middle joint. bend=+1 bends one way, -1 the other."""
    dx, dy = t[0] - s[0], t[1] - s[1]
    d = max(1e-6, min(math.hypot(dx, dy), l1 + l2 - 1e-6))
    a = math.atan2(dy, dx)
    c = max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    b = a + bend * math.acos(c)
    return s[0] + l1 * math.cos(b), s[1] + l1 * math.sin(b)


# the poses: angles in degrees. trunk = lean from vertical (+ forward); legs/arms = (near, far);
# leg = (thigh angle from straight down, + forward; knee bend, + = shin swings back; foot: + toes up)
# arm = (upper-arm angle from straight down, + forward; elbow bend, + = forearm swings forward/up), or ('reach', (x, y))
POSES = {
    'stand':      dict(trunk=0, head=0, legs=((3, 4, 0), (-3, 4, 0)), arms=((6, 8), (-4, 6))),
    'skate':      dict(trunk=24, head=-12, legs=((22, 42, 6), (-52, 6, -12)), arms=((-30, 18), (38, 30)), skates=True),
    'skate_rest': dict(trunk=4, head=0, legs=((8, 12, 0), (-6, 8, 0)), arms=((18, 22), (10, 18)), skates=True),
    'push':       dict(trunk=10, head=-6, legs=((12, 10, 0), (-20, 6, -2)), arms=((80, 4), (74, 8)), skates=True),
    # tuck: back rounded (curl), chin down, knees up at the chest, heels at the seat, toes pointed; both hands hold
    # the front of the shins (grip = (how far in front of the shin, elbow bend)), elbows low beside the thighs
    'tuck':       dict(trunk=12, head=45, legs=((138, 158, -110), (138, 158, -110)), arms=('hug', 'hug'), fold=True,
                       sm=0.5, curl=0.15, grip=(0.28, -1), hips=0),
    'layout':     dict(trunk=0, head=0, legs=((0, 0, -80), (0, 0, -80)), arms=((4, 4), (4, 4)), hips=0),
}


def _person_parts(pose, build=1.0, reach=None):
    """The shapes of a side-view person, in heads, y UP, pelvis at (0, 0), facing +x. Returns (layers, joints):
    layers = [back, middle, front], each a list of circle-lists (each drawn as one hull); joints = named points."""
    P = POSES[pose] if isinstance(pose, str) else pose
    bw = build
    t = math.radians(P['trunk'])
    up = (math.sin(t), math.cos(t))
    along = lambda d, side=0: (up[0] * d + up[1] * side, up[1] * d - up[0] * side)   # side: + = forward of the trunk
    cu = P.get('curl', 0)                       # a rounded back (a tuck): the middle of the trunk bows backward
    torso = [(*along(0.05, -0.06), 0.53 * bw), (*along(1.2, -cu), 0.52 * bw), (*along(1.88, 0.02), 0.56 * bw)]
    sh = along(2.0, 0.02)                       # shoulder joint
    ht = math.radians(P['trunk'] + P.get('head', 0))
    hc = (sh[0] + 1.02 * math.sin(ht), sh[1] + 1.02 * math.cos(ht))   # head centre: a clear gap above the shoulders
    J = dict(pelvis=(0, 0), shoulder=sh, head=hc)

    def leg(spec, side):
        a, k, ft = spec
        hs = P.get('hips', 0.06)                # the two hips' offset (0 when both legs move together, so none peeks out)
        hip = along(-0.02, hs if side else -hs)
        kn = (hip[0] + 1.86 * _dn(a)[0], hip[1] + 1.86 * _dn(a)[1])
        sa = a - k
        an = (kn[0] + 1.84 * _dn(sa)[0], kn[1] + 1.84 * _dn(sa)[1])
        fa = sa + 90 + ft                       # the foot points forward, at right angles to the shin
        toe = (an[0] + 0.78 * _dn(fa)[0], an[1] + 0.78 * _dn(fa)[1])
        heel = (an[0] - 0.12 * _dn(fa)[0] - 0.05 * _dn(sa)[0], an[1] - 0.12 * _dn(fa)[1] - 0.05 * _dn(sa)[1])
        return ([[(*hip, 0.44 * bw), (*kn, 0.28 * bw)], [(*kn, 0.28 * bw), (*an, 0.17 * bw)],
                 [(*heel, 0.17 * bw), (*an, 0.17 * bw), (*toe, 0.13 * bw)]], dict(knee=kn, ankle=an, toe=toe, heel=heel, fdir=fa))

    def arm(spec, side):
        s = (sh[0], sh[1])
        if spec == 'hug':                       # hands round the shins (for a tuck)
            wr = J['shin_mid']                  # elbows out to the sides: from the side the arm looks straight
            el = ((s[0] + wr[0]) / 2, (s[1] + wr[1]) / 2)
            if P.get('grip'):                   # grip = (out, bend): the hand on the front of the shin, the elbow bent
                out, bend = P['grip']
                kx, ky = J['knee']; ax_, ay_ = J['ankle']
                n = math.hypot(kx - ax_, ky - ay_) or 1
                wr = (wr[0] + out * (ky - ay_) / n, wr[1] - out * (kx - ax_) / n)
                el = _ik(s, wr, 1.32, 1.3, bend) if bend else ((s[0] + wr[0]) / 2, (s[1] + wr[1]) / 2)
        elif spec[0] == 'reach':
            el = _ik(s, spec[1], 1.32, 1.3, -1)
            dx, dy = spec[1][0] - el[0], spec[1][1] - el[1]
            n = math.hypot(dx, dy) or 1
            wr = (el[0] + 1.3 * dx / n, el[1] + 1.3 * dy / n)
        else:
            a, e = spec
            el = (s[0] + 1.32 * _dn(a)[0], s[1] + 1.32 * _dn(a)[1])
            wr = (el[0] + 1.3 * _dn(a + e)[0], el[1] + 1.3 * _dn(a + e)[1])
        return [[(*s, 0.29 * bw), (*el, 0.21 * bw)], [(*el, 0.21 * bw), (*wr, 0.18 * bw)]], dict(elbow=el, hand=wr)

    ln, jn = leg(P['legs'][0], 1)
    lf, jf = leg(P['legs'][1], 0)
    J.update(knee=jn['knee'], ankle=jn['ankle'], toe=jn['toe'], knee2=jf['knee'], ankle2=jf['ankle'], toe2=jf['toe'])
    sm = P.get('sm', 0.5); J['shin_mid'] = (jn['knee'][0] * sm + jn['ankle'][0] * (1 - sm), jn['knee'][1] * sm + jn['ankle'][1] * (1 - sm))
    an_, jan = arm(P['arms'][0], 1)
    af, jaf = arm(P['arms'][1], 0)
    J.update(hand=jan['hand'], hand2=jaf['hand'], elbow=jan['elbow'])
    blades = []
    if P.get('skates'):
        for j in (jn, jf):
            fa, sa_ = j['fdir'], None
            d = _dn(fa)
            nrm = (d[1], -d[0])                 # the sole's normal, pointing down (y up)
            if nrm[1] > 0:
                nrm = (-nrm[0], -nrm[1])
            off = 0.3
            a0 = (j['heel'][0] - 0.1 * d[0] + off * nrm[0], j['heel'][1] - 0.1 * d[1] + off * nrm[1])
            a1 = (j['toe'][0] + 0.12 * d[0] + off * nrm[0], j['toe'][1] + 0.12 * d[1] + off * nrm[1])
            blades.append((a0, a1, j['heel'], j['toe'], nrm))
    groups = [('far_arm', af), ('far_leg', lf), ('torso', [torso]), ('head', [[(*hc, 0.5)]]), ('near_leg', ln), ('near_arm', an_)]
    layers = groups
    return layers, J, blades


class Fig:
    """One figure. name = the file name without .svg ('hw12-elevator-fbd'); w, h = viewBox size in units (also its
    natural size in CSS px); alt = the description for screen readers (the page's alt text says the same)."""

    def __init__(self, name, w, h, alt):
        self.name, self.w, self.h, self.alt = name, w, h, alt
        self.defs, self.parts = [], []
        self.boxes = []     # label boxes (x0, y0, x1, y1, text): checked for overlaps on save
        self.fbds, self.nets = [], []      # each free-body diagram's forces, and (its number, length) of each F_net
        self.segs = []      # vector shafts (x1, y1, x2, y2): labels must not cross them
        self.keep = []      # boxes of drawn objects (blocks, carts, ...): automatic labels keep out of them

    def id(self, name):
        return f'{self.name}-{name}'

    def keepout(self, x0, y0, x1, y1):
        """Tell automatic label placement to keep out of this box (an object you drew yourself). Returns ''."""
        self.keep.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
        return ''

    def add(self, *parts):
        self.parts.extend(p for p in parts if p)
        return self

    def svg(self):
        d = f'<defs>{"".join(self.defs)}</defs>' if self.defs else ''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" class="bf" viewBox="0 0 {f(self.w)} {f(self.h)}" '
                f'width="{f(self.w)}" height="{f(self.h)}" role="img" aria-label="{esc(self.alt)}">\n'
                f'<!-- generated by tools/figs (kit.py): do not edit by hand -->\n{_style()}{d}\n'
                + '\n'.join(self.parts) + '\n</svg>\n')

    def check(self):
        """Warnings: labels that overlap each other, cross a vector, or leave the figure."""
        w = []
        for i, a in enumerate(self.boxes):
            if a[0] < 0 or a[1] < 0 or a[2] > self.w or a[3] > self.h:
                w.append(f'label {a[4]!r} goes outside the figure ({f(a[0])},{f(a[1])})-({f(a[2])},{f(a[3])})')
            for b in self.boxes[i + 1:]:
                if _box_overlap(a, b, -1):
                    w.append(f'labels {a[4]!r} and {b[4]!r} overlap')
            for s in self.segs:
                if _seg_hits_box(*s, (a[0] + 1, a[1] + 1, a[2] - 1, a[3] - 1)):
                    w.append(f'label {a[4]!r} crosses a vector')
                    break
        return w

    def save(self, folder=None):
        """Write the SVG into pages/img/ (or folder) and print any warnings. Returns the path."""
        folder = folder or IMG
        os.makedirs(folder, exist_ok=True)
        p = os.path.join(folder, self.name + '.svg')
        open(p, 'w', encoding='utf8').write(self.svg())
        for m in self.check():
            print(f'  {self.name}: {m}')
        return p

    # ================================================================================================================
    # basic shapes
    # ================================================================================================================
    def line(self, x1, y1, x2, y2, role='ink', width=1.4, dash=None, cap='round'):
        return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}"{st(role, None, width, dash, f"stroke-linecap:{cap}")}/>'

    def path(self, d, stroke='ink', fill=None, width=1.4, dash=None, extra='stroke-linejoin:round'):
        return f'<path d="{d}"{st(stroke, fill, width, dash, extra)}/>'

    def poly(self, pts, stroke='ink', fill=None, width=1.4, close=True, dash=None):
        d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts) + (' Z' if close else '')
        return self.path(d, stroke, fill, width, dash)

    def circle(self, x, y, r, stroke='ink', fill=None, width=1.4):
        return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"{st(stroke, fill, width)}/>'

    def rect(self, x, y, w, h, stroke='ink', fill=None, width=1.4, rx=0):
        r = f' rx="{f(rx)}"' if rx else ''
        return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r}{st(stroke, fill, width)}/>'

    # ---- gradients and patterns (stops are roles, so they switch with the theme) --------------------------------------
    def lin(self, name, stops, x2=0, y2=1):
        """A linear gradient across an object's box (default top to bottom). stops: [(offset, role), ...].
        Returns 'url(#id)' to use as fill in raw SVG (fill=... in st() takes roles only, so use gfill())."""
        i = self.id(name)
        if not any(f'id="{i}"' in d for d in self.defs):
            s = ''.join(f'<stop offset="{o}" style="stop-color:{c(r)}"/>' for o, r in stops)
            self.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>')
        return f'url(#{i})'

    def hatch(self, ang=45, gap=7, role='hatch'):
        """A hatching pattern (the drafting sign for a solid cut through): returns 'url(#id)'."""
        i = self.id(f'hatch{int(ang)}{int(gap)}{role}')
        if not any(f'id="{i}"' in d for d in self.defs):
            self.defs.append(f'<pattern id="{i}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" '
                             f'patternTransform="rotate({f(ang)})"><line x1="0" y1="0" x2="0" y2="{gap}"{st(role, None, 1.1)}/></pattern>')
        return f'url(#{i})'

    # ================================================================================================================
    # arrows and lines
    # ================================================================================================================
    def head(self, x, y, ang, role='ink', L=11, W=4.4):
        """A filled arrowhead, tip at (x, y), pointing at angle ang. Drawn as a path (no markers)."""
        ux, uy = unit(ang)
        bx, by = x - ux * L, y - uy * L
        return (f'<path d="M{f(x)} {f(y)} L{f(bx - uy * W)} {f(by + ux * W)} Q{f(x - ux * L * 0.7)} {f(y - uy * L * 0.7)} '
                f'{f(bx + uy * W)} {f(by - ux * W)}Z"{st(None, role)}/>')

    def arrow(self, x1, y1, x2, y2, role='ink', width=1.6, heads='end', L=None, W=None, dash=None, register=False):
        """A straight arrow from (x1, y1) to (x2, y2); the shaft stops inside the head. heads: end, start, both, none."""
        L = L or max(8, width * 4.6); W = W or max(3.2, width * 1.9)
        n = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / n, (y2 - y1) / n
        ang = math.degrees(math.atan2(-uy, ux))
        sx1, sy1, sx2, sy2 = x1, y1, x2, y2
        out = []
        if heads in ('end', 'both'):
            sx2, sy2 = x2 - ux * L * 0.65, y2 - uy * L * 0.65
            out.append(self.head(x2, y2, ang, role, L, W))
        if heads in ('start', 'both'):
            sx1, sy1 = x1 + ux * L * 0.65, y1 + uy * L * 0.65
            out.append(self.head(x1, y1, ang + 180, role, L, W))
        if register:
            self.segs.append((x1, y1, x2, y2))
        if dash and role == 'force':            # a component of a force: tests/test_figs.py adds them up
            self.comps = getattr(self, 'comps', []) + [(x1, y1, x2 - x1, y1 - y2)]
        return self.line(sx1, sy1, sx2, sy2, role, width, dash, 'butt') + ''.join(out)

    def vec(self, x, y, ang, length, role='force', label=None, lab=None, dash=None, width=None, avoid=()):
        """A physics vector: tail at (x, y), pointing at ang, `length` units long, in a role's style. label: math
        markup ('\\vec{F}_N'). The label goes beside the tip automatically, away from other labels and vectors drawn
        so far; lab=(dx, dy) puts its centre at tip + (dx, dy) instead. Returns the SVG; the tip is vec(...).tip."""
        w, L, W = VSTYLE.get(role, VDEF)
        w = width or w
        ux, uy = unit(ang)
        x2, y2 = x + ux * length, y + uy * length
        s = self.arrow(x, y, x2, y2, role, w, 'end', L, W, dash, register=True)
        if label:
            s += self.vlabel(x, y, x2, y2, label, role, lab, avoid)
        return Part(s, tip=(x2, y2), tail=(x, y))

    def net(self, x, y, ang, length, role='force', label='\\vec{F}_net', lab=None):
        """The net force (or any 'result' vector shown BESIDE a free-body diagram, not as another force): a hollow
        double-line arrow in the role's colour, so it never reads as one more force on the object."""
        ux, uy = unit(ang)
        nx, ny = -uy, ux
        hw, HL, HW = 3.4, 15, 9
        x2, y2 = x + ux * length, y + uy * length
        bx, by = x2 - ux * HL, y2 - uy * HL
        P = [(x + nx * hw, y + ny * hw), (bx + nx * hw, by + ny * hw), (bx + nx * HW, by + ny * HW), (x2, y2),
             (bx - nx * HW, by - ny * HW), (bx - nx * hw, by - ny * hw), (x - nx * hw, y - ny * hw)]
        self.segs.append((x, y, x2, y2))
        s = self.poly(P, role, 'bg', 1.6)
        if label:
            s += self.vlabel(x, y, x2, y2, label, role, lab, gap=12)
        return Part(s, tip=(x2, y2), tail=(x, y))

    def fnet(self, x, y, i=-1, lab=None):
        """F_net beside a free-body diagram already on the figure (the i-th one): the sum of its arrows at their own
        scale, tail at (x, y). Never a length of its own."""
        F = self.fbds[i]
        dx = sum(d['len'] * math.cos(math.radians(d['ang'])) for d in F)
        dy = sum(d['len'] * math.sin(math.radians(d['ang'])) for d in F)
        L = math.hypot(dx, dy)
        self.nets.append((i % len(self.fbds), L))
        return self.net(x, y, round(math.degrees(math.atan2(dy, dx)), 2), L, 'force', '\\vec{F}_net', lab=lab)

    def vlabel(self, x1, y1, x2, y2, label, role='ink', lab=None, avoid=(), gap=7):
        """Place a vector's label near its tip: beside the last third of the arrow or just past the tip, whichever
        is clear of labels and vectors already drawn. lab=(dx, dy) fixes the centre at tip + (dx, dy)."""
        size = SIZES['mt']
        bw, bh, _ = self._mbox_size(label, size)
        if lab is not None:
            cx, cy = x2 + lab[0], y2 + lab[1]
        else:
            n = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / n, (y2 - y1) / n
            nx, ny = -uy, ux
            along = lambda dx, dy: abs(dx) * bw / 2 + abs(dy) * bh / 2      # half-extent of the box along (dx, dy)
            cands = []
            for k, frac in enumerate((0.82, 0.62, 1.0)):
                px, py = x1 + (x2 - x1) * frac, y1 + (y2 - y1) * frac
                first = 1 if (nx > 0.2 or (abs(nx) <= 0.2 and ny < 0)) else -1     # prefer the right side, then above
                for sgn in (first, -first):
                    d = along(nx, ny) + gap
                    cands.append((k * 0.6 + (0 if sgn == first else 0.2), px + sgn * nx * d, py + sgn * ny * d))
            d = along(ux, uy) + gap - 2
            cands.append((0.5 if n > 45 else -0.2, x2 + ux * d, y2 + uy * d))    # short arrows: just past the tip
            best = None
            for pref, cx, cy in cands:
                b = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
                pen = pref
                for s in self.segs + list(avoid):
                    dd = _seg_box_dist(*s, b)
                    if dd < 3:
                        pen += 100
                    elif dd < 8 and s != (x1, y1, x2, y2):      # near another arrow: a small cost
                        pen += (8 - dd) * 0.5
                for o in self.boxes:
                    if _box_overlap(b, o, 3):
                        pen += 100
                for o in self.keep:
                    if _box_overlap(b, o, 2):
                        pen += 60
                if b[0] < 2 or b[1] < 2 or b[2] > self.w - 2 or b[3] > self.h - 2:
                    pen += 50
                if best is None or pen < best[0]:
                    best = (pen, cx, cy)
            _, cx, cy = best
        return self.math(cx, cy, label, 'middle', role, valign='middle')

    def components(self, x, y, ang, length, role='force', label=None, labels=(None, None), order='x', angle_label=None):
        """A vector with its x and y components as dashed legs of the same colour, and a right-angle mark.
        order='x': the x leg from the tail, then the y leg up to the tip (the usual textbook picture).
        labels = (x label, y label), e.g. ('F_x', 'F_y'); angle_label: marks the angle from +x at the tail ('θ')."""
        ux, uy = unit(ang)
        tx, ty = x + ux * length, y + uy * length
        cx, cy = (tx, y) if order == 'x' else (x, ty)
        w = VSTYLE.get(role, VDEF)[0]
        s = []
        sx = 1 if tx >= x else -1
        sy = 1 if ty <= y else -1
        if order == 'x':
            s.append(self.arrow(x, y, cx, cy, role, w * 0.7, 'end', dash='6 4'))
            s.append(self.arrow(cx, cy, tx, ty, role, w * 0.7, 'end', dash='6 4'))
            s.append(self.right_angle(cx, cy, 180 if sx > 0 else 0, -90 if sy < 0 else 90, role='muted'))
        else:
            s.append(self.arrow(x, y, cx, cy, role, w * 0.7, 'end', dash='6 4'))
            s.append(self.arrow(cx, cy, tx, ty, role, w * 0.7, 'end', dash='6 4'))
            s.append(self.right_angle(cx, cy, 270 if sy > 0 else 90, 0 if sx < 0 else 180, role='muted'))
        s.append(self.vec(x, y, ang, length, role, label))
        if labels[0]:
            xm = (x + cx) / 2 if order == 'x' else (cx + tx) / 2
            yl = (y if order == 'x' else ty)
            s.append(self.math(xm, yl + (16 if sy > 0 else -10), labels[0], 'middle', role, valign='middle'))
        if labels[1]:
            xl = (cx if order == 'x' else x)
            ym = (cy + ty) / 2 if order == 'x' else (y + cy) / 2
            wl = math_width(labels[1]) / 2 + 9
            s.append(self.math(xl + sx * wl, ym, labels[1], 'middle', role, valign='middle'))
        if angle_label:
            a0, a1 = (0, ang) if sx > 0 else (180, ang)
            s.append(self.angle(x, y, min(34, length * 0.35), a0, a1, angle_label))
        return ''.join(s)

    def dim(self, x1, y1, x2, y2, label=None, role='muted', side=1):
        """A dimension line (a length): thin, a small head at each end, label at the middle on one side."""
        s = self.arrow(x1, y1, x2, y2, role, 1.1, 'both', 8, 3.2)
        if label:
            n = math.hypot(x2 - x1, y2 - y1) or 1
            nx, ny = -(y2 - y1) / n, (x2 - x1) / n
            bw, bh, _ = self._mbox_size(label, SIZES['mt'])
            d = abs(nx) * bw / 2 + abs(ny) * bh / 2 + 5
            s += self.math((x1 + x2) / 2 - side * nx * d, (y1 + y2) / 2 - side * ny * d, label, 'middle', 'ink', valign='middle')
        return s

    def ext(self, x1, y1, x2, y2):
        """An extension line from an object out to a dimension line."""
        return self.line(x1, y1, x2, y2, 'muted', 0.8)

    def guide(self, x1, y1, x2, y2, role='muted'):
        """A construction line (dotted): a reference direction, a level, a path not taken."""
        return self.line(x1, y1, x2, y2, role, 1.1, '1.5 3.5')

    def dashed(self, x1, y1, x2, y2, role='muted', width=1.1):
        """A dashed reference line (the horizontal at an angle, a ghost path)."""
        return self.line(x1, y1, x2, y2, role, width, '5 4', 'butt')

    def leader(self, x1, y1, x2, y2):
        """From a label at (x1, y1) to the thing it names at (x2, y2), ending in a dot."""
        return self.line(x1, y1, x2, y2, 'muted', 0.8) + self.circle(x2, y2, 1.8, None, 'muted')

    def angle(self, cx, cy, r, a0, a1, label=None, role='key', lr=None, width=1.5):
        """An angle arc at (cx, cy) from direction a0 to a1 (degrees), label (math markup) on the bisector outside it."""
        P = lambda a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
        (x0, y0), (x1, y1) = P(a0), P(a1)
        sweep = 0 if a1 > a0 else 1
        big = 1 if abs(a1 - a0) > 180 else 0
        s = f'<path d="M{f(x0)} {f(y0)} A{f(r)} {f(r)} 0 {big} {sweep} {f(x1)} {f(y1)}"{st(role, None, width)}/>'
        if label:
            am = math.radians((a0 + a1) / 2)
            bw, bh, _ = self._mbox_size(label, SIZES['mt'])
            rr = lr or (r + 4 + abs(math.cos(am)) * bw / 2 + abs(math.sin(am)) * bh / 2)
            s += self.math(cx + rr * math.cos(am), cy - rr * math.sin(am), label, 'middle', role, valign='middle')
        return s

    def right_angle(self, x, y, a0, a1=None, size=9, role='muted'):
        """The right-angle mark at the corner (x, y) between directions a0 and a1 (a1 = a0 + 90 by default)."""
        a1 = a0 + 90 if a1 is None else a1
        u0, u1 = unit(a0), unit(a1)
        p1 = (x + u0[0] * size, y + u0[1] * size)
        p2 = (p1[0] + u1[0] * size, p1[1] + u1[1] * size)
        p3 = (x + u1[0] * size, y + u1[1] * size)
        return self.poly([p1, p2, p3], role, None, 1.1, close=False)

    def arc_arrow(self, cx, cy, r, a0, a1, role='ink', width=2, label=None):
        """A curved arrow on a circle from angle a0 to a1 (counterclockwise when a1 > a0), head at a1:
        a rotation, a torque's sense. label (math) sits outside the middle of the arc."""
        P = lambda a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
        sgn = 1 if a1 > a0 else -1
        a1s = a1 - sgn * math.degrees(9 / r)
        (x0, y0), (xs, ys), (xt, yt) = P(a0), P(a1s), P(a1)
        big = 1 if abs(a1s - a0) > 180 else 0
        sweep = 0 if sgn > 0 else 1
        tx, ty = -math.sin(math.radians(a1)) * sgn, -math.cos(math.radians(a1)) * sgn
        # aim the head along the chord of its last stretch, so it sits on the arc
        hx, hy = P(a1 - sgn * math.degrees(11 / r))
        tang = math.degrees(math.atan2(-(yt - hy), xt - hx))
        s = (f'<path d="M{f(x0)} {f(y0)} A{f(r)} {f(r)} 0 {big} {sweep} {f(xs)} {f(ys)}"{st(role, None, width)}/>'
             + self.head(xt, yt, tang, role, 11, 4.6))
        if label:
            am = math.radians((a0 + a1) / 2)
            bw, bh, _ = self._mbox_size(label, SIZES['mt'])
            rr = r + 5 + abs(math.cos(am)) * bw / 2 + abs(math.sin(am)) * bh / 2
            s += self.math(cx + rr * math.cos(am), cy - rr * math.sin(am), label, 'middle', role, valign='middle')
        return s

    # ================================================================================================================
    # text
    # ================================================================================================================
    def text(self, x, y, s, cls='nm', anchor='start', role=None, halo=True, register=True):
        """Words (sans): cls nm = the name of a thing (15, semibold), ds = a description (14, muted),
        pt = a panel title, nt = the corner note. y is the baseline. Lines split on '\\n'."""
        size = SIZES[cls]
        sty = f' style="fill:{c(role)}"' if role else ''
        out = []
        for i, ln in enumerate(s.split('\n')):
            yy = y + i * size * 1.25
            out.append(f'<text x="{f(x)}" y="{f(yy)}" class="{cls}{"" if halo else " nh"}" text-anchor="{anchor}"{sty}>{esc(ln)}</text>')
            if register:
                w = text_width(ln, size, 'sans', cls in ('nm', 'pt'))
                x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
                self.boxes.append((x0, yy - size * 0.74, x0 + w, yy + size * 0.22, ln))
        return ''.join(out)

    def note(self, s='not to scale', x=None, y=None, anchor='end'):
        """The corner note (bottom right by default)."""
        return self.text(self.w - 6 if x is None else x, self.h - 7 if y is None else y, s, 'nt', anchor)

    def _mbox_size(self, s, size):
        """(width, height, ascent) of a math label's ink box."""
        runs = _runs(s)
        w = sum(text_width(r['t'], _run_size(r, size), 'ital' if r['it'] else 'serif') for r in runs)
        w += sum(0.06 * size for i, r in enumerate(runs) if r['lvl'] and i and runs[i - 1]['it'])
        base = ''.join(r['t'] for r in runs if r['lvl'] == 0)
        asc = 0.70 * size if any(ch in _TALL or ch.isdigit() for ch in base) else 0.50 * size
        if any(r['lvl'] == 1 for r in runs):
            asc = max(asc, 0.80 * size)
        if any(r['vec'] for r in runs):
            asc = max(asc, (0.70 if any(ch in _TALL for r in runs if r['vec'] for ch in r['t']) else 0.50) * size + 0.36 * size)
        desc = 0.04 * size
        if any(r['lvl'] == -1 for r in runs):
            desc = 0.36 * size
        if any(ch in _DESC for ch in base):
            desc = max(desc, 0.22 * size)
        return w, asc + desc, asc

    def math(self, x, y, s, anchor='middle', role='ink', size=None, valign='base', halo=True, register=True):
        """A label in maths (serif; italic variables, upright units; see _runs for the markup). anchor: start,
        middle, end; valign 'base' (y = baseline) or 'middle' (y = middle of the label's ink, arrow included).
        Example: math(100, 50, '\\vec{F}_N', role='force'); math(10, 20, 'm = 2.0 kg', 'start')."""
        size = size or SIZES['mt']
        runs = _runs(s)
        w, h, asc = self._mbox_size(s, size)
        x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
        base = y if valign == 'base' else y - h / 2 + asc
        tsp, lvl, xx, arrows = [], 0, x0, []
        for i, r in enumerate(runs):
            rs = _run_size(r, size)
            off = {0: 0, -1: 0.30 * size, 1: -0.40 * size}
            dy = off[r['lvl']] - off[lvl]
            a = []
            if dy:
                a.append(f'dy="{f(dy)}"')
            if r['lvl'] and i and runs[i - 1]['it']:
                a.append(f'dx="{f(0.06 * size)}"'); xx += 0.06 * size
            if r['it']:
                a.append('font-style="italic"')
            if r['lvl']:
                a.append(f'font-size="{f(rs)}"')
            tsp.append(f'<tspan {" ".join(a)}>{esc(r["t"])}</tspan>' if a else esc(r['t']))
            rw = text_width(r['t'], rs, 'ital' if r['it'] else 'serif')
            if r['vec']:
                arrows.append((xx, rw, r['t']))
            xx += rw
            lvl = r['lvl']
        sty = f' style="fill:{c(role)}"' if role != 'ink' else ''
        out = f'<text x="{f(x0)}" y="{f(base)}" class="mt{"" if halo else " nh"}"{sty}' + (f' font-size="{f(size)}"' if size != SIZES['mt'] else '') + f'>{"".join(tsp)}</text>'
        for ax, aw, t in arrows:
            tall = any(ch in _TALL for ch in t)
            ay = base - (0.70 if tall else 0.50) * size - 0.2 * size
            skew = 0.13 * size if t not in GREEK_UP else 0
            L = max(aw * 0.9, 0.5 * size)
            mx = ax + aw / 2 + (skew if tall else skew * 0.4)
            xa, xb = mx - L / 2, mx + L / 2
            hl, hw = 0.26 * size, 0.13 * size
            under = f'<path d="M{f(xa)} {f(ay)} H{f(xb)}"{st("bg", None, 4, None, "stroke-linecap:round")}/>' if halo else ''
            out += (under + f'<path d="M{f(xa)} {f(ay)} H{f(xb - hl * 0.6)}"{st(role, None, f(size / 16))}/>'
                    + self.head(xb, ay, 0, role, hl, hw))
        if register:
            self.boxes.append((x0, base - asc, x0 + w, base - asc + h, s))
        return out

    # ================================================================================================================
    # objects
    # ================================================================================================================
    def dot(self, x, y, r=4.5, role='ink'):
        """The object in a free-body diagram (a particle)."""
        return self.circle(x, y, r, 'bg', role, 1.5)

    def block(self, x, y, w, h, ang=0, kind='box', label=None):
        """A block standing on a surface: (x, y) = the middle of its bottom face; tilted by ang (on an incline).
        kind: 'box' (plain, light grey) or 'crate' (wooden, planks). label: sans text in the middle ('m', '2.0 kg'
        go in math: draw them with math() yourself). Returns a Part with .centre and .top (top-middle point)."""
        g = []
        x0, y0 = x - w / 2, y - h
        if kind == 'crate':
            g.append(self.rect(x0, y0, w, h, 'woodline', 'wood', 1.4, 1.5))
            b = min(w, h) * 0.13
            g.append(self.rect(x0 + b, y0 + b, w - 2 * b, h - 2 * b, 'woodline', 'wood2', 1))
            g.append(self.path(f'M{f(x0 + b)} {f(y - b)} L{f(x0 + w - b)} {f(y0 + b)}', 'woodline', None, b * 0.9, extra='stroke-linecap:butt'))
            g.append(self.path(f'M{f(x0 + b)} {f(y - b)} L{f(x0 + w - b)} {f(y0 + b)}', 'wood', None, b * 0.9 - 2, extra='stroke-linecap:butt'))
        else:
            g.append(self.rect(x0, y0, w, h, 'edge', 'obj', 1.4, 2))
            g.append(self.path(f'M{f(x0 + 1.5)} {f(y - 1)} H{f(x0 + w - 1.5)} V{f(y0 + 2)}', 'obj2', None, 2.2, extra='stroke-linecap:round;opacity:.8'))
        if label:
            g.append(self.text(x, y - h / 2 + 5, label, 'nm', 'middle', halo=False, register=False))
        t = f' transform="rotate({f(-ang)} {f(x)} {f(y)})"' if ang else ''
        cx, cy = pt(x, y, ang, 0, h / 2)
        corners = [pt(x, y, ang, dx, up) for dx in (-w / 2, w / 2) for up in (0, h)]
        self.keepout(min(p[0] for p in corners), min(p[1] for p in corners), max(p[0] for p in corners), max(p[1] for p in corners))
        return Part(f'<g{t}>' + ''.join(g) + '</g>', centre=(cx, cy), top=pt(x, y, ang, 0, h))

    def ground(self, x1, x2, y, depth=11, ang=0, side='down', line=True):
        """A surface seen from the side: a line with a hatched strip under it (side='up': a ceiling, hatched above).
        ang tilts it about (x1, y) (for a ramp, prefer incline())."""
        yy = y if side == 'down' else y - depth
        s = (f'<rect x="{f(x1)}" y="{f(yy)}" width="{f(x2 - x1)}" height="{f(depth)}" style="fill:{c("surf")}"/>'
             f'<rect x="{f(x1)}" y="{f(yy)}" width="{f(x2 - x1)}" height="{f(depth)}" fill="{self.hatch()}"/>')
        if line:
            s += self.line(x1, y, x2, y, 'edge', 1.5, cap='butt')
        if ang:
            s = f'<g transform="rotate({f(-ang)} {f(x1)} {f(y)})">{s}</g>'
        return s

    def wall(self, x, y1, y2, depth=11, side='left'):
        """A vertical wall: a line with hatching on the wall's side (side = where the wall is, left or right of x)."""
        xx = x - depth if side == 'left' else x
        return (f'<rect x="{f(xx)}" y="{f(y1)}" width="{f(depth)}" height="{f(y2 - y1)}" style="fill:{c("surf")}"/>'
                f'<rect x="{f(xx)}" y="{f(y1)}" width="{f(depth)}" height="{f(y2 - y1)}" fill="{self.hatch()}"/>'
                + self.line(x, y1, x, y2, 'edge', 1.5, cap='butt'))

    def incline(self, x, y, base, ang, label='θ', flip=False, ground_ext=(30, 30)):
        """A ramp: a solid wedge whose low corner is (x, y), rising to the right (flip=True: to the left), `base`
        long along the ground, angle ang marked at the low corner with label (math). The ground extends ground_ext
        beyond it. Returns a Part with .low (the low corner), .top (the top corner) and .at(d, up=0): the point d
        along the slope from the low corner, `up` above the surface."""
        hgt = base * math.tan(math.radians(ang))
        k = -1 if flip else 1
        low, foot, top = (x, y), (x + k * base, y), (x + k * base, y - hgt)
        s = [self.ground(min(x, x + k * base) - ground_ext[0], max(x, x + k * base) + ground_ext[1], y, line=True)]
        d = f'M{f(low[0])} {f(low[1])} L{f(foot[0])} {f(foot[1])} L{f(top[0])} {f(top[1])} Z'
        s.append(f'<path d="{d}" style="fill:{c("surf")};stroke:none"/><path d="{d}" fill="{self.hatch(-45 if not flip else 45, 8)}" style="opacity:.55"/>')
        s.append(self.path(d, 'edge', None, 1.5))
        sang = ang if not flip else 180 - ang
        if label:
            s.append(self.angle(x, y, 42, 0 if not flip else 180, sang, label))
        at = lambda dd, up=0: pt(x, y, sang, dd, up if not flip else -up)
        return Part(''.join(s), low=low, top=top, foot=foot, slope=sang, at=at)

    def rope(self, x1, y1, x2, y2, w=3.2):
        """A rope: a dark edge and a light core."""
        return self.line(x1, y1, x2, y2, 'rope2', w + 1.6, cap='butt') + self.line(x1, y1, x2, y2, 'rope', w, cap='butt')

    def cord(self, x1, y1, x2, y2, w=1.6):
        """A thin cord, string or wire."""
        return self.line(x1, y1, x2, y2, 'cord', w, cap='butt')

    def pulley(self, x, y, r):
        """A pulley seen from the side: rim, groove, three spokes, axle."""
        sp = ''.join(self.line(x, y, x + r * 0.72 * math.cos(math.radians(a)), y - r * 0.72 * math.sin(math.radians(a)), 'metal2', 1.6) for a in (90, 210, 330))
        return (self.circle(x, y, r, 'edge', 'metal', 1.4) + self.circle(x, y, r * 0.8, 'metal2', None, 1) + sp
                + self.circle(x, y, max(2.2, r * 0.17), None, 'edge'))

    def spring(self, x1, y1, x2, y2, r=7, coils=9, end=8):
        """A coil spring from (x1, y1) to (x2, y2), any direction, seen from the side: a row of loops (the usual
        textbook coil), with a short straight lead at each end."""
        L = math.hypot(x2 - x1, y2 - y1)
        ang = math.degrees(math.atan2(-(y2 - y1), x2 - x1))
        a, b = end, L - end
        R = r * 0.55                        # how far each loop curls back (more than p / 2 pi makes loops)
        p = (b - a - 2 * R) / coils         # advance per loop
        pts = []
        for k in range(coils * 24 + 1):     # a prolate cycloid: x = a + R + p t / 2pi - R sin t, y = -r sin t
            t = 2 * math.pi * k / 24
            pts.append((a + R + p * t / (2 * math.pi) - R * math.sin(t), -r * math.sin(t)))
        d = f'M0 0 H{f(a + R)} ' + ' '.join(f'L{f(x)} {f(y)}' for x, y in pts) + f' L{f(b)} 0 H{f(L)}'
        return (f'<g transform="translate({f(x1)} {f(y1)}) rotate({f(-ang)})">'
                + self.path(d, 'edge', None, 1.6, extra='stroke-linejoin:round;stroke-linecap:round') + '</g>')

    def ball(self, x, y, r, role='paint'):
        """A ball: a flat colour with a soft highlight and a thin darker rim. role: paint, metal, obj, wood."""
        self.keepout(x - r, y - r, x + r, y + r)
        dark = {'paint': 'paint2', 'metal': 'metal2', 'obj': 'obj2', 'wood': 'wood2'}.get(role, 'edge')
        hl = self.circle(x - r * 0.35, y - r * 0.38, r * 0.28, None, 'bg').replace('/>', ' opacity="0.45"/>')
        return self.circle(x, y, r, dark, role, 1.2) + hl

    def wheel(self, x, y, r):
        return self.circle(x, y, r, None, 'tire') + self.circle(x, y, r * 0.52, 'edge', 'rim', 0.8) + self.circle(x, y, r * 0.14, None, 'edge')

    def cart(self, x, y, w=110, role='metal'):
        """A lab cart on a track or floor: (x, y) = middle of where its wheels touch; w long. Returns a Part with
        .top (middle of its top face) and .centre."""
        h = w * 0.26
        r = w * 0.1
        top = y - 2 * r - h + 2
        s = self.rect(x - w / 2, top, w, h, 'edge', role, 1.4, 3)
        s += self.line(x - w / 2 + 4, top + h * 0.35, x + w / 2 - 4, top + h * 0.35, 'metal2', 1)
        s += self.wheel(x - w * 0.3, y - r, r) + self.wheel(x + w * 0.3, y - r, r)
        self.keepout(x - w / 2, top, x + w / 2, y)
        return Part(s, top=(x, top), centre=(x, top + h / 2))

    def car(self, x, y, w=150, facing='right', role='paint'):
        """A simple car seen from the side: (x, y) = middle of where its tyres touch the road. Returns .centre, .top."""
        k = 1 if facing == 'right' else -1
        X = lambda u: x + k * u * w           # u from -0.5 (back) to 0.5 (front)
        Y = lambda v: y - v * w               # v up from the road
        r = 0.095 * w
        body = (f'M{f(X(-0.5))} {f(Y(0.13))} L{f(X(-0.5))} {f(Y(0.27))} Q{f(X(-0.49))} {f(Y(0.3))} {f(X(-0.45))} {f(Y(0.305))} '
                f'L{f(X(-0.3))} {f(Y(0.31))} L{f(X(-0.17))} {f(Y(0.44))} Q{f(X(-0.15))} {f(Y(0.455))} {f(X(-0.11))} {f(Y(0.455))} '
                f'L{f(X(0.12))} {f(Y(0.455))} Q{f(X(0.16))} {f(Y(0.455))} {f(X(0.19))} {f(Y(0.43))} L{f(X(0.3))} {f(Y(0.32))} '
                f'L{f(X(0.46))} {f(Y(0.29))} Q{f(X(0.5))} {f(Y(0.28))} {f(X(0.5))} {f(Y(0.24))} L{f(X(0.5))} {f(Y(0.13))} '
                f'Q{f(X(0.5))} {f(Y(0.1))} {f(X(0.47))} {f(Y(0.1))} L{f(X(-0.47))} {f(Y(0.1))} Q{f(X(-0.5))} {f(Y(0.1))} {f(X(-0.5))} {f(Y(0.13))} Z')
        win = lambda u0, u1, slant0, slant1: (f'M{f(X(u0 + slant0))} {f(Y(0.425))} L{f(X(u1 - slant1))} {f(Y(0.425))} '
                                              f'L{f(X(u1))} {f(Y(0.315))} L{f(X(u0))} {f(Y(0.315))} Z')
        s = self.path(body, role + '2' if role + '2' in PALETTE else 'edge', role, 1.4)
        s += self.path(win(-0.265, -0.035, 0.095, 0), None, 'glass', 0) + self.path(win(0.0, 0.265, 0, 0.09), None, 'glass', 0)
        s += self.line(X(0.5), Y(0.2), X(0.44), Y(0.2), 'glass', 2.4)          # headlight
        s += self.line(X(-0.36), Y(0.22), X(-0.3), Y(0.22), 'bg', 1.2)          # door handle
        # wheel arches + wheels
        for u in (-0.31, 0.31):
            s += self.circle(X(u), y - r, r * 1.22, None, 'bg') + self.wheel(X(u), y - r, r)
        self.keepout(x - w / 2, Y(0.455), x + w / 2, y)
        return Part(s, centre=(x, Y(0.25)), top=(x, Y(0.455)))

    def truck(self, x, y, w=240, facing='right', role='paint'):
        """A flatbed truck from the side: (x, y) = middle of where its tyres touch the road. Returns a Part with
        .bed = (x_left, x_right, y_top) of the flat bed, to stand a box on, and .centre."""
        k = 1 if facing == 'right' else -1
        X = lambda u: x + k * u * w
        Y = lambda v: y - v * w
        r = 0.065 * w
        s = ''
        # bed (a long low deck) and chassis
        s += self.rect(min(X(-0.5), X(0.17)), Y(0.165), abs(X(0.17) - X(-0.5)), 0.05 * w, 'edge', 'metal', 1.3, 1.5)
        s += self.rect(min(X(-0.47), X(0.45)), Y(0.115), abs(X(0.45) - X(-0.47)), 0.035 * w, None, 'metal2', 0)
        # cab
        cab = (f'M{f(X(0.19))} {f(Y(0.09))} L{f(X(0.19))} {f(Y(0.36))} Q{f(X(0.19))} {f(Y(0.38))} {f(X(0.21))} {f(Y(0.38))} '
               f'L{f(X(0.36))} {f(Y(0.38))} L{f(X(0.44))} {f(Y(0.25))} L{f(X(0.49))} {f(Y(0.23))} Q{f(X(0.5))} {f(Y(0.225))} {f(X(0.5))} {f(Y(0.21))} '
               f'L{f(X(0.5))} {f(Y(0.1))} Q{f(X(0.5))} {f(Y(0.09))} {f(X(0.49))} {f(Y(0.09))} Z')
        s += self.path(cab, role + '2', role, 1.4)
        s += self.path(f'M{f(X(0.29))} {f(Y(0.355))} L{f(X(0.35))} {f(Y(0.355))} L{f(X(0.415))} {f(Y(0.255))} L{f(X(0.29))} {f(Y(0.255))} Z', None, 'glass', 0)
        s += self.line(X(0.5), Y(0.16), X(0.47), Y(0.16), 'glass', 2.2)
        for u in (-0.33, 0.33):
            s += self.circle(X(u), y - r, r * 1.2, None, 'bg') + self.wheel(X(u), y - r, r)
        xs = sorted((X(-0.5), X(0.17)))
        self.keepout(x - w / 2, Y(0.38), x + w / 2, y)
        return Part(s, bed=(xs[0], xs[1], Y(0.165)), centre=(x, Y(0.2)))

    def car_rear(self, x, y, w=80, ang=0, role='paint'):
        """A car seen from behind (the side-view car() turned round): (x, y) = the middle of the road between its
        tyres; w = its width. ang tilts it with the road (a banked curve), about (x, y). Body, rear window, tail
        lights, bumper, number plate and two tyres. Returns a Part with .centre (about where its centre of mass is)
        and .top."""
        P = lambda u, v: pt(x, y, ang, u * w, v * w)          # u across (right +), v up from the road
        poly = lambda pts: 'M' + ' L'.join(f'{f(a)} {f(b)}' for a, b in pts) + ' Z'

        def rr(u0, v0, u1, v1, r):                             # a rounded rectangle in car coordinates
            r = min(r, (u1 - u0) / 2, (v1 - v0) / 2)
            pts = []
            for cu, cv, a0 in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
                for i in range(7):
                    a = math.radians(a0 + 15 * i)
                    pts.append(P(cu + r * math.cos(a), cv + r * math.sin(a)))
            return poly(pts)

        def trap(v0, v1, hw0, hw1, r):                         # a cabin: wider at v0, narrower at v1, round top corners
            pts = [P(-hw0, v0), P(hw0, v0)]
            for i in range(7):
                a = math.radians(15 * i)
                pts.append(P(hw1 - r + r * math.cos(a), v1 - r + r * math.sin(a)))
            for i in range(7):
                a = math.radians(90 + 15 * i)
                pts.append(P(-hw1 + r + r * math.cos(a), v1 - r + r * math.sin(a)))
            return poly(pts)

        dark = role + '2' if role + '2' in PALETTE else 'edge'
        s = ''
        for su in (-1, 1):                                     # tyres, standing on the road
            s += self.path(rr(su * 0.36 - 0.085, 0, su * 0.36 + 0.085, 0.22, 0.035), None, 'tire', 0)
        s += self.path(rr(-0.3, 0.07, 0.3, 0.16, 0.01), None, 'tire', 0)                       # the shadow underneath
        s += self.path(trap(0.44, 0.76, 0.41, 0.31, 0.07), dark, role, 1.3)                     # cabin
        s += self.path(trap(0.5, 0.7, 0.345, 0.27, 0.035), None, 'glass', 0)                    # rear window
        for su in (-1, 1):                                     # wing mirrors
            s += self.path(rr(min(su * 0.41, su * 0.5), 0.5, max(su * 0.41, su * 0.5), 0.56, 0.02), dark, role, 1)
        s += self.path(rr(-0.5, 0.13, 0.5, 0.48, 0.06), dark, role, 1.3)                       # the body
        s += self.line(*P(-0.38, 0.445), *P(0.38, 0.445), dark, 1)                              # boot lid
        for su in (-1, 1):                                     # tail lights
            s += self.path(rr(min(su * 0.32, su * 0.46), 0.33, max(su * 0.32, su * 0.46), 0.41, 0.02), dark, 'tail', 1)
        s += self.path(rr(-0.47, 0.13, 0.47, 0.21, 0.035), None, 'metal2', 0)                   # bumper
        s += self.path(rr(-0.11, 0.23, 0.11, 0.3, 0.01), 'edge', 'obj', 0.8)                    # number plate
        corners = [P(u, v) for u in (-0.53, 0.53) for v in (0, 0.76)]
        self.keepout(min(p[0] for p in corners), min(p[1] for p in corners), max(p[0] for p in corners), max(p[1] for p in corners))
        return Part(s, centre=P(0, 0.33), top=P(0, 0.76))

    def com(self, x, y, r=6):
        """The centre-of-mass sign: a circle in quarters, two filled."""
        return (self.circle(x, y, r, 'ink', 'bg', 1.3)
                + self.path(f'M{f(x)} {f(y)} V{f(y - r)} A{f(r)} {f(r)} 0 0 1 {f(x + r)} {f(y)} Z M{f(x)} {f(y)} V{f(y + r)} A{f(r)} {f(r)} 0 0 1 {f(x - r)} {f(y)} Z', None, 'ink', 0))

    def person(self, x, y, height=80, pose='stand', facing='right', fill='person', build=1.0, ang=0, anchor='feet', hand_at=None):
        """A person as a flat pictogram (no face, no outline), side view. (x, y) = the point under the feet (anchor
        'feet'; with skates, under the blades) or the body's centre (anchor 'centre', for a diver turning in the air).
        height = standing height in units (60-110 in figures); pose: 'stand', 'front' (standing, seen from the
        front), 'skate' (gliding forward on one skate, the other leg back), 'skate_rest' (upright on skates), 'push'
        (on skates, both arms straight forward: two of them facing each other meet palm to palm), 'tuck', 'layout', or a
        dict like POSES' (angles of trunk, head, legs and arms).
        fill = 'person' or 'person2' (two neutral tones to tell two people apart). build > 1 makes a heavier person
        (wider, not taller). ang turns the whole figure (degrees, + = counterclockwise) about (x, y).
        hand_at = (x, y): both hands reach for that point (the push-off: put it at the other skater's hand); place the
        person so it is within reach. Returns a Part with .hand (the near hand's centre), .hand2, .hand_r (its
        radius), .head, .top (the highest point), .centre and .box."""
        h = height / 7.5
        k = 1 if facing == 'right' else -1
        if pose == 'front':
            return self._person_front(x, y, h, fill, build)
        layers, J, blades = _person_parts(pose, build)
        # local (heads, y up) -> figure, before placing: find the lowest point to stand it on y
        allc = [c for nm, L in layers for shape in L for c in shape]
        if anchor == 'feet':
            low = min(cy - r for cx, cy, r in allc)
            if blades:
                low = min(low, min(min(b[0][1], b[1][1]) for b in blades) - 0.045)
            ox, oy = 0, low
        else:
            xs = [cx for cx, cy, r in allc]; ys = [cy for cx, cy, r in allc]
            ox, oy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        a = math.radians(ang)
        if hand_at:                                 # figure point -> local, then both arms reach for it
            u, v = hand_at[0] - x, -(hand_at[1] - y)
            tl = (ox + (u * math.cos(a) + v * math.sin(a)) / (k * h), oy + (-u * math.sin(a) + v * math.cos(a)) / h)
            P2 = dict(POSES[pose] if isinstance(pose, str) else pose)
            P2['arms'] = (('reach', tl), ('reach', tl))
            layers, J, blades = _person_parts(P2, build)

        def T(px, py):                              # heads, y up -> figure units, y down (with facing and turn)
            u, v = k * (px - ox) * h, (py - oy) * h
            return x + u * math.cos(a) - v * math.sin(a), y - (u * math.sin(a) + v * math.cos(a))

        names = [nm for nm, L in layers]
        shapes = [[[(*T(cx, cy), r * h) for cx, cy, r in shape] for shape in L] for nm, L in layers]
        i = getattr(self, '_npeople', 0)
        self._npeople = i + 1
        gap = max(0.9, 0.11 * h)
        paths = [[_hull(s) for s in L] for L in shapes]
        pts = [(cx + dx * r, cy + dy * r) for L in shapes for s in L for cx, cy, r in s for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        x0, x1 = min(p[0] for p in pts) - 4, max(p[0] for p in pts) + 4
        y0, y1 = min(p[1] for p in pts) - 4, max(p[1] for p in pts) + 4
        out = []
        # which parts are NOT cut by a part in front of them: the legs join the hips without a seam (except in a tuck,
        # where the thighs lie across the body), the head is never cut
        join = {('far_leg', 'torso'), ('torso', 'near_leg'), ('far_leg', 'head'), ('torso', 'head'), ('far_arm', 'head')}
        if (POSES.get(pose) if isinstance(pose, str) else pose).get('fold'):
            join = {('far_leg', 'torso'), ('far_leg', 'head'), ('torso', 'head'), ('far_arm', 'head')}
        for li, L in enumerate(paths):
            above = [d for lj, M in enumerate(paths[li + 1:], li + 1) if (names[li], names[lj]) not in join for d in M]
            body = ''.join(f'<path d="{d}"/>' for d in L)
            if above:
                mid = self.id(f'pm{i}-{li}')
                cut = ''.join(f'<path d="{d}" style="fill:#000;stroke:#000;stroke-width:{f(2 * gap)};stroke-linejoin:round"/>' for d in above)
                self.defs.append(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" '
                                 f'height="{f(y1 - y0)}"><rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" '
                                 f'style="fill:#fff"/>{cut}</mask>')
                out.append(f'<g mask="url(#{mid})" style="fill:{c(fill)}">{body}</g>')
            else:
                out.append(f'<g style="fill:{c(fill)}">{body}</g>')
        for b0, b1, heel, toe, nrm in blades:      # a skate: a thin blade under the boot, held by two short posts
            A, B = T(*b0), T(*b1)
            w = max(1.4, 0.1 * h)
            P0 = T(b0[0] + 0.2 * (b1[0] - b0[0]), b0[1] + 0.2 * (b1[1] - b0[1]))
            P1 = T(b0[0] + 0.78 * (b1[0] - b0[0]), b0[1] + 0.78 * (b1[1] - b0[1]))
            Q0 = T(b0[0] + 0.2 * (b1[0] - b0[0]) - nrm[0] * 0.22, b0[1] + 0.2 * (b1[1] - b0[1]) - nrm[1] * 0.22)
            Q1 = T(b0[0] + 0.78 * (b1[0] - b0[0]) - nrm[0] * 0.22, b0[1] + 0.78 * (b1[1] - b0[1]) - nrm[1] * 0.22)
            out.append(self.line(*A, *B, fill, w, cap='round') + self.line(*P0, *Q0, fill, w * 0.8, cap='round')
                       + self.line(*P1, *Q1, fill, w * 0.8, cap='round'))
        self.keepout(x0 + 4, y0 + 4, x1 - 4, y1 - 4)
        g = lambda nm: T(*J[nm])
        return Part(''.join(out), hand=g('hand'), hand2=g('hand2'), hand_r=0.18 * build * h, head=g('head'), top=(x, y0 + 4),
                    centre=((x0 + x1) / 2, (y0 + y1) / 2), box=(x0 + 4, y0 + 4, x1 - 4, y1 - 4), h=h)


    def push_off(self, x, y, left, right, pose='push'):
        """Two people on skates facing each other, palm to palm, the palms meeting at x; y = the ice. left, right =
        person() settings, e.g. dict(height=84, build=1.18) and dict(height=74, fill='person2'). Returns a Part with
        .left and .right (each a person() Part: .box, .head, ...)."""
        probe = Fig('probe', self.w, self.h, '')
        pr = probe.person(0, y, pose=pose, facing='left', **right)
        pl = probe.person(0, y, pose=pose, facing='right', **left)
        r = self.person(x + pr.hand_r - pr.hand[0], y, pose=pose, facing='left', **right)
        touch = (r.hand[0] - r.hand_r - pl.hand_r, r.hand[1])
        l = self.person(touch[0] - pl.hand[0], y, pose=pose, facing='right', hand_at=touch, **left)
        return Part(l + r, left=l, right=r)

    def _person_front(self, x, y, h, fill, build):
        """A standing person seen from the front (see person())."""
        bw = build
        Y = lambda v: y - v * h
        X = lambda u: x + u * h
        torso = [(X(-0.48 * bw), Y(5.93), 0.30 * h), (X(0.48 * bw), Y(5.93), 0.30 * h),
                 (X(-0.46 * bw), Y(4.5), 0.3 * h), (X(0.46 * bw), Y(4.5), 0.3 * h),
                 (X(-0.5 * bw), Y(3.85), 0.32 * h), (X(0.5 * bw), Y(3.85), 0.32 * h)]
        legs = []
        for s in (-1, 1):
            hip, kn, an = (X(s * 0.42 * bw), Y(3.75)), (X(s * 0.36 * bw), Y(2.0)), (X(s * 0.33 * bw), Y(0.32))
            legs.append([(*hip, 0.36 * h * bw), (*kn, 0.25 * h * bw)])
            legs.append([(*kn, 0.25 * h * bw), (*an, 0.16 * h * bw)])
            legs.append([(*an, 0.16 * h * bw), (X(s * 0.42 * bw), Y(0.16), 0.16 * h)])
        arms = []
        for s in (-1, 1):
            shx = s * (0.78 * bw + 0.3)
            sh, el, wr = (X(shx), Y(5.9)), (X(shx + s * 0.16), Y(4.62)), (X(shx + s * 0.26), Y(3.4))
            arms.append([(*sh, 0.25 * h * bw), (*el, 0.19 * h * bw)])
            arms.append([(*el, 0.19 * h * bw), (*wr, 0.165 * h * bw)])
        head = [(x, Y(7.0), 0.5 * h)]
        body = ''.join(f'<path d="{_hull(s)}"/>' for s in [torso] + legs + arms + [head])
        self.keepout(X(-1.4 * bw), Y(7.5), X(1.4 * bw), y)
        return Part(f'<g style="fill:{c(fill)}">{body}</g>', top=(x, Y(7.5)), head=(x, Y(7.0)), centre=(x, Y(3.75)),
                    hand=(X(1.3), Y(3.4)), hand2=(X(-1.3), Y(3.4)), box=(X(-1.4), Y(7.5), X(1.4), y), h=h)

    # ================================================================================================================
    # physics diagrams
    # ================================================================================================================
    def axes_xy(self, x, y, lx=60, ly=60, ang=0, labels=('x', 'y'), back=0.45, role='muted'):
        """Coordinate axes through (x, y): thin arrows for +x (along ang) and +y (ang + 90), with italic labels;
        `back` = how far (as a fraction) they continue on the negative side. Tilt with ang for an incline."""
        s = []
        for a, L, lab in ((ang, lx, labels[0]), (ang + 90, ly, labels[1])):
            ux, uy = unit(a)
            s.append(self.arrow(x - ux * L * back, y - uy * L * back, x + ux * L, y + uy * L, role, 1.1, 'end', 8, 3.3))
            if lab:
                ex, ey = x + ux * (L + 11), y + uy * (L + 11)
                s.append(self.math(ex, ey, lab, 'middle', role, 16, valign='middle'))
        return ''.join(s)

    def fbd(self, x, y, forces, body='dot', box=(46, 34), axes=None, beside=(), beside_at=None, scale=1.0):
        """A free-body diagram centred on (x, y).
        forces: list of (label, angle, length) or dicts with keys label, ang, len, and optionally role ('force'),
                lab=(dx, dy) (label centre relative to the tip: a manual override), start=(dx, dy) (where the
                arrow starts, relative to the centre: for a box when the point of application matters).
                Lengths are in units times `scale`: one scale for all of them, and none under MIN_ARROW (tests/test_figs.py).
        body:   'dot' (a particle, the default) or 'box' (a box of size `box`).
        axes:   None, or dict(ang=0, lx=.., ly=.., labels=('x', 'y')) to draw (tilted) axes through the centre.
        beside: things drawn BESIDE the diagram, never on it: list of (label, angle, length, kind) with kind 'net'
                (the net force: a hollow arrow), 'acc' or 'vel'. beside_at = (x, y) of the middle of the first one
                (default: to the right of the diagram); the next ones go 46 units under it.
        Labels are placed automatically: beside each tip, clear of the other arrows and labels."""
        s = []
        F = []
        for i in forces:
            d = dict(label=i[0], ang=i[1], len=i[2]) if isinstance(i, (tuple, list)) else dict(i)
            d.setdefault('role', 'force'); d['len'] *= scale
            F.append(d)
        self.fbds.append(F)
        if axes:
            a = dict(ang=0, lx=None, ly=None, labels=('x', 'y'))
            a.update(axes)
            ext = max([d['len'] for d in F] + [40])
            s.append(self.axes_xy(x, y, a['lx'] or ext + 22, a['ly'] or ext + 22, a['ang'], a['labels'], back=0.75))
            for aa in (a['ang'], a['ang'] + 90):
                ux, uy = unit(aa)
                L = (a['lx'] or ext + 22) if aa == a['ang'] else (a['ly'] or ext + 22)
                self.segs.append((x - ux * L * 0.75, y - uy * L * 0.75, x + ux * L, y + uy * L))
        if body == 'box':
            bw, bh = box
            s.append(self.rect(x - bw / 2, y - bh / 2, bw, bh, 'edge', 'obj', 1.4, 2))
            self.boxes.append((x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2, '(body)'))
        # all shafts first, so every label can avoid every arrow
        tips = []
        for d in F:
            sx, sy = d.get('start', (0, 0))
            ux, uy = unit(d['ang'])
            x0, y0 = x + sx, y + sy
            if body == 'dot':
                x0, y0 = x0 + ux * 3, y0 + uy * 3
            tips.append((x0, y0, x0 + ux * d['len'], y0 + uy * d['len']))
            self.segs.append(tips[-1])
        for d, (x0, y0, x1, y1) in zip(F, tips):
            w, L, W = VSTYLE.get(d['role'], VDEF)
            s.append(self.arrow(x0, y0, x1, y1, d['role'], w, 'end', L, W))
        if body == 'dot':
            s.append(self.dot(x, y))
            self.boxes.append((x - 5, y - 5, x + 5, y + 5, '(dot)'))
        # labels: longest arrows first (they have the most room)
        order = sorted(range(len(F)), key=lambda k: -F[k]['len'])
        labs = {}
        for k in order:
            d = F[k]
            x0, y0, x1, y1 = tips[k]
            labs[k] = self.vlabel(x0, y0, x1, y1, d['label'], d['role'], d.get('lab'))
        s.extend(labs[k] for k in range(len(F)))
        if body == 'dot':
            self.boxes.pop(next(i for i, b in enumerate(self.boxes) if b[4] == '(dot)'))
        if beside:
            ext = max(abs(unit(d['ang'])[0]) * d['len'] for d in F) if F else 40
            bx, by = beside_at or (x + ext + 70, y)
            for i, (lab, ang, L, kind) in enumerate(beside):
                L *= scale
                ux, uy = unit(ang)
                tx, ty = bx - ux * L / 2, by - uy * L / 2      # centred on the beside point
                if kind == 'net':
                    s.append(self.net(tx, ty, ang, L, 'force', lab))
                else:
                    s.append(self.vec(tx, ty, ang, L, kind, lab))
                by += 46                                       # the next one goes under it
        return ''.join(s)

    def motion_diagram(self, x, y, xs, role='vel', labels=None, vlabel='\\vec{v}', arrows=True, r=4.5):
        """A motion diagram along a horizontal line at height y: a dot at each x in xs (equal time steps), and a
        velocity arrow from each dot toward the next, drawn above the row. labels: text under each dot (e.g.
        ['0 s', '1 s', ...]) or None. vlabel labels the first arrow."""
        s = []
        if arrows:
            for i in range(len(xs) - 1):
                a, b = xs[i], xs[i + 1]
                if abs(b - a) < 2 * r + 8:
                    continue
                k = 1 if b > a else -1
                s.append(self.vec(a + k * (r + 2), y - 14, 0 if k > 0 else 180, abs(b - a) - 2 * r - 4, role,
                                  vlabel if i == 0 else None, lab=(-(abs(b - a) - 2 * r) / 2 * k, -14) if i == 0 else None))
        for i, xx in enumerate(xs):
            s.append(self.dot(xx, y, r))
            if labels and labels[i]:
                s.append(self.text(xx, y + 20, labels[i], 'ds', 'middle'))
        return ''.join(s)

    def vec_sum(self, x, y, vecs, resultant=None, res_role='key'):
        """Vectors added tip to tail from (x, y). vecs: list of (angle, length, label, role). resultant: its label
        (math) or None: drawn from the first tail to the last tip. Returns a Part with .tip (the last tip)."""
        s, cx, cy = [], x, y
        for ang, L, lab, role in vecs:
            p = self.vec(cx, cy, ang, L, role, lab)
            s.append(p)
            cx, cy = p.tip
        if resultant:
            L = math.hypot(cx - x, cy - y)
            ang = math.degrees(math.atan2(-(cy - y), cx - x))
            s.insert(0, self.vec(x, y, ang, L, res_role, resultant))
        return Part(''.join(s), tip=(cx, cy))

    def projectile(self, x0, y0, v0, ang, scale, g=9.8, t_end=None, y_floor=None, marks=(), vscale=6, comps=False,
                   role='vel', path_role='muted'):
        """The path of a projectile launched from (x0, y0) (units) at v0 (m/s) and ang (degrees), `scale` units per
        metre. It ends at t_end (s) or when it comes back down to y_floor (units; default y0). marks: times (s) at
        which to draw the ball's velocity vector (vscale units per m/s), with dashed components if comps=True.
        Returns a Part with .pos(t) -> (x, y) in units."""
        vx, vy = v0 * math.cos(math.radians(ang)), v0 * math.sin(math.radians(ang))
        P = lambda t: (x0 + vx * t * scale, y0 - (vy * t - 0.5 * g * t * t) * scale)
        if t_end is None:
            h = ((y_floor if y_floor is not None else y0) - y0) / scale     # metres below the launch, positive down
            t_end = (vy + math.sqrt(vy * vy + 2 * g * h)) / g
        n = 60
        pts = [P(t_end * i / n) for i in range(n + 1)]
        s = [self.poly(pts, path_role, None, 1.3, close=False, dash='5 4')]
        for t in marks:
            px, py = P(t)
            vyt = vy - g * t
            sp = math.hypot(vx, vyt)
            a = math.degrees(math.atan2(vyt, vx))
            if comps:
                s.append(self.arrow(px, py, px + vx * vscale, py, role, 1.6, dash='5 3'))
                if abs(vyt) * vscale > 6:
                    s.append(self.arrow(px, py, px, py - vyt * vscale, role, 1.6, dash='5 3'))
            s.append(self.vec(px, py, a, sp * vscale, role))
            s.append(self.dot(px, py, 4))
        return Part(''.join(s), pos=P, t_end=t_end)

    def beam(self, x1, x2, y, pivot, thick=10, forces=(), dims=(), rot=None, kind='wood'):
        """A lever or beam from x1 to x2 (its top face at y) on a pivot (a triangle) at x = pivot.
        forces: list of (x, angle, length, label): each arrow STARTS on the beam at x (on the bottom face if it
                points down, on the top face if it points up).
        dims:   list of (xa, xb, label): distances along the beam, drawn above it (lever arms: from the pivot).
        rot:    None, or (label, ccw) for a curved arrow showing the turn the forces give (e.g. ('τ', True))."""
        s = []
        fill = 'wood' if kind == 'wood' else 'metal'
        line = 'woodline' if kind == 'wood' else 'edge'
        # pivot
        ph = 26
        s.append(self.poly([(pivot, y + thick), (pivot - 15, y + thick + ph), (pivot + 15, y + thick + ph)], 'edge', 'obj2', 1.4))
        s.append(self.ground(pivot - 40, pivot + 40, y + thick + ph, 9))
        s.append(self.rect(x1, y, x2 - x1, thick, line, fill, 1.3, 2))
        s.append(self.circle(pivot, y + thick / 2, 2.6, None, 'edge'))
        for i, (xa, xb, lab) in enumerate(dims):     # above the beam, where downward forces leave room
            yy = y - 22 - i * 30
            s.append(self.ext(xa, y - 3, xa, yy - 5) + self.ext(xb, y - 3, xb, yy - 5))
            s.append(self.dim(xa, yy, xb, yy, lab, side=-1))
        for (xf, ang, L, lab) in forces:
            uy = unit(ang)[1]
            sy = y + thick if uy > 0.01 else y if uy < -0.01 else y + thick / 2
            s.append(self.vec(xf, sy, ang, L, 'force', lab))
        if rot:
            lab, ccw = rot
            r = 16
            a0, a1 = (-40, 220) if ccw else (220, -40)
            cy = y - 34 - 30 * len(dims)
            s.append(self.arc_arrow(pivot, cy, r, a0, a1, 'ink', 1.8))
            s.append(self.math(pivot, cy, lab, 'middle', 'ink', 16, valign='middle'))
        return ''.join(s)

    def energy_bars(self, x, y, groups, scale, bw=26, gap=10, ggap=34, below=0, values=False, signs=None):
        """An energy bar chart. (x, y) = the left end of the zero line. groups: list of (title, [(name, value), ...])
        such as [('Before', [('K', 0), ('U_g', 4)]), ('After', [('K', 4), ('U_g', 0)])]. Values in any energy unit
        (J); scale = units of height per J. Bars may be negative (down from the zero line): give `below` = the
        deepest one's depth in units so the labels go under it. signs: e.g. ['+', '='] drawn between the groups.
        Colours follow the names: K, U_g, U_s, E_th, W (W_ext). Returns a Part with .width."""
        s = []
        xx = x
        lab_y = y + below + 22
        tall = max([v for _, bars in groups for _, v in bars] + [0]) * scale
        for gi, (title, bars) in enumerate(groups):
            gw = len(bars) * bw + (len(bars) - 1) * gap
            if title:
                s.append(self.text(xx + gw / 2, y - tall - 14, title, 'pt', 'middle'))
            for name, v in bars:
                role = EROLE.get(name.replace('\\vec', '').strip(), 'muted')
                hgt = v * scale
                if abs(hgt) > 0.3:
                    top = y - hgt if hgt > 0 else y
                    s.append(self.rect(xx, top, bw, abs(hgt), role, role, 1, 1).replace('fill:var', 'fill-opacity:.85;fill:var'))
                    if values:
                        vy = top - 6 if hgt > 0 else top + abs(hgt) + 16
                        s.append(self.text(xx + bw / 2, vy, f'{v:g}', 'tk', 'middle'))
                s.append(self.math(xx + bw / 2, lab_y, name, 'middle', 'ink', 16))
                xx += bw + gap
            xx += ggap - gap
            if gi < len(groups) - 1:
                s.append(self.line(xx - ggap / 2, y - tall - 4, xx - ggap / 2, lab_y - 18, 'rule', 1.2, cap='butt'))
            if signs and gi < len(signs) and signs[gi]:
                s.append(self.math(xx - ggap / 2, lab_y, signs[gi], 'middle', 'ink', 16))
        width = xx - (ggap - gap) - x
        s.insert(0, self.line(x - 8, y, x + width + 8, y, 'ink', 1.3, cap='butt'))
        # dividers between groups
        return Part(''.join(s), width=width + 16)

    def panels(self, titles, splits=None, y=18, top=4, bottom=None):
        """Panel titles (sans, muted) and thin vertical dividers: titles = ('Before', 'After'); splits = x of the
        dividers (default: equal panels). Draw each panel's content in its own x range."""
        n = len(titles)
        splits = splits or [self.w * (i + 1) / n for i in range(n - 1)]
        edges = [0] + list(splits) + [self.w]
        s = []
        for i, t in enumerate(titles):
            if t:
                s.append(self.text((edges[i] + edges[i + 1]) / 2, y, t, 'pt', 'middle'))
        for xs in splits:
            s.append(self.line(xs, top, xs, (bottom or self.h - 4), 'rule', 1.2, cap='butt'))
        return ''.join(s)


# ======================================================================================================================
# graphs
# ======================================================================================================================
def nice_step(span, n=5):
    """A round tick step (1, 2 or 5 times a power of ten) giving about n ticks over span."""
    raw = span / n
    p = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 5, 10):
        if m * p >= raw * 0.99:
            return m * p
    return 10 * p


class Axes:
    """A graph in data coordinates. (x, y) = top-left of the plotting area, w x h its size in units.
    xr, yr = (min, max) data ranges (include 0 where the axis should be). xstep, ystep = tick steps (default:
    round). xtitle, ytitle = (symbol, unit) e.g. ('t', 's'): shown as 't (s)' at the end of each axis.
    Draw: fig.add(ax.frame()), then ax.line(...), ax.area(...), ax.slope(...), ax.dots(...), ax.label(...)."""

    def __init__(self, fig, x, y, w, h, xr, yr, xstep=None, ystep=None, xtitle=('t', 's'), ytitle=('x', 'm'),
                 grid=True, fmt=None):
        self.fig, self.x, self.y, self.w, self.h = fig, x, y, w, h
        self.xr, self.yr = xr, yr
        self.xstep = xstep or nice_step(xr[1] - xr[0])
        self.ystep = ystep or nice_step(yr[1] - yr[0])
        self.xtitle, self.ytitle, self.grid = xtitle, ytitle, grid
        self.fmt = fmt or (lambda v: f'{v:g}'.replace('-', '−'))

    def X(self, v):
        return self.x + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, v):
        return self.y + self.h - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def P(self, a, b):
        return self.X(a), self.Y(b)

    def _ticks(self, r, step):
        k0 = math.ceil(r[0] / step - 1e-9)
        out = []
        k = k0
        while k * step <= r[1] + 1e-9:
            out.append(round(k * step, 10))
            k += 1
        return out

    def frame(self):
        fg = self.fig
        s = []
        x0, y0 = self.X(max(self.xr[0], 0)), self.Y(max(self.yr[0], 0))   # where the axes cross
        xt, yt = self._ticks(self.xr, self.xstep), self._ticks(self.yr, self.ystep)
        if self.grid:
            for v in xt:
                if v != 0:
                    s.append(fg.line(self.X(v), self.y, self.X(v), self.y + self.h, 'grid', 1, cap='butt'))
            for v in yt:
                if v != 0:
                    s.append(fg.line(self.x, self.Y(v), self.x + self.w, self.Y(v), 'grid', 1, cap='butt'))
        s.append(fg.line(self.x, y0, self.x + self.w + 10, y0, 'ink', 1.3, cap='butt'))
        s.append(fg.line(x0, self.y - 10, x0, self.y + self.h, 'ink', 1.3, cap='butt'))
        s.append(fg.head(self.x + self.w + 14, y0, 0, 'ink', 9, 3.6))
        s.append(fg.head(x0, self.y - 14, 90, 'ink', 9, 3.6))
        zero_done = False
        for v in xt:
            X = self.X(v)
            s.append(fg.line(X, y0, X, y0 + 5, 'ink', 1.1, cap='butt'))
            if v == 0 and self.yr[0] < 0:
                continue
            s.append(fg.text(X - (5 if v == 0 else 0), y0 + 19, self.fmt(v), 'tk', 'end' if v == 0 else 'middle'))
            zero_done = zero_done or v == 0
        for v in yt:
            Y = self.Y(v)
            s.append(fg.line(x0 - 5, Y, x0, Y, 'ink', 1.1, cap='butt'))
            if v == 0 and zero_done:
                continue
            s.append(fg.text(x0 - 9, Y + 4.5, self.fmt(v), 'tk', 'end'))
        if self.xtitle:          # just past the arrowhead: leave about 50 units of room right of the plot
            sym, u = self.xtitle
            s.append(fg.math(self.x + self.w + 21, y0, f'{sym} (`{u}`)' if u else sym, 'start', 'ink', 16, valign='middle'))
        if self.ytitle:
            sym, u = self.ytitle
            s.append(fg.math(x0 + 12, self.y - 6, f'{sym} (`{u}`)' if u else sym, 'start', 'ink', 16))
        return ''.join(s)

    def clip(self, svg):
        """Wrap SVG so nothing shows outside the plotting area."""
        i = self.fig.id(f'clip{int(self.x)}x{int(self.y)}')
        if not any(f'id="{i}"' in d for d in self.fig.defs):
            self.fig.defs.append(f'<clipPath id="{i}"><rect x="{f(self.x - 3)}" y="{f(self.y - 3)}" width="{f(self.w + 6)}" height="{f(self.h + 6)}"/></clipPath>')
        return f'<g clip-path="url(#{i})">{svg}</g>'

    def line(self, pts, role='plot', width=2.4, dash=None):
        """A polyline through data points [(x, y), ...], clipped to the plotting area."""
        return self.clip(self.fig.poly([self.P(a, b) for a, b in pts], role, None, width, close=False, dash=dash))

    def curve(self, fn, a, b, role='plot', width=2.4, n=80, dash=None):
        """y = fn(x) from x = a to b."""
        return self.line([(a + (b - a) * i / n, fn(a + (b - a) * i / n)) for i in range(n + 1)], role, width, dash)

    def dots(self, pts, role='plot', r=4):
        return ''.join(self.fig.circle(*self.P(a, b), r, 'bg', role, 1.5) for a, b in pts)

    def area(self, pts, role='disp', opacity=0.2, label=None, at=None):
        """Shade between a polyline [(x, y), ...] and y = 0 (the area under a v-t graph). label (math) goes at
        `at` (data coordinates) or the shape's middle."""
        P = [self.P(a, b) for a, b in pts]
        P = [self.P(pts[0][0], 0)] + P + [self.P(pts[-1][0], 0)]
        d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in P) + ' Z'
        s = f'<path d="{d}" style="fill:{c(role)};fill-opacity:{opacity};stroke:none"/>'
        if label:
            if at:
                lx, ly = self.P(*at)
            else:
                lx = sum(p[0] for p in P) / len(P); ly = sum(p[1] for p in P) / len(P)
            s += self.fig.math(lx, ly, label, 'middle', role, 16, valign='middle', halo=False)   # on the tint: no halo
        return s

    def slope(self, p1, p2, labels=('Δt', 'Δv'), role='muted'):
        """A slope triangle from data point p1 to p2: a dashed run then rise, labelled (math) below and beside."""
        (x1, y1), (x2, y2) = self.P(*p1), self.P(*p2)
        s = [self.fig.line(x1, y1, x2, y1, role, 1.2, '4 3', 'butt'), self.fig.line(x2, y1, x2, y2, role, 1.2, '4 3', 'butt')]
        if labels[0]:
            s.append(self.fig.math((x1 + x2) / 2, y1 + (14 if y2 < y1 else -10), labels[0], 'middle', 'ink', 16, valign='middle'))
        if labels[1]:
            wl = math_width(labels[1], 16) / 2 + 8
            s.append(self.fig.math(x2 + (wl if x2 > x1 else -wl), (y1 + y2) / 2, labels[1], 'middle', 'ink', 16, valign='middle'))
        return ''.join(s)

    def label(self, a, b, s, anchor='start', role='ink', dx=0, dy=0, size=16):
        """A math label at data point (a, b), nudged by (dx, dy) units."""
        x, y = self.P(a, b)
        return self.fig.math(x + dx, y + dy, s, anchor, role, size, valign='middle')

    def guide(self, a, b, role='muted'):
        """Dotted lines from data point (a, b) down to the t axis and across to the y axis."""
        x, y = self.P(a, b)
        x0, y0 = self.X(max(self.xr[0], 0)), self.Y(max(self.yr[0], 0))
        return self.fig.guide(x, y, x, y0, role) + self.fig.guide(x, y, x0, y, role)
