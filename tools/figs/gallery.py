"""tools/figs/gallery.py: one HTML page showing every piece of the kit with its name and the call that drew it.

    python3 tools/figs/gallery.py [OUT_DIR]        (default: $TMPDIR/bookfigs-gallery; never inside the repo)

Open OUT_DIR/index.html. Every picture is an <img> of an SVG, exactly as on a book page, so switching the computer
to dark mode shows the dark colours. The colour table lists each role's contrast against the page background.
"""
import html, inspect, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'bookfigs-gallery')
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hw.css'), encoding='utf8').read()

TILES = []


def tile(name, w, h, note=''):
    """Decorator: the function draws on a fresh Fig and the tile shows it with its source code."""
    def deco(fn):
        TILES.append((name, w, h, note, fn))
        return fn
    return deco


@tile('math(): labels in maths', 360, 200, 'Single letters italic, words and units upright, subscripts upright except x, y, z.')
def _(g):
    rows = ['\\vec{F}_N', '\\vec{F}_net', 'v_0', 'v_x', 'θ = 30°', 'm = 2.0 kg', 'Δx', 'a = 2.5 m/s^2',
            'μ_k', 'ω', 'α', 'τ = rF', 'F_G = mg', '\\vec{v}_1']
    for i, s in enumerate(rows):
        x, y = 20 + (i % 2) * 180, 30 + (i // 2) * 25
        g.add(g.math(x, y, s, 'start'))


@tile('text(): names, descriptions, panel titles, note', 360, 130)
def _(g):
    g.add(g.text(20, 30, 'lamp', 'nm'), g.text(20, 54, 'a thin cord, mass negligible', 'ds'),
          g.text(20, 82, 'BEFORE', 'pt'), g.note())


@tile('vec(): one vector per role', 360, 190, 'force, vel, acc, disp, key; label placed automatically beside the tip.')
def _(g):
    for i, (role, lab) in enumerate((('force', '\\vec{F}'), ('vel', '\\vec{v}'), ('acc', '\\vec{a}'), ('disp', 'Δ\\vec{x}'), ('key', '\\vec{R}'))):
        g.add(g.vec(30 + i * 66, 165, 70, 120, role, lab))


@tile('net(): the net force, beside a diagram', 260, 120)
def _(g):
    g.add(g.net(40, 70, 0, 130, label='\\vec{F}_net'))


@tile('fbd(): free-body diagram, dot', 340, 260, 'Lengths to scale; F_net and a drawn beside, not on the dot.')
def _(g):
    g.add(g.fbd(120, 130, [('\\vec{F}_N', 90, 90), ('\\vec{F}_G', 270, 90), ('\\vec{F}_T', 0, 60), ('\\vec{f}_k', 180, 30)],
                beside=[('\\vec{F}_net', 0, 30, 'net'), ('\\vec{a}', 0, 40, 'acc')], beside_at=(262, 110)))


@tile('fbd(): tilted axes for an incline', 340, 280)
def _(g):
    g.add(g.fbd(160, 140, [('\\vec{F}_N', 120, 80), ('\\vec{F}_G', 270, 95), ('\\vec{f}_s', 30, 48)], axes=dict(ang=30)))


@tile('fbd(body="box"): where forces act matters', 300, 220)
def _(g):
    g.add(g.fbd(150, 110, [dict(label='\\vec{F}_1', ang=90, len=60, start=(-23, -17)), dict(label='\\vec{F}_2', ang=270, len=60, start=(23, 17))],
                body='box'))


@tile('components(): x and y components, right angle, angle', 320, 220)
def _(g):
    g.add(g.components(60, 180, 35, 190, 'force', '\\vec{F}', ('F_x', 'F_y'), angle_label='θ'))


@tile('vec_sum(): tip to tail, with the resultant', 320, 200)
def _(g):
    g.add(g.vec_sum(40, 160, [(20, 140, '\\vec{A}', 'ink'), (75, 90, '\\vec{B}', 'ink')], resultant='\\vec{A} + \\vec{B}'))


@tile('angle(), right_angle(), dim(), leader(), guide(), dashed()', 360, 200)
def _(g):
    g.add(g.line(40, 150, 200, 150, 'ink', 1.5), g.line(40, 150, 160, 70, 'ink', 1.5), g.angle(40, 150, 50, 0, 33.7, 'θ'))
    g.add(g.right_angle(260, 150, 90, 0), g.line(260, 150, 330, 150), g.line(260, 150, 260, 80))
    g.add(g.ext(40, 156, 40, 178), g.ext(200, 156, 200, 178), g.dim(40, 168, 200, 168, 'L', side=-1))
    g.add(g.dashed(40, 40, 150, 40), g.guide(170, 40, 330, 40), g.text(250, 30, 'guide (dotted)', 'ds', 'middle'))


@tile('arc_arrow(): rotation or torque sense', 260, 150)
def _(g):
    g.add(g.arc_arrow(80, 80, 40, 200, -20, 'ink', 2, 'ω'), g.arc_arrow(190, 80, 40, -20, 200, 'force', 2, 'τ'))


@tile('ground(), wall(), incline(), block()', 400, 230)
def _(g):
    r = g.incline(40, 200, 220, 30, 'θ', ground_ext=(30, 150))
    g.add(r)
    bx, by = r.at(130)
    g.add(g.block(bx, by, 50, 34, ang=30))
    g.add(g.wall(380, 40, 200, side='right'))
    g.add(g.block(330, 200, 52, 40, kind='crate'))


@tile('rope(), cord(), pulley(), spring(), ball()', 400, 220)
def _(g):
    g.add(g.ground(20, 380, 30, side='up'))
    g.add(g.cord(80, 30, 80, 90), g.ball(80, 102, 12))
    g.add(g.rope(170, 30, 170, 110), g.block(170, 150, 40, 40))
    g.add(g.pulley(300, 70, 22), g.cord(300, 30, 300, 70), g.rope(278, 70, 278, 180), g.rope(322, 70, 322, 130))
    g.add(g.spring(30, 190, 160, 190), g.ball(170, 190, 9, 'metal'))


@tile('cart(), car(), truck()', 520, 170)
def _(g):
    g.add(g.ground(10, 510, 140))
    g.add(g.cart(80, 140, 100))
    g.add(g.car(220, 140, 140))
    t = g.truck(410, 140, 180)
    g.add(t, g.block((t.bed[0] + t.bed[1]) / 2, t.bed[2], 34, 26, kind='crate'))


@tile('car_rear(): a car seen from behind, tilted with a banked road', 340, 200)
def _(g):
    r = g.incline(40, 170, 240, 18, 'θ', ground_ext=(20, 20))
    g.add(r, g.car_rear(*r.at(140), 80, ang=18))


@tile('person(): standing (front, side), skating, at rest on skates', 520, 150,
      'A flat pictogram: no face, no outline; fill="person" or "person2" tells two people apart; build > 1 is heavier.')
def _(g):
    g.add(g.ground(10, 510, 130))
    g.add(g.person(50, 130, 100, 'front'), g.person(150, 130, 100, 'stand', fill='person2'),
          g.person(260, 130, 90, 'skate'), g.person(380, 130, 90, 'skate_rest', fill='person2'),
          g.person(460, 130, 100, 'stand', facing='left', build=1.2))


@tile('push_off(): two skaters palm to palm', 340, 150)
def _(g):
    g.add(g.ground(10, 330, 130))
    g.add(g.push_off(170, 130, dict(height=86, build=1.18), dict(height=76, fill='person2')))


@tile('person(): a diver laid out and tucked (anchor="centre", ang)', 340, 170)
def _(g):
    g.add(g.person(90, 85, 100, 'layout', ang=-58, anchor='centre'), g.com(90, 85, 5))
    g.add(g.person(250, 85, 100, 'tuck', ang=-30, anchor='centre'))


@tile('axes_xy(): coordinate axes (also tilted)', 300, 170)
def _(g):
    g.add(g.axes_xy(70, 100, 70, 60), g.axes_xy(210, 110, 70, 60, ang=25))


@tile('Axes: a v–t graph with area and slope triangle', 420, 280)
def _(g):
    ax = kit.Axes(g, 50, 40, 300, 190, (0, 5), (0, 4), 1, 1, ('t', 's'), ('v', 'm/s'))
    g.add(ax.frame(), ax.area([(0, 0), (4, 3)], label='Δx', at=(2.9, 0.8)), ax.line([(0, 0), (4, 3), (5, 3)], 'vel'),
          ax.slope((0.5, 0.375), (2, 1.5)))


@tile('Axes: x–t curve, dots, negative values', 420, 280)
def _(g):
    ax = kit.Axes(g, 50, 40, 300, 190, (0, 4), (-2, 6), 1, 2, ('t', 's'), ('x', 'm'))
    g.add(ax.frame(), ax.curve(lambda t: 5 - 1.5 * (t - 1.6) ** 2, 0, 4, 'disp'), ax.dots([(1, 4.46), (3, 2.06)], 'disp'),
          ax.guide(3, 2.06))


@tile('energy_bars(): before and after, a negative bar', 420, 260)
def _(g):
    p = g.energy_bars(60, 170, [('Before', [('K', 2), ('U_g', 4), ('U_s', 0)]), ('After', [('K', 5), ('U_g', -1), ('E_th', 1)])],
                      scale=22, below=22, signs=['='])
    g.add(p)


@tile('motion_diagram(): equal time steps', 420, 110)
def _(g):
    g.add(g.motion_diagram(30, 60, [30, 50, 80, 120, 170, 230, 300, 380], labels=None))


@tile('projectile(): path and velocity vectors with components', 420, 240)
def _(g):
    g.add(g.ground(10, 410, 210))
    p = g.projectile(40, 210, 12, 55, 24, marks=(0, 0.5, 1.0, 1.6), vscale=6, comps=True)
    g.add(p)


@tile('beam(): a lever on a pivot with lever arms', 420, 260)
def _(g):
    g.add(g.beam(40, 380, 140, 160, forces=[(60, 270, 60, '\\vec{F}_1'), (340, 270, 30, '\\vec{F}_2')],
                 dims=[(60, 160, 'r_1'), (160, 340, 'r_2')], rot=('τ', True)))


@tile('panels(): a "before | after" frame', 420, 140)
def _(g):
    g.add(g.panels(('Before', 'After')))
    g.add(g.ground(10, 200, 110), g.cart(55, 110, 64), g.vec(90, 72, 0, 44, 'vel', '\\vec{v}_1'), g.cart(160, 110, 64))
    g.add(g.ground(220, 410, 110), g.cart(281, 110, 64), g.cart(345, 110, 64), g.vec(330, 72, 0, 30, 'vel', '\\vec{v}_2'))


def contrast(a, b):
    def L(h):
        r, g_, b_ = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g_) + 0.0722 * f(b_)
    la, lb = L(a), L(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def main():
    os.makedirs(OUT, exist_ok=True)
    cards = []
    for i, (name, w, h, note, fn) in enumerate(TILES):
        g = kit.Fig(f'g{i:02d}', w, h, name)
        fn(g)
        g.save(OUT)
        src = inspect.getsource(fn).split('\n', 2)[2]
        cards.append(f'<div class="t"><h3>{html.escape(name)}</h3>' + (f'<p class="muted">{html.escape(note)}</p>' if note else '')
                     + f'<figure class="fig"><img src="g{i:02d}.svg" alt=""></figure><details><summary>code</summary><pre>{html.escape(src)}</pre></details></div>')
    rows = ''.join(f'<tr><td><code>{k}</code></td>'
                   f'<td><span class="sw" style="background:{lt}"></span> {lt} <small>{contrast(lt, kit.PALETTE["bg"][0]):.1f}:1</small></td>'
                   f'<td><span class="sw" style="background:{dk}"></span> {dk} <small>{contrast(dk, kit.PALETTE["bg"][1]):.1f}:1</small></td></tr>'
                   for k, (lt, dk) in kit.PALETTE.items())
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Book figure kit</title><style>' + CSS +
            '.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(440px,1fr));gap:18px}.t{border:1px solid var(--rule);border-radius:10px;padding:10px 14px}'
            '.t h3{margin:4px 0}.t figure.fig{margin:8px auto}pre{font-size:12px;overflow:auto;background:var(--paper);padding:8px}'
            '.sw{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;border:1px solid var(--rule)}td{padding:2px 10px}'
            '</style></head><body><main class="in" style="max-width:1400px"><h1>Book figure kit</h1>'
            '<p class="muted">Every piece of tools/figs/kit.py. Pictures are &lt;img&gt; SVGs, as on a page: dark mode follows the computer. '
            'Contrast is against the page background (--bg); roles used for text and thin lines should be 4.5:1 or more.</p>'
            '<div class="grid">' + ''.join(cards) + '</div><h2>Colour roles</h2><table><tr><th>role</th><th>light</th><th>dark</th></tr>'
            + rows + '</table></main></body></html>')
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(page)
    print('gallery ->', os.path.join(OUT, 'index.html'))


main()
