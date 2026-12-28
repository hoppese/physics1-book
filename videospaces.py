"""videospaces.py: a name for every video's place on the pages, one that never changes when the title is reworded or the video moves to another page.
The same file in physics1-book, physics2-book, astro-book and intro-physics-i/afterclass: change one, copy it to the others (test/videolist.test.mjs there compares them).

A page marks a place with <!--VIDEO:todo|Title-->. video-spaces.json (beside the pages) keeps {"spaces": {"p1-b03-2": {"page": "03", "title": "..."}}}. Every build
compares the two (reconcile) and writes the file again if something moved:
  the same title on the same page       the same id
  the same title on another page        the video moved: the same id
  one title gone and one new on a page  the title was reworded: the same id
  anything else                         a new id; the old one is kept as "gone" and never given to another video
video-list.json, beside it, says which of the places have their video, and where a Bridge stops it (written by intro-physics-i/afterclass/video_list.py):
  {"v": 1, "updated": "2027-01-15T14:05Z", "videos": {"p1-b03-2": {"yt": "YouTube's id", "book": "another id", "stops": [[61.5, "question id"], ...], "updated": "..."}}}
"book" is there only for a video with a question slide: the version without it, which the book shows; without "book" the book shows the same video as the Bridge.
It is public and holds nothing else. The Bridges in Moodle and the book's pages read it when they open (video-list.js; engine/videolist.js)."""
import html, json, os, re

TAG = re.compile(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->')
SETH = re.compile(r'\s*\(Seth\b[^()]*\)\s*$')
ABOUT = 'Written by the build (videospaces.py), never by hand: the lasting id of every video place, whatever its title says today.'
SLOT = 'YT0YT0YT0YT'                                                      # where a template of video-list.js gets the YouTube id
def clean(title): return SETH.sub('', html.unescape(re.sub(r'<[^>]+>', '', title))).strip()

def sources(book):
    """[(page name, path)]: pages/NN.html of the physics books, and their optional pages (pages/optional-*.html); pages/bridge/s1-NN.html and pages/book/*.html of the astronomy book."""
    p = os.path.join(book, 'pages'); out = []
    ls = lambda d, pat: sorted(f for f in (os.listdir(d) if os.path.isdir(d) else []) if re.fullmatch(pat, f))
    if os.path.isdir(os.path.join(p, 'bridge')):
        out = [(f[:-5], os.path.join(p, 'bridge', f)) for f in ls(os.path.join(p, 'bridge'), r's\d-\d\d\.html')]
        return out + [('book/' + f[:-5], os.path.join(p, 'book', f)) for f in ls(os.path.join(p, 'book'), r'[\w-]+\.html')]
    return [(f[:-5], os.path.join(p, f)) for f in ls(p, r'\d\d[b-z]?\.html|optional-[\w-]+\.html')]      # (29b.html: a class put in between 29 and 30)

def reconcile(was, now, course):
    """was: {id: {page, title, gone?}}; now: [(page, title)] in page order. -> (the new {id: ...}, what happened, in words). Pure."""
    left, new, out, said = {i: dict(s) for i, s in was.items()}, [], {}, []
    def take(i, page, title): left.pop(i); out[i] = {'page': page, 'title': title}
    for page, title in now:                                               # nothing changed
        i = next((i for i, s in left.items() if (s['page'], s['title']) == (page, title)), None)
        if i: take(i, page, title)
        else: new.append((page, title))
    for page, title in list(new):                                         # the video moved
        hit = [i for i, s in left.items() if s['title'] == title and not s.get('gone')]
        if len(hit) == 1 and sum(t == title for _, t in new) == 1:
            said.append(f'{hit[0]}: moved from page {left[hit[0]]["page"]} to {page}'); take(hit[0], page, title); new.remove((page, title))
    for page in dict.fromkeys(p for p, _ in new):                         # its title was reworded
        hit, fresh = [i for i, s in left.items() if s['page'] == page and not s.get('gone')], [t for p, t in new if p == page]
        if len(hit) == len(fresh) == 1:
            said.append(f'{hit[0]}: “{left[hit[0]]["title"]}” is now “{fresh[0]}”'); take(hit[0], page, fresh[0]); new.remove((page, fresh[0]))
    top = {}
    for i in was:
        m = re.fullmatch(r'(.+)-(\d+)', i); top[m[1]] = max(top.get(m[1], 0), int(m[2]))
    for page, title in new:
        stem = f'{course}-' + ('b' + page if re.fullmatch(r'\d\d[b-z]?', page) else page.replace('/', '-')); top[stem] = top.get(stem, 0) + 1
        i = f'{stem}-{top[stem]}'; out[i] = {'page': page, 'title': title}; said.append(f'{i}: new, “{title}” on page {page}')
    for i, s in left.items():
        if not s.get('gone'): said.append(f'{i}: no page has “{s["title"]}” any more')
        out[i] = {**s, 'gone': True}
    return dict(sorted(out.items())), said

def read(path, default):
    return json.load(open(path, encoding='utf8')) if os.path.exists(path) else default

class Spaces:
    def __init__(self, book, course=None, write=False):
        self.book = book; self.file = os.path.join(book, 'video-spaces.json'); self.list_file = os.path.join(book, 'video-list.json')
        old = read(self.file, {}); self.course = course or old.get('course') or 'x'
        now = [(page, clean(t)) for page, path in sources(book) for _, t in TAG.findall(open(path, encoding='utf8').read())]
        self.spaces, self.said = reconcile(old.get('spaces', {}), now, self.course)
        self.ids = {}
        for i, s in self.spaces.items():
            if not s.get('gone'): self.ids.setdefault((s['page'], s['title']), i)
        if write and (self.said or not old):
            t = json.dumps({'_about': ABOUT, 'course': self.course, 'spaces': self.spaces}, indent=1, ensure_ascii=False)
            tmp = self.file + '.tmp'; open(tmp, 'w', encoding='utf8').write(re.sub(r'\{\n\s+("page"[^{}]*?)\n\s+\}', lambda m: '{' + re.sub(r'\s*\n\s*', ' ', m[1]) + '}', t) + '\n'); os.replace(tmp, self.file)
        self.videos = read(self.list_file, {}).get('videos', {})
    def id(self, page, title): return self.ids.get((page, clean(title)))
    def video(self, page, title):
        """{'yt', 'stops'} if this place has its video, else None."""
        return self.videos.get(self.id(page, title) or '')

def wrap(space, title, todo, card, baked=None, more=''):
    """A video's place on a built page: as it is without a video, and (in a template, so nothing of it is live) the card to show once there is one.
    baked: what the list said at this build, for a page that cannot reach it. The wrapper has no box of its own, so the layout is as without it."""
    if not space: return todo
    b = f' data-built="{html.escape(json.dumps(baked))}"' if baked else ''
    return (f'<div class="vspace" style="display:contents" data-space="{space}" data-title="{html.escape(title)}"{b}>{todo}'
            f'<template class="vs-card">{card(SLOT)}</template>{more}</div>')

YT, SPACE, ITEM, WHEN = r'[\w-]{11}', r'[a-z0-9-]{1,40}', r'[\w-]{1,40}', r'\d{4}-\d\d-\d\dT\d\d:\d\dZ'
def wrong(j):
    """What in a video list does not belong there, in words ([]: nothing). It is public: ids, times and YouTube ids, never a word of a question or an answer."""
    is_ = lambda pat, x: isinstance(x, str) and re.fullmatch(pat, x)
    if not isinstance(j, dict) or set(j) != {'v', 'updated', 'videos'} or j['v'] != 1 or not is_(WHEN, j['updated']) or not isinstance(j['videos'], dict): return ['it must be {"v": 1, "updated": time, "videos": {...}} and nothing else']
    out = []
    for i, e in j['videos'].items():
        if not is_(SPACE, i): out.append(f'{i!r} is not the id of a video place')
        if not isinstance(e, dict) or set(e) - {'book'} != {'yt', 'stops', 'updated'}: out.append(f'{i}: it must have yt, stops and updated (and book, if the book has its own version), and nothing else'); continue
        if not is_(YT, e['yt']): out.append(f'{i}: yt is not a YouTube id')
        if 'book' in e and not is_(YT, e['book']): out.append(f'{i}: book is not a YouTube id')
        if not is_(WHEN, e['updated']): out.append(f'{i}: updated is not a time')
        if not isinstance(e['stops'], list): out.append(f'{i}: stops is not a list'); continue
        for s in e['stops']:
            if not (isinstance(s, list) and len(s) == 2 and type(s[0]) in (int, float) and 0 <= s[0] < 36000 and is_(ITEM, s[1])): out.append(f'{i}: a stop is [seconds, question id], not {s!r}')
    return out

KINDS, LONGEST = ('correction', 'not-counted'), 240
def wrong_notices(j):
    """The same for notices.json, the corrections that students see in red (intro-physics-i/afterclass/notices.py writes it): plain words, short, never an answer."""
    is_ = lambda pat, x: isinstance(x, str) and re.fullmatch(pat, x)
    if not isinstance(j, dict) or set(j) != {'v', 'updated', 'notices'} or j['v'] != 1 or not is_(WHEN, j['updated']) or not isinstance(j['notices'], dict): return ['it must be {"v": 1, "updated": time, "notices": {...}} and nothing else']
    out = []
    for i, n in j['notices'].items():
        if not isinstance(n, dict) or set(n) != {'page', 'q', 'kind', 'date', 'text'}: out.append(f'{i}: it must have page, q, kind, date and text, and nothing else'); continue
        if not is_(SPACE, i) or not is_(ITEM, n['page']) or not (n['q'] is None or is_(ITEM, n['q'])) or n['kind'] not in KINDS or not is_(r'\d{4}-\d\d-\d\d', n['date']): out.append(f'{i}: a wrong id, page, question, kind or date')
        t = n['text']
        if not isinstance(t, str) or len(t) > LONGEST or re.search(r'[<>\n]', t) or (not t.strip() and n['kind'] == 'correction') or (n['kind'] == 'not-counted' and n['q'] is None): out.append(f'{i}: plain words, at most {LONGEST} letters'); continue
        if re.search(r'\b(answer|solution|correct (choice|option)|right (choice|option))s?\b[^.]{0,20}(\bis\b|\bare\b|:|=)', t, re.I): out.append(f'{i}: it seems to give an answer away, and everyone can read this file')
    return out
def dump(j, key='videos'):
    """The list as a file: one line for each video, so a change is one line in the history."""
    v = ',\n'.join(f'  {json.dumps(i)}: {json.dumps(e, ensure_ascii=False)}' for i, e in sorted(j[key].items()))
    return f'{{"v": 1, "updated": {json.dumps(j["updated"])}, "{key}": {{' + (f'\n{v}\n' if v else '') + '}}\n'
