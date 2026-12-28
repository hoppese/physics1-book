"""python3 tests/test_videolist.py: video-list.json is public and may hold only ids, times and YouTube ids; notices.json only short corrections, no answer; every video place on the pages keeps its lasting id.
The same file in physics1-book, physics2-book and astro-book."""
import copy, json, os, sys
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'src')]
import videospaces as V

j = json.load(open(os.path.join(ROOT, 'video-list.json'), encoding='utf8'))
assert V.wrong(j) == [], V.wrong(j)
now = '2027-01-15T14:05Z'
good = {'v': 1, 'updated': now, 'videos': {'p1-b03-1': {'yt': 'dQw4w9WgXcQ', 'stops': [[61.5, 'stop'], [92, 'rest']], 'updated': now}}}
assert V.wrong(good) == [] and json.loads(V.dump(good)) == good and json.loads(V.dump({**good, 'videos': {}}))['videos'] == {}
def bad(change):
    x = copy.deepcopy(good); change(x, x['videos']['p1-b03-1']); assert V.wrong(x), x
bad(lambda x, e: x.update(title='Free fall'))                       # words of any kind
bad(lambda x, e: e.update(title='Free fall'))
bad(lambda x, e: e.update(answer='9.8 m/s'))
bad(lambda x, e: e['stops'].append([5, 'stop', 'the answer is 3 s']))
bad(lambda x, e: e['stops'].append([5, 'How long does it fall?']))
bad(lambda x, e: e['stops'].append(['5', 'stop'])); bad(lambda x, e: e['stops'].append([-1, 'stop'])); bad(lambda x, e: e['stops'].append([True, 'stop']))
bad(lambda x, e: e.update(yt='https://youtu.be/dQw4w9WgXcQ')); bad(lambda x, e: e.update(updated='last week')); bad(lambda x, e: x['videos'].update({'Free fall': e}))
two = copy.deepcopy(good); two['videos']['p1-b03-1']['book'] = 'AAAAAAAAAAA'; assert V.wrong(two) == [], 'the version for the book'
bad(lambda x, e: e.update(book='the other one')); bad(lambda x, e: e.update(book=None))
bad(lambda x, e: e.pop('stops')); bad(lambda x, e: x.update(v=2))

n = json.load(open(os.path.join(ROOT, 'notices.json'), encoding='utf8')); assert V.wrong_notices(n) == [], V.wrong_notices(n)
note = lambda **x: {'v': 1, 'updated': now, 'notices': {'p1-ac17-1': {'page': 'p1-ac17', 'q': 'cart', 'kind': 'correction', 'date': '2027-02-03', 'text': 'Read “4 kg” as “5 kg”.', **x}}}
assert V.wrong_notices(note()) == [] and V.wrong_notices(note(kind='not-counted', text='')) == [] and json.loads(V.dump(note(), 'notices')) == note()
for x in ({'text': ''}, {'text': 'x' * 241}, {'text': '<b>Read</b>'}, {'text': 'The right answer is 3 N.'}, {'text': 'Answer: B'}, {'kind': 'regrade'}, {'q': 'a b'}, {'date': 'Feb 3'}, {'kind': 'not-counted', 'q': None}, {'key': 'B'}): assert V.wrong_notices(note(**x)), x

s = V.Spaces(ROOT); assert not s.said, ('video-spaces.json is behind the pages: python3 build.py', s.said)
for page, path in V.sources(ROOT):
    t = [V.clean(t) for _, t in V.TAG.findall(open(path, encoding='utf8').read())]
    assert len(set(t)) == len(t), f'{path}: two video places with one title'
for i in j['videos']: assert i in s.spaces and not s.spaces[i].get('gone'), f'{i}: in the list, but no page has this place'

# ids last: a title reworded, a video moved to another page, one taken away and another put in its place
was = {'c-b03-1': {'page': '03', 'title': 'A'}, 'c-b03-2': {'page': '03', 'title': 'B'}, 'c-b05-1': {'page': '05', 'title': 'C'}}
ids = lambda now: {t: i for i, x in V.reconcile(was, now, 'c')[0].items() if not x.get('gone') for t in [x['title']]}
assert ids([('03', 'A'), ('03', 'B new words'), ('05', 'C')]) == {'A': 'c-b03-1', 'B new words': 'c-b03-2', 'C': 'c-b05-1'}
assert ids([('03', 'B'), ('03', 'A'), ('07', 'C')]) == {'A': 'c-b03-1', 'B': 'c-b03-2', 'C': 'c-b05-1'}
two = V.reconcile(was, [('03', 'X'), ('03', 'Y'), ('05', 'C')], 'c')[0]        # both reworded at once: nobody can say which is which, so never a wrong video
assert two['c-b03-1']['gone'] and {two[i]['title'] for i in ('c-b03-3', 'c-b03-4')} == {'X', 'Y'}
gone = V.reconcile(was, [('03', 'A'), ('05', 'C')], 'c')[0]; assert gone['c-b03-2']['gone']
assert V.reconcile(gone, [('03', 'A'), ('03', 'New'), ('05', 'C')], 'c')[0]['c-b03-3']['title'] == 'New'      # an old id is never given to another video
assert V.reconcile(gone, [('03', 'A'), ('03', 'B'), ('05', 'C')], 'c')[0]['c-b03-2'] == {'page': '03', 'title': 'B'}      # and comes back with its own
print(f'video list: ok ({len(s.ids)} places, {len(j["videos"])} with a video)')
