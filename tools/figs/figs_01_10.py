"""tools/figs/figs_01_10.py: still figures for pages 01 to 10 (standard: FIGURES.md; pattern: pilot_figs.py).

    python3 tools/figs/figs_01_10.py          # writes pages/img/hw01-..., hw02-..., ... hw08-...svg

One function per figure, named after its file; each docstring says the page and paragraph it belongs to. Every
number and symbol comes from that page's own text. Pages 03, 09 and 10 need none here (page 10's lamp and page 02's
cart graph are pilots in pilot_figs.py).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit


def hw01_cart_xt_graph():
    """Page 01, the Example in "Get ready: 1. The idea": a cart at x = 0.8 m at t = 1 s and at x = 2.9 m at t = 4 s,
    moving steadily. The x-t graph between those two moments is a straight line; its slope triangle is the 2.1 m
    over 3 s of the text, and the slope is the velocity, 0.70 m/s. No two numbers coincide (Seth, 2026-12-15). Only the stretch the text describes is drawn.
    Class medium."""
    fig = kit.Fig('hw01-cart-xt-graph', 440, 262,
                  'A position against time graph. A straight line rises from x = 0.8 m at t = 1 s to x = 2.9 m at '
                  't = 4 s. A dashed triangle under it marks the run, 3 s, and the rise, 2.1 m. The slope, 0.70 m/s, '
                  'is the velocity.')
    ax = kit.Axes(fig, 62, 34, 300, 180, (0, 5), (0, 3.5), 1, 0.5, xtitle=('t', 's'), ytitle=('x', 'm'))
    fig.add(ax.frame(),
            ax.slope((1, 0.8), (4, 2.9), labels=('Δt = 3 s', 'Δx = 2.1 m')),
            ax.line([(1, 0.8), (4, 2.9)], 'disp'),
            ax.dots([(1, 0.8), (4, 2.9)], 'disp'),
            ax.label(2.25, 2.15, 'slope = 0.70 m/s', 'end', 'disp'))
    return fig


def hw02_chord_tangent():
    """Page 02, "Look back: reading motion from a graph", the first two points: average velocity is the slope of the
    straight line (chord) joining two points of the x-t graph; instantaneous velocity is the slope of the tangent at
    one moment. A curved x-t graph (speeding up), a chord between two points and the tangent at the first. No
    numbers: the text gives none. Class medium."""
    fig = kit.Fig('hw02-chord-tangent', 420, 250,
                  'A curved position against time graph that gets steeper. A straight line joins two points on it: '
                  'its slope is the average velocity between them. A dashed line just touches the curve at the first '
                  'point: its slope is the velocity at that moment.')
    ax = kit.Axes(fig, 40, 30, 300, 180, (0, 10), (0, 10), 20, 20, xtitle=('t', None), ytitle=('x', None),
                  grid=False, fmt=lambda v: '')
    fn = lambda t: 0.5 + 0.1 * t * t
    t1, t2 = 2.0, 8.0
    m_ch = (fn(t2) - fn(t1)) / (t2 - t1)
    m_tg = 2 * 0.1 * t1
    # the chord and its label share one colour, the tangent and its label another (Seth, 2026-12-15); each label
    # sits right beside its line
    fig.add(ax.frame(),
            ax.line([(0.4, fn(t1) + m_tg * (0.4 - t1)), (6.4, fn(t1) + m_tg * (6.4 - t1))], 'force', 1.9, '6 4'),
            ax.line([(t1 - 1.0, fn(t1) - 1.0 * m_ch), (t2 + 1.3, fn(t2) + 1.3 * m_ch)], 'vel', 2.0),
            ax.curve(fn, 0, 9.6, 'disp'),
            ax.dots([(t1, fn(t1)), (t2, fn(t2))], 'disp'))
    x, y = ax.P(5.0, fn(t1) + m_ch * (5.0 - t1))
    x, y = x - 8, y - 22
    fig.add(fig.text(x, y, 'chord: slope =', 'ds', 'end', role='vel'),
            fig.text(x, y + 17, 'average velocity', 'ds', 'end', role='vel'))
    x, y = ax.P(6.4, fn(t1) + m_tg * (6.4 - t1))
    x, y = x + 8, y + 2
    fig.add(fig.text(x, y, 'tangent: slope =', 'ds', role='force'),
            fig.text(x, y + 17, 'velocity at that moment', 'ds', role='force'))
    return fig


def hw02_xt_to_vt():
    """Page 02, the "More" overlay on "From a position graph to a velocity graph": a position-time graph in three
    straight pieces (out, wait, part way back) above the velocity-time graph it gives. Each piece of the top graph
    has a constant slope, so each piece of the bottom graph is flat at that slope. Class medium."""
    fig = kit.Fig('hw02-xt-to-vt', 440, 400,
                  'Two graphs, one above the other, with the same time axis. Top: position against time. It rises '
                  'steadily from 0.4 m to 2.2 m in the first 3 s, stays at 2.2 m until 5 s, then falls steadily to '
                  '1.0 m at 8 s. Bottom: velocity against time. It is flat at +0.6 m/s for the first 3 s, zero from '
                  '3 s to 5 s, and flat at −0.4 m/s from 5 s to 8 s.')
    top = kit.Axes(fig, 62, 26, 320, 150, (0, 9), (0, 2.5), 1, 0.5, xtitle=('t', 's'), ytitle=('x', 'm'))
    bot = kit.Axes(fig, 62, 226, 320, 140, (0, 9), (-0.6, 0.8), 1, 0.2, xtitle=('t', 's'), ytitle=('v', 'm/s'))
    pts = [(0, 0.4), (3, 2.2), (5, 2.2), (8, 1.0)]
    fig.add(top.frame(), bot.frame(),
            top.line(pts, 'disp'), top.dots(pts, 'disp'),
            bot.line([(0, 0.6), (3, 0.6)], 'vel', 2.4), bot.line([(3, 0), (5, 0)], 'vel', 2.4),
            bot.line([(5, -0.4), (8, -0.4)], 'vel', 2.4),
            top.label(1.75, 0.95, 'increasing', 'start', 'disp'), top.label(4.0, 2.35, 'flat', 'middle', 'disp'),
            top.label(6.9, 1.85, 'decreasing', 'start', 'disp'),
            bot.label(1.9, 0.6, 'v = +0.6 m/s', 'middle', 'vel', dy=-15), bot.label(4.0, 0, 'v = 0', 'middle', 'vel', dy=-15),
            bot.label(6.5, -0.4, 'v = −0.4 m/s', 'middle', 'vel', dy=16))
    return fig


def hw04_vector_components():
    """Page 04, the Example in "Get ready: 1. The idea": a 5.0 m displacement 37° above the +x axis has
    A_x = 4.0 m and A_y = 3.0 m. To scale, 34 units per meter. Class small."""
    fig = kit.Fig('hw04-vector-components', 300, 200,
                  'Axes x and y. An arrow A, 5.0 m long, points up and to the right at 37° above the +x axis. Dashed '
                  'arrows show its components: A_x, 4.0 m along x, and then A_y, 3.0 m up to the tip of A.')
    s = 34
    ox, oy = 40, 160
    fig.add(fig.axes_xy(ox, oy, 4.0 * s + 40, 3.0 * s + 30, back=0.12))
    fig.add(fig.components(ox, oy, math.degrees(math.atan2(3, 4)), 5.0 * s, 'disp', None,
                           labels=('A_x = 4.0 m', 'A_y = 3.0 m'), angle_label='37°'))
    fig.add(fig.math(ox + 62, oy - 96, 'A = 5.0 m', 'middle', 'disp', valign='middle'))
    return fig


def hw05_walk_sum():
    """Page 05, the Example in "Look back: adding vectors with components": 40 m east, then 25 m at 60° north of
    west; the sum is 35.0 m at 38° north of east. Tip to tail, to scale (5.4 units per meter). Class medium."""
    fig = kit.Fig('hw05-walk-sum', 400, 210,
                  'A walk drawn tip to tail. The first arrow goes 40 m east. From its tip the second arrow goes 25 m '
                  'up and to the left, 60° north of west. The resultant R runs from the start to the end: 35.0 m at '
                  '38° north of east.')
    s = 5.4
    ox, oy = 60, 170
    a = fig.vec(ox, oy, 0, 40 * s, 'disp')
    bx, by = a.tip
    b = fig.vec(bx, by, 120, 25 * s, 'disp')
    ex, ey = b.tip
    r = fig.vec(ox, oy, math.degrees(math.atan2(oy - ey, ex - ox)), math.hypot(ex - ox, ey - oy), 'key')
    fig.add(a, b, r)
    fig.add(fig.math(ox + 20 * s, oy + 20, '40 m east', 'middle', 'disp', valign='middle'),
            fig.math((bx + ex) / 2 + 34, (by + ey) / 2 - 4, '25 m', 'middle', 'disp', valign='middle'),
            fig.math((ox + ex) / 2 - 52, (oy + ey) / 2 - 10, '\\vec{R} = 35.0 m', 'middle', 'key', valign='middle'),
            fig.angle(bx, by, 26, 120, 180, '60°', 'muted'),
            fig.angle(ox, oy, 52, 0, 38, '38°'))
    # compass: x east, y north (as the text sets them)
    cx, cy = 352, 64
    fig.add(fig.arrow(cx, cy, cx + 30, cy, 'muted', 1.1, L=8, W=3.3), fig.arrow(cx, cy, cx, cy - 30, 'muted', 1.1, L=8, W=3.3),
            fig.text(cx + 36, cy + 5, 'E', 'ds'), fig.text(cx, cy - 36, 'N', 'ds', 'middle'))
    return fig


def hw06_cyclist_dv():
    """Page 06, the Example in "Look back: velocity and acceleration in 2D": a cyclist going east at 6.0 m/s is
    going north at 6.0 m/s 3.0 s later. Drawn tail to tail, the change Δv runs from the tip of the first velocity to
    the tip of the second: it points northwest, and so does the average acceleration (beside it). Class small."""
    fig = kit.Fig('hw06-cyclist-dv', 300, 230,
                  'Two velocity arrows of equal length drawn from the same point: v initial, 6.0 m/s east, and v final, '
                  '6.0 m/s north. The change in velocity, Δv, runs from the tip of v initial to the tip of v final and '
                  'points northwest. Beside it, the average acceleration also points northwest.')
    L = 110
    ox, oy = 50, 180
    vi = fig.vec(ox, oy, 0, L, 'vel', '\\vec{v}_{initial}', lab=(-L / 2, 18))
    vf = fig.vec(ox, oy, 90, L, 'vel', '\\vec{v}_{final}', lab=(-2, -14))
    dv = fig.vec(ox + L, oy, 135, L * math.sqrt(2), 'key')
    fig.add(fig.right_angle(ox, oy, 0), vi, vf, dv)
    fig.add(fig.math(ox + L / 2 + 30, oy - L / 2 + 8, 'Δ\\vec{v}', 'middle', 'key', valign='middle'))
    fig.add(fig.vec(262, 92, 135, 50, 'acc', '\\vec{a}_{avg}', lab=(-6, -14)))
    cx, cy = 250, 190
    fig.add(fig.arrow(cx, cy, cx + 26, cy, 'muted', 1.1, L=8, W=3.3), fig.arrow(cx, cy, cx, cy - 26, 'muted', 1.1, L=8, W=3.3),
            fig.text(cx + 31, cy + 5, 'E', 'ds'), fig.text(cx, cy - 31, 'N', 'ds', 'middle'))
    return fig


def hw07_kick():
    """Page 07, the Example in "Look back: projectiles": a ball kicked at 20 m/s, 30° above level ground:
    v0x = 17.3 m/s, v0y = 10.0 m/s, top at t_up = 1.02 s, lands at 2.04 s, 35 m away. The path is to scale
    (10 units per meter); the velocity arrow uses its own scale (7 units per m/s). Class medium."""
    fig = kit.Fig('hw07-kick', 460, 192,
                  'A ball kicked from level ground at 20 m/s, 30° above the horizontal, with dashed components '
                  'v_0x = 17.3 m/s and v_0y = 10.0 m/s. Its dashed path rises and falls symmetrically: the top is '
                  'reached at t = 1.02 s and it lands 35 m away at t = 2.04 s.')
    s, vs = 10, 7
    x0, y0 = 40, 120
    p = fig.projectile(x0, y0, 20, 30, s)
    fig.add(fig.ground(14, 446, y0), p)
    fig.add(fig.components(x0, y0, 30, 20 * vs, 'vel', None, angle_label='30°'))
    tx, ty = p.pos(10.0 / 9.8)
    lx, ly = p.pos(20.4 / 9.8)
    fig.add(fig.math(112, 52, '\\vec{v}_0 = 20 m/s', 'end', 'vel', valign='middle'),
            fig.math(x0 + 17.3 * vs / 2, y0 + 26, 'v_{0 x} = 17.3 m/s', 'middle', 'vel', valign='middle'),
            fig.math(x0 + 17.3 * vs + 8, y0 - 28, 'v_{0 y} = 10.0 m/s', 'start', 'vel', valign='middle'),
            fig.dot(tx, ty, 4), fig.text(tx + 10, ty - 10, 't = 1.02 s', 'ds', 'start'),
            fig.dot(lx, ly, 4), fig.text(lx - 6, y0 + 30, 't = 2.04 s', 'ds', 'end'),
            fig.ext(x0, y0 + 12, x0, y0 + 56), fig.ext(lx, y0 + 12, lx, y0 + 56),
            fig.dim(x0, y0 + 50, lx, y0 + 50, '35 m', side=-1),
            fig.note(y=16))   # the velocity arrow has its own scale, not the path's
    return fig


def hw08_boat_aim():
    """Page 08, the Example in "Look back": a boat moving at 4.0 m/s through the water, current 2.0 m/s; aimed
    φ = 30° upstream of straight across, it goes straight across at 3.46 m/s. Velocities tip to tail, to scale
    (34 units per m/s), between the two banks (the river's width is not to scale). Class medium."""
    fig = kit.Fig('hw08-boat-aim', 420, 214,
                  'A river flowing to the right between two banks. From the near bank, the boat’s velocity through '
                  'the water, 4.0 m/s, points 30° upstream of straight across. Added tip to tail, the current, '
                  '2.0 m/s downstream, brings the sum to 3.46 m/s straight across.')
    k = 34
    ox, oy = 236, 188
    b = fig.vec(ox, oy, 120, 4.0 * k, 'vel')
    rv = fig.vec(*b.tip, 0, 2.0 * k, 'vel')
    sm = fig.vec(ox, oy, 90, 2.0 * math.sqrt(3) * k, 'key')
    top = b.tip[1] - 38
    fig.add(fig.ground(20, 400, oy + 5), fig.ground(20, 400, top, side='up'))
    fig.add(b, rv, sm)
    fig.add(fig.angle(ox, oy, 38, 90, 120),
            fig.math(ox - 24, oy - 24, 'φ = 30°', 'end', 'key', valign='middle'),
            fig.math(ox - 52, oy - 70, '\\vec{v}_{boat} = 4.0 m/s', 'end', 'vel', valign='middle'),
            fig.math(b.tip[0] + k, b.tip[1] - 17, '\\vec{v}_{river} = 2.0 m/s', 'middle', 'vel', valign='middle'),
            fig.math(ox + 14, oy - 59, '\\vec{v}_{across} = 3.46 m/s', 'start', 'key', valign='middle'))
    return fig


ALL = (hw01_cart_xt_graph, hw02_chord_tangent, hw02_xt_to_vt, hw04_vector_components, hw05_walk_sum, hw06_cyclist_dv, hw07_kick,
       hw08_boat_aim)

if __name__ == '__main__':
    for fn in ALL:
        r = fn()
        print(r.save() if isinstance(r, kit.Fig) else r)
