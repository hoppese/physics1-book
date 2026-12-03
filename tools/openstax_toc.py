"""homework/tools/openstax_toc.py: section number -> URL slug and title for OpenStax University Physics Volume 1
(homework/tools/openstax_toc.json). Only the table of contents is read, never the text: OpenStax's terms forbid feeding
its books to generative AI, so the pages link or embed OpenStax's own pages instead of copying them."""
import json, os, re, html, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
BOOK, SLUG = 'd50f6e32-0fda-46ef-a362-9bd36ca7c97d', 'university-physics-volume-1'
UA = {'User-Agent': 'Mozilla/5.0 (course site link map)'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
rel = json.loads(get('https://openstax.org/rex/release.json'))
ver = rel['books'][BOOK]['defaultVersion']
tree = json.loads(get(f'https://openstax.org{rel["archiveUrl"]}/contents/{BOOK}@{ver}.json'))['tree']
assert 'University Physics' in tree['title'], tree['title']
sections = {}
def walk(node):
    for ch in node.get('contents', []):
        if 'contents' in ch: walk(ch); continue
        t = html.unescape(re.sub(r'<[^>]+>', ' ', ch['title'])).split()
        if t and re.fullmatch(r'\d+\.\d+', t[0]): sections[t[0]] = dict(slug=ch['slug'], title=' '.join(t[1:]))
walk(tree)
json.dump({'book': SLUG, 'sections': sections}, open(os.path.join(HERE, 'openstax_toc.json'), 'w'), indent=1)
print(tree['title'], len(sections), 'sections')
