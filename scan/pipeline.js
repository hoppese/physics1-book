// pipeline.js: from a phone photo of a page to a flat, clean page. Plain arithmetic on arrays: no library, no page,
// no network, so node can test it. Pictures are { w, h, data } with data = RGBA bytes (canvas ImageData shape).
//   findPage(img)             -> { corners: [TL, TR, BR, BL] in pixels, sure: true|false, score, why: [reasons to have a look] }
//                                why: 'edges' not found well; 'two' sheets; 'desk' inside the outline; 'shape' unlike a sheet of paper
//   pageShape(corners, w, h)  -> width / height of the real sheet (snapped to letter paper when it is close)
//   flatten(img, corners, W, H, color) -> the page seen face on: gray { w, h, data: one byte each }, or RGBA
//   clean(gray, style)        -> gray: shadows removed, paper white, pencil darkened ('gray' or 'bw')

export const LETTER_RATIO = 8.5 / 11;

/* ---------- small helpers ---------- */
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

/** Shrinks by averaging blocks. pick: 'min' = the darkest color channel (white paper stays bright, a wooden desk
 *  goes dark even when it is as light as the paper), 'lum' = ordinary brightness. */
export function shrink(img, long, pick = 'min') {
  const f = Math.max(1, Math.max(img.w, img.h) / long), w = Math.round(img.w / f), h = Math.round(img.h / f);
  const out = new Float32Array(w * h), d = img.data;
  for (let y = 0; y < h; y++) {
    const y0 = Math.floor((y * img.h) / h), y1 = Math.max(y0 + 1, Math.floor(((y + 1) * img.h) / h));
    const sy = Math.max(1, Math.floor((y1 - y0) / 3));
    for (let x = 0; x < w; x++) {
      const x0 = Math.floor((x * img.w) / w), x1 = Math.max(x0 + 1, Math.floor(((x + 1) * img.w) / w));
      const sx = Math.max(1, Math.floor((x1 - x0) / 3));
      let r = 0, g = 0, b = 0, n = 0;
      for (let yy = y0; yy < y1; yy += sy) for (let xx = x0; xx < x1; xx += sx) { const i = (yy * img.w + xx) * 4; r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
      out[y * w + x] = (pick === 'min' ? Math.min(r, g, b) : 0.299 * r + 0.587 * g + 0.114 * b) / n;
    }
  }
  return { w, h, data: out };
}

// Largest (sign 1) or smallest (sign -1) value within r pixels, rows then columns.
function extreme(src, w, h, r, sign) {
  const pass = (a, n, m, step, stride) => {
    const o = new Float32Array(a.length);
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) {
      let v = -Infinity;
      for (let k = Math.max(0, i - r), e = Math.min(n - 1, i + r); k <= e; k++) { const q = sign * a[j * stride + k * step]; if (q > v) v = q; }
      o[j * stride + i * step] = sign * v;
    }
    return o;
  };
  return pass(pass(src, w, h, 1, w), h, w, w, 1);
}
/** Removes dark marks thinner than about 2r (writing, ruled lines) and keeps wide things (the desk, shadows). */
const eraseWriting = (a, w, h, r) => extreme(extreme(a, w, h, r, 1), w, h, r, -1);

function blur(a, w, h, r) {
  const pass = (s, n, m, step, stride) => {
    const o = new Float32Array(s.length);
    for (let j = 0; j < m; j++) {
      let sum = 0, c = 0;
      for (let k = 0; k <= Math.min(r, n - 1); k++) { sum += s[j * stride + k * step]; c++; }
      for (let i = 0; i < n; i++) {
        o[j * stride + i * step] = sum / c;
        if (i + r + 1 < n) { sum += s[j * stride + (i + r + 1) * step]; c++; }
        if (i - r >= 0) { sum -= s[j * stride + (i - r) * step]; c--; }
      }
    }
    return o;
  };
  return pass(pass(a, w, h, 1, w), h, w, w, 1);
}

/* ---------- finding the page ---------- */
// The gradient of the log of the brightness: a shadow makes both paper and desk darker by the same factor, so the
// step at the edge of the paper stays the same size.
function gradients(small, r) {
  const { w, h } = small, a = blur(eraseWriting(small.data, w, h, r), w, h, 1);
  const L = a.map((v) => Math.log(v + 6)), gx = new Float32Array(w * h), gy = new Float32Array(w * h);
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x;
    gx[i] = (L[i + 1 - w] + 2 * L[i + 1] + L[i + 1 + w] - L[i - 1 - w] - 2 * L[i - 1] - L[i - 1 + w]) / 8;
    gy[i] = (L[i + w - 1] + 2 * L[i + w] + L[i + w + 1] - L[i - w - 1] - 2 * L[i - w] - L[i - w + 1]) / 8;
  }
  return { w, h, gx, gy, a };
}

// Lines are { c, s, rho }: c*x + s*y = rho, with (c, s) pointing toward the brighter side (into the paper).
function meet(p, q) {
  const D = p.c * q.s - p.s * q.c;
  if (Math.abs(D) < 1e-6) return null;
  return [(p.rho * q.s - p.s * q.rho) / D, (p.c * q.rho - p.rho * q.c) / D];
}

const STRONG = 0.09;   // a log step this steep counts as a full edge
const FRAME = 0.3;     // what a side is worth when the paper runs off the edge of the photo

function sideSupport(G, p, q, line, strong) {
  if (line.frame) return FRAME;
  const N = 28, { w, h, gx, gy } = G;
  let sum = 0;
  for (let k = 0; k < N; k++) {
    const t = (k + 0.5) / N, x = p[0] + (q[0] - p[0]) * t, y = p[1] + (q[1] - p[1]) * t;
    let best = 0;
    for (let o = -2; o <= 2; o++) {
      const xx = Math.round(x + o * line.c), yy = Math.round(y + o * line.s);
      if (xx < 1 || yy < 1 || xx >= w - 1 || yy >= h - 1) continue;
      const i = yy * w + xx, g = gx[i] * line.c + gy[i] * line.s;
      if (g > best) best = g;
    }
    sum += Math.min(1, best / strong);
  }
  return sum / N;
}

export function findPage(img) {
  const r = lookTwice(img), shape = pageShape(r.corners, img.w, img.h), long = Math.min(shape, 1 / shape);
  r.why = [!r.sure && 'edges', r.two && 'two', (r.inner > 0.25 || r.gap > 0.045) && 'desk', r.sure && (long < 0.66 || long > 0.88) && 'shape'].filter(Boolean);
  return r;
}
function lookTwice(img) {
  const a = search(img, 4, STRONG);
  if (a.sure) return a;
  // White paper on a white desk: the only sign of the edge is its own thin shadow, which the first look wipes out
  // together with the writing. Look again, keeping thin marks and accepting fainter steps.
  const b = search(img, 1, STRONG * 0.6);
  return b.sure || b.score > a.score + 0.1 ? b : a;
}
function search(img, wipe, strong) {
  const small = shrink(img, 420), { w, h } = small, G = gradients(small, wipe), { gx, gy } = G;
  // Vote for lines. Directions run all the way round, because the bright side tells left edges from right edges.
  const TH = 180, R = Math.ceil(Math.hypot(w, h)), NR = 2 * R + 1, votes = new Float32Array(TH * NR);
  const cos = [], sin = [];
  for (let t = 0; t < TH; t++) { cos.push(Math.cos((t * 2 * Math.PI) / TH)); sin.push(Math.sin((t * 2 * Math.PI) / TH)); }
  for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) {
    const i = y * w + x, m = Math.hypot(gx[i], gy[i]);
    if (m < 0.012) continue;
    const t0 = Math.round((Math.atan2(gy[i], gx[i]) * TH) / (2 * Math.PI)), v = Math.min(1, m / strong);
    for (let d = -3; d <= 3; d++) { const t = (t0 + d + TH) % TH; votes[t * NR + Math.round(x * cos[t] + y * sin[t]) + R] += v; }
  }
  // The strongest lines whose bright side faces right, down, left, up: candidates for the left, top, right, bottom.
  const lines = [0, 1, 2, 3].map((side) => {
    const mid = (side * TH) / 4, half = Math.round((TH * 48) / 360), found = [], cand = [];
    for (let d = -half; d <= half; d++) {
      const t = (mid + d + TH) % TH;
      for (let r = 1; r < NR - 1; r++) { const v = votes[t * NR + r]; if (v > 0.1 * Math.min(w, h) && v >= votes[t * NR + r - 1] && v >= votes[t * NR + r + 1]) cand.push([v, t, r - R]); }
    }
    cand.sort((a, b) => b[0] - a[0]);
    for (const [, t, rho] of cand) {
      if (found.every((f) => Math.min(Math.abs(f.t - t), TH - Math.abs(f.t - t)) > 4 || Math.abs(f.rho - rho) > 6)) found.push({ t, rho, c: cos[t], s: sin[t] });
      if (found.length >= 9) break;
    }
    found.push([{ c: 1, s: 0, rho: 0, frame: true }, { c: 0, s: 1, rho: 0, frame: true }, { c: -1, s: 0, rho: -(w - 1), frame: true }, { c: 0, s: -1, rho: -(h - 1), frame: true }][side]);
    return found;
  });
  let best = null; const good = [];
  const mx = w * 0.04, my = h * 0.04, inside = (p) => p && p[0] >= -mx && p[1] >= -my && p[0] <= w - 1 + mx && p[1] <= h - 1 + my;
  const corner = (A, B) => A.map((a) => B.map((b) => { const p = meet(a, b); return inside(p) ? p : null; }));
  const [Ls, Ts, Rs, Bs] = lines, LT = corner(Ls, Ts), RT = corner(Rs, Ts), RB = corner(Rs, Bs), LB = corner(Ls, Bs);
  Ls.forEach((l, li) => Ts.forEach((t, ti) => {
    const tl = LT[li][ti]; if (!tl) return;
    Rs.forEach((r, ri) => {
      const tr = RT[ri][ti]; if (!tr) return;
      Bs.forEach((b, bi) => {
        const br = RB[ri][bi], bl = LB[li][bi]; if (!br || !bl) return;
        const q = [tl, tr, br, bl], area = quadArea(q) / (w * h);
        if (area < 0.12 || !goodShape(q) || !!t.frame + !!r.frame + !!b.frame + !!l.frame > 2) return;
        const s = [sideSupport(G, tl, tr, t, strong), sideSupport(G, tr, br, r, strong), sideSupport(G, br, bl, b, strong), sideSupport(G, bl, tl, l, strong)];
        const low = Math.min(...s), mean = (s[0] + s[1] + s[2] + s[3]) / 4, score = (0.6 * mean + 0.4 * low) * Math.pow(area, 0.22);
        if (low > 0.42 && mean > 0.6) good.push({ q, area });
        if (!best || score > best.score) best = { score, low, mean, s, q, L: [t, r, b, l] };
      });
    });
  }));
  // No edges to be seen: most likely the paper fills the picture, so nothing is cut away.
  if (!best || best.mean < 0.3) return { sure: false, score: best ? best.score : 0, corners: wholePicture(img.w, img.h) };
  // A side that is hardly there is not trusted to cut anything off: it moves out to the edge of the picture.
  if (best.low <= 0.42 || best.mean <= 0.6) {
    const rim = lines.map((l) => l[l.length - 1]), side = [1, 2, 3, 0].map((k, i) => (best.s[i] < 0.42 ? rim[k] : best.L[i]));
    const q = [meet(side[3], side[0]), meet(side[0], side[1]), meet(side[1], side[2]), meet(side[2], side[3])].map((p) => p && [clamp(p[0], 0, w - 1), clamp(p[1], 0, h - 1)]);
    if (q.every(Boolean) && goodShape(q)) { best.q = q; best.L = side; }
  }
  const q = refine(img, best.q.map(([x, y]) => [(x + 0.5) / w, (y + 0.5) / h]), best.L.map((l) => !!l.frame), wipe === 1 ? 2 : 7);
  return { corners: q.map(([x, y]) => [clamp(x * img.w, 0, img.w - 1), clamp(y * img.h, 0, img.h - 1)]), sure: best.low > 0.42 && best.mean > 0.6, score: best.score, two: twoSheets(good), inner: innerEdge(G, best.q, lines, strong), gap: Math.max(...best.L.map((l, i) => bareStretch(G, best.q[i], best.q[(i + 1) % 4], l, strong))) };
}
/** The longest part of a side with no paper edge under it. */
function bareStretch(G, p, q, line, strong) {
  if (line.frame) return 0;
  const { w, h, gx, gy } = G, N = 60; let run = 0, most = 0;
  for (let k = 2; k < N - 2; k++) {
    const x = p[0] + ((q[0] - p[0]) * k) / N, y = p[1] + ((q[1] - p[1]) * k) / N; let g = 0;
    for (let o = -4; o <= 4; o++) { const xx = Math.round(x + o * line.c), yy = Math.round(y + o * line.s); if (xx > 0 && yy > 0 && xx < w - 1 && yy < h - 1) g = Math.max(g, gx[yy * w + xx] * line.c + gy[yy * w + xx] * line.s); }
    if (g < 0.35 * strong) most = Math.max(most, ++run / N); else run = 0;
  }
  return most;
}
export const wholePicture = (w, h) => [[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]];

/** Two well-outlined sheets lying beside each other: the middle of each is outside the other. */
function twoSheets(good) {
  const mid = (q) => [0, 1].map((k) => (q[0][k] + q[1][k] + q[2][k] + q[3][k]) / 4), big = Math.max(0, ...good.map((g) => g.area)), list = good.filter((g) => g.area > 0.25 * big).map((g) => ({ q: g.q, m: mid(g.q) }));
  return list.some((a, i) => list.slice(i + 1).some((b) => !within(a.m, b.q, 0) && !within(b.m, a.q, 0)));
}
const within = ([x, y], q, gap) => q.every((p, i) => { const n = q[(i + 1) % 4], dx = n[0] - p[0], dy = n[1] - p[1]; return dx * (y - p[1]) - dy * (x - p[0]) > gap * Math.hypot(dx, dy); });
/** The longest straight, strong edge that runs inside the outline, as a part of the page's width: another sheet, or desk. */
function innerEdge(G, q, lines, strong) {
  const { w, h, gx, gy } = G, across = Math.min(Math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]), Math.hypot(q[3][0] - q[0][0], q[3][1] - q[0][1])), gap = 0.035 * across;
  let most = 0;
  for (const l of lines.flat()) {
    if (l.frame) continue;
    const L = Math.hypot(w, h); let run = 0, miss = 0;
    for (let t = -L; t <= L; t++) {
      const x = l.c * l.rho - l.s * t, y = l.s * l.rho + l.c * t; let g = 0;
      if (x > 1 && y > 1 && x < w - 2 && y < h - 2 && within([x, y], q, gap)) for (let o = -2; o <= 2; o++) { const i = Math.round(y + o * l.s) * w + Math.round(x + o * l.c); g = Math.max(g, gx[i] * l.c + gy[i] * l.s || 0); }
      if (g > strong) { run++; miss = 0; most = Math.max(most, run); } else if (++miss > 3) run = 0;
    }
  }
  return most / across;
}

// Second look at higher resolution: along each side, find the steepest point near the first guess and fit a line.
function refine(img, q, frame, wipe) {
  const small = shrink(img, 1100), { w, h } = small, G = gradients(small, wipe), P = q.map(([x, y]) => [x * w - 0.5, y * h - 0.5]);
  const L = P.map((p, i) => {
    const e = P[(i + 1) % 4], dx = e[0] - p[0], dy = e[1] - p[1], len = Math.hypot(dx, dy), c = -dy / len, s = dx / len;   // (c, s) points into the page
    const first = { c, s, rho: c * p[0] + s * p[1] };
    if (frame[i]) return first;
    let pts = [];
    for (let k = 0; k < 60; k++) {
      const t = 0.03 + (0.94 * k) / 59, x = p[0] + dx * t, y = p[1] + dy * t;
      let bv = 0.02, bo = null;
      for (let o = -9; o <= 9; o++) {
        const xx = Math.round(x + o * c), yy = Math.round(y + o * s);
        if (xx < 1 || yy < 1 || xx >= w - 1 || yy >= h - 1) continue;
        const v = (G.gx[yy * w + xx] * c + G.gy[yy * w + xx] * s) * (1 - Math.abs(o) / 24);
        if (v > bv) { bv = v; bo = o; }
      }
      if (bo !== null) pts.push([t, bo]);
    }
    if (pts.length < 15) return first;
    let a = 0, b = 0;
    for (let pass = 0; pass < 5; pass++) {
      let n = 0, st = 0, so = 0, stt = 0, sto = 0;
      for (const [t, o] of pts) { n++; st += t; so += o; stt += t * t; sto += t * o; }
      const D = n * stt - st * st; if (n < 10 || Math.abs(D) < 1e-6) break;
      b = (n * sto - st * so) / D; a = (so - b * st) / n;
      const res = pts.map(([t, o]) => Math.abs(o - a - b * t)), lim = Math.max(1.2, 1.8 * res.slice().sort((x, y) => x - y)[res.length >> 1]);
      pts = pts.filter((_, j) => res[j] <= lim);
    }
    const p1 = [p[0] + a * c, p[1] + a * s], p2 = [e[0] + (a + b) * c, e[1] + (a + b) * s], l2 = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]);
    const cc = -(p2[1] - p1[1]) / l2, ss = (p2[0] - p1[0]) / l2;
    return { c: cc, s: ss, rho: cc * p1[0] + ss * p1[1] };
  });
  const out = [meet(L[3], L[0]), meet(L[0], L[1]), meet(L[1], L[2]), meet(L[2], L[3])];
  if (out.some((p, i) => !p || Math.hypot(p[0] - P[i][0], p[1] - P[i][1]) > 40)) return q;
  return out.map(([x, y]) => [(x + 0.5) / w, (y + 0.5) / h]);
}

export function quadArea(q) { let a = 0; for (let i = 0; i < 4; i++) { const p = q[i], n = q[(i + 1) % 4]; a += p[0] * n[1] - n[0] * p[1]; } return Math.abs(a) / 2; }
/** Four corners in order, bending the same way at each, no angle sharper than 40 degrees (or whatever sine is asked for). */
export function goodShape(q, least = 0.64) {
  for (let i = 0; i < 4; i++) {
    const p = q[(i + 3) % 4], c = q[i], n = q[(i + 1) % 4], ax = c[0] - p[0], ay = c[1] - p[1], bx = n[0] - c[0], by = n[1] - c[1];
    const la = Math.hypot(ax, ay), lb = Math.hypot(bx, by);
    if (la < 8 || lb < 8 || (ax * by - ay * bx) / (la * lb) < least) return false;
  }
  return true;
}

/* ---------- the true shape of the sheet ---------- */
/** Width over height of the sheet, worked out from how the perspective squeezes it (Zhang and He's formula; the
 *  center of the photo is taken as the optical axis). Letter paper is assumed when the answer is close to it. */
export function pageShape(corners, w, h) {
  const m = corners.map(([x, y]) => [x - w / 2, y - h / 2, 1]), [m1, m2, m4, m3] = m;   // TL, TR, BR, BL
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const c14 = cross(m1, m4), k2 = dot(c14, m3) / dot(cross(m2, m4), m3), k3 = dot(c14, m2) / dot(cross(m3, m4), m2);
  const n2 = m2.map((v, i) => k2 * v - m1[i]), n3 = m3.map((v, i) => k3 * v - m1[i]), long = Math.max(w, h);
  let f = Math.sqrt(-(n2[0] * n3[0] + n2[1] * n3[1]) / (n2[2] * n3[2]));
  if (!(f > 0.6 * long && f < 2.2 * long) || Math.abs(n2[2]) < 0.03 || Math.abs(n3[2]) < 0.03) f = 0.76 * long;   // a phone's main camera
  let r = Math.sqrt((n2[0] ** 2 / f ** 2 + n2[1] ** 2 / f ** 2 + n2[2] ** 2) / (n3[0] ** 2 / f ** 2 + n3[1] ** 2 / f ** 2 + n3[2] ** 2));
  if (!Number.isFinite(r)) r = LETTER_RATIO;
  for (const s of [LETTER_RATIO, 1 / LETTER_RATIO]) if (Math.abs(r / s - 1) < 0.08) return s;
  return clamp(r, 0.25, 4);
}

/* ---------- face on ---------- */
/** The 8 numbers of the map from the unit square to a four-cornered shape. */
export function squareToQuad([[x0, y0], [x1, y1], [x2, y2], [x3, y3]]) {
  const sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, D = dx1 * dy2 - dx2 * dy1;
  const g = (sx * dy2 - dx2 * sy) / D, h = (dx1 * sy - sx * dy1) / D;
  return [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h];
}

export function flatten(img, corners, W, H, color = false) {
  const [a, b, c, d, e, f, g, h] = squareToQuad(corners), s = img.data, w = img.w, mx = img.w - 1.001, my = img.h - 1.001;
  const out = color ? new Uint8ClampedArray(W * H * 4) : new Uint8ClampedArray(W * H);
  // The color of the bare paper under this light, so that "blue" below means bluer than the paper.
  const top = [0, 1, 2].map((k) => { const v = []; for (let y = 1; y < 30; y++) for (let x = 1; x < 30; x++) { const u = x / 30, t = y / 30, z = 1 / (g * u + h * t + 1); v.push(s[((clamp((d * u + e * t + f) * z, 0, my) | 0) * w + (clamp((a * u + b * t + c) * z, 0, mx) | 0)) * 4 + k]); } v.sort((p, q) => p - q); return Math.max(20, v[(v.length * 0.8) | 0]); });
  const wr = (0.2 * top[1]) / top[0], wb = (0.5 * top[1]) / top[2];
  for (let y = 0, o = 0; y < H; y++) {
    const v = (y + 0.5) / H;
    for (let x = 0; x < W; x++) {
      const u = (x + 0.5) / W, z = 1 / (g * u + h * v + 1), px = clamp((a * u + b * v + c) * z, 0, mx), py = clamp((d * u + e * v + f) * z, 0, my);
      const ix = px | 0, iy = py | 0, fx = px - ix, fy = py - iy, i = (iy * w + ix) * 4, j = i + w * 4;
      const p = (1 - fx) * (1 - fy), q = fx * (1 - fy), r = (1 - fx) * fy, t = fx * fy;
      const R = p * s[i] + q * s[i + 4] + r * s[j] + t * s[j + 4], G = p * s[i + 1] + q * s[i + 5] + r * s[j + 1] + t * s[j + 5], B = p * s[i + 2] + q * s[i + 6] + r * s[j + 2] + t * s[j + 6];
      if (color) { out[o++] = R; out[o++] = G; out[o++] = B; out[o++] = 255; } else out[o++] = Math.max(0.299 * R + 0.587 * G + 0.114 * B, wr * R + 0.3 * G + wb * B);   // the second mix fades the blue lines of notebook paper
    }
  }
  return { w: W, h: H, data: out };
}

/* ---------- cleaning ---------- */
/** Divides by the brightness of the bare paper around each spot (which removes shadows), then stretches the contrast.
 *  'gray' keeps the shades of a pencil; 'bw' pushes almost everything to black or white. */
export function clean(gray, style = 'gray', trim = true) {
  const { w, h, data } = gray, B = 8, bw = Math.ceil(w / B), bh = Math.ceil(h / B), pa = new Float32Array(bw * bh);
  // the bright end of each 8 x 8 block (its third brightest of 16 samples, so a speck of glare does not count)
  const v = new Array(16);
  for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) {
    for (let k = 0; k < 16; k++) v[k] = data[Math.min(h - 1, y * B + (k >> 2) * 2) * w + Math.min(w - 1, x * B + (k & 3) * 2)];
    v.sort((p, q) => q - p); pa[y * bw + x] = v[2];
  }
  const paper = blur(blur(eraseWriting(pa, bw, bh, 4), bw, bh, 1), bw, bh, 1);
  const n = new Float32Array(w * h), hist = new Uint32Array(512);
  for (let y = 0; y < h; y++) {
    const fy = clamp((y - B / 2 + 0.5) / B, 0, bh - 1.001), iy = fy | 0, ty = fy - iy, iy2 = Math.min(bh - 1, iy + 1);
    for (let x = 0; x < w; x++) {
      const fx = clamp((x - B / 2 + 0.5) / B, 0, bw - 1.001), ix = fx | 0, tx = fx - ix, ix2 = Math.min(bw - 1, ix + 1);
      const p = (pa2(iy, ix) * (1 - tx) + pa2(iy, ix2) * tx) * (1 - ty) + (pa2(iy2, ix) * (1 - tx) + pa2(iy2, ix2) * tx) * ty;
      const r = data[y * w + x] / Math.max(12, p); n[y * w + x] = r; hist[Math.min(511, (r * 256) | 0)]++;
    }
  }
  function pa2(j, i) { return paper[j * bw + i]; }
  // how grainy the bare paper is: the most common value and the spread above it (writing is all below it)
  let mode = 200; for (let i = 180; i < 330; i++) if (hist[i] > hist[mode]) mode = i;
  let above = 0; for (let i = mode; i < 512; i++) above += hist[i];
  let c = 0, sig = 1; for (let i = mode; i < 512; i++) { c += hist[i]; if (c >= above * 0.68) { sig = i - mode + 1; break; } }
  // how dark the writing gets on this page: a page in light pencil is stretched further than one in black pen
  let dark = 0, ink = 0; for (c = 0; dark < 511 && (c += hist[dark]) < 0.006 * w * h; dark++);
  ink = dark / 256;
  // grainy photos (dim rooms, deep shadow) get a second, wider smoothing before the contrast goes up
  const m = sig > 7 ? blur(n, w, h, 1) : n, grain = sig > 7 ? sig * 0.6 : sig;
  const white = clamp((mode - 2.8 * grain) / 256, 0.74, 0.93);
  const black = style === 'bw' ? white - 0.2 : clamp(ink, 0.3, white - 0.3), pow = style === 'bw' ? 1 : 1.5;
  const lut = new Uint8ClampedArray(1025); for (let i = 0; i <= 1024; i++) lut[i] = 255 * Math.pow(clamp((i / 512 - black) / (white - black), 0, 1), pow);
  const out = new Uint8ClampedArray(w * h).fill(255), rim = trim ? Math.round(w * 0.006) : 1;   // the outer millimeter is desk or paper edge: left white (not when the outline is the whole picture)
  for (let y = rim; y < h - rim; y++) for (let x = rim; x < w - rim; x++) {
    // a light smoothing (center counts 4, neighbors 1 each) takes the edge off camera noise
    const i = y * w + x, l = x ? m[i - 1] : m[i], r = x < w - 1 ? m[i + 1] : m[i], u = y ? m[i - w] : m[i], d = y < h - 1 ? m[i + w] : m[i];
    out[i] = lut[Math.min(1024, ((4 * m[i] + l + r + u + d) * 64) | 0)];
  }
  return { w, h, data: out };
}
