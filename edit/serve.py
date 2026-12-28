"""edit/serve.py: the Physics 1 book on this Mac, with an Edit switch on every page.

  python3 edit/serve.py [PORT]      (default 8134; or double-click "Edit the book.command")

It serves site/ at http://localhost:PORT/ and adds the editor (editor.js, editor.css) to each page. The editor is added
HERE, never by build.py, so the public copy of the site carries no editing code at all: only someone at this computer
can edit. Each Save rewrites pages/NN.html, rebuilds the site, and makes ONE COMMIT in this repository, which is then
pushed to GitHub (if that fails, for instance with no internet, the commit waits and goes up with the next save).
A page's History is its list of commits; nothing else keeps versions (the editor shows each one with what changed marked,
and Restore saves an earlier version again as a new commit). If the page changed on disk while it was being edited,
Save combines both sets of changes, or refuses if they overlap. Figures go to pages/img/.
"""
import base64, json, os, re, shutil, subprocess, sys, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE, PAGES, IMG = os.path.join(ROOT, 'site'), os.path.join(ROOT, 'pages'), os.path.join(ROOT, 'pages', 'img')
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8134
INJECT = '<script>window.__EDIT = %s;</script><link rel="stylesheet" href="/_edit/editor.css"><script defer src="/_edit/editor.js"></script></body>'

def config(nn):
    return {'key': nn, 'label': f'Homework {nn.lstrip("0")}', 'end': 'p.nav', 'q': {'cls': 'bigq', 'before': '.top .go'}, 'keyClass': 'know', 'math': True}
MARK = 'Saved from the page editor.'          # in the body of every commit the editor makes: History shows those as "You"
last_pull = 0

def git(*a, timeout=20):
    try:
        r = subprocess.run(['git', *a], capture_output=True, text=True, cwd=ROOT, timeout=timeout)
        return r.returncode == 0, r.stdout
    except subprocess.TimeoutExpired:
        return False, ''

def remote(): return bool(git('remote')[1].strip())

def pull(force=False):
    """Bring in changes made elsewhere (Claude's edits, another computer) before reading or saving a page."""
    global last_pull
    if not remote() or (not force and time.time() - last_pull < 60): return
    last_pull = time.time()
    if not git('pull', '--rebase', '--autostash', '-q', timeout=12)[0]: git('rebase', '--abort')

def push():
    if not remote(): return False
    if git('push', '-q', timeout=25)[0]: return True
    pull(force=True)
    return git('push', '-q', timeout=25)[0]

def waiting():
    """How many commits have not reached GitHub yet."""
    ok, out = git('rev-list', '--count', '@{u}..HEAD')
    return int(out.strip() or 0) if ok else 0

def versions(nn):
    """Every version of a page, newest first: one for each commit that changed it."""
    ok, out = git('log', '--format=%H%x1f%ct%x1f%an%x1f%s%x1f%b%x1e', '--', f'pages/{nn}.html')
    not_up = set(git('rev-list', '@{u}..HEAD')[1].split())
    vs = []
    for rec in out.split('\x1e'):
        f = rec.strip('\n').split('\x1f')
        if len(f) < 5: continue
        who = 'You' if MARK in f[4] else 'Claude' if 'Claude' in f[4] else f[2]
        vs.append({'id': f[0][:12], 'when': int(f[1]), 'who': who, 'what': f[3], 'uploaded': f[0] not in not_up})
    return vs

def at(nn, rev):
    ok, out = git('show', f'{rev}:pages/{nn}.html')
    return out if ok else ''

def merge(mine, base, theirs):
    """The page changed on disk while it was being edited (Claude, another window): combine both sets of changes, line by
    line, as git does. Returns (the combined page, whether it combined cleanly)."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        ps = []
        for n, t in (('yours', mine), ('before', base), ('theirs', theirs)):
            ps.append(os.path.join(d, n)); open(ps[-1], 'w', encoding='utf8', newline='').write(t)
        r = subprocess.run(['git', 'merge-file', '-p', *ps], capture_output=True, text=True)
        return r.stdout, r.returncode == 0

CONFLICT = ('Not saved: while you were editing, this page was also changed somewhere else (by Claude, or in another window), '
            'in the same places you changed. Your edits are still here on the screen. Tell Claude, who can combine the two.')

def build():
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], capture_output=True, text=True, cwd=ROOT)
    return r.stdout + r.stderr

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=SITE, **k)
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()

    def send(self, body, ctype='application/json', code=200):
        if not isinstance(body, bytes): body = (json.dumps(body) if ctype == 'application/json' else body).encode('utf8')
        self.send_response(code); self.send_header('Content-Type', ctype + '; charset=utf-8'); self.send_header('Content-Length', str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def local(self):
        # only this computer's own browser, on a page this server served (stops another website posting to localhost)
        host = (self.headers.get('Host') or '').split(':')[0]
        origin = self.headers.get('Origin')
        return host in ('localhost', '127.0.0.1') and (origin is None or re.match(r'^http://(localhost|127\.0\.0\.1):%d$' % PORT, origin))

    def do_GET(self):
        p = self.path.split('?')[0]
        if not self.local(): return self.send({'error': 'local only'}, code=403)
        if p in ('/_edit/editor.js', '/_edit/editor.css'):
            return self.send(open(os.path.join(HERE, p.rsplit('/', 1)[1]), 'rb').read(), 'text/javascript' if p.endswith('.js') else 'text/css')
        m = re.match(r'^/_edit/(source|history)/(\d\d[b-z]?)$', p)
        if m:
            kind, nn = m.groups(); f = os.path.join(PAGES, nn + '.html')
            if kind == 'source':
                before = open(f, encoding='utf8').read() if os.path.exists(f) else None
                pull()
                if os.path.exists(f) and open(f, encoding='utf8').read() != before: build()
            if not os.path.exists(f): return self.send({'error': 'This page has not been written yet.'})
            return self.send({'source': open(f, encoding='utf8').read()} if kind == 'source' else {'versions': versions(nn)})
        m = re.match(r'^/_edit/version/(\d\d[b-z]?)/([0-9a-f]{7,40})$', p)
        if m:
            nn, rev = m.groups(); src = at(nn, rev)
            return self.send({'source': src, 'before': at(nn, rev + '^')} if src else {'error': 'That version could not be read.'})
        if p == '/': p = '/index.html'
        f = os.path.join(SITE, p.lstrip('/'))
        if p.endswith('.html') and os.path.isfile(f) and os.path.realpath(f).startswith(os.path.realpath(SITE)):
            m = re.match(r'^/(\d\d[b-z]?)\.html$', p)
            page = open(f, encoding='utf8').read()
            return self.send(page.replace('</body>', INJECT % json.dumps(config(m.group(1)))) if m else page, 'text/html')
        return super().do_GET()

    def do_POST(self):
        if not self.local() or self.headers.get('X-Homework-Edit') != '1': return self.send({'error': 'local only'}, code=403)
        data = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode('utf8'))
        m = re.match(r'^/_edit/(save|upload)/(\d\d[b-z]?)$', self.path)
        if not m: return self.send({'error': 'unknown'}, code=404)
        kind, nn = m.groups()
        if kind == 'save':
            f = os.path.join(PAGES, nn + '.html'); src = data['source']
            if not os.path.exists(f) or '<section' not in src: return self.send({'error': 'Nothing saved: the page came through empty.'}, code=400)
            pull()
            disk, base, merged = open(f, encoding='utf8').read(), data.get('base'), None
            if base is not None and disk != base and src != disk:      # changed underneath: keep both, or refuse if they overlap
                merged, clean = merge(src, base, disk)
                if not clean or '<section' not in merged: return self.send({'error': CONFLICT, 'conflict': True}, code=409)
                src = merged
            open(f, 'w', encoding='utf8').write(src)
            out = build()
            warns = [l.strip() for l in out.splitlines() if l.strip().startswith(f'homework {nn.lstrip("0")}:') and 'sentences in a row' in l or 'Traceback' in l or 'Error' in l]
            # one save = one commit: this page and any pictures added to it
            git('add', '--', f'pages/{nn}.html', 'video-spaces.json', *([f'pages/img'] if os.path.isdir(IMG) else []))
            changed = not git('diff', '--cached', '--quiet')[0]
            if changed:
                what = re.sub(r'\s+', ' ', data.get('summary') or '').strip()[:200] or f'Homework {nn.lstrip("0")}: edited'
                if not git('commit', '-q', '-m', what, '-m', MARK)[0]: return self.send({'error': 'The page was written but could not be recorded in the history. Tell Claude.'})
            up = push() if (changed or waiting()) else True
            return self.send({'ok': True, 'changed': changed, 'uploaded': bool(up), 'warnings': warns, **({'merged': merged} if merged else {})})
        # a figure: keep the name readable, never overwrite, shrink big photos
        name = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(data.get('name') or 'figure')[0].lower()).strip('-')[:40] or 'figure'
        ext = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif', 'image/svg+xml': 'svg', 'image/webp': 'webp'}.get(data.get('type'))
        if not ext: return self.send({'error': 'That file is not a picture (use PNG, JPEG, GIF, SVG or WebP).'}, code=400)
        os.makedirs(IMG, exist_ok=True)
        fn, i = f'hw{nn}-{name}.{ext}', 1
        while os.path.exists(os.path.join(IMG, fn)): i += 1; fn = f'hw{nn}-{name}-{i}.{ext}'
        open(os.path.join(IMG, fn), 'wb').write(base64.b64decode(data['data']))
        if ext in ('png', 'jpg'):   # shrink big photos (never enlarge a small picture)
            dims = [int(x) for x in re.findall(r'pixel(?:Width|Height): (\d+)', subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', os.path.join(IMG, fn)], capture_output=True, text=True).stdout)]
            if dims and max(dims) > 1800: subprocess.run(['sips', '-Z', '1800', os.path.join(IMG, fn)], capture_output=True)
        os.makedirs(os.path.join(SITE, 'img'), exist_ok=True)
        shutil.copy(os.path.join(IMG, fn), os.path.join(SITE, 'img', fn))
        return self.send({'ok': True, 'src': 'img/' + fn})

if __name__ == '__main__':
    pull(force=True)
    if waiting(): push()
    print(build().strip())
    print(f'\nThe Physics 1 book, with the Edit switch: http://localhost:{PORT}/\n(Leave this window open while you edit. Close it to stop.)')
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
