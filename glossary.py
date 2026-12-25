"""The glossary: important terms are words the reader can click for a short definition (Seth, 2026-12-16).

src/glossary.json holds  "term": "definition"  or  "term": ["definition", "another spelling", …].
On every Bridge the first use of a term in each section becomes clickable, automatically.
To drop a term, delete its line in glossary.json. By hand: <span class="term">declination</span>, or
<span class="term" data-term="latitude">Your latitude</span> when the words shown differ from the term.
"""
import html, json, os, re
esc = html.escape
SRC = os.path.dirname(os.path.abspath(__file__))
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}

def _load():
    raw = json.load(open(os.path.join(SRC, 'glossary.json'), encoding='utf8'))
    defs, forms = {}, {}
    for t, v in raw.items():
        d, also = (v, []) if isinstance(v, str) else (v[0], v[1:])
        defs[t.lower()] = (t, d)
        for f in [t] + also:
            forms[f.lower()] = t.lower()
            if "’" in f: forms[f.lower().replace("’", "'")] = t.lower()
        if len(t) > 3: forms.setdefault(t.lower() + 's', t.lower())          # the plain plural
    alt = '|'.join(re.escape(f) for f in sorted(forms, key=len, reverse=True))
    return defs, forms, re.compile(r'(?<![\w–-])(' + alt + r')(?![\w–-])', re.I)
DEFS, FORMS, RE = _load()
SKIP = {'a', 'button', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'summary', 'script', 'style', 'code', 'kbd', 'svg', 'nav', 'label',
        'textarea', 'select', 'iframe', 'figcaption', 'canvas', 'math', 'th', 'dt'}
CASED = {'newton', 'pascal', 'joule', 'watt', 'kelvin'}          # matched only in lower case (the unit, not the person)
HEAD = '''<style>
.term { cursor: help; border-bottom: 1.5px dotted var(--acc, #2a5db0); }
.term:hover, .term[aria-expanded="true"] { color: var(--acc, #2a5db0); } .term:focus-visible { outline: 2px solid var(--acc, #2a5db0); outline-offset: 2px; }
b > .term { font-weight: 700; }
.term-pop { position: absolute; z-index: 50; width: min(320px, calc(100vw - 16px)); box-sizing: border-box; padding: 10px 13px; font-family: inherit; font-size: 15px; line-height: 1.45; font-weight: 400; color: var(--ink, #222); background: var(--paper, #fff); border: 1px solid var(--acc, #2a5db0); border-radius: 10px; box-shadow: 0 6px 22px rgba(0,0,0,.18); }
.term-pop b { display: block; font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--acc, #2a5db0); margin-bottom: 3px; }
.term-say { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
@media print { .term { border-bottom: 0; } }
</style>'''
JS = r'''<script>
// A glossary word: a click shows its definition in a small card under the word; a click anywhere else, or Esc, closes it.
// Esc puts the keyboard back on the word.
(function () {
  var pop = null, from = null, timer = 0;
  // the definition is also spoken: a hidden live line gets the words (one on the page from the start; one in a More box, since
  // a screen reader hears nothing outside an open box)
  function line(root) {
    var r = root.querySelector(':scope > .term-say');
    if (!r) { r = document.createElement('div'); r.className = 'term-say'; r.setAttribute('role', 'status'); root.appendChild(r); }
    return r;
  }
  function say(root, words) { var r = line(root); clearTimeout(timer); r.textContent = ''; timer = setTimeout(function () { r.textContent = words; }, 60); }
  function hush() { clearTimeout(timer); document.querySelectorAll('.term-say').forEach(function (r) { r.textContent = ''; }); }
  line(document.body);
  function close() { if (pop) { pop.remove(); pop = null; from.setAttribute('aria-expanded', 'false'); from.removeAttribute('aria-controls'); from = null; hush(); } }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('.term');
    if (!t) { if (!e.target.closest('.term-pop')) close(); return; }
    e.preventDefault();
    var same = t === from; close(); if (same) return;
    from = t; t.setAttribute('aria-expanded', 'true');
    pop = document.createElement('div'); pop.className = 'term-pop'; pop.id = 'term-pop'; pop.setAttribute('role', 'note'); t.setAttribute('aria-controls', 'term-pop');
    var b = document.createElement('b'); b.textContent = t.dataset.term; pop.appendChild(b);
    pop.appendChild(document.createTextNode(t.dataset.def));
    // inside an open More box (a <dialog> in the top layer) the card goes into the box itself, or it would sit underneath
    var dlg = t.closest('dialog'); (dlg || document.body).appendChild(pop);
    say(dlg || document.body, t.dataset.term + ': ' + t.dataset.def);
    var r = t.getBoundingClientRect(), w = pop.offsetWidth, vw = document.documentElement.clientWidth;
    var x = Math.max(8, Math.min(r.left, vw - w - 8)), y = r.bottom + 6;
    if (y + pop.offsetHeight > window.innerHeight - 8 && r.top > pop.offsetHeight + 14) y = r.top - pop.offsetHeight - 6;
    if (dlg) { pop.style.position = 'fixed'; pop.style.left = x + 'px'; pop.style.top = y + 'px'; }
    else { pop.style.left = (x + window.scrollX) + 'px'; pop.style.top = (y + window.scrollY) + 'px'; }
  });
  document.addEventListener('close', close, true);   // a More box closing takes its card with it
  document.addEventListener('scroll', function (e) { if (pop && pop.style.position === 'fixed' && e.target.nodeType === 1 && e.target.matches('dialog')) close(); }, true);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if (pop) { var back = from; e.preventDefault(); close(); back.focus({ preventScroll: true }); } }   // (the card first; a More box around it stays)
    else if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('term')) { e.preventDefault(); e.target.click(); }
  });
})();
</script>'''
WARN, COUNT = [], {}

def glossary(page, where=''):
    """A whole built page in, the same page out with its glossary terms clickable (inside <main> only)."""
    m = re.search(r'<main\b[^>]*>(.*)</main>', page, re.S)
    if not m: return page
    def button(key, shown):
        t, d = DEFS[key]; COUNT[t] = COUNT.get(t, 0) + 1
        return f'<span class="term" role="button" tabindex="0" data-term="{esc(t)}" data-def="{esc(d)}" aria-expanded="false">{shown}</span>'
    out, seen, skip, used, outer = [], set(), [], 0, []
    parts = re.split(r'(<!--.*?-->|<[^>]+>)', m.group(1), flags=re.S)
    i = 0
    while i < len(parts):
        x = parts[i]
        if i % 2:                                                       # a tag or a comment
            tm = re.match(r'<(/?)([a-zA-Z][\w-]*)', x)
            if tm:
                name, closing = tm.group(2).lower(), tm.group(1) == '/'
                hand = re.match(r'<span class="term"(?: data-term="([^"]*)")?>$', x)
                if hand and not skip:                                    # written by hand: up to its </span>
                    j, inner = i + 1, ''
                    while j < len(parts) and parts[j] != '</span>': inner += parts[j]; j += 1
                    key = FORMS.get((hand.group(1) or re.sub(r'<[^>]+>', '', inner)).strip().lower())
                    if key: out.append(button(key, inner)); seen.add(key); used += 1
                    else: out.append(inner); WARN.append(f'{where}: no glossary entry for "{hand.group(1) or inner}"')
                    i = j + 1; continue
                if name == 'section' and not closing: seen = set()
                if name == 'details':                                    # a fold is its own scope: a term inside a closed
                    if not closing: outer.append(seen); seen = set()     # fold must not use up the first use in the text
                    elif outer: seen = outer.pop()
                if closing:
                    if skip and skip[-1] == name: skip.pop()
                elif name in SKIP and name not in VOID and not x.endswith('/>'): skip.append(name)
            out.append(x)
        elif skip or not x.strip(): out.append(x)
        else:                                                           # words: never inside math
            for k, piece in enumerate(re.split(r'(\\\(.*?\\\)|\\\[.*?\\\])', x, flags=re.S)):
                if k % 2: out.append(piece); continue
                def one(mm):
                    nonlocal used
                    f = mm.group(1); key = FORMS.get(f.lower())
                    if not key or key in seen or (f.lower() in CASED and f != f.lower()): return f
                    seen.add(key); used += 1
                    return button(key, f)
                out.append(RE.sub(one, piece))
        i += 1
    if not used: return page
    page = page[:m.start(1)] + ''.join(out) + page[m.end(1):]
    return page.replace('</head>', HEAD + '</head>', 1).replace('</body>', JS + '</body>', 1)
