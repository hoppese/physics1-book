"""tools/figs/figs_11_20.py: the still figures for pages 11 to 20 (standard: FIGURES.md; pattern: pilot_figs.py).

    python3 tools/figs/figs_11_20.py          # writes pages/img/hw11-..., hw14-..., ... hw19-...svg

One function per figure, named after its file. Each uses only the numbers, names and symbols its page already
states, and says on its first line which page and which paragraph it belongs to. Run, then `python3 build.py`.
The pilots on pages 12 and 13 (hw12-elevator-fbd, hw13-truck-box) live in pilot_figs.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit


def hw11_sled():
    """Page 11, the Example in "Get ready: Newton's second law": a rope pulls a 25 kg sled across smooth ice with a
    horizontal 60 N. Left: the set-up; right: the sled's free-body diagram, with the acceleration beside it.
    Lengths 0.45 units per newton: F_T = 60 N; F_N = F_G = mg (245 N for 25 kg; the ice is smooth, so no friction).
    Class medium."""
    fig = kit.Fig('hw11-sled', 440, 310,
                  'Left: a 25 kg wooden sled on steel runners, on smooth ice, pulled to the right by a horizontal rope with 60 N. Right: its '
                  'free-body diagram: the normal force F_N up and the force of gravity F_G down, equal in length, and '
                  'a shorter tension F_T pointing right. The acceleration and the net force F_net are drawn beside it, also to the right.')
    fig.add(fig.panels(('The sled on ice', 'Its free-body diagram'), splits=[250], y=18, top=36, bottom=296))
    gy = 200
    fig.add(fig.rect(16, gy, 220, 7, None, 'glass', 0), fig.line(16, gy, 236, gy, 'edge', 1.3, cap='butt'))   # ice
    # the sled: a wooden deck of slats on struts, steel runners curling up at the front, the rope tied there
    x0, x1, dy = 46, 140, gy - 20
    fig.add(*[fig.line(x, gy - 3, x - 4, dy + 4, 'edge', 2.2) for x in (58, 92, 126)])
    fig.add(fig.path(f'M{x0 - 4} {gy - 2} H{x1} Q{x1 + 14} {gy - 2} {x1 + 14} {gy - 14} Q{x1 + 14} {dy - 2} {x1 + 2} {dy - 2}',
                     'edge', None, 2.6, extra='stroke-linecap:round;stroke-linejoin:round'))
    fig.add(fig.rect(x0, dy - 4, x1 - x0, 8, 'woodline', 'wood', 1.2, 2))
    fig.add(*[fig.line(x, dy - 4, x, dy + 4, 'woodline', 1) for x in (70, 94, 118)])
    fig.keepout(x0 - 4, dy - 6, x1 + 16, gy)
    fig.add(fig.math((x0 + x1) / 2, dy - 16, '25 kg', 'middle', size=16))
    ry = gy - 14
    fig.add(fig.rope(x1 + 14, ry, 196, ry, 2.6))
    fig.add(fig.vec(196, ry, 0, 36, 'force', '60 N', lab=(-20, -20)))
    fig.add(fig.text(70, 238, 'smooth ice', 'ds', 'middle'))
    k = 0.45                                      # units per newton
    fig.add(fig.fbd(320, 166, [('\\vec{F}_N', 90, 245 * k), ('\\vec{F}_G', 270, 245 * k), ('\\vec{F}_T', 0, 60 * k)],
                    beside=[('\\vec{a}', 0, 40, 'acc')], beside_at=(400, 100)))
    fig.add(fig.fnet(386, 238))
    fig.add(fig.note(x=240, y=302))
    return fig.save()


def hw14_ramp_block():
    """Page 14, "Look back: friction", the ramp item of the list: a block at rest on a ramp at angle θ. Its
    free-body diagram on axes along and across the slope; the weight's two parts are dashed: mg sin θ down the
    slope and mg cos θ into it. F_N balances the first and f_s the second, so they are drawn the same lengths.
    The ramp is drawn at 30°, F_G 92 units long. Goes right after the list. Class medium."""
    import math
    fig = kit.Fig('hw14-ramp-block', 470, 270,
                  'Left: a block resting on a ramp that makes an angle θ with the ground. Right: its free-body '
                  'diagram on tilted axes, x along the slope and y across it. The force of gravity F_G points straight '
                  'down; dashed lines split it into F_G sin θ down the slope and F_G cos θ into the slope. The '
                  'normal force F_N points out of the slope, as long as F_G cos θ, and static friction f_s points '
                  'up the slope, as long as F_G sin θ. Beside it: F_net = 0.')
    fig.add(fig.panels(('At rest on a ramp', 'Its free-body diagram'), splits=[196], y=18, top=36, bottom=258))
    th = 30
    ramp = fig.incline(22, 218, 150, th, 'θ', ground_ext=(10, 16))
    fig.add(ramp)
    bx, by = ramp.at(92)
    fig.add(fig.block(bx, by, 40, 28, ang=th, kind='crate'))
    # the free-body diagram
    cx, cy, G = 318, 130, 92
    par, perp = G * math.sin(math.radians(th)), G * math.cos(math.radians(th))
    down, into = 180 + th, th - 90            # down the slope; into the slope
    p1 = kit.pt(cx, cy, down, par)            # tip of mg sin θ
    p2 = kit.pt(cx, cy, into, perp)           # tip of mg cos θ
    g = (cx, cy + G)
    fig.add(fig.axes_xy(cx, cy, 104, 96, th, back=0.0))
    fig.segs += [(cx, cy, *kit.pt(cx, cy, th, 104)), (cx, cy, *kit.pt(cx, cy, th + 90, 96))]
    fig.add(fig.guide(*p1, *g), fig.guide(*p2, *g))
    fig.add(fig.arrow(cx, cy, *p1, 'force', 1.8, dash='6 4', register=True),
            fig.arrow(cx, cy, *p2, 'force', 1.8, dash='6 4', register=True))
    fig.add(fig.fbd(cx, cy, [dict(label='\\vec{F}_G', ang=270, len=G, lab=(16, 10)), ('\\vec{F}_N', th + 90, perp), ('\\vec{f}_s', th, par)]))
    fig.add(fig.angle(cx, cy, 40, 270, 270 + th, 'θ', lr=54))
    fig.add(fig.math(cx - 0.6 * (cx - p1[0]) - 6, cy + 0.6 * (p1[1] - cy) - 14, 'F_G sin θ', 'end', 'force', 16),      # each beside its own dashed piece
            fig.math(cx + 0.7 * (p2[0] - cx) + 10, cy + 0.7 * (p2[1] - cy) - 2, 'F_G cos θ', 'start', 'force', 16))
    fig.add(fig.math(424, 246, '\\vec{F}_net = 0', 'middle', 'force'))
    return fig.save()


def hw14_falling():
    """The optional drag page (before 2026-12-27: page 14, "Get ready: drag and terminal speed"), the list items on dropping something from rest: the free-body
    diagram at three moments. Just let go: D = 0, a = g. Speeding up: drag has grown, the net force and the
    acceleration are smaller. At terminal speed: D equals the weight, a = 0. F_G 80 units each time; D 0, 40, 80;
    the acceleration beside it 50, 25, 0 (g, then half: a picture, not numbers the text gives). Goes right after
    the list. Class medium."""
    fig = kit.Fig('hw14-falling', 440, 236,
                  'Three free-body diagrams of a falling object, each with the force of gravity F_G pointing down. '
                  'Just let go: no drag, and the acceleration points down. Speeding up: an upward drag force D, '
                  'shorter than F_G, and a smaller acceleration. At terminal speed: D as long as F_G, and no '
                  'acceleration. Beside each, the net force F_net: down, then down but shorter, then zero.')
    fig.add(fig.panels(('Just let go', 'Speeding up', 'Terminal speed'), splits=[140, 280], y=18, top=36, bottom=228))
    G, y0 = 80, 128
    for i, (D, A) in enumerate(((0, 50), (40, 25), (80, 0))):
        x = 34 + 140 * i
        forces = [('\\vec{F}_G', 270, G)] + ([('\\vec{D}', 90, D)] if D else [])
        fig.add(fig.fbd(x, y0, forces))
        if A:
            fig.add(fig.vec(x + 56, 60, 270, A, 'acc', '\\vec{a}', lab=(14, -6)))
            fig.add(fig.fnet(x + 56, 136, lab=(28, -G / 4)))
        else:
            fig.add(fig.math(x + 66, 86, 'a = 0', 'middle', 'acc', 16), fig.math(x + 66, 165, '\\vec{F}_net = 0', 'middle', 'force', 16))
    fig.add(fig.math(34, y0 - 20, 'D = 0', 'middle', 'muted', 16))
    return fig.save()


def _slope_fbd(fig, cx, cy, th, G, fr, sign, name, lab=None):
    """A free-body diagram on a ramp at th: F_G (G units) with its two dashed components, F_N as long as F_G cos th, and
    friction (fr units; sign +1 up the ramp, -1 down it). Friction up the ramp: both components start at the dot, as in
    hw14_ramp_block. Friction down the ramp would cover F_G sin th there, so the components go tip to tail instead."""
    import math
    par, perp = G * math.sin(math.radians(th)), G * math.cos(math.radians(th))
    p1, p2, g = kit.pt(cx, cy, 180 + th, par), kit.pt(cx, cy, th - 90, perp), (cx, cy + G)
    if sign > 0:
        fig.add(fig.guide(*p1, *g), fig.guide(*p2, *g), fig.arrow(cx, cy, *p1, 'force', 1.8, dash='6 4', register=True))
        fig.add(fig.math(cx - 0.6 * (cx - p1[0]) - 6, cy + 0.6 * (p1[1] - cy) - 14, 'F_G sin θ', 'end', 'force', 16))
    else:
        fig.add(fig.arrow(*p2, *g, 'force', 1.8, dash='6 4', register=True))
        fig.add(fig.math((p2[0] + g[0]) / 2 + 12, (p2[1] + g[1]) / 2 + 20, 'F_G sin θ', 'start', 'force', 16))
    fig.add(fig.arrow(cx, cy, *p2, 'force', 1.8, dash='6 4', register=True))
    fig.add(fig.math((cx + p2[0]) / 2 + 14, (cy + p2[1]) / 2 + 2, 'F_G cos θ', 'start', 'force', 16))
    fig.add(fig.fbd(cx, cy, [dict(label='\\vec{F}_G', ang=270, len=G, lab=(18, 2) if sign > 0 else (-16, 2)), ('\\vec{F}_N', th + 90, perp),
                             dict(label=name, ang=th if sign > 0 else 180 + th, len=fr, **({'lab': lab} if lab else {}))]))


def hw14_sliding():
    """Page 14, "Shoved up a ramp": after the shove. Left: a crate sliding right on a level floor; friction is the whole net
    force. Right: a crate still sliding up a 25 degree ramp: friction and gravity's part along the slope both point down it.
    F_G 96 units, mu_k 0.35 as in the page's example. Class medium."""
    import math
    fig = kit.Fig('hw14-sliding', 470, 376, ALT14)
    fig.add(fig.panels(('Sliding on the level', 'Sliding up a ramp'), splits=[220], y=18, top=36, bottom=368))
    G, mu, th = 96, 0.35, 25
    fig.add(fig.rect(14, 130, 192, 7, None, 'surf', 0), fig.line(14, 130, 206, 130, 'edge', 1.3, cap='butt'))
    fig.add(fig.block(84, 130, 44, 32, kind='crate'), fig.vec(112, 88, 0, 46, 'vel', '\\vec{v}', lab=(14, 0)))
    fig.add(fig.fbd(96, 258, [('\\vec{F}_G', 270, G), ('\\vec{F}_N', 90, G), ('\\vec{f}_k', 180, mu * G)]))
    fig.add(fig.fnet(192, 258, lab=(14, 24)))
    ramp = fig.incline(248, 146, 176, th, 'θ', ground_ext=(8, 16)); fig.add(ramp)
    bx, by = ramp.at(94); fig.add(fig.block(bx, by, 40, 28, ang=th, kind='crate'))
    vx, vy = ramp.at(84, 44); fig.add(fig.vec(vx, vy, th, 44, 'vel', '\\vec{v}', lab=(6, -12)))
    _slope_fbd(fig, 316, 258, th, G, mu * G * math.cos(math.radians(th)), -1, '\\vec{f}_k')
    fig.add(fig.fnet(448, 226, lab=(8, -34)))
    return fig.save()


def hw15_slip():
    """Page 15, "Practice: how far, and how steep": a block on a ramp just before and just after it slips. mu_s = tan 35, mu_k = 0.3.
    F_G 104 units; before, static friction is as long as F_G sin 35 and F_net = 0; after, kinetic friction is shorter. Class medium."""
    import math
    fig = kit.Fig('hw15-slip', 520, 380, ALT15)
    fig.add(fig.panels(('Just before it slips', 'Sliding down'), splits=[260], y=18, top=36, bottom=372))
    G, th = 104, 35
    for i, (fr, name) in enumerate(((G * math.sin(math.radians(th)), '\\vec{f}_s'), (0.3 * G * math.cos(math.radians(th)), '\\vec{f}_k'))):
        x = 260 * i
        ramp = fig.incline(x + 40, 150, 140, th, 'θ', ground_ext=(8, 16)); fig.add(ramp)
        bx, by = ramp.at(104 if i == 0 else 88); fig.add(fig.block(bx, by, 40, 28, ang=th, kind='crate'))
        if i:
            vx, vy = ramp.at(108, 46); fig.add(fig.vec(vx, vy, 180 + th, 40, 'vel', '\\vec{v}', lab=(-14, -2)))
        _slope_fbd(fig, x + 116, 252, th, G, fr, 1, name)
        if i: fig.add(fig.fnet(x + 236, 236, lab=(-4, -34)))
        else: fig.add(fig.math(x + 212, 204, '\\vec{F}_net = 0', 'middle', 'force'))
    return fig.save()


ALT14 = ('Left: a crate sliding to the right on a level floor, with its velocity to the right. Its free-body diagram: the force of gravity F_G down, the normal force F_N up, '
         'equally long, and kinetic friction f_k to the left. The net force F_net beside it points left, as long as the friction. Right: a crate sliding up a ramp at angle θ, with '
         'its velocity up the slope. Its free-body diagram: F_G straight down, with its dashed components F_G cos θ into the slope and F_G sin θ down the slope; F_N out of the '
         'slope, as long as F_G cos θ; and f_k down the slope. The net force F_net beside it points down the slope and is longer than the friction.')
ALT15 = ('Left: a block on a ramp at angle θ just before it slips. Its free-body diagram: the force of gravity F_G straight down, with its dashed components F_G sin θ down the '
         'slope and F_G cos θ into it; the normal force F_N out of the slope, as long as F_G cos θ; and static friction f_s up the slope, as long as F_G sin θ. Beside it: F_net = '
         '0. Right: the same block sliding down, with its velocity down the slope. F_G, its components and F_N are the same, but kinetic friction f_k up the slope is shorter, and '
         'the net force F_net points down the slope.')


def hw15_two_blocks():
    """Page 15, the Example in "Get ready: Newton's 3rd law": a 12 N push moves a 3.5 kg block, which pushes a
    1.5 kg block ahead of it, on a frictionless floor. Top: the set-up. Bottom: the horizontal forces on each block
    (the 3rd-law pair at the contact, 3.6 N each way). 7.5 units per newton. Class medium."""
    fig = kit.Fig('hw15-two-blocks', 440, 290,
                  'Top: on a frictionless floor, a 12 N push to the right acts on a 3.5 kg block, which touches a '
                  '1.5 kg block in front of it. Bottom: the horizontal forces on each block. On the 3.5 kg block: the '
                  '12 N push to the right and a 3.6 N push from the front block to the left. On the 1.5 kg block: a '
                  '3.6 N push from the rear block to the right. The two 3.6 N forces are a third-law pair. Beside each block, '
                  'its net force F_net points right.')
    gy = 100
    fig.add(fig.text(220, 18, 'The set-up', 'pt', 'middle'))
    fig.add(fig.ground(70, 380, gy))
    b1x, b2x = 200, 272
    fig.add(fig.block(b1x, gy, 72, 52, kind='box'), fig.block(b2x + 6, gy, 60, 40, kind='box'))
    fig.add(fig.math(b1x, gy - 22, '3.5 kg', 'middle', size=16, halo=False),
            fig.math(b2x + 6, gy - 16, '1.5 kg', 'middle', size=16, halo=False))
    fig.add(fig.vec(b1x - 36 - 63, gy - 26, 0, 63, 'force', '12 N', lab=(-32, -18)))
    fig.add(fig.text(390, gy + 30, 'frictionless floor', 'ds', 'end'))
    fig.add(fig.line(10, 150, 430, 150, 'rule', 1.2, cap='butt'))
    fig.add(fig.text(220, 176, 'The horizontal forces on each block', 'pt', 'middle'))
    k = 7.5                                 # units per newton
    y, x1, x2 = 232, 78, 320
    fig.add(fig.text(x1 + 62, 278, 'the 3.5 kg block', 'nm', 'middle'),
            fig.text(x2 + 40, 278, 'the 1.5 kg block', 'nm', 'middle'))
    fig.add(fig.fbd(x1, y, [dict(label='\\vec{F}', ang=0, len=12 * k, lab=(-40, -20)),
                            dict(label='\\vec{F}_{2 on 1}', ang=180, len=3.6 * k, lab=(-2, -22))]))
    fig.add(fig.fbd(x2, y, [dict(label='\\vec{F}_{1 on 2}', ang=0, len=3.6 * k, lab=(2, -22))]))
    fig.add(fig.text(x1 + 34, y + 22, '12 N', 'ds', 'middle'), fig.text(x1 - 14, y + 22, '3.6 N', 'ds', 'middle'),
            fig.text(x2 + 14, y + 22, '3.6 N', 'ds', 'middle'))
    fig.add(fig.fnet(x1 + 100, y, 0, lab=(-22, -24)), fig.fnet(x2 + 66, y, 1, lab=(-10, -24)))
    return fig.save()


def hw16_cart_pulley():
    """Page 16, the Example in "Get ready: ropes and pulleys": a 3.5 kg cart on a frictionless table, tied over a
    pulley to a 2.5 kg block hanging off the edge. Left: the set-up; middle and right: the free-body diagram of
    each, with its acceleration beside it (the way the system moves). Lengths 2.8 units per newton: F_T = 14.3 N on
    both, the hanging block's weight 24.5 N (both stated), the cart's F_N = F_G = 34.3 N (3.5 kg). Class medium."""
    fig = kit.Fig('hw16-cart-pulley', 460, 290,
                  'Left: a 3.5 kg cart on a frictionless table, joined by a rope over a pulley at the table edge to a '
                  '2.5 kg block hanging below. Middle: the cart’s free-body diagram: the normal force F_N up and the '
                  'force of gravity F_G down, equal in length, and the tension F_T to the right; its acceleration '
                  'points right. Right: the hanging block’s free-body diagram: the tension F_T up, shorter than the '
                  'force of gravity F_G down; its acceleration points down. Beside each, the net force F_net points the way it accelerates.')
    fig.add(fig.panels(('The set-up', 'The cart', 'The block'), splits=[212, 340], y=18, top=36, bottom=276))
    ty = 112                                   # table top
    px, pr = 168, 11                           # pulley at the table's right edge
    fig.add(fig.rect(14, ty, 150, 10, 'woodline', 'wood', 1.3, 1.5),
            fig.rect(24, ty + 10, 9, 140, 'woodline', 'wood2', 1.1),
            fig.rect(142, ty + 10, 9, 140, 'woodline', 'wood2', 1.1),
            fig.ground(8, 206, ty + 150))
    cart = fig.cart(76, ty, 86)
    py = cart.centre[1] + pr                   # the rope leaves the cart level with the top of the pulley
    fig.add(fig.line(158, ty, px, py, 'edge', 2.4), fig.rect(154, ty - 3, 10, 4, 'edge', 'metal2', 1))
    fig.add(fig.cord(76 + 43, cart.centre[1], px, cart.centre[1]), cart,
            fig.cord(px + pr, py, px + pr, 196), fig.pulley(px, py, pr))
    fig.add(fig.block(px + pr, 230, 62, 34, kind='box'))
    fig.add(fig.math(px + pr - 6, 218, '2.5 kg', 'middle', size=14, halo=False))
    fig.add(fig.math(76, ty - 50, '3.5 kg', 'middle', size=16))
    fig.add(fig.text(87, ty + 32, 'frictionless', 'ds', 'middle'))
    k = 2.8                                    # units per newton
    fig.add(fig.fbd(250, 150, [('\\vec{F}_N', 90, 34.3 * k), ('\\vec{F}_G', 270, 34.3 * k), ('\\vec{F}_T', 0, 14.29 * k)],
                    beside=[('\\vec{a}', 0, 36, 'acc')], beside_at=(312, 84)))
    fig.add(fig.fnet(286, 224, lab=(-14, -24)))
    bx = 400                                   # the block's diagram: values to its right, a to its left
    fig.add(fig.fbd(bx, 150, [dict(label='\\vec{F}_T', ang=90, len=14.29 * k, lab=(0, -16)),
                              dict(label='\\vec{F}_G', ang=270, len=24.5 * k, lab=(0, 18))],
                    beside=[('\\vec{a}', 270, 36, 'acc')], beside_at=(364, 122)))
    fig.add(fig.fnet(364, 176, lab=(0, 18)))
    fig.add(fig.text(bx + 9, 136, '14.3 N', 'ds', 'start'), fig.text(bx + 9, 184, '24.5 N', 'ds', 'start'))
    fig.add(fig.note(x=208, y=286))
    return fig.save()


def hw18_banked():
    """Page 18, "Look back: what makes things go around", the banked-curve item and its Dig deeper fold: a car on a
    curve banked at θ, seen from behind, with the center of the curve to the left. Its free-body diagram with no
    friction: F_N tilted θ from the vertical, toward the center, split (dashed) into F_N cos θ (up, as long as F_G)
    and F_N sin θ (toward the center). The acceleration beside it points to the center. Drawn at the example's 20°.
    Goes right after the list, before the fold. Class medium."""
    import math
    th = 20
    fig = kit.Fig('hw18-banked', 440, 260,
                  'Left: a car on a road banked at angle θ, seen from behind; the center of the curve is to the '
                  'left, down the slope. Right: its free-body diagram with no friction: the force of gravity F_G '
                  'straight down, and the normal force F_N tilted θ from the vertical toward the center. Dashed '
                  'lines split F_N into F_N cos θ, straight up and as long as F_G, and F_N sin θ, toward the '
                  'center. The acceleration and the net force F_net, beside it, point toward the center.')
    fig.add(fig.panels(('Banked, from behind', 'Its free-body diagram'), splits=[214], y=18, top=36, bottom=248))
    # the road: a wedge rising to the right; the car, seen from behind, tilted with it
    ramp = fig.incline(36, 196, 160, th, 'θ', ground_ext=(18, 12))
    fig.add(ramp)
    fig.add(fig.car_rear(*ramp.at(96), 78, ang=th))
    fig.add(fig.vec(74, 68, 180, 48, 'muted', None), fig.text(52, 90, 'to the center', 'ds', 'middle'))
    fig.keepout(14, 52, 100, 96)
    # the free-body diagram
    x, y, G = 316, 154, 86
    N = G / math.cos(math.radians(th))
    tip = kit.pt(x, y, 90 + th, N)
    fig.add(fig.guide(tip[0], tip[1], x, tip[1]), fig.guide(tip[0], tip[1], tip[0], y))
    fig.add(fig.arrow(x, y, x, tip[1], 'force', 1.8, dash='6 4', register=True),
            fig.arrow(x, y, tip[0], y, 'force', 1.8, dash='6 4', register=True))
    fig.add(fig.fbd(x, y, [('\\vec{F}_N', 90 + th, N, ), ('\\vec{F}_G', 270, G)]))
    fig.add(fig.angle(x, y, 46, 90, 90 + th, 'θ', lr=58))
    fig.add(fig.math(x + 8, tip[1] + 22, 'F_N cos θ', 'start', 'force', 16),
            fig.math(x - 22, y + 21, 'F_N sin θ', 'end', 'force', 16))
    fig.add(fig.vec(426, 120, 180, 40, 'acc', '\\vec{a}', lab=(20, -18)), fig.fnet(430, 196))
    fig.add(fig.note(x=210, y=252))
    return fig.save()


def hw19_hilltop():
    """Page 19, the Example in "Look back: loops, Ferris wheels and orbits": a 1100 kg car over the top of a hill
    with a 40 m radius of curvature, at 12 m/s. Left: the set-up, the center of the curve below; right: the car's
    free-body diagram at the top: F_N = 6820 N up, shorter than F_G = 10,800 N down (both stated); 0.009 units per
    newton. The acceleration beside it points down, to the center. Class medium."""
    fig = kit.Fig('hw19-hilltop', 420, 250,
                  'Left: a car at the top of a rounded hill, moving right at 12 m/s; the hill’s curve has a radius of '
                  '40 m, with its center below the car. Right: the car’s free-body diagram at the top: the normal '
                  'force F_N, 6820 N, pointing up, and the longer force of gravity F_G, 10,800 N, pointing down. The '
                  'acceleration and the net force F_net, beside it, point down, toward the center.')
    fig.add(fig.panels(('Over the top', 'The car at the top'), splits=[236], y=18, top=36, bottom=238))
    import math
    cx, cy, R = 118, 262, 150                 # the hill: an arc of a circle centered below the figure
    a0, a1 = 43, 137                           # its ends at the panel's edges
    P = lambda a: (cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a)))
    pts = [P(a0 + (a1 - a0) * i / 60) for i in range(61)]
    d = 'M' + ' L'.join(f'{kit.f(px)} {kit.f(py)}' for px, py in pts)
    fig.add(fig.path(d + f' L{kit.f(pts[-1][0])} 238 L{kit.f(pts[0][0])} 238 Z', None, 'surf', 0), fig.path(d, 'edge', None, 1.6))
    top = cy - R
    car = fig.car(cx, top, 96)
    fig.add(car)
    fig.add(fig.math(cx, top - 54, '1100 kg', 'middle', size=16))
    fig.add(fig.vec(cx + 56, top - 26, 0, 40, 'vel', '12 m/s', lab=(14, -16)))
    fig.add(fig.arrow(cx, top + 6, cx, 226, 'muted', 1.2, L=8, W=3.2))
    fig.add(fig.math(cx + 8, 186, 'r = 40 m', 'start', size=16), fig.text(cx + 8, 206, 'to the center', 'ds'))
    k = 0.009
    x, y = 316, 124
    fig.add(fig.fbd(x, y, [('\\vec{F}_N', 90, 6820 * k), ('\\vec{F}_G', 270, 10800 * k)],
                    beside=[('\\vec{a}', 270, 44, 'acc')], beside_at=(392, y - 30)))
    fig.add(fig.fnet(388, y + 38, lab=(0, 18)))
    fig.add(fig.text(x - 10, y - 30, '6820 N', 'ds', 'end'), fig.text(x - 10, y + 50, '10,800 N', 'ds', 'end'))
    fig.add(fig.note(x=230, y=246))
    return fig.save()


ALL = (hw11_sled, hw14_ramp_block, hw14_sliding, hw14_falling, hw15_slip, hw15_two_blocks, hw16_cart_pulley, hw18_banked, hw19_hilltop)

if __name__ == '__main__':
    only = sys.argv[1:]
    for fn in ALL:
        if not only or any(o in fn.__name__ for o in only):
            print(fn())
