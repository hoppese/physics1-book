"""tools/figs/figs_31_40.py: still figures for pages 31 to 40 (standard: FIGURES.md; pattern: pilot_figs.py).

    python3 tools/figs/figs_31_40.py          # writes pages/img/hw31-... to hw40-...svg

One function per figure, named after its file. Each uses only the numbers, names and symbols its page already
states, and its docstring says which page and which paragraph it belongs to. Run, then `python3 build.py`.
Page 38's pressure example (one number, nothing to picture) gets no figure.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit


def _fill(fig, d, role, opacity):
    """A filled shape in a role color at some opacity (the kit's area() does the same for graphs)."""
    return f'<path d="{d}" style="fill:{kit.c(role)};fill-opacity:{opacity};stroke:none"/>'


def hw31_wrench():
    """Page 31, the Example under "Get ready: torque": a 0.30 m wrench pulled with 75 N at 40° to the handle.
    Top view: the wrench, r, the force at φ = 40°, and the dashed part of the force across the handle (the part that
    turns it). Class medium."""
    fig = kit.Fig('hw31-wrench', 440, 236,
                  'Top view of a wrench on a nut. The handle runs 0.30 m to the right of the nut, which is the axis. '
                  'At the end of the handle a 75 N force pulls up and to the right, at 40° to the handle. A dashed '
                  'arrow shows the part of the force straight across the handle, F sin φ.')
    ax, ay, gx = 58, 160, 298            # axis, handle line, grip point (0.30 m = 240 units)
    # the wrench: a ring around the nut and a handle
    fig.add(fig.rect(ax + 14, ay - 8, gx - ax + 4, 16, 'edge', 'metal', 1.4, 8),
            fig.circle(ax, ay, 24, 'edge', 'metal', 1.4),
            fig.poly([(ax + 12 * math.cos(math.radians(a)), ay - 12 * math.sin(math.radians(a))) for a in range(30, 390, 60)],
                     'edge', 'metal2', 1.2),
            fig.circle(ax, ay, 2.6, None, 'ink'))
    fig.keepout(ax - 24, ay - 24, gx + 18, ay + 8)
    fig.add(fig.text(ax, ay - 34, 'axis', 'ds', 'middle'))
    # r, below the handle
    fig.add(fig.ext(ax, ay + 26, ax, ay + 44), fig.ext(gx, ay + 10, gx, ay + 44),
            fig.dim(ax, ay + 38, gx, ay + 38, 'r = 0.30 m', side=-1))
    # the force at 40°, its across-the-handle part (dashed), and the angle
    L, phi = 112, 40
    tip = kit.pt(gx, ay, phi, L)
    fig.add(fig.dashed(gx, ay, gx + 96, ay),
            fig.arrow(gx, ay, gx, tip[1], 'force', 1.8, dash='6 4', register=True),
            fig.right_angle(gx, tip[1], 0, 270, role='muted'),
            fig.line(gx, tip[1], tip[0], tip[1], 'faint', 1, '2 3'),
            fig.angle(gx, ay, 40, 0, phi, 'φ = 40°', lr=80),
            fig.vec(gx, ay, phi, L, 'force', 'F = 75 N', lab=(-6, -16)),
            fig.math(gx - 10, (ay + tip[1]) / 2 + 2, 'F sin φ', 'end', 'force', valign='middle'))
    return fig.save()


def hw32_merry_go_round():
    """Page 32, the Example under "Get ready: rotational dynamics": a merry-go-round, a solid disk 150 kg and
    1.5 m in radius, pushed at the rim, at right angles, with 60 N. Top view. Class small."""
    fig = kit.Fig('hw32-merry-go-round', 290, 250,
                  'Top view of a merry-go-round, a solid disk of radius R = 1.5 m and mass 150 kg. At the rim a 60 N '
                  'push acts along the edge, at right angles to the radius, so the disk turns counterclockwise.')
    cx, cy, R = 122, 128, 88
    fig.add(fig.circle(cx, cy, R, 'edge', 'obj', 1.6),
            fig.circle(cx, cy, R - 7, 'obj2', None, 1),
            fig.circle(cx, cy, 3.2, None, 'ink'))
    fig.add(fig.arc_arrow(cx, cy, 52, 200, 330, 'muted', 1.6))
    fig.add(fig.line(cx, cy, cx + R, cy, 'ink', 1.3),
            fig.math(cx + R / 2 - 8, cy - 12, 'R = 1.5 m', 'middle'),
            fig.right_angle(cx + R, cy, 180, 90),
            fig.vec(cx + R, cy, 90, 70, 'force', 'F = 60 N', lab=(-4, -16)),
            fig.text(cx, cy + R + 24, 'solid disk, 150 kg', 'ds', 'middle'),
            fig.note('top view'))
    return fig.save()


def hw33_diver():
    """Page 33, the Example in "Get ready: angular momentum": a diver leaves the board laid out (I = 14 kg·m²,
    0.80 rev/s) and tucks (I = 4.0 kg·m², 2.8 rev/s, the text's result). The same person drawn at the same scale both
    ways, turning about her center of mass: tucking pulls her mass in toward the axis. "Laid out" and "tuck" are
    diving words a student may not know; the picture says what they are. Class medium."""
    fig = kit.Fig('hw33-diver', 420, 236,
                  'The same diver drawn twice at the same scale, turning about her center of mass. Left, laid out: '
                  'body straight, I = 14 kg·m², turning at 0.80 rev/s. Right, tucked: knees pulled to the chest and '
                  'hugged, so her mass is closer to the axis; I = 4.0 kg·m², turning at 2.8 rev/s.')
    fig.add(fig.panels(('Laid out', 'Tucked'), splits=[236], y=18, top=36, bottom=228))
    H = 108                                   # her standing height, the same in both
    # laid out: straight body, turned part-way through a somersault; the axis marked at her center of mass
    c1 = (118, 112)
    p1 = fig.person(*c1, H, 'layout', ang=-58, anchor='centre')
    fig.add(fig.arc_arrow(*c1, 66, 150, 30, 'ink', 2), p1, fig.com(*c1, 5))
    # tucked: the same person folded up, so it turns faster (a longer arc arrow, the same time)
    c2 = (328, 116)
    p2 = fig.person(*c2, H, 'tuck', ang=-20, anchor='centre')
    fig.add(fig.arc_arrow(*c2, 48, 170, -60, 'ink', 2), p2, fig.com(c2[0] + 1, c2[1] - 6, 4.5))
    for x, I, w in ((118, 'I = 14 kg·m^2', 'ω = 0.80 rev/s'), (328, 'I = 4.0 kg·m^2', 'ω = 2.8 rev/s')):
        fig.add(fig.math(x, 196, I, 'middle', size=17), fig.math(x, 220, w, 'middle', size=17))
    return fig.save()


def hw34_forearm():
    """Page 34, the Example under "Get ready: static equilibrium": a horizontal forearm holds a 5.0 kg dumbbell
    0.35 m from the elbow; the biceps pulls straight up 0.045 m from the elbow, 381 N. The forearm with every
    force where it acts. The push from the joint (down, 332 N: the Dig deeper fold) acts at the elbow, so it has no
    lever arm about it. Lengths 0.28 units per newton; distances to scale (914 units per meter). Class medium."""
    fig = kit.Fig('hw34-forearm', 460, 266,
                  'The forearm drawn as a horizontal bar, with the elbow at its left end and the hand at its right. '
                  'The biceps pulls straight up, 381 N, 0.045 m from the elbow. The dumbbell pushes down on the hand, '
                  '49 N, 0.35 m from the elbow: a far shorter arrow. The joint pushes down at the elbow itself.')
    ex, y, th = 92, 132, 14              # elbow x, top of the forearm, its thickness
    hx = ex + 320                        # the hand, 0.35 m out
    bx = ex + 41                         # the biceps, 0.045 m out
    k = 0.28                             # units per newton
    fig.add(fig.rect(ex - 6, y, hx - ex + 14, th, 'edge', 'obj', 1.4, 7),
            fig.circle(ex, y + th / 2, 9, 'edge', 'metal', 1.4),
            fig.circle(ex, y + th / 2, 2.4, None, 'ink'))
    fig.keepout(ex - 10, y - 2, hx + 8, y + th + 2)
    fig.add(fig.text(ex - 16, y + 12, 'elbow', 'ds', 'end'),
            fig.text(hx + 14, y + 12, 'hand', 'ds'))
    # forces, each where it acts
    fig.add(fig.vec(bx, y, 90, 381 * k, 'force', '\\vec{F}_b', lab=(18, 8)),
            fig.text(bx + 10, y - 381 * k + 34, '381 N', 'ds'),
            fig.vec(hx, y + th, 270, 49 * k, 'force'),
            fig.text(hx - 8, y + th + 30, 'dumbbell, 49 N', 'ds', 'end'),
            fig.vec(ex, y + th, 270, 332 * k, 'force', '\\vec{F}_{joint}', lab=(36, -4)))
    # distances from the elbow
    fig.add(fig.ext(ex, y - 3, ex, y - 30),
            fig.dim(ex, y - 22, bx, y - 22),
            fig.math(bx - 8, y - 32, '0.045 m', 'end'),
            fig.ext(hx, y + th + 22, hx, y + th + 66),
            fig.dim(ex, y + th + 58, hx, y + th + 58, '0.35 m', side=-1))
    return fig.save()


def hw35_apple_moon():
    """Page 35, "Example: Newton's test": the Moon is about 60 Earth radii away, so its acceleration toward the
    Earth should be 3600 times smaller than g: 0.00272 m/s². Both distances measured from the Earth's center.
    Not to scale (the Moon's distance is cut). Class medium."""
    fig = kit.Fig('hw35-apple-moon', 450, 226,
                  'The Earth, an apple at its surface and the Moon far away, not to scale. The apple is one Earth '
                  'radius, R_E, from the Earth\'s center and accelerates toward it at g = 9.8 m/s². The Moon is 60 R_E '
                  'from the center and accelerates toward it at only 0.00272 m/s².')
    ex, cy, R = 72, 96, 42
    fig.add(fig.circle(ex, cy, R, 'edge', 'glass', 1.4), fig.circle(ex, cy, 2.4, None, 'ink'),
            fig.text(ex, cy - R - 10, 'Earth', 'nm', 'middle'))
    fig.keepout(ex - R, cy - R, ex + R, cy + R)
    apx = ex + R + 7
    fig.add(fig.ball(apx, cy, 6.5),
            fig.text(apx + 10, cy + 26, 'apple', 'ds', 'middle'),
            fig.vec(apx - 2, cy, 180, 32, 'acc'),
            fig.math(apx + 12, cy - 24, 'g = 9.8 m/s^2', 'start', 'acc', valign='middle'))
    mx = 400
    fig.add(fig.circle(mx, cy, 13, 'edge', 'metal', 1.3),
            fig.text(mx, cy + 34, 'Moon', 'nm', 'middle'),
            fig.vec(mx - 14, cy, 180, 14, 'acc'),
            fig.math(mx + 30, cy - 30, 'a = 0.00272 m/s^2', 'end', 'acc', valign='middle'))
    fig.keepout(mx - 13, cy - 13, mx + 13, cy + 13)
    # distances from the center
    y1, y2 = cy + 58, cy + 88
    fig.add(fig.ext(ex, cy + 6, ex, y2 + 6), fig.ext(apx, cy + 34, apx, y1 + 6), fig.ext(mx, cy + 42, mx, y2 + 6),
            fig.dim(ex, y1, apx, y1), fig.math(apx + 8, y1, '*R*_E', 'start', valign='middle'),
            fig.dim(ex, y2, mx, y2, '60 *R*_E', side=-1))
    bx = (ex + mx) / 2 + 60                       # a break in the long distance: it is cut short
    fig.add(fig.rect(bx - 6, y2 - 8, 12, 16, None, 'bg', 0),
            fig.line(bx - 9, y2 + 7, bx - 1, y2 - 7, 'muted', 1.1), fig.line(bx + 1, y2 + 7, bx + 9, y2 - 7, 'muted', 1.1),
            fig.note(x=444, y=16))
    return fig.save()


def hw36_newtons_mountain():
    """Page 36, the Dig deeper fold "Newton's mountain": a ball thrown sideways from a mountain top lands; faster, it
    lands farther; fast enough, it never lands. Paths are true ellipses for launches at 0.7, 0.9 and 1.0 times the
    circular speed (no numbers shown): the two that land solid, the orbit dashed. Mountain hugely exaggerated.
    Class small (in a fold)."""
    fig = kit.Fig('hw36-newtons-mountain', 300, 262,
                  'A round Earth with a very tall mountain on top. Three paths start sideways from the peak: a slow '
                  'ball curves down and lands not far around, a faster one lands farther around, and the fastest goes '
                  'all the way around in a dashed circle: an orbit.')
    cx, cy, R = 130, 132, 64
    r0 = 90
    peak = (cx, cy - r0)
    fig.add(fig.circle(cx, cy, r0, 'key', None, 1.6).replace('stroke-width:1.6', 'stroke-width:1.6;stroke-dasharray:6 4'))
    fig.add(fig.circle(cx, cy, R, 'edge', 'glass', 1.4))
    fig.add(fig.poly([(cx - 15, cy - R + 2), (cx, cy - r0 + 1), (cx + 15, cy - R + 2)], 'edge', 'surf', 1.3))
    fig.keepout(cx - r0, cy - r0, cx + r0, cy + r0)
    ends = []
    for frac in (0.7, 0.9):
        e = 1 - frac ** 2
        pts = []
        for i in range(400):
            phi = math.radians(i * 0.5)
            r = r0 * (1 - e) / (1 - e * math.cos(phi))
            pts.append((cx + r * math.sin(phi), cy - r * math.cos(phi)))
            if r <= R:
                break
        ends.append(pts[-1])
        fig.add(fig.poly(pts, 'vel', None, 1.8, close=False), fig.circle(*pts[-1], 3.4, None, 'vel'))
    fig.add(fig.vec(peak[0] + 2, peak[1], 0, 40, 'vel', '\\vec{v}', lab=(10, -12)))
    tx = cx + r0 + 12
    (x1, y1), (x2, y2) = ends
    fig.add(fig.leader(tx - 3, y1 - 4, x1 + 3, y1 - 1), fig.text(tx, y1, 'lands', 'ds'),
            fig.leader(tx - 3, y2 + 2, x2 + 3, y2 + 1), fig.text(tx, y2 + 6, 'lands\nfarther', 'ds'),
            fig.text(cx, cy + r0 + 26, 'faster still: an orbit', 'ds', 'middle', role='key'),
            fig.note(x=296, y=16))
    return fig.save()


def hw37_door():
    """Page 37, "3. Torque" practice problem: a 0.80 m wide door pushed at its handle with 30 N, the push at 40°
    to the door's surface. Top view, set-up only (the answer stays in its fold). Class small."""
    fig = kit.Fig('hw37-door', 300, 190,
                  'Top view of a door, 0.80 m wide, hinged at the left on a wall. At the handle, at the right end, a '
                  '30 N push acts at 40° to the door\'s surface.')
    hx, y, dx = 34, 70, 256             # hinge, the door's line, the handle (0.80 m = 222 units)
    fig.add(fig.wall(hx - 6, y - 36, y + 36, side='left'),
            fig.rect(hx - 6, y - 4, dx - hx + 12, 8, 'woodline', 'wood', 1.3, 2),
            fig.circle(hx, y, 4.5, 'edge', 'metal', 1.2))
    fig.keepout(hx - 6, y - 4, dx + 6, y + 4)
    fig.add(fig.text(hx + 8, y + 26, 'hinge', 'ds'),
            fig.ext(hx, y - 8, hx, y - 34), fig.ext(dx, y - 8, dx, y - 34),
            fig.dim(hx, y - 26, dx, y - 26, '0.80 m', side=-1))
    fig.add(fig.angle(dx, y + 4, 40, 180, 220, '40°', lr=60),
            fig.vec(dx, y + 4, 220, 96, 'force', 'F = 30 N', lab=(-8, 18)),
            fig.note('top view'))
    return fig.save()


def hw38_buoyancy():
    """Page 38, the "Buoyancy" point of "Get ready: pressure, depth and buoyancy": the water pushes on every face
    of a submerged block, harder on the bottom (deeper) than the top; the side pushes cancel; what is left is an
    upward push, the buoyant force, drawn beside. Arrow lengths only show which is bigger. Class small."""
    fig = kit.Fig('hw38-buoyancy', 300, 222,
                  'A block under water. Arrows show the water pushing on every face: short arrows pushing down on '
                  'the top, longer arrows pushing up on the bottom, and equal pairs pushing in from the two sides. '
                  'Beside it, the net upward push, the buoyant force F_B.')
    top = 44
    fig.add(_fill(fig, f'M8 {top} H226 V214 H8 Z', 'glass', 0.85),
            fig.line(8, top, 226, top, 'vel', 1.6),
            fig.text(14, top - 8, 'water surface', 'ds'))
    bx, by, bw, bh = 117, 112, 80, 64     # center of the block, its size
    x0, y0, x1, y1 = bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2
    fig.add(fig.rect(x0, y0, bw, bh, 'edge', 'obj', 1.4, 2))
    fig.keepout(x0, y0, x1, y1)
    lt, lb = 20, 40                       # pushes on the top and the bottom
    for xx in (x0 + 16, bx, x1 - 16):
        fig.add(fig.arrow(xx, y0 - 2 - lt, xx, y0 - 2, 'force', 2, L=9, W=3.8),
                fig.arrow(xx, y1 + 2 + lb, xx, y1 + 2, 'force', 2, L=9, W=3.8))
    for yy, L in ((y0 + 16, 26), (y1 - 16, 34)):    # deeper on the side: a longer push, the same on both sides
        fig.add(fig.arrow(x0 - 2 - L, yy, x0 - 2, yy, 'force', 2, L=9, W=3.8),
                fig.arrow(x1 + 2 + L, yy, x1 + 2, yy, 'force', 2, L=9, W=3.8))
    fig.add(fig.net(262, by + 34, 90, 64, 'force', '\\vec{F}_B', lab=(0, -14)),
            fig.text(262, by + 62, 'net push', 'ds', 'middle'))
    return fig.save()


def hw39_artery():
    """Page 39, the Example under "Get ready: fluids in motion": a plaque narrows an artery to half its area; the
    blood speeds up from 0.40 m/s to 0.80 m/s and its pressure drops. Side view, cut along the artery; the narrow
    part's width is drawn 1/sqrt(2) of the wide part's, so its AREA is half. Class medium."""
    fig = kit.Fig('hw39-artery', 450, 228,
                  'An artery cut along its length, with blood flowing to the right. In the middle a plaque on the '
                  'wall narrows it to half its area. The velocity arrow in the wide part, 0.40 m/s, is half as long '
                  'as the one in the narrow part, 0.80 m/s, where the pressure is lower.')
    xa, xb, xc, xd = 10, 440, 0, 0
    yt, yb = 78, 162                     # the wall's inner faces in the wide part (84 units across)
    nar = (84 - 84 / math.sqrt(2)) / 2   # how far the plaque sticks in, top and bottom
    s1, s2, s3, s4 = 140, 185, 270, 315  # the plaque: ramps in, flat, ramps out
    prof = lambda sgn, base: (f'M{xa} {base} L{s1} {base} C{s1 + 22} {base} {s2 - 22} {base + sgn * nar} {s2} {base + sgn * nar} '
                              f'L{s3} {base + sgn * nar} C{s3 + 22} {base + sgn * nar} {s4 - 22} {base} {s4} {base} L{xb} {base}')
    lumen = (prof(1, yt) + f' L{xb} {yb} L{s4} {yb} C{s4 - 22} {yb} {s3 + 22} {yb - nar} {s3} {yb - nar} '
             f'L{s2} {yb - nar} C{s2 - 22} {yb - nar} {s1 + 22} {yb} {s1} {yb} L{xa} {yb} Z')
    fig.add(_fill(fig, lumen, 'paint', 0.22))
    for base, sgn in ((yt, 1), (yb, -1)):
        fig.add(fig.rect(xa, base - 9 if sgn > 0 else base, xb - xa, 9, None, 'paint2', 0).replace('fill:var', 'fill-opacity:.55;fill:var'),
                _fill(fig, f'M{s1} {base} C{s1 + 22} {base} {s2 - 22} {base + sgn * nar} {s2} {base + sgn * nar} L{s3} {base + sgn * nar} '
                           f'C{s3 + 22} {base + sgn * nar} {s4 - 22} {base} {s4} {base} Z', 'lit', 0.95),
                fig.path(prof(sgn, base), 'edge', None, 1.4),
                fig.line(xa, base - 9 * sgn, xb, base - 9 * sgn, 'edge', 1.2))
    my = (yt + yb) / 2
    fig.add(fig.vec(48, my, 0, 50, 'vel'), fig.vec(178, my, 0, 100, 'vel'), fig.vec(350, my, 0, 50, 'vel'))
    fig.add(fig.math(73, yb + 30, 'v_1 = 0.40 m/s', 'middle', 'vel'),
            fig.math(228, yb + 30, 'v_2 = 0.80 m/s', 'middle', 'vel'),
            fig.math(73, 52, 'A_1,  p_1', 'middle'),
            fig.math(228, 52, 'A_2,  p_2', 'middle'),
            fig.text(228, 22, 'half the area, lower pressure', 'ds', 'middle'),
            fig.leader(366, 48, 300, yt + 6),
            fig.text(370, 52, 'plaque', 'ds'),
            fig.text(445, yb + 56, 'blood flows to the right', 'nt', 'end'))
    return fig.save()


def hw40_leaky_bottle():
    """Page 40, "Try it: predict where the jet lands": the water surface 10 cm above the hole, the hole 20 cm above
    the counter, the jet leaving sideways. Set-up only: where it lands is the student's prediction, so the jet is
    drawn only as it leaves and the landing distance is a question mark. Class small."""
    fig = kit.Fig('hw40-leaky-bottle', 300, 270,
                  'An open plastic bottle, with no cap, standing on a box on a counter. The water surface is 10 cm above a small hole in '
                  'the side, and the hole is 20 cm above the counter. Water leaves the hole sideways; a cup on the '
                  'counter marks the guess for where it lands, at a distance marked with a question mark.')
    cy = 238                               # the counter
    s = 4.2                                # units per cm
    hy = cy - 20 * s                       # the hole
    wy = hy - 10 * s                       # the water surface
    bl, br, bb = 108, 164, cy - 46         # bottle left, right, bottom (on the box)
    fig.add(fig.ground(8, 292, cy),
            fig.rect(92, bb, 92, 46, 'woodline', 'wood', 1.3, 2))
    bottle = (f'M{br - 18} {wy - 66} L{br - 16} {wy - 52} Q{br} {wy - 44} {br} {wy - 26} L{br} {bb} '
              f'L{bl} {bb} L{bl} {wy - 26} Q{bl} {wy - 44} {bl + 16} {wy - 52} L{bl + 18} {wy - 66}')   # open at the top
    fig.add(_fill(fig, f'M{bl} {wy} L{br} {wy} L{br} {bb} L{bl} {bb} Z', 'glass', 1),
            fig.line(bl, wy, br, wy, 'vel', 1.4),
            fig.path(bottle, 'edge', None, 1.5))     # no cap: a capped bottle stops flowing (Bridge 38)
    fig.keepout(bl, wy - 72, br, bb)
    # the jet as it leaves, its velocity, and a cup where you guess it lands
    jet = f'M{br} {hy} Q{br + 26} {hy} {br + 40} {hy + 14}'
    fig.add(fig.path(jet, 'vel', None, 3).replace('stroke:var(--vel)', 'stroke:var(--vel);stroke-opacity:.45'),
            fig.vec(br + 2, hy - 14, 0, 34, 'vel', '\\vec{v}', lab=(10, -4)))
    cx = 252
    fig.add(fig.path(f'M{cx - 13} {cy - 26} L{cx - 10} {cy} L{cx + 10} {cy} L{cx + 13} {cy - 26}', 'edge', 'obj', 1.4),
            fig.text(cx, cy - 34, 'cup', 'ds', 'middle'))
    fig.keepout(cx - 13, cy - 26, cx + 13, cy)
    fig.add(fig.guide(br, hy, br, cy - 2),
            fig.dim(br, cy - 10, cx - 16, cy - 10),
            fig.math((br + cx - 16) / 2, cy - 22, '?', 'middle'))
    # the two heights, as a chain on the left
    dx = 62
    fig.add(fig.guide(bl - 2, wy, dx - 6, wy), fig.guide(br, hy, dx - 6, hy), fig.ext(dx - 6, cy, dx + 4, cy),
            fig.dim(dx, wy, dx, hy), fig.dim(dx, hy, dx, cy),
            fig.math(dx - 8, (wy + hy) / 2, '10 cm', 'end', valign='middle'),
            fig.math(dx - 8, (hy + cy) / 2, '20 cm', 'end', valign='middle'),
            fig.circle(br, hy, 2.6, None, 'ink'),
            fig.text(br + 44, hy + 30, 'hole', 'ds', 'start'),
            fig.leader(br + 42, hy + 26, br + 3, hy + 2),
            fig.note(x=294, y=16))
    return fig.save()


if __name__ == '__main__':
    for fn in (hw31_wrench, hw32_merry_go_round, hw33_diver, hw34_forearm, hw35_apple_moon, hw36_newtons_mountain, hw37_door,
               hw38_buoyancy, hw39_artery, hw40_leaky_bottle):
        print(fn())
