"""build.py: the Physics 1 book pages, one for each gap between classes -> site/.

  python3 build.py [OUT_DIR]

Bridge n comes after class n and is due at the start of class n+1. Its Practice part works on class n and its Prep part
gets students ready for class n+1: a short self-contained explanation, a video, a sim to try (OpenStax only as an optional extra). The graded questions are a Moodle quiz (kept in the private course
repository, intro-physics-i/homework/moodle; two tries each); this public page says which questions go with which part but never shows them.

Sources: pages/NN.html (sections with an <h2>; tags below). House style (Seth): concise, never more than 2 sentences in a
row before an equation, a list, a sim or a drill; a short video in each part; the page ends with <section id="memorize">
("Memorize me": what students are expected to know by heart). The build warns when a page breaks these. Without a source the page is an outline from the schedule.
  <!--SIM:slug?query-->      an Intro-physics-sims sim; it loads by itself as the reader scrolls to it
  <!--OPENSTAX:3.1-->        an optional link to that section of OpenStax University Physics Vol 1, set like Dig deeper.
                             The pages are self-contained: OpenStax is only for students who want more (Seth, 2026-11-30).
  <details class="calc"><summary>Calculus: …</summary><div>…</div></details>   the calculus behind an idea (purple, folded):
                             the course is algebra-based (algebra and calculus students together), never required
  <!--QUESTION:…-->          the big question this Bridge serves, shown at the top of the page
  <!--VIDEO:youtube-id|title-->  a video loaded on request; 'todo' shows a marked "Video to come" space and is listed
  <details class="deeper"><summary>Dig deeper: title</summary><div>…</div></details>   (the editor's "Dig deeper" button)
                             what a curious or stuck student might want (a derivation, the why, an extra example), kept
                             out of the main text (Seth, 2026-12-12: pages short, extras folded). Write it right after the
                             paragraph, list or figure it belongs to. The build makes it a closed "DIG DEEPER · title"
                             block: on a wide screen in the margin to the right, level with that element; on a narrow
                             screen an ordinary fold after it; printed, the title only. See dig_layout and hw.css.
                             A details.deeper whose summary does not start "Dig deeper" (e.g. "Check your answer") stays
                             an ordinary fold in the text. The style check skips the text inside Dig deeper folds.
The schedule (tools/course.json) is read from the Spring 2027 course map (course-map/course-map-spring-27.html).
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'site')
SIMS = 'https://hoppese.github.io/Intro-physics-sims/'
DAYS = json.load(open(os.path.join(HERE, 'tools', 'course.json'), encoding='utf8'))
TOC = json.load(open(os.path.join(HERE, 'tools', 'openstax_toc.json'), encoding='utf8'))
MOODLE = json.load(open(os.path.join(HERE, 'moodle_links.json'))) if os.path.exists(os.path.join(HERE, 'moodle_links.json')) else {}
SIMNAME = {'motion-diagram': 'Motion Diagram', 'motion-lab': 'Motion Lab', 'drop-and-toss': 'Drop and Toss', 'forces-lab': 'Forces Lab',
           'energy-track': 'Energy Track', 'momentum-lab': 'Momentum Lab', 'circular-motion': 'Circular Motion', 'relative-velocity': 'Relative Velocity',
           'center-of-mass': 'Center of Mass', 'universal-gravitation': 'Universal Gravitation', 'keplers-laws': "Kepler's Laws", 'kinetic-theory-speeds': 'Kinetic Theory: Molecular Speeds', 'math-practice': 'Math Practice',
           'drills/components': 'Streak drill: components of a vector', 'drills/circular': 'Streak drill: directions in circular motion',
           'drills/forces': 'Streak drill: which way does it point?', 'drills/whichidea': 'Streak drill: which idea?'}
# natural size of each sim's card (width, height in CSS px), measured 2026-11-30; the page then fits the frame to the
# sim's live size whenever it can read it (same site), so these only matter for the first paint and for local previews
SIZE = {'motion-lab': (920, 668), 'drop-and-toss': (700, 900), 'relative-velocity': (700, 900), 'center-of-mass': (700, 900), 'universal-gravitation': (700, 900), 'keplers-laws': (700, 900), 'kinetic-theory-speeds': (700, 900), 'forces-lab': (920, 820),
        'energy-track': (920, 700), 'momentum-lab': (920, 700), 'circular-motion': (920, 700), 'drills/components': (780, 1180), 'drills/circular': (780, 1090), 'drills/forces': (780, 1120), 'drills/whichidea': (780, 800)}
# each embedded sim's card as it opens in its frame (frame width, height of the card's bottom edge, CSS px), measured
# 2026-12-14 from screenshots of the sims in frames 1200px tall (several fit themselves to the window, so a frame shows
# them differently from a whole tab); keyed by slug + query as written in the pages. Used for the first paint and
# whenever the page cannot measure the sim live (another site). A new or changed embed falls back to SIZE.
FIT = {"center-of-mass?m1=3&x1=2&y1=5&m2=1.5&x2=5&y2=5&m3=2&x3=8&y3=5&hide=1": (698, 464),
       "center-of-mass?m1=4&x1=1&y1=5&m2=2&x2=6&y2=5&m3=1&x3=9&y3=5&hide=1": (698, 464),
       "circular-motion?s=banked&road=icy&mass=1200&radius=45&bank=20&speed=15&hide=1": (918, 576),
       "circular-motion?s=ferris&mass=62&radius=18&speed=3.6&hide=1": (918, 593),
       "circular-motion?s=ferris&radius=20&speed=3": (918, 593),
       "circular-motion?s=flat&road=dry&mass=1200&radius=45&speed=15&hide=1": (918, 576),
       "circular-motion?s=orbit&height=1000": (918, 593),
       "circular-motion?s=orbit&height=400": (918, 593),
       "circular-motion?s=puck": (918, 576),
       "circular-motion?s=vertical&variant=string&mass=0.5&radius=0.8&bottomspeed=5&hide=1": (918, 576),
       "energy-track?track=halfPipe&rider=ice&hide=1": (918, 605),
       "energy-track?track=hill": (918, 605),
       "energy-track?track=loop&hide=1": (918, 605),
       "energy-track?track=loop&loop=circle&radius=4&rider=ice&hide=1": (918, 605),
       "energy-track?track=loop&loop=circle&radius=4.5&rider=ball&hide=1": (918, 605),
       "energy-track?track=twoHills&graph=x&hide=1": (918, 605),
       "energy-track?track=valley&hide=1": (918, 605),
       "energy-track?track=valley&rider=ice": (918, 605),
       "energy-track?track=valley&rider=ice&friction=0.12&hide=1": (918, 605),
       "energy-track?track=valley&rider=ice&hide=1": (918, 605),
       "forces-lab?lab=eyJ2IjoxLCJlIjpbWyJzdXJmYWNlIiwxLC0zLDAsMCw2LDAsMF0sWyJibG9jayIsMiwwLDEsNTAsMS4yLDAuMywwLDAsMCwwLjUsMC40XSxbImJsb2NrIiwzLDAsMS40NSw2MCwwLjQsMC42LDAsMCwwLDAuNSwwLjRdLFsicHVzaCIsNCwyLDEyMTAsOTAsMF1dfQ&hide=1": (918, 773),
       "forces-lab?lab=eyJ2IjoxLCJlIjpbWyJzdXJmYWNlIiwxLC0zLDAsMCwxMSwwLDBdLFsiYmxvY2siLDIsLTEsMC4yLDMsMC41LDAuNCwwLDAsMCwwLjUsMC40XSxbImJsb2NrIiwzLC0wLjUsMC4yLDEuNSwwLjUsMC40LDAsMCwwLDAuNSwwLjRdLFsicHVzaCIsNCwzLDksMTgwLDBdXX0&hide=1": (918, 773),
       "forces-lab?preset=atwood": (918, 773),
       "forces-lab?preset=atwood&hide=1": (918, 773),
       "forces-lab?preset=hanging": (918, 773),
       "forces-lab?preset=harder": (918, 753),
       "forces-lab?preset=incline&hide=1": (918, 773),
       "forces-lab?preset=pair&hide=1": (918, 773),
       "forces-lab?preset=push": (918, 753),
       "forces-lab?preset=rampPulley&hide=1": (918, 773),
       "forces-lab?preset=spring": (918, 773),
       "forces-lab?preset=table&hide=1": (918, 773),
       "forces-lab?preset=wall&hide=1": (918, 753),
       "keplers-laws": (698, 465),
       "kinetic-theory-speeds?T=300&M=28&hide=1": (698, 420),
       "momentum-lab?mode=space&preset=moon": (918, 766),
       "momentum-lab?mode=space&preset=pluto": (918, 766),
       "momentum-lab?mode=space&preset=satellite&bodies=A,5.972e24,0,0,0,0,6371000;B,1200,0,-7000000,8000,0,0": (918, 766),
       "momentum-lab?mode=table&preset=crossing&hide=1": (918, 766),
       "momentum-lab?mode=table&preset=split": (918, 766),
       "momentum-lab?mode=track&preset=chase": (918, 736),
       "momentum-lab?mode=track&preset=chase&hide=1": (918, 736),
       "momentum-lab?mode=track&preset=equal&hide=1": (918, 736),
       "momentum-lab?mode=track&preset=explosion&hide=1": (918, 736),
       "momentum-lab?mode=track&preset=lightHeavy&hide=1": (918, 736),
       "momentum-lab?mode=track&preset=sticky&hide=1": (918, 736),
       "motion-lab?activity=cars": (918, 600),
       "motion-lab?activity=cars&preset=chase": (918, 600),
       "motion-lab?activity=diagram": (918, 600),
       "motion-lab?activity=launch&game=cliff": (918, 570),
       "motion-lab?activity=launch&game=race&H=42&speed=4&angle=0": (918, 570),
       "motion-lab?activity=launch&game=target": (918, 570),
       "motion-lab?activity=match&task=drive&target=stand-walk": (918, 641),
       "motion-lab?activity=match&task=drive&target=turn-v": (918, 641),
       "motion-lab?activity=match&task=sketch&target=there-back&sketch=v": (918, 600),
       "motion-lab?activity=match&task=sketch&target=turn-x&sketch=v": (918, 600),
       "motion-lab?activity=program&build=acceleration&start=0&velocity=0&pieces=4.8:1,2.4:1,1.2:1,0.6:1,0.3:1,0:2": (918, 726),
       "motion-lab?activity=program&build=acceleration&start=0&velocity=0&pieces=4:1,0:4": (918, 600),
       "motion-lab?activity=toss&game=free": (918, 600),
       "motion-lab?activity=toss&game=meet": (918, 600),
       "motion-lab?activity=toss&game=shelf": (918, 600),
       "relative-velocity?vBoat=4&angBoat=90&vRiver=0&width=80": (698, 557),
       "relative-velocity?vBoat=4&angBoat=90&vRiver=2&width=80&hide=1": (698, 557),
       "relative-velocity?vBoat=5&angBoat=90&vRiver=2&width=60": (698, 557),
       "universal-gravitation": (698, 436),
       "universal-gravitation?M1=6&M2=1&r=0.9&hide=1": (698, 436)}
WD = {'Mon': 'Monday', 'Wed': 'Wednesday', 'Fri': 'Friday'}
OSBOOK = 'https://openstax.org/details/books/university-physics-volume-1'
esc = html.escape

def osurl(sec):
    e = TOC['sections'].get(sec)
    return (f'https://openstax.org/books/{TOC["book"]}/pages/{e["slug"]}', e['title']) if e else (OSBOOK, '')

def sim(slug, q=''):
    u = SIMS + slug + '/' + q
    w, h = FIT.get(slug + q) or SIZE.get(slug, (920, 700))
    return (f'<figure class="card sim" data-src="{esc(u)}" style="--w:{w}px;--h:{h}px"><div class="card-head"><b>{esc(SIMNAME.get(slug, slug))}</b><span class="sp"></span>'
            f'<a href="{esc(u)}" target="_blank" rel="noopener">Open full size ↗</a></div><div class="slot"><button type="button" class="load">Load the sim</button></div></figure>')

def openstax(sec):
    # only a link, set like a Dig deeper item (Seth, 2026-12-14): in the margin on a wide screen, a quiet line otherwise
    u, t = osurl(sec)
    return (f'<a class="txt" href="{esc(u)}" target="_blank" rel="noopener"><span class="dig-k">Textbook</span> '
            f'<span class="dig-t">OpenStax §{esc(sec)} {esc(t)}</span></a>')

def video(vid, title):
    u = f'https://www.youtube-nocookie.com/embed/{vid}'
    return (f'<figure class="card" data-src="{esc(u)}"><div class="card-head"><b>▶ {esc(title)}</b><span class="sp"></span>'
            f'<a href="https://www.youtube.com/watch?v={esc(vid)}" target="_blank" rel="noopener">YouTube ↗</a></div><div class="slot"><button type="button" class="load">Play the video here</button></div></figure>')

def video_todo(title):
    # a video Seth still has to make: shown as a marked space so the page reads the way it will once the video is in
    return (f'<figure class="card vid-todo"><div class="card-head"><b>▶ {esc(title)}</b></div>'
            '<div class="slot"><span>Video to come</span></div></figure>')

def readings(up):
    """'1.1–1.6; 3.1' -> links to each section's page."""
    out = []
    for part in up.replace('Vol 2: ', '').split(';'):
        for r in part.split(','):
            r = r.strip()
            if not r: continue
            first = r.split('–')[0]
            u, t = osurl(first) if 'Vol 2' not in up else (OSBOOK.replace('-1', '-2'), '')
            out.append(f'<a href="{esc(u)}" target="_blank" rel="noopener">§{esc(r)}</a>')
    return ', '.join(out)

HEAD = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap">
<link rel="stylesheet" href="hw.css">
<script>window.MathJax={{tex:{{inlineMath:[['\\\\(','\\\\)']]}}}};</script><script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>
</head><body>'''

JS = '''<script>
document.addEventListener('click', (e) => {
  const b = e.target.closest('button.load'); if (!b) return;
  const f = b.closest('figure.card'); f.querySelector('.slot').innerHTML = `<iframe src="${f.dataset.src}" title="${f.querySelector('b').textContent}" allowfullscreen></iframe>`;
  if (f.classList.contains('sim')) fit(f, f.querySelector('iframe'));
});
// size the frame to the sim's own card, so nothing is cut off and there is no grey margin (only possible on the same site)
function fit(fig, ifr) {
  const measure = () => {
    let d; try { d = ifr.contentDocument; } catch (e) { return; } if (!d || !d.body) return;
    const cards = [...d.querySelectorAll('div')].filter((e) => parseFloat(getComputedStyle(e).borderTopLeftRadius) >= 10 && e.getBoundingClientRect().width > 400);
    if (!cards.length) return;
    const r = cards.map((e) => e.getBoundingClientRect()).sort((a, b) => b.width * b.height - a.width * a.height)[0];
    fig.style.setProperty('--w', Math.ceil(r.width) + 'px'); fig.style.setProperty('--h', Math.ceil(r.bottom + Math.max(r.top, 0)) + 'px');
  };
  ifr.addEventListener('load', () => { measure(); setTimeout(measure, 800); try { new ResizeObserver(measure).observe(ifr.contentDocument.body); } catch (e) {} });
}
// a sim loads by itself a little before it scrolls into view (Seth, 2026-12-14), one at a time as the reader gets there,
// so a page with three labs does not start all three at once; the button stays for browsers that cannot watch scrolling
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return; io.unobserve(e.target);
    const b = e.target.querySelector('button.load'); if (b) b.click();
  }), { rootMargin: '500px 0px' });
  document.querySelectorAll('figure.card.sim').forEach((f) => io.observe(f));
}
</script>'''

from html.parser import HTMLParser
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
class _Tree(HTMLParser):
    """Element spans (start and end offsets in the text) with their children: enough to find a fold's previous sibling.
    (The same as the astronomy guides' build: astro-labs/planetarium/tools/guide/build.py.)"""
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.lines = text, [0]
        for ln in text.split('\n')[:-1]: self.lines.append(self.lines[-1] + len(ln) + 1)
        self.root = dict(tag='', attrs={}, kids=[]); self.stack = [self.root]
        self.feed(text); self.close()
    def _at(self): l, c = self.getpos(); return self.lines[l - 1] + c
    def handle_starttag(self, tag, attrs):
        a = self._at(); n = dict(tag=tag, attrs=dict(attrs), start=a, open_end=a + len(self.get_starttag_text()), kids=[])
        if tag in VOID: n['end'] = n['open_end']; self.stack[-1]['kids'].append(n)
        else: self.stack.append(n)
    def handle_startendtag(self, tag, attrs):
        a = self._at(); self.stack[-1]['kids'].append(dict(tag=tag, attrs=dict(attrs), start=a, end=a + len(self.get_starttag_text()), kids=[]))
    def handle_endtag(self, tag):
        if not any(n['tag'] == tag for n in self.stack[1:]): return
        a = self._at(); close = self.text.index('>', a) + 1
        while True:
            n = self.stack.pop(); n['close_start'], n['end'] = (a, close) if n['tag'] == tag else (n.get('close_start', a), a)
            self.stack[-1]['kids'].append(n)
            if n['tag'] == tag: break

DIG = re.compile(r'\s*Dig deeper\s*[:·]?\s*', re.I)
def dig_layout(body):
    """Each Dig deeper fold (<details class="deeper"><summary>Dig deeper: title</summary><div>…</div></details>) ->
    <div class="dig-pair"><details class="dig">…</details>(the element it follows)</div>. The fold comes first so that on a
    wide screen it floats into the right margin level with the top of that element; on a narrow screen the pair is a
    flex column that shows it after the element (hw.css, "Dig deeper"). After a sim the fold stays after it (a sim can be
    wider than the text and would cover the margin). Several folds in a row share one spot. Run on the built body."""
    tree = _Tree(body)
    def summary(n): return next((k for k in n['kids'] if k['tag'] == 'summary'), None)
    def is_dig(n):
        if n['tag'] != 'details' or 'deeper' not in (n['attrs'].get('class') or '').split(): return False
        s = summary(n); return bool(s and 'close_start' in s and DIG.match(re.sub(r'<[^>]+>', '', body[s['open_end']:s['close_start']])))
    groups = []
    def walk(n):
        kids = n['kids']; i = 0
        while i < len(kids):
            if is_dig(kids[i]):
                j = i
                while j < len(kids) and is_dig(kids[j]): j += 1
                groups.append((kids[i - 1] if i else None, kids[i:j])); i = j
            else: walk(kids[i]); i += 1
    walk(tree.root)
    for prev, digs in sorted(groups, key=lambda g: -g[1][0]['start']):
        out = ''
        for d in digs:
            s = summary(d)
            title = DIG.sub('', body[s['open_end']:s['close_start']], count=1).strip() or 'More'
            rest = [k for k in d['kids'] if k is not s]
            inner = (body[rest[0]['open_end']:rest[0]['close_start']] if len(rest) == 1 and rest[0]['tag'] == 'div' and not rest[0]['attrs'] and 'close_start' in rest[0]
                     else body[s['end']:d['close_start']])
            out += (f'<details class="dig"><summary><span class="dig-k">Dig deeper</span> <span class="dig-t">{title}</span></summary>'
                    f'<div class="dig-body">{inner}</div></details>')
        after = bool(prev and 'sim' in (prev['attrs'].get('class') or '').split())
        a = prev['start'] if prev else digs[0]['start']
        keep = body[prev['start']:prev['end']] if prev else ''
        body = body[:a] + '<div class="dig-pair' + (' after' if after else '') + '">' + (keep + out if after else out + keep) + '</div>' + body[digs[-1]['end']:]
    return body

ZONE = {'back': 'Practice', 'ahead': 'Prep', 'memorize': 'Memorize me'}
def test_name(day):
    """'Test 1: Kinematics' -> 'Test 1' for a test day, else ''."""
    return day['title'].split(':')[0] if day['kind'].startswith('T') else ''

def when(day): return f'{WD[day["dow"]]}, {day["d"]}'

def zone_labels(k, d, n, has_ahead):
    """The small line above each zone's heading: says in plain words which class the zone is about, with its date
    (tools/course.json). Practice works on class k (d), Prep gets ready for class k+1 (n)."""
    if test_name(n) and not has_ahead: back = f'for {test_name(n)} in class {k + 1}, {when(n)}'
    elif test_name(d): back = f'after {test_name(d)} in class {k}, {when(d)}'
    else: back = f'what we did in class {k}, {when(d)}'
    ahead = (f'for {test_name(n)} in class {k + 1}, {when(n)}' if test_name(n) else f'for class {k + 1}, {when(n)}')
    return {'back': back, 'ahead': ahead, 'memorize': 'know these by heart'}

PREFIX = re.compile(r'^\s*(Practice|Prep|Memorize me)\s*:?\s*', re.I)
def topic(t):
    """'Practice: reading motion from a graph' -> 'Reading motion from a graph' (the zone's name is said once, above it)."""
    t = PREFIX.sub('', t).strip()
    return t[:1].upper() + t[1:]

def zones(body, labels):
    """Each zone opens with its name, large, and beside it which class it is about; under that the section's own heading
    is only the topic (Seth, 2026-12-14: do not say "Practice" twice). Memorize me has no topic, so its heading goes.
    Only the built page: the editor shows the page source, where the bands still show (they hang on the section ids)."""
    def one(m):
        z, t = m.group(2), topic(m.group(3))
        return (m.group(1) + f'<p class="zone-k"><b>{ZONE[z]}</b> <span>{esc(labels[z])}</span></p>'
                + (f'<h2>{t}</h2>' if t else f'<h2 class="vh">{ZONE[z]}</h2>'))
    return re.sub(r'(<section id="(back|ahead|memorize)">)\s*<h2>(.*?)</h2>', one, body, flags=re.S)

def toc_html(toc):
    """'On this page': one row per zone, its name in the zone's colour and then its topic."""
    rows = ''
    for a, t in toc:
        z = ZONE.get(a)
        rows += (f'<a class="toc-z z-{a}" href="#{a}"><b>{z}</b><span>{topic(t) or "know these by heart"}</span></a>' if z
                 else f'<a href="#{a}">{t}</a>')
    return f'<nav class="toc"><b class="toc-h">On this page</b>{rows}</nav>'

def without_dig(body):
    """The page without its Dig deeper folds: what is always on screen (for the style check)."""
    return re.sub(r'<details class="deeper"><summary>\s*Dig deeper.*?</details>', '', body, flags=re.S | re.I)

def lint(k, body):
    """Seth's rule (2026-11-30): never more than 2 sentences in a row before an equation, a list, a sim or a drill;
    and every page ends with a 'Memorize me' section. Text inside Dig deeper folds is not checked (it is optional)."""
    out = []   # the editor (edit/serve.py) finds its warnings by the 'homework N:' prefix: keep it
    body = without_dig(body)
    for m in re.finditer(r'<p(?: class="[^"]*")?>(.*?)</p>', body, re.S):
        if 'class="credit"' in m.group(0): continue
        runs = re.split(r'\\\(.*?\\\)|\\\[.*?\\\]', m.group(1), flags=re.S)   # display or inline maths breaks a run
        for run in runs:
            text = re.sub(r'<[^>]+>', '', run)
            n = len(re.findall(r'[.?!](?:\s|$)', text))
            if n > 2: out.append(f'  homework {k}: {n} sentences in a row: "{text.strip()[:70]}…"')
    if 'id="memorize"' not in body: out.append(f'  homework {k}: no Memorize me section')
    return out

def main():
    os.makedirs(OUT, exist_ok=True)
    import shutil; shutil.copy(os.path.join(HERE, 'hw.css'), os.path.join(OUT, 'hw.css'))
    if os.path.isdir(os.path.join(HERE, 'pages', 'img')): shutil.copytree(os.path.join(HERE, 'pages', 'img'), os.path.join(OUT, 'img'), dirs_exist_ok=True)   # figures added in the editor
    wanted, written, warns = [], 0, []
    for i, (d, n) in enumerate(zip(DAYS, DAYS[1:])):
        k = i + 1
        src = os.path.join(HERE, 'pages', f'{k:02d}.html')
        if os.path.exists(src):
            body = open(src, encoding='utf8').read(); written += 1
            qm = re.search(r'<!--QUESTION:(.*?)-->', body, re.S)   # before the header comment is dropped: it may come first
            question = qm.group(1).strip() if qm else ''
            body = re.sub(r'<!--QUESTION:.*?-->', '', body, flags=re.S)
            body = body[body.index('-->') + 3:] if body.lstrip().startswith('<!--') and not re.match(r'\s*<!--\s*(SIM|VIDEO|OPENSTAX|GAME)', body) else body
            warns.extend(lint(k, body))
            body = re.sub(r'<!--SIM:([\w/-]+)(\?[^>]*?)?-->', lambda m: sim(m.group(1), m.group(2) or ''), body)
            body = re.sub(r'<!--OPENSTAX:([\d.]+)-->', lambda m: openstax(m.group(1)), body)
            for vid, vt in re.findall(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', body):
                if vid == 'todo': wanted.append(f'Bridge {k}: {vt}')
            body = re.sub(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', lambda m: video_todo(m.group(2)) if m.group(1) == 'todo' else video(m.group(1), m.group(2)), body)
            body = dig_layout(body)
            toc = re.findall(r'<section id="([^"]+)">\s*<h2>(.*?)</h2>', body)
            body = zones(body, zone_labels(k, d, n, 'id="ahead"' in body))
        else:
            question = ''
            body = ('<section id="outline"><h2>Not written yet</h2><p class="muted">Until this Bridge is written, here is what the schedule says to do before the next class.</p><ul>'
                    + (f'<li>Read OpenStax <i>University Physics</i> {readings(n["up"])}.</li>' if n['up'] else '') + '</ul></section>')
            toc = []
        cm = MOODLE.get(f'hw{k:02d}')
        go = (f'<a class="go" href="{esc(cm)}" target="_blank" rel="noopener">Open the Bridge {k} quiz on Moodle ↗</a>' if cm else
              f'<span class="go off">The Bridge {k} quiz on Moodle: the link goes here once it is up</span>')
        prev_ = f'<a href="{k - 1:02d}.html">‹ Bridge {k - 1}</a>' if k > 1 else '<span></span>'
        next_ = f'<a href="{k + 1:02d}.html">Bridge {k + 1} ›</a>' if k + 1 < len(DAYS) else '<span></span>'
        o = HEAD.format(title=f'Bridge {k} · Physics 1', desc=esc(f'After {d["title"]}, before {n["title"]}.'))
        o += ('<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span>'
              f'<h1>Bridge {k}</h1><dl class="facts"><dt>After</dt><dd>{esc(d["title"])} ({WD[d["dow"]]}, {esc(d["d"])})</dd>'
              f'<dt>Before</dt><dd>{esc(n["title"])}</dd><dt>Due</dt><dd><b>{WD[n["dow"]]}, {esc(n["d"])}, at the start of class</b></dd></dl>'
              + (f'<p class="bigq"><b>The question</b> {question}</p>' if question else '') + f'{go}<p class="how">Practice works on the class just held; Prep gets you ready for the next one. The graded questions are a Moodle quiz with two tries per question. This page has everything you need for them: what to learn, watch and try, and which questions go with which part. Everything here is algebra-based; the <span class="calc-key"><i>∫</i> Calculus</span> boxes show the calculus behind an idea, for anyone taking it, and are never needed for the questions.</p></div></header>')
        o += '<main class="in">' + (toc_html(toc) if toc else '')
        o += body + f'<p class="nav">{prev_}<a href="index.html">All Bridges</a>{next_}</p></main>{JS}</body></html>\n'
        open(os.path.join(OUT, f'{k:02d}.html'), 'w', encoding='utf8').write(o)
    # the index
    o = HEAD.format(title='Bridges · Physics 1', desc='Physics 1 Bridges, one between each pair of classes.')
    o += '<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span><h1>Bridges</h1><p class="how">One Bridge between each pair of classes, due at the start of the next one.</p></div></header><main class="in"><ol class="list">'
    for i, (d, n) in enumerate(zip(DAYS, DAYS[1:])):
        k = i + 1; ok = os.path.exists(os.path.join(HERE, 'pages', f'{k:02d}.html'))
        o += f'<li><a href="{k:02d}.html"><b>Bridge {k}</b> <span>after {esc(d["title"])}</span> <small>due {esc(n["dow"])} {esc(n["d"])}{"" if ok else " · outline"}</small></a></li>'
    o += f'</ol></main></body></html>\n'
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(o)
    print(f'Bridges: {len(DAYS) - 1} pages, {written} written -> {OUT}')
    if wanted: print('  videos wanted:\n    ' + '\n    '.join(wanted))
    if warns: print('  STYLE:\n' + '\n'.join(warns))

main()
