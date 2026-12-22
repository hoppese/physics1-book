// find.js: search inside the book, and the Contents strip. The SAME FILE serves both books (astro-book/book/ and
// physics1-book/). Written for these books: no library, nothing fetched but the book's own search.json (made by the build,
// src/bookfind.py), and that only when a student first uses the search. The top half is the search itself, plain
// functions that node can test (tests/find.test.js); the bottom half is the page.
(function (root) {
  'use strict';
  const GREEK = { α: 'alpha', β: 'beta', γ: 'gamma', δ: 'delta', ε: 'epsilon', θ: 'theta', λ: 'lambda', μ: 'mu', ν: 'nu', π: 'pi', ρ: 'rho', σ: 'sigma', τ: 'tau', φ: 'phi', ω: 'omega', η: 'eta' };
  const NAMES = Object.fromEntries(Object.entries(GREEK).map(([g, n]) => [n, g]));
  const STOP = new Set('a an and are as at be by do does for from how i in is it its of on or that the this to was what when where which why with'.split(' '));
  const WORD = /[\p{L}\p{M}\p{N}]+(?:['’]\p{L}+)?/gu;
  // one word in the form it is compared in: no accents or capitals, no possessive, ² -> 2, plural -> singular
  function fold(w) {
    w = w.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/ς/g, 'σ').replace(/['’]s?$|['’]s$/, '').replace(/['’]/g, '');
    if (w.length > 4 && w.endsWith('ies')) return w.slice(0, -3) + 'y';
    if (w.length > 4 && /(sses|xes|ches|shes)$/.test(w)) return w.slice(0, -2);
    if (w.length > 3 && w.endsWith('s') && !/(ss|us|is)$/.test(w)) return w.slice(0, -1);
    return w;
  }
  const words = (t) => [...t.matchAll(WORD)].map((m) => ({ w: fold(m[0]), at: m.index, end: m.index + m[0].length })).filter((x) => x.w);

  function build(data) {
    const vocab = new Map();                                       // word -> [[section, title, heading, key term, text] counts]
    const F = 5, n = data.sections.length;
    const put = (i, f, t) => { for (const { w } of words(t)) { let r = vocab.get(w); if (!r) vocab.set(w, r = new Map()); let c = r.get(i); if (!c) r.set(i, c = new Array(F).fill(0)); c[f]++; } };
    const joined = [];
    data.sections.forEach(([c, , head, text, keys], i) => {
      put(i, 1, data.chapters[c][2]); put(i, 2, head); put(i, 3, keys); put(i, 4, text);
      joined[i] = [data.chapters[c][2], head, keys, text].map((t) => ' ' + words(t).map((x) => x.w).join(' ') + ' ');
    });
    const line = (t) => words(t).map((x) => x.w).join(' ');
    const gloss = (data.words || []).map(([t, alts, def, rel]) => ({ t, def, rel, names: [t, ...alts].map(line) }));
    return { data, vocab, joined, n, gloss, long: data.chapters.map((c) => words(c[2]).filter((x) => !STOP.has(x.w)).length || 1) };
  }

  // at most `max` single-letter slips (a wrong, missing, extra or swapped letter)
  function slips(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let p2 = null, p = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const r = [i]; let low = i;
      for (let j = 1; j <= b.length; j++) {
        r[j] = Math.min(p[j] + 1, r[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) r[j] = Math.min(r[j], p2[j - 2] + 1);
        low = Math.min(low, r[j]);
      }
      if (low > max) return max + 1;
      p2 = p; p = r;
    }
    return p[b.length];
  }

  // the words of the book that one typed word can mean, each with how sure we are: itself, a Greek letter by its name or
  // sign, a beginning ("declin"), and, if the book does not have the word itself, a misspelling
  function meanings(ix, q, exact) {
    const out = new Map(), set = (w, s) => { if (ix.vocab.has(w) && (out.get(w) || 0) < s) out.set(w, s); };
    set(q, 1); if (GREEK[q]) set(GREEK[q], 1); if (NAMES[q]) set(NAMES[q], 1);
    if (q.length >= 3) for (const w of ix.vocab.keys()) if (w.length > q.length && w.startsWith(q)) set(w, 0.45 + 0.4 * q.length / w.length);
    if (!ix.vocab.has(q) && !exact && q.length >= 4) {
      const max = q.length >= 8 ? 2 : 1; let best = max + 1; const near = [];
      for (const w of ix.vocab.keys()) {
        if (w.length < 4 || w.startsWith(q)) continue;
        let d = slips(q, w, max);
        if (d > max && w.length > q.length + 1 && q.length >= 5) d = slips(q, w.slice(0, q.length), 1) + 0.5;      // a misspelled beginning
        if (d <= max + 0.5) { near.push([w, d]); best = Math.min(best, d); }
      }
      for (const [w, d] of near) if (d <= best) set(w, 0.6 - 0.1 * d);
    }
    return out;
  }

  // the glossary word a student has typed, or begun to type
  function define(ix, query) {
    const q = words(query).map((x) => x.w).join(' '); if (q.length < 3) return null;
    return ix.gloss.find((g) => g.names.includes(q)) || (q.length >= 4 && ix.gloss.filter((g) => g.names.some((n) => n.startsWith(q) && n.split(' ').length === q.split(' ').length)).sort((a, b) => a.t.length - b.t.length)[0]) || null;
  }

  function search(ix, query, limit = 20) {
    const word = define(ix, query), r = find(ix, query, limit, !!word);
    if (!word) return r;
    r.word = { term: word.t, def: word.def };
    if (r.hits.length) return r;
    // no chapter uses the word: the sections on the terms its definition is made of
    const by = new Map();
    for (const t of word.rel) find(ix, t, 6, true).hits.forEach((h) => { const id = h.url + '#' + h.id, was = by.get(id); by.set(id, { ...h, score: (was ? was.score : 0) + h.score }); });
    r.hits = [...by.values()].sort((a, b) => b.score - a.score).slice(0, 5); r.near = true; r.words = word.rel.flatMap((t) => words(t).map((x) => x.w));
    return r;
  }

  function find(ix, query, limit, exact) {
    let qs = words(query).map((x) => x.w); const real = qs.filter((w) => !STOP.has(w)); if (real.length) qs = real;
    qs = [...new Set(qs)].slice(0, 8); if (!qs.length) return { hits: [], words: [] };
    const W = [0, 8, 9, 5, 1], score = new Map(), got = new Map(), used = new Set();
    for (const q of qs) {
      const here = new Map();
      for (const [w, sure] of meanings(ix, q, exact)) {
        used.add(w); const rows = ix.vocab.get(w), rare = Math.log(1 + ix.n / rows.size);
        for (const [i, c] of rows) {
          let s = 0; for (let f = 1; f < c.length; f++) if (c[f]) s += W[f] * (f === 4 ? 1 + Math.log(c[f]) : 1);
          s *= sure * rare; if (s > (here.get(i) || 0)) here.set(i, s);
        }
      }
      for (const [i, s] of here) { score.set(i, (score.get(i) || 0) + s); got.set(i, (got.get(i) || 0) + 1); }
    }
    // the words side by side, a misspelled one put right, the last perhaps unfinished
    const right = (w) => { if (ix.vocab.has(w)) return w; const m = [...meanings(ix, w, exact)].sort((a, b) => b[1] - a[1])[0]; return m && !m[0].startsWith(w) ? m[0] : w; };
    const phrase = ' ' + words(query).map((x) => right(x.w)).join(' ');
    // "momentum" is not "angular momentum": a heading that has the word only inside a longer glossary term counts for less
    const typed = phrase.trim(), longer = ix.gloss.flatMap((g) => g.names).filter((n) => n !== typed && ` ${n} `.includes(` ${typed} `));
    const alone = (t) => !longer.length || longer.reduce((x, n) => x.split(` ${n} `).join('  '), t).includes(phrase);
// the chapter that introduces the word: the first with it in its title, or else in a section's heading
    const has = (f) => Math.min(...[...score.keys()].filter((i) => (f === 0 || !ix.data.sections[i][2].includes(' › ')) && ix.joined[i][f].includes(phrase) && alone(ix.joined[i][f])).map((i) => ix.data.sections[i][0]));
    const intro = Number.isFinite(has(0)) ? has(0) : has(1);
    let hits = [...score].map(([i, s]) => {
      const j = ix.joined[i], sec = ix.data.sections[i]; s *= (got.get(i) / qs.length) ** 2;
      if ((j[1].includes(phrase) || j[0].includes(phrase)) && !alone(j[1]) && !alone(j[0])) s *= 0.4;
      if (j[1].includes(phrase)) s *= 1.3 + 0.7 * phrase.trim().split(' ').length / words(sec[2].replace(/^(Practice|Prep): /, '')).length; else if (j[2].includes(phrase)) s *= 1.3; else if (j[0].includes(phrase)) s *= 1.3; else if (qs.length > 1 && j[3].includes(phrase)) s *= 1.2;
      if (j[0].includes(phrase)) s *= 1 + phrase.trim().split(' ').length / ix.long[sec[0]];      // the more of the chapter's title it is, the better
      if (sec[0] === intro) s *= 1.4;
      if (sec[5]) s *= 0.4;                                        // Check yourself, Memorize me: after the explanation
      return { i, s, all: got.get(i) === qs.length };
    }).sort((a, b) => b.s - a.s || a.i - b.i);
    if (hits.some((h) => h.all)) hits = hits.filter((h) => h.all);
    const per = {}, out = [];
    for (const h of hits) { const c = ix.data.sections[h.i][0]; if ((per[c] = (per[c] || 0) + 1) > 3) continue; out.push(h); if (out.length >= limit) break; }
    return { hits: out.map(({ i, s }) => { const [c, id, head, text] = ix.data.sections[i], [url, num, title] = ix.data.chapters[c]; return { url, id, num, title, head, text, score: s }; }), words: [...used] };
  }

  // the stretch of text around the densest matches, as [text, is it a match] pieces
  function snippet(text, found, room = 150) {
    const set = new Set(found), hit = words(text).filter((x) => set.has(x.w));
    let from = 0;
    if (hit.length) {
      let best = -1;
      for (const h of hit) { const n = new Set(hit.filter((x) => x.at >= h.at && x.at < h.at + room - 40).map((x) => x.w)).size; if (n > best) { best = n; from = h.at; } }
      from = Math.max(0, from - 45); if (from) { const s = text.indexOf(' ', from); from = s < 0 ? from : s + 1; }
    }
    let to = Math.min(text.length, from + room); if (to < text.length) { const s = text.lastIndexOf(' ', to); if (s > from) to = s; }
    // never cut a subscript in half: take in its closing mark
    const open = (a) => { let d = 0; for (const ch of text.slice(from, a)) { if (ch === '\ue000' || ch === '\ue002') d++; if (ch === '\ue001' || ch === '\ue003') d--; } return d; };
    while (to < text.length && open(to) > 0) to++;
    const out = [[from ? '… ' : '', false]]; let at = from;
    for (const h of hit) if (h.at >= from && h.end <= to) { out.push([text.slice(at, h.at), false], [text.slice(h.at, h.end), true]); at = h.end; }
    out.push([text.slice(at, to) + (to < text.length ? ' …' : ''), false]);
    return out.filter((p) => p[0]);
  }

  const api = { fold, words, build, define, search, snippet, slips };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

  // ------------------------------------------------------------------ the page
  const bar = root.document.querySelector('[data-bf]'); if (!bar) return;
  const doc = root.document, $ = (s) => bar.querySelector(s), form = $('.bf-form'), box = $('#bf-q'), res = $('.bf-res'), say = $('[role="status"]'), toc = $('.bf-toc');
  const esc = (t) => t.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const marks = (t) => t.replace(/[\ue000-\ue003]/g, (c) => ['<sub>', '</sub>', '<sup>', '</sup>'][c.charCodeAt(0) - 0xe000]);
  const paint = (t, found) => { const set = new Set(found); let o = '', at = 0; for (const w of words(t)) if (set.has(w.w)) { o += esc(t.slice(at, w.at)) + '<mark>' + esc(t.slice(w.at, w.end)) + '</mark>'; at = w.end; } return marks(o + esc(t.slice(at))); };
  form.hidden = false; form.classList.add('on');

  let ix = null, coming = null, pick = -1, timer = 0;
  const load = () => coming || (coming = fetch('search.json', { cache: 'no-cache' }).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => { ix = build(d); }).catch((e) => { coming = null; throw e; }));
  const links = () => [...res.querySelectorAll('a.bf-hit')];
  function choose(n) {
    const l = links(); pick = l.length ? (n + l.length) % l.length : -1;
    l.forEach((a, i) => { a.classList.toggle('on', i === pick); a.setAttribute('aria-selected', i === pick ? 'true' : 'false'); });
    if (pick >= 0) { box.setAttribute('aria-activedescendant', l[pick].id); l[pick].scrollIntoView({ block: 'nearest' }); } else box.removeAttribute('aria-activedescendant');
  }
  function shut() { res.hidden = true; box.setAttribute('aria-expanded', 'false'); box.removeAttribute('aria-activedescendant'); pick = -1; }
  function draw() {
    const q = box.value.trim(); if (!q) { shut(); say.textContent = ''; return; }
    if (!ix) {
      res.hidden = false; res.innerHTML = '<p class="bf-msg">Opening the search…</p>';
      load().then(draw, () => { res.innerHTML = '<p class="bf-msg">The search could not be opened. The Index lists every term.</p>'; say.textContent = 'The search could not be opened.'; }); return;
    }
    const r = search(ix, q);
    pick = -1; box.removeAttribute('aria-activedescendant');
    const card = r.word ? `<p class="bf-word"><b>${esc(r.word.term)}</b> ${esc(r.word.def)}</p>${r.near && r.hits.length ? '<p class="bf-msg">No chapter uses this word yet. Closest sections:</p>' : ''}` : '';
    res.innerHTML = card + (r.hits.length ? '<div role="listbox" aria-label="Search results">' + r.hits.map((h, k) =>
      `<a class="bf-hit" role="option" aria-selected="false" id="bf-h${k}" href="${esc(h.url)}?find=${encodeURIComponent(q)}#${esc(h.id)}"><small>${h.num ? esc(h.num) + ' · ' : ''}${esc(h.title)}</small><b>${paint(h.head, r.words)}</b><span>${snippet(h.text, r.words).map(([t, m]) => m ? '<mark>' + esc(t) + '</mark>' : esc(t)).join('').replace(/[\ue000-\ue003]/g, marks)}</span></a>`).join('') + '</div>'
      : r.word ? '' : `<p class="bf-msg">Nothing in the book matches “${esc(q)}”. Try fewer words, or the <a href="${esc($('.bf-ix').getAttribute('href'))}">index</a>.</p>`);
    res.hidden = false; res.scrollTop = 0; box.setAttribute('aria-expanded', r.hits.length ? 'true' : 'false');
    say.textContent = (r.word ? `${r.word.term}: ${r.word.def} ` : '') + (r.hits.length ? `${r.hits.length} result${r.hits.length > 1 ? 's' : ''}. Use the arrow keys.` : r.word ? '' : 'No results.');
  }
  box.addEventListener('focus', () => { toc.open = false; load().catch(() => {}); if (box.value.trim() && res.hidden) draw(); });
  box.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(draw, 90); });
  form.addEventListener('submit', (e) => { e.preventDefault(); clearTimeout(timer); const go = () => { if (res.hidden || !links().length) draw(); const l = links(); if (l.length) l[Math.max(pick, 0)].click(); }; if (pick < 0) draw(); if (ix) go(); else load().then(go, () => {}); });
  bar.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { if (!res.hidden || toc.open) { e.preventDefault(); const t = toc.open; shut(); toc.open = false; (t ? toc.querySelector('summary') : box).focus(); } else if (e.target === box) box.blur(); return; }
    if (res.hidden || !(e.target === box || res.contains(e.target))) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (e.target !== box) { pick = links().indexOf(e.target.closest('a')); box.focus(); } choose(pick < 0 && e.key === 'ArrowUp' ? -1 : pick + (e.key === 'ArrowDown' ? 1 : -1)); }
  });
  doc.addEventListener('keydown', (e) => {                         // "/" goes to the search, unless something is being typed
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) return;
    const t = e.target; if (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || doc.querySelector('dialog[open]') || doc.body.classList.contains('ed-on')) return;
    e.preventDefault(); box.focus(); box.select();
  });
  doc.addEventListener('click', (e) => { if (!bar.contains(e.target)) { shut(); toc.open = false; } });
  bar.addEventListener('focusout', (e) => { if (e.relatedTarget && !bar.contains(e.relatedTarget)) { shut(); toc.open = false; } });
  toc.addEventListener('toggle', () => { if (!toc.open) return; shut(); const p = toc.querySelector('.bf-panel'); p.scrollTop = 0; });
  toc.addEventListener('click', (e) => { const a = e.target.closest('a[href^="#"]'); if (a) toc.open = false; });

  // ------------------------------------------------------------------ arriving from a result: ?find=… marks the words in that section
  const q = new URLSearchParams(root.location.search).get('find'), id = decodeURIComponent(root.location.hash.slice(1));
  const from = q && id && doc.getElementById(id); if (!from) return;
  box.value = q;
  load().then(() => {
    const found = new Set(search(ix, q).words); if (!found.size) return;
    const area = []; if (/^H\d$/.test(from.tagName)) { for (let n = from; n && (n === from || !/^H[23]$/.test(n.tagName)); n = n.nextElementSibling) area.push(n); } else for (const n of from.children) { if (n.tagName === 'H3') break; area.push(n); }
    const nodes = [];
    for (const a of area) {
      const w = doc.createTreeWalker(a, NodeFilter.SHOW_TEXT, { acceptNode: (n) => n.parentElement.closest('svg, script, style, button, mjx-container, .MathJax, figure.card, figure.sim, .zone-k, .ix-frame') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
      for (let n; (n = w.nextNode());) nodes.push(n);
    }
    let made = [];
    for (const n of nodes) {
      const t = n.data, math = [...t.matchAll(/\\\(.*?\\\)|\\\[[\s\S]*?\\\]/g)].map((m) => [m.index, m.index + m[0].length]);     // an equation not drawn yet: leave it whole
      const hit = words(t).filter((x) => found.has(x.w) && !math.some(([a, b]) => x.at < b && x.end > a)); if (!hit.length) continue;
      const f = doc.createDocumentFragment(); let at = 0;
      for (const h of hit) { f.append(t.slice(at, h.at)); const m = doc.createElement('mark'); m.className = 'bf-mark'; m.textContent = t.slice(h.at, h.end); f.append(m); made.push(m); at = h.end; }
      f.append(t.slice(at)); n.replaceWith(f);
    }
    if (!made.length) return;
    const inFold = (m) => m.closest('details:not([open])');
    const first = made.find((m) => !inFold(m) && m.offsetParent) || made[0];
    for (let d; (d = inFold(first));) d.open = true;               // only in a fold: open it
    const see = () => { const r = first.getBoundingClientRect(); if (r.top < 60 || r.bottom > root.innerHeight - 40) first.scrollIntoView({ block: 'center' }); };
    see(); if (doc.readyState !== 'complete') root.addEventListener('load', () => setTimeout(see, 50), { once: true });
  }, () => {});
})(typeof window !== 'undefined' ? window : globalThis);
