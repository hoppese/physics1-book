"""tools/figs/pilot_figs.py: the first figures of the book, and the examples to copy (standard: FIGURES.md).

    python3 tools/figs/pilot_figs.py          # writes pages/img/hw02-..., hw10-..., hw12-..., hw13-...svg

One function per figure, named after its file. Each uses only the numbers, names and symbols its page already
states, and says on its first line which page and which paragraph it belongs to. Run, then `python3 build.py`.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit


def hw02_cart_vt_graph():
    """Page 02, the Example in "Look ahead: acceleration": a cart already moving at 1.2 m/s speeds up steadily to
    3.0 m/s in 4.0 s. The v-t graph is a straight line (slope = a = 0.45 m/s²). The area under it, down to v = 0, is
    a rectangle (4.8 m, from the starting velocity) plus a triangle (3.6 m, from the speeding up): 8.4 m in all.
    Not from rest, so that it is clear which part of the graph is the area (Seth, 2026-12-15). Class medium."""
    fig = kit.Fig('hw02-cart-vt-graph', 440, 270,
                  'A velocity against time graph. A straight line rises from 1.2 m/s at t = 0 to 3.0 m/s at '
                  't = 4.0 s. Its slope is the acceleration, 0.45 m/s². The area under the line, all the way down to '
                  'the time axis, is shaded in two parts: a rectangle of height 1.2 m/s, area 4.8 m, and a triangle '
                  'above it, area 3.6 m. Together they are 8.4 m, how far the cart went.')
    ax = kit.Axes(fig, 62, 34, 300, 186, (0, 4.5), (0, 4), 1, 1, xtitle=('t', 's'), ytitle=('v', 'm/s'))
    x0, y0 = ax.P(0, 1.2); x1, _ = ax.P(4, 1.2)
    fig.add(ax.frame(),
            ax.area([(0, 1.2), (4, 3.0)], 'disp', opacity=0.16),
            ax.area([(0, 1.2), (4, 1.2)], 'disp', opacity=0.16, label='rectangle: 4.8 m', at=(2.0, 0.6)),
            fig.dashed(x0, y0, x1, y0, 'disp'),
            ax.guide(4, 3.0),
            ax.line([(0, 1.2), (4, 3.0)], 'vel'),
            ax.dots([(0, 1.2), (4, 3.0)], 'vel'),
            ax.label(2.95, 1.72, 'triangle: 3.6 m', 'middle', 'disp'),
            ax.label(1.25, 2.45, 'slope = 0.45 m/s^2', 'middle', 'vel'))
    return fig.save()


def hw10_lamp():
    """Page 10, the Example under "Drawing a free-body diagram": a 3.0 kg lamp hangs at rest from a cord. The
    sketch, and beside it the diagram with its two equal arrows. Class medium."""
    fig = kit.Fig('hw10-lamp', 400, 236,
                  'Left: a lamp hanging at rest from a cord fixed to the ceiling. Right: its free-body diagram, a dot '
                  'with two arrows of equal length: the tension F_T pointing up and the force of gravity F_G '
                  'pointing down. Beside it: F_net = 0.')
    fig.add(fig.panels(('The lamp', 'Its free-body diagram'), splits=[170], y=18, top=36, bottom=222))
    # the sketch: ceiling, cord, lamp (a shade drawn with kit paths in theme roles, so it also works in dark mode)
    cx, top, shade_y = 85, 44, 150
    fig.add(fig.ground(25, 145, top + 11, depth=11, side='up'),
            fig.rect(cx - 9, top + 11, 18, 5, 'edge', 'metal', 1.1, 1.5),
            fig.cord(cx, top + 16, cx, shade_y - 22))
    shade = (f'M{cx - 9} {shade_y - 22} L{cx + 9} {shade_y - 22} L{cx + 13} {shade_y - 10} '
             f'Q{cx + 34} {shade_y - 4} {cx + 38} {shade_y + 12} L{cx - 38} {shade_y + 12} Q{cx - 34} {shade_y - 4} {cx - 13} {shade_y - 10} Z')
    fig.add(fig.path(f'M{cx - 14} {shade_y + 12} A14 11 0 0 0 {cx + 14} {shade_y + 12} Z', 'edge', 'lit', 1.1),   # bulb
            fig.path(shade, 'edge', 'obj', 1.4),
            fig.path(f'M{cx - 30} {shade_y + 6} L{cx + 30} {shade_y + 6}', 'obj2', None, 2))
    fig.keepout(cx - 38, shade_y - 22, cx + 38, shade_y + 24)
    fig.add(fig.text(cx + 10, top + 52, 'cord', 'ds'),
            fig.math(cx, shade_y + 50, 'm = 3.0 kg', 'middle'))
    # the free-body diagram: at rest, so the two arrows are the same length
    fig.add(fig.fbd(265, 132, [('\\vec{F}_T', 90, 72), ('\\vec{F}_G', 270, 72)]))
    fig.add(fig.math(350, 137, '\\vec{F}_net = 0', 'middle', 'force'))      # beside it, never on the dot
    return fig.save()


def hw12_elevator_fbd():
    """Page 12, the Example in "Get ready": a 70 kg person in an elevator going up and slowing down. F_N = 532 N up
    and mg = 686 N down, drawn to scale (0.15 units per newton); velocity and acceleration BESIDE the diagram, in
    their own colors: moving up, accelerating down. Class small."""
    fig = kit.Fig('hw12-elevator-fbd', 350, 250,
                  'Free-body diagram of the person: a dot with the normal force F_N, 532 N, pointing up and the force '
                  'of gravity F_G, 686 N, pointing down; the downward arrow is longer. Beside it, the velocity points '
                  'up, and the acceleration and the net force F_net point down.')
    s = 0.15
    fig.add(fig.fbd(100, 118, [('\\vec{F}_N', 90, 532 * s, ), ('\\vec{F}_G', 270, 686 * s)]))
    fig.add(fig.text(108, 78, '532 N', 'ds'), fig.text(108, 233, '686 N', 'ds'))     # sizes the text gives
    fig.add(fig.vec(205, 150, 90, 60, 'vel', '\\vec{v}'),
            fig.vec(250, 90, 270, 60, 'acc', '\\vec{a}'),
            fig.net(305, 90, 270, 60, 'force', '\\vec{F}_net', lab=(4, 20)),
            fig.text(228, 186, 'moving up,', 'ds', 'middle'),
            fig.text(228, 204, 'slowing down', 'ds', 'middle'))
    return fig.save()


def hw13_truck_box():
    """Page 13, the Example in "Get ready: friction": a 12 kg box rides on a truck bed while the truck speeds up at
    2.5 m/s². Left: the set-up; right: the box's free-body diagram, with static friction pointing FORWARD and the
    acceleration beside it. Lengths: F_G = F_N (mg = 118 N, from the text's 12 kg; 0.7 units per newton), f_s = 30 N.
    440 wide, not 520, so its labels stay readable on a phone. Class medium."""
    fig = kit.Fig('hw13-truck-box', 440, 236,
                  'Left: a flatbed truck driving to the right with a box on its bed; an arrow above shows the '
                  'acceleration, 2.5 m/s² to the right. Right: the free-body diagram of the box: the normal force F_N '
                  'up and the force of gravity F_G down, equal in length, and a short static friction force f_s '
                  'pointing forward, to the right. The acceleration and the net force F_net are drawn beside it, also to the right.')
    fig.add(fig.panels(('The truck speeds up', 'The box'), splits=[262], y=18, top=36, bottom=222))
    t = fig.truck(130, 196, 220)
    bx = t.bed[0] + 50
    fig.add(fig.ground(12, 250, 196), t, fig.block(bx, t.bed[2], 38, 30, kind='crate'))
    fig.add(fig.vec(92, 66, 0, 64, 'acc', 'a = 2.5 m/s^2', lab=(6, -16)))
    k = 0.7                                   # units per newton
    fig.add(fig.fbd(330, 126, [('\\vec{F}_N', 90, 118 * k), ('\\vec{F}_G', 270, 118 * k), ('\\vec{f}_s', 0, 30 * k)],
                    beside=[('\\vec{a}', 0, 40, 'acc')], beside_at=(404, 66)))
    fig.add(fig.net(384, 190, 0, 40, 'force', '\\vec{F}_net'))
    fig.add(fig.note(x=256, y=228))           # the truck sketch is not to scale; the diagram is
    return fig.save()


if __name__ == '__main__':
    for fn in (hw02_cart_vt_graph, hw10_lamp, hw12_elevator_fbd, hw13_truck_box):
        print(fn())
