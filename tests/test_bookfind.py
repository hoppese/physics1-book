"""The book's contents, index and search, as built: python3 build.py, then python3 -m unittest discover tests"""
import glob, html, json, os, re, subprocess, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bookfind
BOOK = tempfile.mkdtemp(prefix='physics1-book-test-')
subprocess.run([sys.executable, os.path.join(ROOT, 'build.py'), BOOK], check=True, capture_output=True)
SRC = os.path.join(ROOT, 'pages')
CHAPTERS = [os.path.basename(f) for f in sorted(glob.glob(os.path.join(SRC, '[0-9][0-9].html')) + glob.glob(os.path.join(SRC, '[0-9][0-9][a-z].html')), key=lambda f: os.path.basename(f).replace('.html', ''))]   # 29, 29b, 30
CHAPTERS += ['final.html'] + [os.path.basename(f) for f in sorted(glob.glob(os.path.join(SRC, 'optional-*.html')))]   # after the classes: the final's study page, then the optional pages
TERMS = os.path.join(ROOT, 'index-terms.json')
QUIET = {'memorize'}

def text(*p):
    with open(os.path.join(*p), encoding='utf8') as f: return f.read()
def page(n): return text(BOOK, n)
def main(n): return re.search(r'<main\b.*</main>', page(n), re.S).group(0)
def ids(n): return re.findall(r'\bid="([^"]+)"', re.sub(r'<script\b.*?</script>', '', page(n), flags=re.S))

class Contents(unittest.TestCase):
    def test_every_chapter_once_in_order(self):
        got = re.findall(r'<h3><a href="([^"#]+)"', main('index.html'))
        self.assertEqual(got, CHAPTERS)

    def test_every_section_listed(self):
        links = set(re.findall(r'href="([^"]+#[^"]+)"', main('index.html')))
        for c in CHAPTERS:
            for s in re.findall(r'<section id="([^"]+)"', main(c)):
                if s not in QUIET: self.assertIn(f'{c}#{s}', links)

    def test_strip_on_every_page(self):
        for c in CHAPTERS + ['index.html', 'book-index.html']:
            t = page(c); self.assertEqual(t.count('data-bf'), 1, c)
            bar = t[t.index('data-bf'):t.index('bf-form')]
            self.assertEqual([x for x in re.findall(r'href="([^"#]+)"', bar) if x != 'index.html'], CHAPTERS)
            if c in CHAPTERS: self.assertEqual(re.findall(r'href="([^"]+)" aria-current="page"', bar), [c])

    def test_ids_are_unique(self):
        for c in CHAPTERS + ['index.html', 'book-index.html']:
            i = ids(c); self.assertEqual(sorted({x for x in i if i.count(x) > 1}), [], c)

class Links(unittest.TestCase):
    def test_links_between_pages(self):
        """Every link and picture inside the book exists, and every #place is on its page."""
        n = 0
        for f in sorted(x for x in os.listdir(BOOK) if x.endswith('.html')):
            t = re.sub(r'<script\b[^>]*>.*?</script>', '', page(f), flags=re.S)
            for u in re.findall(r'\b(?:href|src)="([^"]+)"', t):
                u = html.unescape(u)
                if re.match(r'[a-z]+:|//', u): continue
                p, _, frag = u.partition('#'); p = p.split('?')[0] or f; n += 1
                self.assertTrue(os.path.exists(os.path.join(BOOK, p)), f'{f}: {u}')
                if frag: self.assertIn(frag, ids(p), f'{f}: {u}')
        print(f'{n} links inside the book checked')

class Index(unittest.TestCase):
    def test_every_entry_points_somewhere(self):
        t, have = main('book-index.html'), {}
        rows = re.findall(r'<div id="(t-[^"]+)"><dt>(.*?)</dt><dd>(.*?)</dd></div>', t)
        self.assertGreater(len(rows), 100)
        for i, term, dd in rows:
            links = re.findall(r'href="([^"#]*)#([^"]+)"', dd); self.assertTrue(links, term)
            for f, a in links:
                f = f or 'book-index.html'; have.setdefault(f, set(ids(f))); self.assertIn(a, have[f], term)

    def test_listed_terms_are_found(self):
        """Every entry Seth adds in index-terms.json is on the index page, so it points at a real place in the book."""
        o = json.loads(text(TERMS)); shown = {bookfind.norm(html.unescape(x)) for x in re.findall(r'<dt>(.*?)</dt>', main('book-index.html'))}
        for t in [*o['add'], *o['see']]: self.assertIn(bookfind.norm(t), shown, f'index-terms.json: "{t}" is found nowhere in the book')
        for t in o['leave_out']: self.assertNotIn(bookfind.norm(t), shown - {bookfind.norm(x) for x in [*o['add'], *o['see']]})

    def test_a_term_that_points_nowhere_is_reported(self):
        import tempfile
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f: json.dump({'add': {'phlogiston': [], 'lost': {'at': ['x#nowhere']}, 'pendulum': []}}, f)
        b = bookfind.Book(terms_file=f.name); os.unlink(f.name)
        b.add('x', 'x.html', 'U', 'Clocks', '<section id="a"><h2>Swinging</h2><p>A pendulum swings.</p></section>')
        self.assertEqual(sorted(b.entries()['empty']), ['lost', 'phlogiston']); self.assertEqual([t for t, _ in b.entries()['terms']], ['pendulum'])

class Search(unittest.TestCase):
    def test_covers_every_chapter(self):
        d = json.loads(page('search.json')); self.assertEqual([c[0] for c in d['chapters']], CHAPTERS)
        self.assertEqual({s[0] for s in d['sections']}, set(range(len(CHAPTERS))))
        for c, i, *_ in d['sections']: self.assertIn(f'id="{i}"', page(CHAPTERS[c]))

    def test_equations_become_words(self):
        plain = lambda t: bookfind.bare(bookfind.plain(t))
        self.assertEqual(plain(r'so \( \sum \vec F = m\vec a \).'), 'so Σ F = ma.')
        self.assertEqual(plain(r'\[ v = \dfrac{\Delta x}{\Delta t} \]'), 'v = Δx/Δt')
        self.assertEqual(plain(r'\(\hat x\), \(5{,}000\ \text{m/s}^2\)'), 'x̂, 5,000 m/s2')

class Rules(unittest.TestCase):
    def test_videos_are_full_and_nothing_graded(self):
        """A video that stops for questions, a graded question or a written-homework problem never shows in the book."""
        for c in CHAPTERS:
            t = main(c)
            for bad in ('data-stops', 'class="aqv', 'class="wprob', 'class="vid-todo', 'data-check='): self.assertNotIn(bad, t, c)
            src = text(SRC, c)
            for v, _ in re.findall(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', src): self.assertTrue(v == 'todo' or re.fullmatch(r'[\w-]{11}', v), f'{c}: {v}')

if __name__ == '__main__': unittest.main()
