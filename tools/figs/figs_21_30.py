"""tools/figs/figs_21_30.py: still figures for pages 21 to 30 (work, energy, momentum, the start of rotation).

    python3 tools/figs/figs_21_30.py          # writes pages/img/hw21-...svg to hw30-...svg

One function per figure, named after its file; each docstring names the page and the paragraph it belongs to.
Only the numbers, names and symbols of the page's own text are drawn (standard: FIGURES.md). Page 29 (a test-review
checklist, every skill already paired with a sim) has none.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import pt


def ghost(fig, x, y, w, h):
    """A dashed outline of a block where it ends up (an earlier/later position), in the faint role."""
    return (f'<rect x="{kit.f(x - w / 2)}" y="{kit.f(y - h)}" width="{kit.f(w)}" height="{kit.f(h)}" rx="2"'
            f'{kit.st("faint", None, 1.4, "5 4")}/>')


def hw21_work_angle():
    """Page 21, "Get ready: work and kinetic energy", after the list "1. The idea": W = F d cos θ, θ the angle
    between the force and the displacement. A block pulled at an angle; only the part of F along d (F cos θ) does
    work. No numbers: the text gives none. Class small."""
    fig = kit.Fig('hw21-work-angle', 300, 214,
                  'A block on a floor is pulled by a force F that points up and to the right at an angle θ above the '
                  'floor. Dashed lines split F into a part along the floor, F cos θ, and a part straight up. Under '
                  'the floor, the displacement d points to the right.')
    gy = 158
    fig.add(fig.ground(10, 290, gy))
    fig.add(fig.block(80, gy, 64, 42))
    comp = fig.components(112, gy - 34, 32, 120, 'force', None, labels=('F cos θ', None), angle_label='θ')
    tx, ty = pt(112, gy - 34, 32, 120)
    fig.add(comp, fig.math(tx - 16, ty - 6, '\\vec{F}', 'middle', 'force', valign='middle'))
    fig.add(fig.vec(60, 196, 0, 130, 'disp', '\\vec{d}', lab=(16, 0)))
    return fig.save()


def hw21_crate_push():
    """Page 21, the Example in "Get ready: work and kinetic energy": a 25 N push slides a 4.0 kg crate 2.0 m from
    rest across a floor with μ_k = 0.30; kinetic friction is 11.8 N. Left: the crate's start and end, 2.0 m apart.
    Right: its free-body diagram, to scale at k = 2.2 units per newton (F_N = F_G = (4.0)(9.8) = 39.2 N, which the
    text's friction line multiplies out; push 25 N; f_k 11.8 N). F_N and F_G are at right angles to the motion: they
    do no work. Class medium."""
    fig = kit.Fig('hw21-crate-push', 440, 290,
                  'Left: a crate of mass 4.0 kg on a floor with μ_k = 0.30, and a dashed outline of where it ends up, '
                  '2.0 m to the right. Right: its free-body diagram: the push F_push to the right, kinetic friction '
                  'f_k to the left, about half as long, and the normal force F_N up and gravity F_G down, equal. Beside it, the net '
                  'force F_net, to the right.')
    fig.add(fig.panels(('The crate slides 2.0 m', 'The crate'), splits=[262], y=18, top=36, bottom=276))
    gy, sx, ex, bw, bh = 186, 62, 202, 52, 42       # 2.0 m = 140 units
    fig.add(fig.ground(14, 250, gy))
    fig.add(ghost(fig, ex, gy, bw, bh))
    fig.add(fig.block(sx, gy, bw, bh, kind='crate'))
    fig.keepout(ex - bw / 2, gy - bh, ex + bw / 2, gy)
    yd = gy - bh - 26
    fig.add(fig.ext(sx, gy - bh - 4, sx, yd - 6), fig.ext(ex, gy - bh - 4, ex, yd - 6),
            fig.dim(sx, yd, ex, yd, 'd = 2.0 m', side=-1))
    fig.add(fig.math(sx, gy + 32, 'm = 4.0 kg', 'middle'), fig.math(196, gy + 32, 'μ_k = 0.30', 'middle'))
    k = 2.2                                   # units per newton
    fig.add(fig.fbd(330, 158, [('\\vec{F}_N', 90, 39.2 * k), ('\\vec{F}_G', 270, 39.2 * k),
                               ('\\vec{F}_push', 0, 25 * k), ('\\vec{f}_k', 180, 11.8 * k)]))
    fig.add(fig.fnet(376, 232))
    fig.add(fig.note(x=256, y=282))           # the sketch is not to scale; the diagram is
    return fig.save()


def hw22_stairs_ramp():
    """Page 22, the Example in "Get ready: potential energy": a 60 kg student climbs to a landing 3.0 m up, by the
    stairs or by the long ramp. Both routes end at the same height. Class medium."""
    fig = kit.Fig('hw22-stairs-ramp', 440, 222,
                  'A landing 3.0 m above the ground. Stairs climb to it from the left; a long, gentle ramp climbs to '
                  'it from the right. Both routes start on the ground and end at the same height.')
    gy, top = 186, 66                         # 3.0 m = 120 units
    lx0, lx1 = 150, 206                       # the landing
    rx = 404                                  # foot of the ramp
    steps = 6
    sw, sh = (lx0 - 30) / steps, (gy - top) / steps
    P = [(30, gy)]
    for i in range(steps):
        P += [(30 + i * sw, gy - (i + 1) * sh), (30 + (i + 1) * sw, gy - (i + 1) * sh)]
    P += [(lx1, top), (rx, gy)]
    fig.add(fig.ground(10, 430, gy))
    d = 'M' + ' L'.join(f'{kit.f(x)} {kit.f(y)}' for x, y in P) + ' Z'
    fig.add(f'<path d="{d}" style="fill:var(--surf);stroke:none"/>'
            f'<path d="{d}" fill="{fig.hatch(-45, 8)}" style="opacity:.55"/>', fig.path(d, 'edge', None, 1.5))
    fig.keepout(30, top, rx, gy)
    fig.add(fig.text(62, 104, 'stairs', 'nm', 'middle'), fig.text(326, 112, 'ramp', 'nm', 'middle'),
            fig.text((lx0 + lx1) / 2, top - 10, 'landing', 'nm', 'middle'))
    # the height: a level line from the landing out to the right, and the dimension beside the ramp's foot
    xd = 424
    fig.add(fig.dashed(lx1 + 4, top, xd + 6, top), fig.dim(xd, top, xd, gy, 'h = 3.0 m', side=-1))
    fig.add(fig.note(x=10, y=214, anchor='start'))
    return fig.save()


def hw22_force_area():
    """Page 22, the question in the fold "Calculus: work when the force changes": 12 N for 2.5 m, then straight down to
    zero at 6.5 m, to scale. The area is not shaded: finding it is the question. Class small."""
    fig = kit.Fig('hw22-force-area', 300, 200,
                  'A graph of the force in newtons against position in meters. The force is a flat 12 N from 0 to 2.5 m, '
                  'then a straight line down to zero at 6.5 m.')
    ax = kit.Axes(fig, 48, 30, 186, 126, (0, 7), (0, 15), 1, 3, xtitle=('x', 'm'), ytitle=('F', 'N'))
    fig.add(ax.frame(), ax.line([(0, 12), (2.5, 12), (6.5, 0)], 'force', 2.4))
    return fig.save()


def hw23_energy_diagram():
    """Page 23, "Get ready: conservation of energy", after the list "1. The idea": an energy diagram. U against
    position, a flat line at the total E, the gap between them is K; the turning points are where the line meets
    the U curve, and nothing can go where U > E. A shape like the sim's "twoHills" track, without numbers (the text
    gives none). Class medium."""
    fig = kit.Fig('hw23-energy-diagram', 440, 262,
                  'An energy diagram. A curve shows the potential energy U against position x: high on the left, a '
                  'valley, then a hill on the right that rises above a flat dashed line at the total energy E. '
                  'Between the curve and the line, a double arrow marks the kinetic energy K. Where the line meets '
                  'the curve, on each side of the valley, dots mark the turning points. Over the hill, where U is '
                  'more than E, the object cannot go.')
    x0, y0, W, H = 56, 222, 330, 176          # plot box: value 0 at y0, value 1 at y0 - H
    X = lambda s: x0 + s * W
    Y = lambda u: y0 - u * H
    def U(s):
        return 0.2 + 0.75 * (1 - s / 0.35) ** 2 if s < 0.35 else 0.2 + 0.78 * math.exp(-((s - 0.75) / 0.15) ** 2)
    E = 0.62
    # axes
    fig.add(fig.line(x0, y0, x0 + W + 8, y0, 'ink', 1.3, cap='butt'), fig.head(x0 + W + 14, y0, 0, 'ink', 9, 3.6),
            fig.line(x0, y0, x0, y0 - H - 14, 'ink', 1.3, cap='butt'), fig.head(x0, y0 - H - 20, 90, 'ink', 9, 3.6),
            fig.math(x0 + W + 22, y0, 'x', 'start', 'ink', 16, valign='middle'),
            fig.text(x0 + 10, y0 - H - 12, 'energy', 'ds'))
    # the forbidden region (U > E) tinted, then the curve and the E line
    sl = (1 - math.sqrt((E - 0.2) / 0.75)) * 0.35
    sr = 0.75 - 0.15 * math.sqrt(math.log(0.78 / (E - 0.2)))
    sr2 = 0.75 + (0.75 - sr)
    pts = [(X(s), Y(U(s))) for s in [i / 200 for i in range(201)]]
    fig.add(fig.poly(pts, 'Ug', None, 2.6, close=False))
    fig.add(fig.dashed(x0, Y(E), x0 + W, Y(E), 'ink', 1.5))
    fig.add(fig.math(x0 + W + 10, Y(E), 'E', 'start', 'ink', valign='middle'),
            fig.math(X(0.985) + 4, Y(U(0.985)) - 14, 'U', 'start', 'Ug', valign='middle'))
    fig.keepout(X(sr), Y(0.98), X(sr2), Y(E))
    # K: the gap at one place in the valley
    sk = 0.40
    fig.add(fig.arrow(X(sk), Y(U(sk)) - 1, X(sk), Y(E) + 1, 'K', 2, 'both', 9, 3.8),
            fig.math(X(sk) + 9, (Y(U(sk)) + Y(E)) / 2, 'K', 'start', 'K', valign='middle'))
    # turning points
    for s in (sl, sr):
        fig.add(fig.circle(X(s), Y(E), 4.5, 'bg', 'ink', 1.5))
    fig.add(fig.text(X(sl) + 8, Y(E) - 28, 'turning\npoint', 'ds', 'start'),
            fig.text(X(sr) - 8, Y(E) - 28, 'turning\npoint', 'ds', 'end'))
    fig.add(fig.math(X(0.75), Y(U(0.75)) - 30, 'U > E', 'middle', 'ink', 16),
            fig.text(X(0.75), Y(U(0.75)) - 10, 'it cannot go here', 'ds', 'middle'))
    return fig.save()


def hw24_spring():
    """Page 24, "Get ready: springs and power", after the list "1. The idea": Hooke's law. A block on a spring at
    its natural length, stretched by Δx, and squeezed by Δx; the spring's force F_sp always points back toward the
    natural length (the dashed line). No numbers: the list gives none. Class medium."""
    fig = kit.Fig('hw24-spring', 420, 330,
                  'Three pictures of a block on a spring fixed to a wall. Top: the spring at its natural length; a '
                  'dashed line marks where the block\'s face sits. Middle: the block pulled out a distance Δx past '
                  'the line; the spring force F_sp points back, to the left. Bottom: the block pushed in a distance '
                  'Δx; the spring force points out, to the right.')
    nat, bw, bh = 196, 46, 34
    rows = ((62, 0, 'natural length'), (170, 62, 'stretched'), (276, -50, 'squeezed'))
    fig.add(fig.dashed(nat, 4, nat, 300))
    for y, dx, name in rows:
        left = nat + dx
        fig.add(fig.wall(46, y - 52, y), fig.ground(46, 404, y))
        fig.add(fig.spring(46, y - bh / 2, left, y - bh / 2, r=8, coils=8 if dx >= 0 else 7))
        fig.add(fig.block(left + bw / 2, y, bw, bh))
        fig.add(fig.text(404, y - 12, name, 'ds', 'end'))
        if dx:
            yd = y + 22
            a, b = sorted((nat, left))
            fig.add(fig.ext(left, y + 13, left, yd + 5), fig.dim(a, yd, b, yd, 'Δx', side=-1))
            cx = left + bw / 2
            ang = 180 if dx > 0 else 0
            ya = y - bh - 12                       # clear above the block, not on it
            fig.add(fig.vec(cx, ya, ang, 44, 'force'))
            lx = cx + 26 if dx > 0 else cx - 26    # label beside the tail, away from the dashed line
            fig.add(fig.math(lx, ya, '\\vec{F}_sp', 'middle', 'force', valign='middle'))
    return fig.save()


def hw25_landing_graph():
    """Page 25, the Example in "Get ready: impulse and momentum": a 70 kg person lands at 4.4 m/s; stiff legs stop
    in 0.010 s with an average force of 31 kN, bent knees in 0.20 s with 1.5 kN. Drawn to scale on a force-time
    graph: a tall thin spike and a long low strip, the same area (the same change in momentum). Class medium."""
    fig = kit.Fig('hw25-landing-graph', 440, 262,
                  'A graph of average net force in kilonewtons against time in seconds. Stiff legs: a tall, thin '
                  'rectangle, 31 kN high and 0.010 s wide. Bent knees: a long, low rectangle, 1.5 kN high and '
                  '0.20 s wide. The two rectangles have the same area.')
    ax = kit.Axes(fig, 62, 34, 300, 186, (0, 0.25), (0, 35), 0.05, 10, xtitle=('t', 's'), ytitle=('F', 'kN'))
    stiff = [(0, 31), (0.01, 31)]
    bent = [(0, 1.5), (0.2, 1.5)]
    fig.add(ax.frame(),
            ax.area(bent, 'force', 0.28), ax.area(stiff, 'force', 0.28),
            ax.line([(0, 0), (0, 1.5), (0.2, 1.5), (0.2, 0)], 'force', 2),
            ax.line([(0, 0), (0, 31), (0.01, 31), (0.01, 0)], 'force', 2))
    fig.add(fig.text(ax.X(0.016), ax.Y(30.2), 'Stiff legs', 'nm', 'start'),
            fig.text(ax.X(0.016), ax.Y(30.2) + 19, '31 kN for 0.010 s', 'ds', 'start'),
            fig.text(ax.X(0.1), ax.Y(1.5) - 27, 'Bent knees', 'nm', 'middle'),
            fig.text(ax.X(0.1), ax.Y(1.5) - 9, '1.5 kN for 0.20 s', 'ds', 'middle'))
    return fig.save()


def hw26_skaters():
    """Page 26, the Example in "Get ready: conservation of momentum": a 60 kg skater and a 90 kg skater push off each
    other from rest; the 60 kg skater glides away at 1.8 m/s and the 90 kg skater at 1.2 m/s the other way (the
    text's v = −1.2 m/s). Before: palm to palm at rest; after: gliding backward, apart, still facing each other.
    The 90 kg skater is drawn taller and broader. Velocities to scale, 30 units per m/s. Class medium."""
    fig = kit.Fig('hw26-skaters', 420, 312,
                  'Top, before: two skaters stand on ice facing each other, palms together, at rest: a bigger 90 kg '
                  'skater on the left and a smaller 60 kg skater on the right. Bottom, after the push: they glide '
                  'apart. The 60 kg skater moves right at 1.8 m/s; the 90 kg skater moves left at 1.2 m/s, a '
                  'shorter arrow.')
    k = 30
    A = dict(height=74, fill='person2')                  # 60 kg
    B = dict(height=84, fill='person', build=1.18)       # 90 kg

    def ice(y):                                          # a sheet of ice: a pale strip under a thin line
        return fig.rect(16, y, 388, 7, None, 'glass', 0) + fig.line(16, y, 404, y, 'edge', 1.3, cap='butt')

    def mass(p, s):
        return fig.math(p.box[0] / 2 + p.box[2] / 2, p.box[1] - 9, s, 'middle', size=16)

    y1, y2 = 134, 296
    fig.add(fig.text(14, 22, 'Before: at rest', 'pt'), fig.text(14, 176, 'After the push', 'pt'))
    fig.add(fig.line(10, 154, 410, 154, 'rule', 1.2, cap='butt'))
    fig.add(ice(y1), ice(y2))
    # before: palm to palm at x = 210 (90 kg on the left, facing right; 60 kg on the right, facing left)
    pair = fig.push_off(210, y1, left=B, right=A)
    fig.add(pair, mass(pair.right, '60 kg'), mass(pair.left, '90 kg'))
    # after: upright on their skates, gliding backward, apart
    a2 = fig.person(300, y2, pose='skate_rest', facing='left', **A)
    b2 = fig.person(120, y2, pose='skate_rest', facing='right', **B)
    fig.add(b2, a2, mass(a2, '60 kg'), mass(b2, '90 kg'))
    vy = y2 - 46
    fig.add(fig.vec(a2.box[2] + 6, vy, 0, 1.8 * k, 'vel', '1.8 m/s', lab=(0, -20)),
            fig.vec(b2.box[0] - 6, vy, 180, 1.2 * k, 'vel', '1.2 m/s', lab=(0, -20)))
    return fig.save()


def hw27_clay_cart():
    """Page 27, the Example in "Get ready: collisions and explosions": a 25 g ball of clay at 16 m/s sticks to a
    475 g cart at rest (momentum across the crash gives 0.80 m/s), then the cart rolls up a frictionless ramp
    (energy gives h = 3.3 cm). Three moments; speeds and the ramp not to scale. Class none (460 wide)."""
    fig = kit.Fig('hw27-clay-cart', 460, 228,
                  'Three moments. Before the crash: a 25 g ball of clay flies right at 16 m/s toward a 475 g cart at '
                  'rest. Just after: the clay is stuck to the cart, and they move right together at 0.80 m/s. At the '
                  'top: the cart has rolled up a ramp and stopped, a height h = 3.3 cm above the floor. The crash is '
                  'worked with momentum, the climb with energy.')
    fig.add(fig.panels(('Before the crash', 'Just after', 'At the top'), splits=[136, 262], y=18, top=36, bottom=170))
    gy, cw = 150, 60
    # 1: before
    c1 = fig.cart(96, gy, cw)
    cy = c1.centre[1]
    fig.add(fig.ground(6, 130, gy), c1)
    fig.add(fig.ball(18, cy, 6), fig.vec(28, cy, 0, 28, 'vel'))
    fig.add(fig.math(40, cy - 20, '16 m/s', 'middle', 'vel'),
            fig.math(18, gy + 27, '25 g', 'middle', size=16), fig.math(96, gy + 27, '475 g', 'middle', size=16))
    # 2: just after (clay stuck to the cart's back)
    c2 = fig.cart(206, gy, cw)
    fig.add(fig.ground(142, 256, gy), c2, fig.ball(206 - cw / 2 - 5, cy, 6))
    fig.add(fig.vec(182, gy - 50, 0, 22, 'vel', '0.80 m/s', lab=(14, -16)))
    # 3: at the top of the ramp, stopped; the height it rose as a dimension beside the ramp's tall side
    ang = 20
    inc = fig.incline(268, gy, 82, ang, label=None, ground_ext=(4, 110))
    fig.add(inc)
    px, py = inc.at(58)
    c3 = fig.cart(px, py, 46)
    fig.add(f'<g transform="rotate({-ang} {kit.f(px)} {kit.f(py)})">{c3}</g>')
    xd = inc.foot[0] + 12
    fig.add(fig.dashed(px + 8, py, xd + 6, py), fig.dim(xd, py, xd, gy, 'h = 3.3 cm', side=1))
    # the two steps
    fig.add(fig.text(136, 204, 'crash: momentum', 'ds', 'middle'), fig.text(262, 204, 'climb: energy', 'ds', 'middle'))
    fig.add(fig.note(x=454, y=222))
    return fig.save()


def hw28_momentum_sum():
    """Page 28, the Example in "Get ready: collisions in two dimensions": a 1200 kg car east at 12 m/s hits a
    1600 kg car north at 10 m/s and they lock together. P_x = 14 400 kg·m/s east and P_y = 16 000 kg·m/s north, added
    tip to tail, give the total momentum at θ = 48° north of east (the text's result). To scale, 0.012 units per
    kg·m/s. Class medium."""
    fig = kit.Fig('hw28-momentum-sum', 440, 282,
                  'Momentum vectors added tip to tail. An arrow east, P_x = 14 400 kg·m/s, the momentum of the car '
                  'going east; from its tip an arrow north, P_y = 16 000 kg·m/s, the momentum of the car going north. '
                  'The total momentum P runs from the start to the end, at θ = 48° north of east.')
    s = 0.012
    ox, oy = 50, 232
    px, py = 14400 * s, 16000 * s
    fig.add(fig.vec(ox, oy, 0, px, 'ink'), fig.vec(ox + px, oy, 90, py, 'ink'))
    ang = math.degrees(math.atan2(py, px))
    fig.add(fig.vec(ox, oy, ang, math.hypot(px, py), 'key', '\\vec{P}', lab=(-62, 46)))
    fig.add(fig.right_angle(ox + px, oy, 180, 90))
    fig.add(fig.angle(ox, oy, 40, 0, ang, 'θ = 48°', lr=74))
    fig.add(fig.math(ox + px / 2, oy + 24, 'P_x = 14 400 kg·m/s', 'middle', valign='middle'),
            fig.text(ox + px / 2, oy + 46, 'the car going east', 'ds', 'middle'))
    fig.add(fig.math(ox + px + 12, oy - py / 2 - 8, 'P_y = 16 000 kg·m/s', 'start', valign='middle'),
            fig.text(ox + px + 12, oy - py / 2 + 16, 'the car going north', 'ds', 'start'))
    # compass
    cx, cy = 372, 70
    fig.add(fig.arrow(cx, cy, cx + 30, cy, 'muted', 1.2, L=8, W=3.3), fig.arrow(cx, cy, cx, cy - 30, 'muted', 1.2, L=8, W=3.3),
            fig.text(cx + 36, cy + 5, 'E', 'ds'), fig.text(cx - 4, cy - 36, 'N', 'ds'))
    return fig.save()


def hw30_fan():
    """Page 30, the Example in "Get ready: rotational kinematics": a ceiling fan at 120 rpm (12.6 rad/s), blade tips
    0.65 m from the axle, moving at 8.2 m/s; a point halfway along has the same ω but half the speed. Seen from below;
    the two velocity arrows are in the ratio 2 : 1. Class small."""
    fig = kit.Fig('hw30-fan', 300, 268,
                  'A ceiling fan seen from below, turning counterclockwise at ω = 12.6 rad/s. One blade is marked '
                  'with two dots: the tip, r = 0.65 m from the axle, and a point halfway along. Each moves at right '
                  'angles to the blade; the tip\'s arrow, 8.2 m/s, is twice as long as the halfway point\'s.')
    cx, cy, R = 120, 150, 104
    fig.add(f'<circle cx="{cx}" cy="{cy}" r="{R}"{kit.st("faint", None, 1.1, "4 4")}/>')
    def blade(a):
        p = lambda d, w: pt(cx, cy, a, d, w)
        P = [p(14, -9), p(R - 8, -15), p(R, -8), p(R, 8), p(R - 8, 15), p(14, 9)]
        return fig.poly(P, 'edge', 'obj', 1.3)
    A = 30
    for a in (A, A + 120, A + 240):
        fig.add(blade(a))
    fig.add(fig.circle(cx, cy, 17, 'edge', 'metal', 1.4), fig.circle(cx, cy, 3, None, 'edge'))
    fig.keepout(cx - 18, cy - 18, cx + 18, cy + 18)
    tip, mid = pt(cx, cy, A, R - 4), pt(cx, cy, A, (R - 4) / 2)
    vt = fig.vec(tip[0], tip[1], A + 90, 64, 'vel')
    vm = fig.vec(mid[0], mid[1], A + 90, 32, 'vel')
    fig.add(vt, vm, fig.dot(*tip), fig.dot(*mid))
    fig.add(fig.math(vt.tip[0] + 8, vt.tip[1] - 2, '8.2 m/s', 'start', 'vel', valign='middle'))
    fig.add(fig.text(vm.tip[0] - 6, vm.tip[1] - 8, 'half as fast', 'ds', 'middle'))
    # r along the blade, on its lower side
    a0, b0 = pt(cx, cy, A, 0, -26), pt(cx, cy, A, R - 4, -26)
    fig.add(fig.ext(*pt(cx, cy, A, 0, -20), *pt(cx, cy, A, 0, -31)), fig.ext(*pt(cx, cy, A, R - 4, -12), *pt(cx, cy, A, R - 4, -31)))
    fig.add(fig.dim(*a0, *b0, None))
    lx, ly = pt(cx, cy, A, (R - 4) / 2, -44)
    fig.add(fig.math(lx + 4, ly, 'r = 0.65 m', 'start', valign='middle'))
    fig.add(fig.arc_arrow(cx, cy, 30, 176, 244, 'ink', 1.8, 'ω'))
    fig.add(fig.math(8, 26, 'ω = 12.6 rad/s', 'start'))
    return fig.save()


FIGS = (hw21_work_angle, hw21_crate_push, hw22_stairs_ramp, hw22_force_area, hw23_energy_diagram, hw24_spring, hw25_landing_graph,
        hw26_skaters, hw27_clay_cart, hw28_momentum_sum, hw30_fan)

if __name__ == '__main__':
    only = sys.argv[1:]
    for fn in FIGS:
        if not only or any(o in fn.__name__ for o in only):
            print(fn())
