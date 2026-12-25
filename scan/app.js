// app.js: the scanner's screens. Photos and PDFs stay in this browser: the page has no way to send them anywhere
// (see the Content-Security-Policy in index.html). A draft is kept on the device for a day in case the browser
// closes the page while the camera is open.
import { findPage, pageShape, flatten, clean } from './pipeline.js';
import { readLink, fileName, fullName, MOODLE } from './names.js';

const P = window.PdfPages, app = document.getElementById('app'), sayEl = document.getElementById('say');
const LONG = 2600;       // photos are kept at this many pixels on the long side
const SHEET = 1970;      // a cleaned page's long side: 190 dots per inch on letter paper
const MAX_MB = 50;       // warn above this (the size limit to set in the Moodle assignment)
const HEAVY_MB = 150;    // an iPad PDF above this is refused before it can crash the browser
const DAY = 24 * 3600 * 1000;

const link = readLink(location.hash);
const S = { who: { last: link.last, first: link.first }, title: link.title || 'Written homework', code: link.code, cmid: link.cmid, due: link.due, pages: [], files: {}, date: '' };
const draftKey = `${link.code || link.title || 'hw'}|${link.last}|${link.first}`;

/* ---------- small helpers ---------- */
function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'class') e.className = v; else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kids.flat().filter((x) => x !== null && x !== undefined && x !== false));
  return e;
}
let urls = [], shown = [];   // picture addresses: made for the next screen, in use on this one
const urlOf = (blob) => { const u = URL.createObjectURL(blob); urls.push(u); return u; };
function show(...kids) { const old = shown; shown = urls; urls = []; app.replaceChildren(...kids.flat().filter(Boolean)); old.forEach((u) => URL.revokeObjectURL(u)); scrollTo(0, 0); }
const say = (t) => { sayEl.textContent = t; };
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const mb = (b) => (b < 95000 ? `${Math.max(1, Math.round(b / 1000))} KB` : `${(b / 1e6).toFixed(1)} MB`);
const rest = () => new Promise((ok) => setTimeout(ok, 30));   // lets the screen draw before heavy work
const uid = () => Math.random().toString(36).slice(2, 10);
const busy = (t) => { show(h('div', { class: 'busy card', role: 'status' }, h('p', {}, t))); say(t); return rest(); };

/* ---------- the draft on this device ---------- */
const db = new Promise((ok) => {
  try { const r = indexedDB.open('homework-scan', 1); r.onupgradeneeded = () => r.result.createObjectStore('d'); r.onsuccess = () => ok(r.result); r.onerror = () => ok(null); } catch { ok(null); }
});
async function store(mode, f) {
  const d = await db; if (!d) return null;
  return new Promise((ok) => { try { const t = d.transaction('d', mode), r = f(t.objectStore('d')); t.oncomplete = () => ok(r && r.result); t.onerror = t.onabort = () => ok(null); } catch { ok(null); } });
}
const saveDraft = () => store('readwrite', (o) => (S.pages.length ? o.put({ when: Date.now(), who: S.who, pages: S.pages, files: S.files }, draftKey) : o.delete(draftKey)));
async function openDraft() {
  const keys = (await store('readonly', (o) => o.getAllKeys())) || [];
  for (const k of keys) { const v = await store('readonly', (o) => o.get(k)); if (!v || Date.now() - v.when > DAY) await store('readwrite', (o) => o.delete(k)); }
  const d = await store('readonly', (o) => o.get(draftKey));
  if (d && d.pages?.length) { S.pages = d.pages; S.files = d.files || {}; if (d.who?.last || d.who?.first) S.who = d.who; return true; }
  return false;
}

/* ---------- photos ---------- */
const canvas = (w, hh) => { const c = document.createElement('canvas'); c.width = w; c.height = hh; return c; };
const free = (c) => { c.width = c.height = 0; };   // Safari gives the memory back only when a canvas shrinks
const jpeg = (c, q) => new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new Error('jpeg'))), 'image/jpeg', q));

// The browser turns the photo upright (it reads the camera's orientation tag) and shrinks it while drawing.
async function pixels(blob, long = LONG) {
  const u = URL.createObjectURL(blob), im = new Image();
  try {
    im.src = u; await im.decode();
    const f = Math.min(1, long / Math.max(im.naturalWidth, im.naturalHeight)), w = Math.round(im.naturalWidth * f), hh = Math.round(im.naturalHeight * f), c = canvas(w, hh), x = c.getContext('2d', { willReadFrequently: true });
    x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, w, hh);
    return { c, img: { w, h: hh, data: x.getImageData(0, 0, w, hh).data } };
  } finally { URL.revokeObjectURL(u); im.src = ''; }
}
let held = null;   // the pixels of the one photo being worked on
async function hold(p) { if (held?.id !== p.id) { const r = await pixels(p.src); free(r.c); held = { id: p.id, img: r.img }; } return held.img; }

async function addPhoto(file) {
  const { c, img } = await pixels(file), p = { id: uid(), kind: 'photo', w: img.w, h: img.h, style: 'bw' };
  p.src = await jpeg(c, 0.88); free(c);
  const f = findPage(img); p.corners = f.corners; p.sure = f.sure;
  held = { id: p.id, img }; await render(p);
  return p;
}
async function render(p) {
  const img = await hold(p), r = pageShape(p.corners, p.w, p.h), W = Math.round(r > 1 ? SHEET : SHEET * r), H = Math.round(r > 1 ? SHEET / r : SHEET), c = canvas(W, H), x = c.getContext('2d');
  let d;
  if (p.style === 'photo') d = flatten(img, p.corners, W, H, true).data;
  else { const g = clean(flatten(img, p.corners, W, H), p.style).data; d = new Uint8ClampedArray(W * H * 4); for (let i = 0, o = 0; i < g.length; i++) { d[o++] = d[o++] = d[o++] = g[i]; d[o++] = 255; } }
  x.putImageData(new ImageData(d, W, H), 0, 0);
  p.out = await jpeg(c, 0.74); p.ow = W; p.oh = H;
  const t = canvas(Math.round((150 * W) / Math.max(W, H)), Math.round((150 * H) / Math.max(W, H))), y = t.getContext('2d'); y.imageSmoothingQuality = 'high'; y.drawImage(c, 0, 0, t.width, t.height);
  p.thumb = await jpeg(t, 0.8); free(c); free(t);
}

async function takePhotos(list, replace) {
  const files = [...list]; if (!files.length) return;
  const bad = []; let last = null;
  for (let i = 0; i < files.length; i++) {
    const f = files[i];
    await busy(files.length > 1 ? `Straightening photo ${i + 1} of ${files.length}…` : 'Finding the edges of your page…');
    if (/pdf$/i.test(f.type) || /\.pdf$/i.test(f.name)) { const why = await addPdf(f); if (why) bad.push(why); continue; }
    try {
      last = await addPhoto(f);
      const at = replace ? S.pages.indexOf(replace) : -1;
      if (at >= 0) S.pages[at] = last; else S.pages.push(last);
      await saveDraft();   // after every photo, so a crash loses at most one
    } catch { bad.push(`${f.name || 'One photo'} could not be read.${/hei[cf]/i.test(f.type + f.name) ? ' It is in Apple’s HEIC format: open this page in Safari, or take the photo with the button here.' : ''}`); }
  }
  await saveDraft();
  if (files.length === 1 && last) outline(last); else { held = null; pages(bad); }
}

/* ---------- PDFs ---------- */
let pdfLib = null;   // loaded only when needed (it is most of the page's weight)
const loadPdfLib = () => (pdfLib ??= new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'vendor/pdf-lib.min.js'; s.onload = () => ok(window.PDFLib); s.onerror = () => { pdfLib = null; no(new Error('Part of this page did not load. Check your connection and try again.')); }; document.head.append(s); }));

// Returns a sentence when the file cannot be used.
async function addPdf(file) {
  const name = file.name || 'your PDF';
  if (file.size > HEAVY_MB * 1e6) return `${name} is ${mb(file.size)}, too big to open here safely. Export it again at a lower quality, or hand it in to Moodle in parts.`;
  try {
    const L = await loadPdfLib(), doc = await P.openPdf(L, new Uint8Array(await file.arrayBuffer())), key = uid();
    // the pages of one file become separate entries, so they can be moved and mixed with photos
    const list = doc.getPages().map((g, i) => { const b = g.getCropBox(), rot = g.getRotation().angle || 0; return { id: uid(), kind: 'pdf', file: key, name, index: i, of: doc.getPageCount(), parts: P.pieceCount(b.width, b.height, rot), wide: ((rot / 90) % 2 ? b.height > b.width : b.width > b.height) }; });
    S.files[key] = new Blob([file], { type: 'application/pdf' }); S.pages.push(...list);
    return '';
  } catch (e) { return { locked: `${name} is locked with a password. Export a copy without one.`, empty: `${name} has no pages in it.`, unreadable: `${name} could not be read as a PDF.` }[e.code] || e.message || `${name} could not be read.`; }
}
async function takePdfs(list) {
  const bad = [];
  for (const f of [...list]) { await busy(`Opening ${f.name}…`); const why = await addPdf(f); if (why) bad.push(why); }
  await saveDraft(); pages(bad);
}

/* ---------- making the PDF ---------- */
async function build() {
  const L = await loadPdfLib(), out = await L.PDFDocument.create(), F = P.makeFonts(await out.embedFont(L.StandardFonts.Helvetica), await out.embedFont(L.StandardFonts.HelveticaBold));
  const date = new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }), name = fullName(S.who);
  out.setTitle(`${S.title}: ${name}`); out.setAuthor(name); out.setCreator(P.MAKER); out.setSubject(date);
  const ready = new Map();
  for (const key of new Set(S.pages.filter((p) => p.kind === 'pdf').map((p) => p.file))) {
    const mine = S.pages.filter((p) => p.file === key), doc = await P.openPdf(L, new Uint8Array(await S.files[key].arrayBuffer()));
    (await P.pdfItems(L, out, doc, mine.map((p) => p.index))).forEach((items, i) => ready.set(mine[i].id, items));
  }
  for (const p of S.pages) if (p.kind === 'photo') ready.set(p.id, [{ type: 'image', obj: await out.embedJpg(await p.out.arrayBuffer()), W: p.ow, H: p.oh, rot: 0 }]);
  const all = S.pages.flatMap((p) => ready.get(p.id)), picture = await P.namePicture(L, out, F, name);
  all.forEach((it, i) => { const g = out.addPage([P.LETTER.w, P.LETTER.h]); P.drawItem(L, g, it); P.drawHeader(L, g, F, { name, picture, title: S.title, date, k: i + 1, n: all.length }); });
  return { blob: new Blob([await out.save()], { type: 'application/pdf' }), n: all.length, lost: all.some((i) => i.lost) };
}

/* ---------- screens ---------- */
const pick = (text, attrs, fn, cls = 'btn') => { const i = h('input', { type: 'file', ...attrs, onchange: () => { const f = [...i.files]; i.value = ''; if (f.length) fn(f); } }); return h('label', { class: cls }, text, i); };
const camera = (t, cls, rep) => pick(t, { accept: 'image/*', capture: 'environment' }, (f) => takePhotos(f, rep), cls);
const library = (t, cls) => pick(t, { accept: 'image/*', multiple: true }, (f) => takePhotos(f), cls);
const pdfPick = (t, cls) => pick(t, { accept: 'application/pdf,.pdf', multiple: true }, takePdfs, cls);
const btn = (t, fn, cls = '', attrs = {}) => h('button', { type: 'button', class: cls, onclick: fn, ...attrs }, t);
const top = () => [h('h1', {}, S.title), S.due && h('p', { class: 'soft' }, `Due ${S.due}`)];

function start(bad = []) {
  show(top(), bad.map((t) => h('p', { class: 'note', role: 'alert' }, t)), h('div', { class: 'two' },
    h('section', { class: 'card' }, h('h2', {}, 'Photograph paper pages'), h('p', { class: 'soft' }, 'One page per photo, all four corners showing. A slant or a shadow is fine.'), camera('Take a photo', 'btn go wide'), library('Choose photos', 'btn wide')),
    h('section', { class: 'card' }, h('h2', {}, 'I already have a PDF'), h('p', { class: 'soft' }, 'From Notability, GoodNotes, Notes or any other app. Your pages keep their colors.'), pdfPick('Choose a PDF', 'btn go wide'))),
  h('p', { class: 'soft' }, 'You can mix photos and PDFs. Everything stays on this device until you hand in the finished PDF in Moodle. Paper is fine too.'));
}

function nameCard(open) {
  const { last, first } = S.who;
  if (last && first && !open) return h('p', {}, 'Name on every page: ', h('b', {}, fullName(S.who)), ' ', btn('Change', (e) => { const c = nameCard(true); e.target.closest('p').replaceWith(c); c.querySelector('input').focus(); }, '', { 'aria-label': 'Change the name' }));
  const f = (k, label, ac) => h('label', {}, label, h('input', { value: S.who[k], autocomplete: ac, autocapitalize: 'words', maxlength: 80, id: 'n-' + k, oninput: (e) => { S.who[k] = e.target.value.replace(/\s+/g, ' ').trim(); }, onchange: saveDraft }));
  return h('div', { class: 'card' }, h('h2', {}, 'Your name'), h('div', { class: 'fields' }, f('first', 'First name', 'given-name'), f('last', 'Last name', 'family-name')));
}

function pages(bad = []) {
  if (!S.pages.length) return start(bad);
  const move = (i, d) => { const [p] = S.pages.splice(i, 1); S.pages.splice(i + d, 0, p); saveDraft(); pages(); say(`Now page ${i + d + 1}.`); document.querySelectorAll('ol.pages li')[i + d]?.querySelector(d < 0 ? '.up' : '.dn')?.focus(); };
  const drop = (i) => { const [p] = S.pages.splice(i, 1); if (p.kind === 'pdf' && !S.pages.some((q) => q.file === p.file)) delete S.files[p.file]; saveDraft(); pages(); say('Page removed.');
    const undo = h('p', { class: 'note' }, 'Page removed. ', btn('Undo', () => { S.pages.splice(i, 0, p); if (p.kind === 'pdf') S.files[p.file] ??= gone; saveDraft(); pages(); })); app.querySelector('ol.pages, .two')?.before(undo); };
  let gone = null; const dropKeep = (i) => { gone = S.files[S.pages[i].file]; drop(i); };
  const item = (p, i) => h('li', {},
    p.kind === 'photo' ? h('button', { type: 'button', class: 'thumb', 'aria-label': `Page ${i + 1}: check or fix`, onclick: async () => { await busy('Opening the page…'); await hold(p); result(p); } }, h('img', { src: urlOf(p.thumb), alt: '' })) : h('div', { class: 'thumb btn' }, 'PDF'),
    h('div', {}, h('div', { class: 'meta' }, h('b', {}, `Page ${i + 1}`), p.kind === 'photo' ? (p.sure ? ' photo' : ' photo: check the edges') : ` ${p.name}, page ${p.index + 1} of ${p.of}`,
      p.parts > 1 && h('div', { class: 'soft' }, `Very long page: it will be cut into ${p.parts} letter pages, with a small overlap so no line is lost.`), p.wide && h('div', { class: 'soft' }, 'Wide page: turned sideways to fill the sheet.')),
      h('div', { class: 'small' }, btn('↑', () => move(i, -1), 'up', { 'aria-label': `Move page ${i + 1} earlier`, disabled: i === 0 }), btn('↓', () => move(i, 1), 'dn', { 'aria-label': `Move page ${i + 1} later`, disabled: i === S.pages.length - 1 }), btn('Delete', () => dropKeep(i), '', { 'aria-label': `Delete page ${i + 1}` }))));
  show(top(), bad.map((t) => h('p', { class: 'note', role: 'alert' }, t)), nameCard(), h('ol', { class: 'pages', 'aria-label': 'Your pages, in order' }, S.pages.map(item)),
    h('div', { class: 'row' }, camera('Photograph another page'), library('Choose photos'), pdfPick('Add a PDF')), h('p', {}), btn('I’m done for this assignment', finish, 'go wide'));
}

// Step 1 for a photo: the suggested outline, with four corners to drag.
async function outline(p) {
  const img = await hold(p), wrap = h('div', { class: 'stage' }), ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg'), poly = document.createElementNS(ns, 'polygon'), c = p.corners.map((q) => q.slice());
  svg.setAttribute('viewBox', `0 0 ${p.w} ${p.h}`); svg.setAttribute('aria-hidden', 'true'); svg.append(poly);
  const lens = h('canvas', { class: 'lens', width: 260, height: 260, hidden: true, 'aria-hidden': 'true' }), pic = h('img', { src: urlOf(p.src), alt: 'Your photo' });
  const draw = () => { poly.setAttribute('points', c.map((q) => q.join(',')).join(' ')); grips.forEach((g, i) => { g.style.left = `${(c[i][0] / p.w) * 100}%`; g.style.top = `${(c[i][1] / p.h) * 100}%`; }); };
  const zoom = (i) => {   // a magnifier in the far corner, because the finger hides the spot
    const [x, y] = c[i], R = p.w * 0.055, g = lens.getContext('2d'); lens.hidden = false; g.fillStyle = '#000'; g.fillRect(0, 0, 260, 260); g.drawImage(pic, ((x - R) * pic.naturalWidth) / p.w, ((y - R) * pic.naturalHeight) / p.h, (2 * R * pic.naturalWidth) / p.w, (2 * R * pic.naturalHeight) / p.h, 0, 0, 260, 260);
    g.strokeStyle = '#39a7ff'; g.lineWidth = 4; for (const j of [(i + 3) % 4, (i + 1) % 4]) { g.beginPath(); g.moveTo(130, 130); g.lineTo(130 + ((c[j][0] - x) * 130) / R, 130 + ((c[j][1] - y) * 130) / R); g.stroke(); }
    lens.style.left = x < p.w / 2 ? 'auto' : '6px'; lens.style.right = x < p.w / 2 ? '6px' : 'auto'; lens.style.top = y < p.h / 2 ? 'auto' : '6px'; lens.style.bottom = y < p.h / 2 ? '6px' : 'auto';
  };
  const set = (i, x, y) => { c[i] = [Math.min(p.w - 1, Math.max(0, x)), Math.min(p.h - 1, Math.max(0, y))]; draw(); };
  const grips = ['Top left', 'Top right', 'Bottom right', 'Bottom left'].map((n, i) => {
    let off = null;
    return h('button', { type: 'button', class: 'grip', 'aria-label': `${n} corner of the page. Arrow keys move it.`,
      onpointerdown: (e) => { e.preventDefault(); e.currentTarget.setPointerCapture(e.pointerId); const b = wrap.getBoundingClientRect(); off = [c[i][0] - ((e.clientX - b.left) * p.w) / b.width, c[i][1] - ((e.clientY - b.top) * p.h) / b.height]; zoom(i); },
      onpointermove: (e) => { if (!off) return; const b = wrap.getBoundingClientRect(); set(i, ((e.clientX - b.left) * p.w) / b.width + off[0], ((e.clientY - b.top) * p.h) / b.height + off[1]); zoom(i); },
      onpointerup: () => { off = null; lens.hidden = true; }, onpointercancel: () => { off = null; lens.hidden = true; }, onblur: () => { lens.hidden = true; },
      onkeydown: (e) => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!d) return; e.preventDefault(); const s = (e.shiftKey ? 0.02 : 0.003) * p.w; set(i, c[i][0] + d[0] * s, c[i][1] + d[1] * s); zoom(i); } });
  });
  wrap.append(pic, svg, ...grips, lens);
  const use = async () => { p.corners = c; await busy('Straightening…'); await render(p); p.sure = true; await saveDraft(); result(p); };
  const redo = () => { const f = findPage(img); f.corners.forEach((q, i) => { c[i] = q; }); draw(); say('Outline reset.'); };
  show(h('h1', {}, 'Does the outline match your page?'), !p.sure && h('p', { class: 'note', role: 'alert' }, 'The edges were hard to find here. Please drag the corners into place.'),
    h('div', { class: 'side' }, wrap, h('div', {}, h('p', { class: 'soft' }, 'If not, drag the corners onto the corners of the paper.'), btn('Looks right', use, 'go wide'), h('div', { class: 'row' }, camera('Retake', 'btn', p), btn('Reset outline', redo), btn('Delete', () => { S.pages.splice(S.pages.indexOf(p), 1); saveDraft(); pages(); })))));
  const size = () => { const land = innerWidth > innerHeight && innerWidth >= 760, room = wrap.parentElement.clientWidth * (land ? 0.58 : 1), k = Math.min((room - 16) / p.w, (innerHeight * (land ? 0.8 : 0.58)) / p.h); wrap.style.width = `${p.w * k}px`; wrap.style.height = `${p.h * k}px`; };
  size(); draw(); addEventListener('resize', function f() { if (!wrap.isConnected) removeEventListener('resize', f); else size(); });
}

// Step 2 for a photo: the finished page.
function result(p) {
  const styles = [['bw', 'Black and white'], ['gray', 'Softer gray'], ['photo', 'Color photo']];
  const again = async (t, f) => { await busy(t); f(); await render(p); await saveDraft(); result(p); };
  show(h('h1', {}, `Page ${S.pages.indexOf(p) + 1}: can you read everything?`), h('div', { class: 'side' }, h('img', { class: 'sheet', src: urlOf(p.out), alt: 'Your page, straightened and cleaned' }),
    h('div', {}, h('div', { class: 'seg', role: 'group', 'aria-label': 'Look of the page' }, styles.map(([k, t]) => btn(t, () => p.style !== k && again('Changing the look…', () => { p.style = k; }), '', { 'aria-pressed': String(p.style === k) }))),
      h('div', { class: 'row' }, btn('Rotate', () => again('Turning the page…', () => { p.corners = [p.corners[3], ...p.corners.slice(0, 3)]; }), '', { 'aria-label': 'Rotate a quarter turn' }), btn('Fix corners', () => outline(p)), camera('Retake', 'btn', p)), h('p', {}),
      camera('Add another page', 'btn go wide'), btn('See all pages', () => { held = null; pages(); }, 'wide'), btn('I’m done for this assignment', finish, 'wide'))));
}

async function finish() {
  held = null;
  if (!fullName(S.who)) { pages(['Please fill in your name: it goes on every page.']); document.getElementById('n-first')?.focus(); return; }   // (one name is enough: some people have one)
  await busy('Making your PDF…');
  let r; try { r = await build(); } catch (e) { console.error(e); return pages([`The PDF could not be made (${e.message || e}). Your pages are still here. If a PDF is very large, remove it and hand it in to Moodle by itself.`]); }
  const name = fileName({ ...S.who, code: S.code, title: S.title }), file = new File([r.blob], name, { type: 'application/pdf' }), url = urlOf(r.blob);
  let share = false; try { share = matchMedia('(pointer: coarse)').matches && !!navigator.canShare?.({ files: [file] }); } catch { /* no share sheet here */ }
  const keep = share ? btn('Save the PDF', async () => { try { await navigator.share({ files: [file] }); } catch { /* closed without choosing */ } }, 'go wide') : h('a', { class: 'btn go wide', href: url, download: name }, 'Save the PDF');
  show(top(), h('section', { class: 'card' }, h('h2', {}, '1. Save your PDF'), h('p', {}, h('span', { class: 'file' }, name), ` (${plural(r.n, 'page')}, ${mb(r.blob.size)})`),
    r.blob.size > MAX_MB * 1e6 && h('p', { class: 'note' }, `This is over ${MAX_MB} MB, which Moodle may refuse. Export your PDF at a lower quality and try again.`), r.lost && h('p', { class: 'note' }, 'One page of your PDF came out empty. Open the PDF and check it.'),
    keep, share && h('p', { class: 'soft' }, 'In the menu that opens, choose “Save to Files”.'), h('a', { class: 'btn wide', href: url, target: '_blank', rel: 'noopener' }, 'Open it to check')),
  h('section', { class: 'card' }, h('h2', {}, '2. Hand it in'), h('p', {}, 'It is not handed in yet. In Moodle, choose Add submission, pick this file, and save.'), S.cmid && h('a', { class: 'btn go wide', href: MOODLE + S.cmid, target: '_blank', rel: 'noopener noreferrer' }, 'Open the assignment in Moodle')),
  h('div', { class: 'row' }, btn('Change my pages', () => pages()), btn('Handed in: clear this device', async () => { S.pages = []; S.files = {}; await saveDraft(); start(); say('Cleared.'); })));
}

(async () => { document.title = S.title; if (await openDraft()) pages(); else start(); })();
window.__scan = { S, build };   // for the tests
