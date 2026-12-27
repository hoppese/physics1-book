// sepvec.js: the draggable picture of the separation vector (page 36; build.py puts it in every page's script, and it does
// nothing where no <figure data-sepvec> is). Two masses on a grid, 1 square = 1 m. Drag either one (or Tab to it and use the
// arrow keys), choose which one feels the force, and r⃗, r̂ and the force are drawn and written out live. Nothing is graded.
(function () {
  const NS = 'http://www.w3.org/2000/svg', S = 40, W = 6, H = 4, G = 6.67e-11, M = { A: 440, B: 250 };
  const el = (t, a, p) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (p) p.append(e); return e; };
  const num = (x, d) => { const s = Math.abs(x).toFixed(d || 0); return (x < 0 && +s !== 0 ? '−' : '') + s; };
  const vec = (s) => `<i class="sv-v">${s}</i>`, hat = (s) => `<i class="sv-h">${s}</i>`, sub = (s) => `<sub>${s}</sub>`;
  const both = (x, y, d, tail) => `⟨${num(x, d)}, ${num(y, d)}⟩${tail} = ${tail ? '(' : ''}${num(x, d)} ${hat('x')} ${y < 0 ? '−' : '+'} ${num(Math.abs(y), d)} ${hat('y')}${tail ? ')' : ''}${tail}`;
  const sci = (x) => { let e = Math.floor(Math.log10(x)), m = x / 10 ** e; if (+m.toFixed(2) >= 10) { m /= 10; e++; } return [m, e]; };
  document.querySelectorAll('figure[data-sepvec]').forEach((fig) => {
    const pos = { A: [-2, 3], B: [3, 1] }; let on = 'B', heavy = false;
    const box = document.createElement('div'); box.className = 'sv';
    box.innerHTML = `<div class="sv-row" role="group" aria-label="Which mass feels the force?"><span>Force on</span><button type="button" data-on="A">A</button><button type="button" data-on="B">B</button>`
      + `<button type="button" class="sv-m" aria-pressed="false">Double both masses</button></div><div class="sv-main"><div class="sv-pic"></div><ol class="sv-out" aria-live="polite"></ol></div>`;
    fig.prepend(box); fig.classList.add('on');
    const svg = el('svg', { viewBox: `${-W * S - 14} ${-H * S - 14} ${2 * W * S + 28} ${2 * H * S + 28}`, role: 'group', 'aria-label': 'Two masses on a grid; drag them' }); box.querySelector('.sv-pic').append(svg);
    for (let x = -W; x <= W; x++) el('line', { x1: x * S, x2: x * S, y1: -H * S, y2: H * S, class: x ? 'sv-g' : 'sv-ax' }, svg);
    for (let y = -H; y <= H; y++) el('line', { y1: y * S, y2: y * S, x1: -W * S, x2: W * S, class: y ? 'sv-g' : 'sv-ax' }, svg);
    const arrows = el('g', {}, svg), balls = {};
    for (const k of ['A', 'B']) {
      const g = el('g', { class: 'sv-ball', tabindex: 0, role: 'application', 'aria-label': `Mass ${k}: drag it, or move it with the arrow keys` }, svg);
      el('circle', { r: 24, class: 'sv-hit' }, g); el('circle', { r: 13, class: 'sv-dot' }, g); el('text', { y: 5, 'text-anchor': 'middle' }, g).textContent = k; balls[k] = g;
      const put = (x, y) => { x = Math.max(-W, Math.min(W, Math.round(x))); y = Math.max(-H, Math.min(H, Math.round(y))); const o = pos[k === 'A' ? 'B' : 'A']; if (Math.hypot(x - o[0], y - o[1]) < 2) return; if (x !== pos[k][0] || y !== pos[k][1]) { pos[k] = [x, y]; draw(); } };
      let held = false;
      g.addEventListener('pointerdown', (ev) => { held = true; g.setPointerCapture(ev.pointerId); ev.preventDefault(); g.focus({ preventScroll: true }); });
      // a finger: the drag is the ball's, not the page's (touch-action on a part of an SVG is not enough)
      ['touchstart', 'touchmove'].forEach((t) => g.addEventListener(t, (ev) => { if (ev.cancelable) ev.preventDefault(); }, { passive: false }));
      g.addEventListener('pointermove', (ev) => { if (!held) return; const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(svg.getScreenCTM().inverse()); put(p.x / S, -p.y / S); });
      ['pointerup', 'pointercancel'].forEach((t) => g.addEventListener(t, () => { held = false; }));
      g.addEventListener('keydown', (ev) => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[ev.key]; if (!d) return; ev.preventDefault(); put(pos[k][0] + d[0], pos[k][1] + d[1]); });
    }
    function arrow(from, to, cls, name, side, isHat) {
      const [x1, y1, x2, y2] = [from[0] * S, -from[1] * S, to[0] * S, -to[1] * S], L = Math.hypot(x2 - x1, y2 - y1), u = [(x2 - x1) / L, (y2 - y1) / L], h = Math.min(14, L * 0.5), g = el('g', { class: 'sv-' + cls }, arrows);
      el('line', { x1, y1, x2: x2 - u[0] * h * 0.8, y2: y2 - u[1] * h * 0.8 }, g);
      el('polygon', { points: [[x2, y2], [x2 - u[0] * h - u[1] * h * 0.5, y2 - u[1] * h + u[0] * h * 0.5], [x2 - u[0] * h + u[1] * h * 0.5, y2 - u[1] * h - u[0] * h * 0.5]].map((p) => p.join()).join(' ') }, g);
      const lx = (x1 + x2) / 2 - u[1] * 20 * side, ly = (y1 + y2) / 2 + u[0] * 20 * side; el('text', { x: lx, y: ly + 6, 'text-anchor': 'middle' }, g).textContent = name;
      el('path', { d: isHat ? `M${lx - 5} ${ly - 7}l5 -5l5 5` : `M${lx - 7} ${ly - 11}h14m-4 -3l4 3l-4 3`, class: 'sv-mark' }, g);
    }
    function draw() {
      const src = on === 'A' ? 'B' : 'A', o = pos[on], s = pos[src], d = [o[0] - s[0], o[1] - s[1]], r = Math.hypot(...d), u = d.map((t) => t / r), k = heavy ? 2 : 1, F = G * M.A * M.B * k * k / (r * r), [m, e] = sci(F);
      arrows.replaceChildren(); const n = [-u[1], u[0]], off = (p, w) => [p[0] + n[0] * w, p[1] + n[1] * w];
      arrow(s, [o[0] - u[0] * 0.36, o[1] - u[1] * 0.36], 'r', 'r', -1); arrow(off(s, -0.45), off([s[0] + u[0], s[1] + u[1]], -0.45), 'u', 'r', 1, true);
      const L = Math.min(r * 0.8, 0.9 + 0.5 * Math.log2(1 + F / 1e-7)); arrow(off(o, -0.45), off([o[0] - u[0] * L, o[1] - u[1] * L], -0.45), 'f', 'F', -1);
      for (const q of ['A', 'B']) { balls[q].setAttribute('transform', `translate(${pos[q][0] * S} ${-pos[q][1] * S})`); balls[q].classList.toggle('feels', q === on); }
      box.querySelectorAll('[data-on]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.on === on)); box.querySelector('.sv-m').setAttribute('aria-pressed', heavy);
      const f = u.map((t) => -t * F / 10 ** e), p10 = ` × 10<sup>−${-e}</sup> N`;
      box.querySelector('.sv-out').innerHTML = `<li><span>${vec('r')} = ${vec('r')}${sub(on)} − ${vec('r')}${sub(src)}</span><span>= ${both(d[0], d[1], 0, ' m')}</span></li><li><span><i>r</i> = ${r.toFixed(2)} m</span></li>`
        + `<li><span>${hat('r')} = ${vec('r')} divided by <i>r</i></span><span>= ${both(u[0], u[1], 2, '')}</span></li>`
        + `<li><span><i>G m</i>${sub('A')}<i>m</i>${sub('B')} divided by <i>r</i><sup>2</sup> = ${m.toFixed(2)}${p10}</span><span>times −${hat('r')}: ${vec('F')} = ⟨${num(f[0], 2)}, ${num(f[1], 2)}⟩${p10}</span></li>`
        + `<li class="sv-note"><i>m</i>${sub('A')} = ${M.A * k} kg, <i>m</i>${sub('B')} = ${M.B * k} kg. 1 square is 1 m. The force arrow is not to scale.</li>`;
    }
    box.addEventListener('click', (ev) => { const b = ev.target.closest('button'); if (!b) return; if (b.dataset.on) on = b.dataset.on; else heavy = !heavy; draw(); });
    draw();
  });
})();
