"""tools/figs/figs_second_pass.py: figures added in the second pass over the pages that had none (3, 9, 17, 20, 29).

    python3 tools/figs/figs_second_pass.py      # writes the SVGs below into pages/img/

Standard: FIGURES.md; pattern: pilot_figs.py. One function per figure, named after its file; each uses only the
numbers, names and symbols its page states, and its docstring says which page and paragraph it belongs to.
Pages judged to need no figure: 3 (one-line stopping-distance and toss examples; Motion Bench draws the graphs),
9, 20 and 29 (review checklists whose every item is practiced in a sim, and many ask the student to draw the
free-body diagram), and the flat-curve car on page 17 (the page asks the student to draw that diagram).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit


def hw17_table_friction():
    """Page 17, the Example in "Look back: connected systems": a 4.0 kg block on a table (mu_k = 0.20) tied over a
    pulley to a hanging 1.5 kg block; it slides. The free-body diagram of each while it slides, with the
    acceleration beside each (the way the system moves). Page 16 has the same set-up without friction
    (hw16-cart-pulley); this one adds kinetic friction, the new force. Lengths 2.4 units per newton: F_N = F_G =
    39.2 N (4.0 kg), f_k = 7.84 N and the hanging weight 14.7 N (both stated). The page gives no number for F_T, so
    it carries none: drawn the same on both, shorter than the hanging weight (the page: F_T < m_2 g) and longer
    than f_k (the block speeds up). Class medium."""
    fig = kit.Fig('hw17-table-friction', 400, 270,
                  'Left: the free-body diagram of the 4.0 kg block on the table while it slides: the normal force '
                  'F_N up and the force of gravity F_G down, equal in length; the tension F_T to the right; and '
                  'kinetic friction f_k, 7.84 N, to the left, shorter than F_T. Its acceleration points right. '
                  'Right: the hanging 1.5 kg block: the tension F_T up, shorter than the force of gravity F_G, '
                  '14.7 N, down. Its acceleration points down. Beside each, the net force F_net points the way it accelerates.')
    fig.add(fig.panels(('The 4.0 kg block', 'The 1.5 kg block'), splits=[236], y=18, top=36, bottom=260))
    k = 2.4                                    # units per newton
    T = 12                                     # the tension's length in newtons: between 7.84 and 14.7, no number shown
    cx, cy = 108, 154
    fig.add(fig.fbd(cx, cy, [('\\vec{F}_N', 90, 39.2 * k), ('\\vec{F}_G', 270, 39.2 * k),
                             ('\\vec{F}_T', 0, T * k), dict(label='\\vec{f}_k', ang=180, len=7.84 * k, lab=(-4, -18))],
                    beside=[('\\vec{a}', 0, 36, 'acc')], beside_at=(186, 84)))
    fig.add(fig.net(168, 232, 0, 36, 'force', '\\vec{F}_net', lab=(-14, -24)), fig.net(290, 200, 270, 34, 'force', '\\vec{F}_net', lab=(0, 18)))
    fig.add(fig.text(cx - 14, cy + 24, '7.84 N', 'ds', 'end'))
    bx = 340
    fig.add(fig.fbd(bx, cy, [dict(label='\\vec{F}_T', ang=90, len=T * k, lab=(0, -16)),
                             dict(label='\\vec{F}_G', ang=270, len=14.7 * k, lab=(0, 18))],
                    beside=[('\\vec{a}', 270, 36, 'acc')], beside_at=(294, cy)))
    fig.add(fig.text(bx + 9, cy + 26, '14.7 N', 'ds', 'start'))
    return fig.save()


if __name__ == '__main__':
    for fn in (hw17_table_friction,):
        print(fn())
