"""bookfind.py: the book's contents page, its index, and its search. The SAME FILE serves both books (astro-book/src/ and
physics1-book/): change it in one, copy it to the other. Everything here is made by the normal build, from the built
chapters, so nothing can go stale and nothing is edited by hand. The page side is find.js and find.css (also shared).

The build makes a Book, gives it every chapter with add(), then asks for:
  bar(ch)       the strip at the top of a page: Contents (this chapter's sections, then every chapter), search, Index
  contents()    the contents page's list: units, chapters, sections
  index()       the index page's body: letters, terms, links to the sections
  search_json() what find.js searches, loaded the first time a student searches

THE INDEX is collected, not written. Its terms are
  1. every glossary term that the book uses (the glossary's other spellings are found too; a real synonym becomes "see");
  2. words in bold in the running text and the terms of definition lists (not in steps, captions or notes, and not a bold
     lead-in that ends with "." or ":");
  3. what index-terms.json adds. That file also leaves out words that are bold only for emphasis.
A term links to the sections that define or feature it: where it is bold, in a heading, or in the chapter's title; a term
that is never featured links to the sections that use it most.

index-terms.json:
  "add":       {"Brahe, Tycho": ["Tycho Brahe", "Tycho"]}    an entry, and the words to look for ([]: the entry itself)
               {"ladder, ancient": {"at": ["earth-moon#ladder"]}}    or exactly where it points (chapter#section, or chapter)
  "leave_out": ["across", "not"]                             never an entry
  "see":       {"barycenter": "center of mass"}              an extra "see" line
"""
import html, json, os, re
from html.parser import HTMLParser
esc = html.escape
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
BLOCK = {'p', 'li', 'ul', 'ol', 'dl', 'dt', 'dd', 'div', 'section', 'h2', 'h3', 'h4', 'table', 'tr', 'td', 'th', 'figure', 'figcaption', 'details',
         'summary', 'aside', 'br', 'blockquote'}
# not the book's words: drawings, controls, frames, notes about the graded work
SKIP_TAG = {'svg', 'script', 'style', 'iframe', 'button', 'nav', 'canvas', 'noscript', 'dialog', 'form', 'select', 'textarea'}
SKIP_CLASS = {'moodle-note', 'written', 'card', 'sim', 'ix-fallback', 'vid-soon', 'zone-k', 'sketch-note', 'bk-credit', 'dig-k', 'txt', 'daynav', 'sprint-banner'}
# bold here is a button's name or a lead-in, never a term
NO_TERM = {'steps', 'ix-ask', 'sim-steps', 'figcaption', 'summary', 'th', 'table'}
MAX_LINKS = 6

# ------------------------------------------------------------------ equations as plain words (for search and snippets)
SUB, SUP = ('\ue000', '\ue001'), ('\ue002', '\ue003')      # marks for a subscript and a superscript: find.js draws them as <sub>, <sup>
SYM = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε', 'varepsilon': 'ε', 'theta': 'θ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν',
       'pi': 'π', 'rho': 'ρ', 'sigma': 'σ', 'tau': 'τ', 'phi': 'φ', 'varphi': 'φ', 'omega': 'ω', 'eta': 'η', 'Delta': 'Δ', 'Sigma': 'Σ', 'Omega': 'Ω',
       'sum': 'Σ', 'times': '×', 'cdot': '·', 'approx': '≈', 'neq': '≠', 'ne': '≠', 'le': '≤', 'leq': '≤', 'ge': '≥', 'geq': '≥', 'pm': '±', 'sim': '∼',
       'propto': '∝', 'infty': '∞', 'circ': '°', 'degree': '°', 'to': '→', 'rightarrow': '→', 'Rightarrow': '⇒', 'Longrightarrow': '⇒', 'odot': '☉', 'ell': 'ℓ',
       'perp': '⊥', 'parallel': '∥', 'int': '∫', 'partial': '∂', 'll': '≪', 'gg': '≫', 'prime': '′', 'ldots': '…', 'dots': '…', 'cdots': '…', 'div': '÷',
       'oplus': '⊕', 'uparrow': '↑', 'downarrow': '↓', 'leftarrow': '←', 'langle': '⟨', 'rangle': '⟩', 'lvert': '|', 'rvert': '|', 'vert': '|'}
FUNCS = {'sin', 'cos', 'tan', 'log', 'ln', 'exp', 'max', 'min', 'arcsin', 'arccos', 'arctan'}
HATS = {'x': 'x̂', 'y': 'ŷ', 'z': 'ẑ', 'r': 'r̂'}

def tex(s):
    """A LaTeX equation as plain text: \\dfrac{a}{b} -> a/b, \\vec F_\\text{N} -> F with a marked subscript N."""
    pos = 0
    def group():                                             # one argument: {...}, a command, or a character
        nonlocal pos
        while pos < len(s) and s[pos].isspace(): pos += 1
        if pos >= len(s): return ''
        if s[pos] == '{': pos += 1; return run('}')
        if s[pos] == '\\': return command()
        pos += 1; return s[pos - 1]
    def wrap(x):
        x = re.sub(r'Δ (?=\w)', 'Δ', x); return f'({x})' if re.search(r'[\s+−/×·-]', x.strip()) else x
    def command():
        nonlocal pos
        m = re.match(r'\\([A-Za-z]+|.)', s[pos:], re.S); pos += m.end(); c = m.group(1)
        if c in ('frac', 'dfrac', 'tfrac'): a, b = group().strip(), group().strip(); return f'{wrap(a)}/{wrap(b)}'
        if c == 'sqrt':
            if pos < len(s) and s[pos] == '[': pos = s.index(']', pos) + 1
            return '√' + wrap(group().strip())
        if c in ('text', 'mathrm', 'textbf', 'mathbf', 'boxed', 'operatorname', 'textit', 'mathit', 'vec', 'overline', 'bar', 'overrightarrow', 'underline', 'cancel'): return group()
        if c == 'hat': x = group(); return HATS.get(x, x)
        if c in ('begin', 'end'): group(); return ' '
        if c in ('color', 'phantom', 'vphantom', 'hphantom', 'hspace', 'label'): group(); return ''
        if c in ('left', 'right', 'big', 'Big', 'bigl', 'bigr', 'Bigl', 'Bigr', 'displaystyle', 'textstyle', 'limits', '!'):
            if pos < len(s) and s[pos] == '.': pos += 1
            return ''
        if c in FUNCS: return f' {c} '
        if c in SYM: return SYM[c]
        if c in ('{', '}', '%', '$', '#', '&', '_'): return c
        return ' '                                            # spacing (\\, \\; \\quad \\\\) and anything not known
    def run(end=None):
        nonlocal pos
        out = ''
        while pos < len(s):
            ch = s[pos]
            if ch == end: pos += 1; break
            if ch == '\\': out += command()
            elif ch == '{': pos += 1; out += run('}')
            elif ch in '_^':
                pos += 1; x = group().strip()
                out = out.rstrip() + ('°' if x == '°' else x if x in ('′', '″') else (SUB if ch == '_' else SUP)[0] + x + (SUB if ch == '_' else SUP)[1])
            elif ch in '&~': pos += 1; out += ' '
            elif ch == '-': pos += 1; out += '−'
            else: pos += 1; out += ch
        return out
    return re.sub(r'Δ (?=\w)', 'Δ', re.sub(r'\s+', ' ', run())).strip()

def plain(t):
    t = re.sub(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', lambda m: tex(m.group(1) if m.group(1) is not None else m.group(2)), t, flags=re.S)
    return re.sub(r'\s+([.,;:!?)])', r'\1', re.sub(r'\s+', ' ', t.replace('\u00ad', ''))).strip()

def strip_tags(t): return plain(html.unescape(re.sub(r'<[^>]+>', '', t)))
def bare(t): return re.sub('[\ue000-\ue003]', '', t)

def slug(t):
    t = re.sub(r'[^a-z0-9]+', '-', bare(strip_tags(t)).lower().replace('’', '')).strip('-')
    return '-'.join(t.split('-')[:7]) or 'part'

# ------------------------------------------------------------------ a chapter, read section by section
def add_ids(body):
    """Every <h3> of a chapter gets an id, so contents, index and search can land on it."""
    used, sec, out, at = set(re.findall(r'\bid="([^"]+)"', body)), '', '', 0
    for m in re.finditer(r'<section id="([^"]+)"[^>]*>|<h3>(.*?)</h3>', body, re.S):
        if m.group(1): sec = m.group(1); continue
        base = i = f'{sec}-{slug(re.sub(r"^[0-9]+[.] ", "", strip_tags(m.group(2))))}'.strip('-'); n = 2
        while i in used: i = f'{base}-{n}'; n += 1
        used.add(i); out += body[at:m.start()] + f'<h3 id="{i}">{m.group(2)}</h3>'; at = m.end()
    return out + body[at:]

class _Read(HTMLParser):
    def __init__(self, skip_sections):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip_sections = [], skip_sections           # parts: {sec, id, head, text, bold}
        self.stack, self.skip, self.noterm, self.cap, self.sec = [], 0, 0, None, None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = set((a.get('class') or '').split())
        if tag == 'section' and a.get('id'):
            self.sec = None if a['id'] in self.skip_sections else a['id']
            if self.sec: self.parts.append(dict(sec=self.sec, id=self.sec, head='', text='', bold=[]))
        if tag in BLOCK: self.put(' ')
        if tag in VOID: return
        sk = tag in SKIP_TAG or bool(cls & SKIP_CLASS); nt = bool(({tag} | cls) & NO_TERM)
        self.stack.append((tag, sk, nt)); self.skip += sk; self.noterm += nt
        if self.skip or not self.sec: return
        if tag == 'h3' and a.get('id'): self.parts.append(dict(sec=self.sec, id=a['id'], head='', text='', bold=[]))
        if tag in ('h2', 'h3'): self.cap = [tag, '']
        elif tag in ('b', 'dt') and not self.noterm and not self.cap: self.cap = [tag, '']
        elif tag in ('sup', 'sub'): self.put(SUP[0] if tag == 'sup' else SUB[0])
    def handle_endtag(self, tag):
        if not any(t == tag for t, _, _ in self.stack): return
        if tag in ('sup', 'sub') and not self.skip: self.put(SUP[1] if tag == 'sup' else SUB[1])
        while True:
            t, sk, nt = self.stack.pop(); self.skip -= sk; self.noterm -= nt
            if t == tag: break
        if self.cap and self.cap[0] == tag:
            kind, t = self.cap; self.cap = None
            if self.parts:
                p = self.parts[-1]
                if kind in ('h2', 'h3'): p['head'] = plain(t)
                else: p['bold'].append((kind, plain(re.sub(r'\\\(.*?\\\)', '', t, flags=re.S) if kind == 'dt' else t)))
        if tag in BLOCK: self.put(' ')
        if tag == 'section': self.sec = None
    def put(self, t):
        if self.skip or not self.sec or not self.parts: return
        if self.cap: self.cap[1] += t
        if not self.cap or self.cap[0] not in ('h2', 'h3'): self.parts[-1]['text'] += t
    def handle_data(self, d): self.put(d)

def read(body, skip_sections=()):
    r = _Read(set(skip_sections)); r.feed(body); r.close()
    for p in r.parts: p['text'] = plain(p['text'])
    return r.parts

# ------------------------------------------------------------------ words
def norm(t):
    """The form two spellings are compared in: 'Inverse–square laws' and 'inverse square law' are the same entry."""
    t = re.sub(r'[\s\-–—]+', ' ', bare(t).lower().replace("'", '’')).strip(' .,;:')
    w = t.split(' ')
    w[-1] = singular(w[-1])
    return ' '.join(w)
def singular(w):
    if len(w) < 4 or w.endswith(('ss', 'us', 'is', '’s')): return w
    if w.endswith('ies') and len(w) > 4: return w[:-3] + 'y'
    if w.endswith(('sses', 'xes', 'ches', 'shes')): return w[:-2]
    return w[:-1] if w.endswith('s') else w
EVERYDAY = set('a all also always and any away both bottom by change changes down each every everything faster feel first forward from inside just less light lower more '
               'most never next no not on one only opposite or other outside same slower the then to top toward turn two up why with without would yes'.split())

class Book:
    """glossary: the glossary.json file; cased: units matched only in lower case (au, newton). skip_sections: section ids that are not the chapter's own words."""
    def __init__(self, glossary=None, cased=(), terms_file=None, skip_sections=(), quiet=(), index_url='book-index.html', name='the book'):
        self.chs, self.units, self.skip_sections, self.quiet, self.cased = [], [], skip_sections, set(quiet), {x.lower() for x in cased}
        raw = json.load(open(glossary, encoding='utf8')) if glossary else {}
        self.defs = {t: (v if isinstance(v, str) else v[0]) for t, v in raw.items()}
        self.g = {t: ([] if isinstance(v, str) else v[1:]) for t, v in raw.items()}                    # term: its other spellings
        self.index_url, self.name, self.warn = index_url, name, []
        self.opts = json.load(open(terms_file, encoding='utf8')) if terms_file and os.path.exists(terms_file) else {}

    def add(self, id, url, unit, title, body, num='', note='', lede='', zones=None, sub=None):
        """A chapter in course order. num: 'Bridge 12' or 'Chapter 3'. zones: {section id: 'Practice'}, said before a section's
        heading. sub(heading): how an h3 is named in the contents, or '' to leave it out. Returns the body with ids on its h3s."""
        body = add_ids(body)
        ch = dict(id=id, url=url, unit=unit, title=title, num=num, note=note, lede=lede, parts=read(body, self.skip_sections), zones=zones or {}, sub=sub or (lambda h: h))
        if unit not in self.units: self.units.append(unit)
        self.chs.append(ch); return body

    def head(self, ch, p):
        z = ch['zones'].get(p['sec'])
        if p['id'] != p['sec']: return p['head']
        return f'{z}: {p["head"]}' if z and z != p['head'] else p['head']

    def sections(self, ch, quiet=False):
        """[(id, heading, [(id, h3 heading)…])] for the contents. quiet: also the sections every chapter ends with."""
        out = []
        for p in ch['parts']:
            if p['sec'] in self.quiet and not quiet: continue
            if p['id'] == p['sec']: out.append((p['id'], self.head(ch, p), []))
            elif out and ch['sub'](p['head']): out[-1][2].append((p['id'], ch['sub'](p['head'])))
        return out

    # -------------------------------------------------------------- the strip on every page
    def bar(self, ch=None, page=''):
        t = lambda s: show(s)
        here = ''
        if ch:
            here = (f'<p class="bf-k">In this chapter</p><ol class="bf-here">' + ''.join(
                f'<li><a href="#{esc(i)}">{t(h)}</a>' + (('<ol>' + ''.join(f'<li><a href="#{esc(a)}">{t(b)}</a></li>' for a, b in subs) + '</ol>') if subs else '') + '</li>'
                for i, h, subs in self.sections(ch, True)) + '</ol>')
        rows = ''
        for u in self.units:
            rows += f'<p class="bf-u">{esc(u)}</p><ol class="bf-all">' + ''.join(
                f'<li><a href="{esc(c["url"])}"' + (' aria-current="page"' if c is ch else '') + f'>{self.short(c)}<span>{t(c["title"])}</span></a></li>' for c in self.chs if c['unit'] == u) + '</ol>'
        cur = lambda k: ' aria-current="page"' if page == k else ''
        return ('<div class="bf-bar" data-bf><div class="bf-in">'
                f'<details class="bf-toc"><summary>Contents</summary><nav class="bf-panel" aria-label="Contents of {esc(self.name)}">'
                f'<p class="bf-full"><a href="index.html"{cur("contents")}>Full contents page</a></p>{here}{rows}</nav></details>'
                '<form class="bf-form" role="search" hidden><label class="bf-vh" for="bf-q">Search the book</label>'
                '<input id="bf-q" type="search" placeholder="Search the book" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" '
                'role="combobox" aria-expanded="false" aria-controls="bf-r" aria-autocomplete="list"><kbd aria-hidden="true">/</kbd></form>'
                f'<noscript><span class="bf-no">Search needs JavaScript; the index does not.</span></noscript>'
                f'<a class="bf-ix" href="{esc(self.index_url)}"{cur("index")}>Index</a>'
                '<div class="bf-res" id="bf-r" hidden></div><p class="bf-vh" role="status" aria-live="polite"></p></div></div>')

    def short(self, c):
        n = re.findall(r'\d+[b-z]?\b', c['num']); return f'<b>{n[-1] if n else ""}</b>'

    # -------------------------------------------------------------- the contents page
    def contents(self):
        o = ''
        for k, u in enumerate(self.units):
            o += f'<section class="bf-unit" id="unit-{k + 1}"><h2>{esc(u)}</h2><ol class="bf-ch">'
            for c in [c for c in self.chs if c['unit'] == u]:
                note = f' <span>{esc(c["note"])}</span>' if c['note'] else ''
                # a page whose sections already say its name (Practice: …, Prep: …) is headed by its number
                o += (f'<li id="ch-{esc(c["id"])}">' + (f'<h3><a href="{esc(c["url"])}">{esc(c["num"])}</a>{note}</h3>' if c['zones'] else
                      f'<p class="bf-num">{esc(c["num"])}{note}</p><h3><a href="{esc(c["url"])}">{show(c["title"])}</a></h3>') + (f'<p class="bf-lede">{esc(c["lede"])}</p>' if c['lede'] else '') + '<ul>')
                for i, h, subs in self.sections(c):
                    o += f'<li><a href="{esc(c["url"])}#{esc(i)}">{show(h)}</a>' + (
                        '<span class="bf-subs">' + ' · '.join(f'<a href="{esc(c["url"])}#{esc(a)}">{show(b)}</a>' for a, b in subs) + '</span>' if subs else '') + '</li>'
                ends = [(p['id'], self.head(c, p)) for p in c['parts'] if p['sec'] in self.quiet and p['id'] == p['sec']]
                if ends: o += '<li class="bf-ends">' + ' · '.join(f'<a href="{esc(c["url"])}#{esc(i)}">{show(h)}</a>' for i, h in ends) + '</li>'
                o += '</ul></li>'
            o += '</ol></section>'
        return o

    # -------------------------------------------------------------- the index
    def entries(self):
        """{'terms': [(shown, [(chapter, part)…])], 'see': {shown: target}, 'empty': [added terms found nowhere]}"""
        if hasattr(self, '_e'): return self._e
        leave = {norm(x) for x in self.opts.get('leave_out', []) if x}
        shown, forms, see, at = {}, {}, {}, {}                # by norm(): the entry as printed, the spellings to look for
        def entry(t, words):
            k = norm(t); shown.setdefault(k, t); forms.setdefault(k, set()).update([t, *words]); return k
        gloss = set()
        for t, alts in self.g.items():
            if norm(t) not in leave: gloss.add(entry(t, alts))
        for t, v in self.opts.get('add', {}).items():
            if isinstance(v, dict) and v.get('at'): shown[norm(t)] = t; at[norm(t)] = v['at']
            else: entry(t, v['words'] if isinstance(v, dict) else v)
        taken = {norm(f): k for k, fs in forms.items() for f in fs}
        words_ = ' '.join(p['text'] + ' ' + p['head'] for c in self.chs for p in c['parts'])
        for c in self.chs:
            for p in c['parts']:
                for kind, b in p['bold']:
                    b = re.sub(r'\s*\(.*?\)$', '', b)
                    if kind == 'b' and re.search(r'[.:,;?!]$', b): continue
                    for x in (re.split(r',\s*', b.strip(' ,')) if kind == 'dt' else [b]):
                        k = norm(x)
                        if (k in taken or k in leave or k in EVERYDAY or len(k) < 3 or len(k.split()) > 4 or re.search(r'[\d=+×≈▶\ue000-\ue003]', x)): continue
                        x = re.sub(r'^[Tt]he ', '', x); k = norm(x)
                        if k in taken or k in leave or k in EVERYDAY or len(k) < 3: continue
                        low = x[:1].lower() + x[1:]             # a capital that only starts a sentence: small, unless it is a name
                        one = lambda w: re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', words_)
                        small = one(low) or (not re.search('[A-Z]', x[1:]) and one(low.split(' ')[0]))
                        entry(low if small else x, []); taken[k] = k
        # a term inside a longer one does not count: "moment of inertia" is not "inertia"
        spelled = {re.sub(r'[\s\-–—]+', ' ', f.lower().replace("'", '’')) for fs in forms.values() for f in fs}
        flex = lambda f: re.escape(f).replace(r'\ ', r'[\s\-–—]+')
        rx = {}
        for k, fs in forms.items():
            alts, own = set(), {re.sub(r'[\s\-–—]+', ' ', f.lower().replace("'", '’')) for f in fs}
            longer = sorted((x for x in spelled - own if any(re.search(r'(?<!\w)' + re.escape(f) + r'(?!\w)', x) for f in own)), key=len, reverse=True)
            for f in fs:
                f = flex(re.sub(r'[\s\-–—]+', ' ', f.replace("'", '’')))
                alts.add(f if re.search(r's$', f) or len(f) <= 3 else f + r'(?:s|es)?')
            # a name (Io, Mars) or a unit written small (au, newton) counts only in its own case
            if any(f in self.cased for f in fs): alts = {f'(?-i:{a})' if a in self.cased else a for a in alts}
            case = 0 if shown[k][:1].isupper() or shown[k] in self.cased else re.I
            skip = '(?i:' + '|'.join(flex(x) + '(?:s|es)?' for x in longer) + r')(?!\w)|' if longer else ''
            rx[k] = re.compile(r'(?<!\w)(?:' + skip + '(' + '|'.join(sorted(alts, key=len, reverse=True)) + r')(?!\w))', case)
        count = lambda k, t: sum(1 for m in rx[k].finditer(bare(t)) if m.group(1))
        out, empty = [], []
        parts = [(c, p) for c in self.chs for p in c['parts']]
        for k, t in shown.items():
            if k in at:
                hits = [self.find(a) for a in at[k]]
                if all(hits) and hits: out.append((t, hits))
                else: empty.append(t)
                continue
            names, best = {norm(f) for f in forms[k]}, {}
            for i, (c, p) in enumerate(parts):
                n = count(k, p['text']); s = min(n, 3)
                if count(k, p['head']): s += 13 if p['id'] == p['sec'] else 10
                if any(norm(x) in names for kind, b in p['bold'] for x in ([b] if kind == 'b' else re.split(r',\s*', b))): s += 8
                if s and count(k, c['title']): s += 3
                if p['sec'] in self.quiet: s = min(s, 2)
                key = (c['id'], p['sec'])                      # one link for a section: its best part
                if s and (key not in best or s > best[key][0]): best[key] = (s, i)
            if not best:
                if k not in gloss: empty.append(t)
                continue
            top = [x for x in best.values() if x[0] >= 8]
            rest = sorted((x for x in best.values() if x[0] < 8), key=lambda x: (-x[0], x[1]))
            if len(top) < 2: top += [x for x in rest if x[0] >= 3][:3 - len(top)] or rest[:0 if top else 2]
            top = sorted(sorted(top, key=lambda x: (-x[0], x[1]))[:MAX_LINKS], key=lambda x: x[1])
            out.append((t, [parts[i] for _, i in top]))
        have = {norm(t): t for t, _ in out}
        for t, alts in self.g.items():                         # a glossary's other name for a term, unless it is only a variant
            squash = lambda x: re.sub(r'\W', '', norm(x))
            for f in alts:
                if norm(f) in have or norm(t) not in have or norm(f) in leave: continue
                if squash(f)[:5] == squash(t)[:5] or squash(f) in squash(t) or squash(t) in squash(f): continue
                see[f] = have[norm(t)]
        for a, b in self.opts.get('see', {}).items():
            if norm(b) in have: see.update({} if norm(a) in have else {a: have[norm(b)]})
            else: empty.append(f'{a} (see {b})')
        self._e = dict(terms=sorted(out, key=lambda x: self.key(x[0])), see=see, empty=empty); return self._e

    def key(self, t): return re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-–]', ' ', t.lower()))

    def find(self, a):
        cid, _, sec = a.partition('#')
        c = next((c for c in self.chs if c['id'] == cid), None)
        return next(((c, p) for p in c['parts'] if not sec or p['id'] == sec), None) if c else None

    def index(self):
        e = self.entries()
        rows = [(t, None, hits) for t, hits in e['terms']] + [(a, b, None) for a, b in e['see'].items()]
        rows.sort(key=lambda r: self.key(r[0]))
        by = {}
        for r in rows: by.setdefault((self.key(r[0])[:1] or '#').upper(), []).append(r)
        o = '<nav class="bf-az" aria-label="Letters">' + ''.join(f'<a href="#az-{l}">{l}</a>' for l in by) + '</nav>'
        for l, rs in by.items():
            o += f'<section class="bf-l" id="az-{l}"><h2>{l}</h2><dl>'
            for t, target, hits in rs:
                o += f'<div id="t-{slug(t)}"><dt>{esc(t)}</dt><dd>'
                if target: o += f'<i>see</i> <a href="#t-{slug(target)}">{esc(target)}</a>'
                else:
                    chs = []
                    for c, p in hits:
                        if not chs or chs[-1][0] is not c: chs.append((c, []))
                        chs[-1][1].append(p)
                    o += ''.join(f'<span class="bf-e"><span class="bf-c">{esc(c["num"] if c["zones"] else c["title"])}:</span> ' + ', '.join(
                        f'<a href="{esc(c["url"])}#{esc(p["id"])}">{show(self.label(c, p))}</a>' for p in ps) + '</span>' for c, ps in chs)
                o += '</dd></div>'
            o += '</dl></section>'
        return o

    def label(self, c, p):
        """A section as the index and the search name it. An h3 such as 'The idea' says nothing alone: its h2 speaks for it."""
        if p['id'] == p['sec']: return self.head(c, p)
        s = c['sub'](p['head'])
        return s or self.head(c, next(q for q in c['parts'] if q['id'] == p['sec']))

    # -------------------------------------------------------------- the search
    def search_json(self):
        """chapters: [address, number, title]; sections: [chapter, id, name, text, its key terms, is it a closing section];
        words: the glossary, [term, other spellings, definition, the glossary terms its definition uses]. The search shows a
        glossary word's definition first, and for a word no chapter uses yet, the sections on the terms that define it."""
        keys = {}
        for t, hits in self.entries()['terms']:
            for c, p in hits: keys.setdefault((c['id'], p['id']), []).append(t)
        chs = [[c['url'], c['num'], c['title']] for c in self.chs]
        secs = []
        for i, c in enumerate(self.chs):
            for p in c['parts']:
                name = self.head(c, p)
                if p['id'] != p['sec']:
                    up = self.head(c, next(q for q in c['parts'] if q['id'] == p['sec']))
                    name = f'{up} › ' + (c['sub'](p['head']) or re.sub(r'^\d+[.] ', '', p['head']))
                secs.append([i, p['id'], name, p['text'], '; '.join(keys.get((c['id'], p['id']), [])), 1 if p['sec'] in self.quiet else 0])
        words = []
        for t, d in self.defs.items():
            rel = [x for x in self.g if x != t and re.search(r'(?<!\w)' + re.escape(x) + r'(?:s|es)?(?!\w)', d, re.I)]
            words.append([t, self.g[t], d, [x for x in rel if not any(x != y and x in y for y in rel)]])
        return json.dumps({'chapters': chs, 'sections': secs, 'words': words}, ensure_ascii=False, separators=(',', ':'))

    def report(self):
        e = self.entries()
        return (f'  {len(self.chs)} chapters in the contents; index: {len(e["terms"])} terms, {len(e["see"])} "see"; '
                f'search index {len(self.search_json().encode()) // 1024} KB'
                + (f'\n  warning: index-terms.json: found nowhere in the book: {", ".join(e["empty"])}' if e['empty'] else ''))

def show(t):
    """Text with marked sub- and superscripts, as HTML."""
    return re.sub('[\ue000-\ue003]', lambda m: ['<sub>', '</sub>', '<sup>', '</sup>'][ord(m.group()) - 0xe000], esc(t))

if __name__ == '__main__':
    print(tex(r'F_\text{N} - mg = m a_y \qquad\Longrightarrow\qquad \dfrac{a+b}{c^2} \vec F = 5{,}000\ \text{m/s}^2'))
