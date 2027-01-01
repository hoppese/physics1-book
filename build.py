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
The front of the book (index.html, the contents by unit), its index (book-index.html), the Contents / search / Index strip on
every page and what the search reads (search.json) are made here too, by bookfind.py; index-terms.json adds and removes index
entries. In the book a video is always the FULL video, played straight through; only the graded Bridges in Moodle stop one for
questions. The written homework is graded, so the book page only says where it is (WRITTEN_IN_BOOK).
The schedule (tools/course.json) is read from the Spring 2027 course map (course-map/course-map-spring-27.html).
"""
import hashlib, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import videospaces         # the lasting ids of the video places, and which have their video
import glossary            # important terms are clickable for a short definition (glossary.json)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'site')
SIMS = 'https://hoppese.github.io/Intro-physics-sims/'
DAYS = json.load(open(os.path.join(HERE, 'tools', 'course.json'), encoding='utf8'))
def class_ids(days):
    """The classes' numbers: their places in the list, except that one with "inserted": true (put in later) takes the
    number of the class before it and a letter: 29, '29b', 30 (schedule/classes.py in the course repository: the same)."""
    out, n, x = [], 0, 'a'
    for d in days:
        if d.get('inserted'): x = chr(ord(x) + 1); out.append(f'{n}{x}')
        else: n += 1; x = 'a'; out.append(n)
    return out
IDS = class_ids(DAYS)
def at(k): return IDS.index(k)                       # class k's place in the list, from 0
def nn(k): return f'{k:02d}' if isinstance(k, int) else str(k).zfill(3)          # in file names: '07', '29b'
def cid(s): s = str(s).lstrip('0'); return int(s) if s.isdigit() else s          # '07' -> 7, '29b' -> '29b'
TOC = json.load(open(os.path.join(HERE, 'tools', 'openstax_toc.json'), encoding='utf8'))
MOODLE = json.load(open(os.path.join(HERE, 'moodle_links.json'))) if os.path.exists(os.path.join(HERE, 'moodle_links.json')) else {}
SIMNAME = {'motion-diagram': 'Motion Diagram', 'motion-lab': 'Motion Bench', 'drop-and-toss': 'Drop and Toss', 'forces-lab': 'Forces Bench',
           'energy-track': 'Energy Track', 'momentum-lab': 'Momentum Bench', 'circular-motion': 'Circular Motion', 'relative-velocity': 'Relative Velocity',
           'center-of-mass': 'Center of Mass', 'universal-gravitation': 'Universal Gravitation', 'kinetic-theory-speeds': 'Kinetic Theory: Molecular Speeds', 'math-practice': 'Math Practice',
           'drills/components': 'Streak drill: components of a vector', 'drills/circular': 'Streak drill: directions in circular motion',
           'drills/forces': 'Streak drill: which way does it point?', 'drills/whichidea': 'Streak drill: which idea?'}
# natural size of each sim's card (width, height in CSS px), measured 2026-11-30; the page then fits the frame to the
# sim's live size whenever it can read it (same site), so these only matter for the first paint and for local previews
SIZE = {'motion-lab': (920, 668), 'drop-and-toss': (700, 900), 'relative-velocity': (700, 900), 'center-of-mass': (700, 900), 'universal-gravitation': (700, 900), 'kinetic-theory-speeds': (700, 900), 'forces-lab': (920, 820),
        'energy-track': (920, 700), 'momentum-lab': (920, 700), 'circular-motion': (920, 700), 'drills/components': (780, 1180), 'drills/circular': (780, 1090), 'drills/forces': (780, 1120), 'drills/whichidea': (780, 800)}
# each embedded sim: the height its card needs at a given frame width, as rows (frame width or wider, height), widest
# first; the last row (0) is for anything narrower. Measured 2026-12-15 by opening every embed as its own page at 900,
# 760, 600 and 390 px wide in a short window (the height the sim cannot shrink below). The page picks the row for the
# width the frame really has (JS, bucket). Measured again 2026-12-22: from about 700 px the labs keep their controls
# beside the picture, so the 700 row (a tablet) is much shorter than before. The small sims (gravitation, center of mass,
# kinetic theory, boat and river) already do so from 660 px. In a frame taller than it needs, a lab makes its picture taller. A new or changed embed falls back to SIZE until it is measured.
# Measured again 2026-12-22 for the staged embeds (stage=N: only the controls the class has reached, so the narrow rows,
# where the controls are under the picture, are shorter; Intro-physics-sims/docs/STAGED-CONTROLS.md).
FIT = {"center-of-mass?m1=3&x1=2&y1=5&m2=1.5&x2=5&y2=5&m3=2&x3=8&y3=5&hide=1": [[700,391],[660,391],[600,799],[0,799]],
       "center-of-mass?m1=4&x1=1&y1=5&m2=2&x2=6&y2=5&m3=1&x3=9&y3=5&hide=1": [[700,391],[660,391],[600,799],[0,799]],
       "circular-motion?s=banked&road=icy&mass=1200&radius=60&bank=12&speed=15&hide=1": [[900,577],[700,531],[600,904],[0,914]],
       "circular-motion?s=ferris&mass=62&radius=18&speed=3.6&hide=1&stage=2": [[900, 594], [700, 565], [600, 923], [0, 923]],
       "circular-motion?s=ferris&radius=20&speed=3&hide=1": [[900,594],[700,565],[600,1115],[0,1115]],
       "circular-motion?s=flat&road=dry&mass=1200&radius=45&speed=15&hide=1&stage=2": [[900, 577], [700, 548], [600, 895], [0, 897]],
       "circular-motion?s=orbit&height=1000&hide=1": [[900,594],[700,548],[600,1075],[0,1075]],
       "circular-motion?s=orbit&height=400&hide=1": [[900,594],[700,548],[600,1075],[0,1075]],
       "circular-motion?s=puck&hide=1&stage=1": [[900, 577], [700, 531], [600, 802], [0, 724]],
       "circular-motion?s=vertical&variant=string&mass=0.5&radius=0.8&bottomspeed=5&hide=1&stage=2": [[900, 577], [700, 548], [600, 897], [0, 903]],
       "drills/circular": [[900,735],[760,944],[600,1018],[0,1347]],
       "drills/components": [[900,746],[760,990],[600,1122],[0,1399]],
       "drills/forces": [[900,771],[760,1005],[600,1158],[0,1405]],
       "drills/whichidea": [[900,799],[760,846],[600,933],[0,1237]],
       "energy-track?track=halfPipe&rider=ice&hide=1": [[900,516],[700,574],[600,935],[0,1047]],
       "energy-track?track=hill&stage=2": [[900, 518], [700, 574], [600, 911], [0, 1034]],
       "energy-track?track=loop&hide=1&stage=2": [[900, 598], [700, 613], [600, 983], [0, 1106]],
       "energy-track?track=loop&loop=circle&radius=4&rider=ice&hide=1": [[900,516],[700,574],[600,983],[0,1106]],
       "energy-track?track=loop&loop=circle&radius=4.5&rider=ball&hide=1": [[900,517],[700,574],[600,983],[0,1121]],
       "energy-track?track=twoHills&graph=x&hide=1&stage=1": [[900, 516], [700, 574], [600, 865], [0, 963]],
       "energy-track?track=valley&hide=1&stage=1": [[900, 516], [700, 574], [600, 865], [0, 978]],
       "energy-track?track=valley&rider=ice": [[900,516],[700,574],[600,970],[0,1066]],
       "energy-track?track=valley&rider=ice&friction=0.12&hide=1": [[900,516],[700,574],[600,962],[0,1074]],
       "energy-track?track=valley&rider=ice&hide=1": [[900,516],[700,574],[600,935],[0,1047]],
       "forces-lab?lab=eyJ2IjoxLCJlIjpbWyJzdXJmYWNlIiwxLC0zLDAsMCw2LDAsMF0sWyJibG9jayIsMiwwLDEsNTAsMS4yLDAuMywwLDAsMCwwLjUsMC40XSxbImJsb2NrIiwzLDAsMS40NSw2MCwwLjQsMC42LDAsMCwwLDAuNSwwLjRdLFsicHVzaCIsNCwyLDEyMTAsOTAsMF1dfQ&hide=1": [[900,773],[700,771],[600,1084],[0,1114]],
       "forces-lab?lab=eyJ2IjoxLCJlIjpbWyJzdXJmYWNlIiwxLC0zLDAsMCw2LDAsMF0sWyJibG9jayIsMiwwLDEsNTAsMS4yLDAuMywwLDAsMCwwLjUsMC40XSxbImJsb2NrIiwzLDAsMS40NSw2MCwwLjQsMC42LDAsMCwwLDAuNSwwLjRdLFsicHVzaCIsNCwyLDEyMTAsOTAsMF1dfQ&hide=1&stage=3": [[900, 773], [700, 771], [600, 1084], [0, 1114]],
       "forces-lab?lab=eyJ2IjoxLCJlIjpbWyJzdXJmYWNlIiwxLC0zLDAsMCwxMSwwLDBdLFsiYmxvY2siLDIsLTEsMC4yLDMsMC41LDAuNCwwLDAsMCwwLjUsMC40XSxbImJsb2NrIiwzLC0wLjUsMC4yLDEuNSwwLjUsMC40LDAsMCwwLDAuNSwwLjRdLFsicHVzaCIsNCwzLDksMTgwLDBdXX0&hide=1&stage=3": [[900, 773], [700, 771], [600, 1084], [0, 1114]],
       "forces-lab?preset=atwood": [[900,773],[700,771],[600,1084],[0,1114]],
       "forces-lab?preset=atwood&hide=1&stage=3": [[900, 773], [700, 771], [600, 1084], [0, 1114]],
       "forces-lab?preset=hanging": [[900,773],[700,756],[600,1005],[0,1005]],
       "forces-lab?preset=hanging&stage=2": [[900, 773], [700, 756], [600, 1005], [0, 991]],
       "forces-lab?preset=harder": [[900,753],[700,741],[600,1003],[0,1008]],
       "forces-lab?preset=harder&stage=3": [[900, 753], [700, 741], [600, 1003], [0, 1008]],
       "forces-lab?preset=incline&hide=1": [[900,773],[700,751],[600,1005],[0,1005]],
       "forces-lab?preset=pair&hide=1": [[900,773],[700,741],[600,1084],[0,1084]],
       "forces-lab?preset=push": [[900,753],[700,741],[600,1003],[0,1008]],
       "forces-lab?preset=push&stage=2": [[900, 753], [700, 741], [600, 1003], [0, 1008]],
       "forces-lab?preset=rampPulley&hide=1&stage=3": [[900, 773], [700, 771], [600, 1084], [0, 1114]],
       "forces-lab?preset=spring": [[900,773],[700,751],[600,1005],[0,1020]],
       "forces-lab?preset=table&hide=1": [[900,773],[700,741],[600,1084],[0,1084]],
       "forces-lab?preset=wall&hide=1": [[900,753],[700,741],[600,985],[0,990]],
       "forces-lab?preset=wall&hide=1&stage=1": [[900, 741], [700, 596], [600, 800], [0, 680]],
       "kinetic-theory-speeds?T=300&M=28&hide=1": [[700,421],[660,421],[600,740],[0,773]],
       "momentum-lab?mode=space&preset=moon&hide=forces": [[900,767],[700,698],[600,1192],[0,1192]],
       "momentum-lab?mode=space&preset=pluto": [[900,767],[700,698],[600,1192],[0,1192]],
       "momentum-lab?mode=space&preset=satellite&bodies=A,5.972e24,0,0,0,0,6371000;B,1200,0,-7000000,8000,0,0": [[900,767],[700,698],[600,1192],[0,1192]],
       "momentum-lab?mode=table&preset=split&hide=1": [[900, 767], [700, 698], [600, 1258], [0, 1258]],
       "rotation-lab?preset=ringDrop&hide=1": [[900, 742], [700, 640], [600, 1216], [0, 1216]],
       "circular-motion?s=puck&hide=1": [[900, 577], [700, 600], [600, 890], [0, 900]],
       "momentum-lab?mode=table&preset=crossing&hide=1&stage=3": [[900, 767], [700, 698], [600, 1227], [0, 1227]],
       "momentum-lab?mode=table&preset=split": [[900,767],[700,698],[600,1295],[0,1258]],
       "momentum-lab?mode=track&preset=chase": [[900,737],[700,698],[600,1167],[0,1150]],
       "momentum-lab?mode=track&preset=chase&hide=1&stage=1": [[900, 737], [700, 698], [600, 1034], [0, 850]],
       "momentum-lab?mode=track&preset=equal&hide=1&stage=2": [[900, 737], [700, 698], [600, 1150], [0, 970]],
       "momentum-lab?mode=track&preset=explosion&hide=1": [[900,737],[700,698],[600,1181],[0,1181]],
       "momentum-lab?mode=track&preset=explosion&hide=1&stage=1": [[900, 737], [700, 698], [600, 1065], [0, 880]],
       "momentum-lab?mode=track&preset=lightHeavy&hide=1&stage=1": [[900, 737], [700, 698], [600, 1034], [0, 850]],
       "momentum-lab?mode=track&preset=sticky&hide=1&stage=2": [[900, 737], [700, 698], [600, 1150], [0, 970]],
       "motion-lab?activity=cars&stage=2": [[900, 601], [700, 620], [600, 996], [0, 1100]],
       "motion-lab?activity=cars&preset=chase": [[900,601],[700,620],[600,1158],[0,1057]],
       "motion-lab?activity=diagram&stage=2": [[900, 601], [700, 620], [600, 928], [0, 1017]],
       "motion-lab?activity=launch&game=cliff&stage=3": [[900, 571], [700, 620], [600, 921], [0, 1057]],
       "motion-lab?activity=launch&game=race&H=42&speed=4&angle=0&stage=3": [[900, 571], [700, 620], [600, 938], [0, 1075]],
       "motion-lab?activity=launch&game=target": [[900,571],[700,620],[600,1101],[0,1062]],
       "motion-lab?activity=match&task=drive&target=stand-walk&drive=v&stage=1": [[900, 679], [700, 705], [600, 1127], [0, 1031]],
       "motion-lab?activity=match&task=drive&target=turn-v&drive=a&stage=2&lever=stay": [[900, 663], [700, 735], [600, 1163], [0, 1117]],
       "motion-lab?activity=match&task=sketch&target=there-back&sketch=v&stage=1": [[900, 601], [700, 620], [600, 854], [0, 870]],
       "motion-lab?activity=match&task=sketch&target=turn-x&sketch=v": [[900,601],[700,620],[600,1046],[0,930]],
       "motion-lab?activity=program&build=acceleration&start=0&velocity=0&pieces=4.8:1,2.4:1,1.2:1,0.6:1,0.3:1,0:2": [[900,601],[700,620],[600,1330],[0,1294]],
       "motion-lab?activity=program&build=acceleration&start=0&velocity=0&pieces=4:1,0:4": [[900,601],[700,620],[600,1133],[0,1033]],
       "motion-lab?activity=toss&game=free": [[900,601],[700,620],[600,1079],[0,1011]],
       "motion-lab?activity=toss&game=meet&stage=3": [[900, 601], [700, 620], [600, 987], [0, 1081]],
       "motion-lab?activity=toss&game=shelf": [[900,601],[700,620],[600,1111],[0,1043]],
       "motion-lab?activity=toss&game=shelf&stage=2": [[900, 601], [700, 620], [600, 924], [0, 1018]],
       "relative-velocity?vBoat=4&angBoat=90&vRiver=0&width=80": [[700,469],[660,469],[600,955],[0,988]],
       "relative-velocity?vBoat=4&angBoat=90&vRiver=1.5&width=80&hide=1": [[700,469],[660,469],[600,955],[0,988]],
       "relative-velocity?vBoat=5&angBoat=90&vRiver=2&width=60&hide=1": [[700,469],[660,469],[600,955],[0,988]],
       "universal-gravitation": [[700,437],[660,437],[600,796],[0,828]],
       "universal-gravitation?M1=6&M2=1&r=0.9&hide=1": [[700,437],[660,437],[600,795],[0,828]],
       "forces-lab?preset=wallPush&hide=1&stage=1": [[900, 741], [700, 596], [600, 800], [0, 680]]}
WD = {'Mon': 'Monday', 'Wed': 'Wednesday', 'Fri': 'Friday'}
OSBOOK = 'https://openstax.org/details/books/university-physics-volume-1'
esc = html.escape

def osurl(sec):
    e = TOC['sections'].get(sec)
    return (f'https://openstax.org/books/{TOC["book"]}/pages/{e["slug"]}', e['title']) if e else (OSBOOK, '')

def sim(slug, q=''):
    """The frame is the sim and nothing else: the sims carry their own name and full-size link (Seth, 2026-12-15), so
    only the drills, which have neither, keep a title bar. data-fit lists (frame width, height the sim needs at that
    width or wider), widest first; the page picks the row for the width the frame really has."""
    u = SIMS + slug + '/' + q
    name = SIMNAME.get(slug, slug)
    fit = FIT.get(slug + q) or [list(SIZE.get(slug, (920, 700)))]
    if isinstance(fit[0], int): fit = [list(fit)]
    head = (f'<div class="card-head"><b>{esc(name)}</b><span class="sp"></span><a href="{esc(u)}" target="_blank" rel="noopener">Open full size ↗</a></div>'
            if slug.startswith('drills/') else '')
    return (f'<figure class="card sim" data-src="{esc(u)}" data-title="{esc(name)}" data-fit="{esc(json.dumps(fit, separators=(",", ":")))}" style="--w:{918 if len(fit) > 1 and fit[0][0] >= 900 else fit[0][0]}px;--h:{fit[0][1]}px">'
            f'{head}<div class="slot"><button type="button" class="load">Load {esc(name)}</button></div></figure>')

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
<script>window.MathJax={{tex:{{inlineMath:[['\\\\(','\\\\)']]}},options:{{menuOptions:{{settings:{{inTabOrder:false}}}}}},startup:{{pageReady:function(){{return MathJax.startup.defaultPageReady().then(function(){{if(!window.ResizeObserver)return;var o=new ResizeObserver(function(l){{l.forEach(function(e){{var c=e.target;if(c.scrollWidth>c.clientWidth+1)c.setAttribute('tabindex','0');else c.removeAttribute('tabindex')}})}});document.querySelectorAll('mjx-container[display="true"],mjx-container.m-wide').forEach(function(c){{o.observe(c)}})}})}}}}}};</script><script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>
</head><body>'''
# equations not yet set are small gray bars, never raw code (mathwait.js; the doubled braces are for HEAD.format)
HEAD = HEAD.replace('<script>window.MathJax', '<script>' + re.sub(r'^/\*.*?\*/\n', '', open(os.path.join(HERE, 'mathwait.js'), encoding='utf8').read(), flags=re.S).replace('{', '{{').replace('}', '}}') + '</script><script>window.MathJax', 1)

# a number and its unit stay on one line (unitjoin.js)
HEAD = HEAD.replace('</head>', '<script>' + re.sub(r'^/\*.*?\*/\n', '', open(os.path.join(HERE, 'unitjoin.js'), encoding='utf8').read(), flags=re.S).replace('{', '{{').replace('}', '}}') + '</script></head>', 1)

# The Weekly Sprint (the course's weekly timed game for extra credit; the leaderboard service is "the board"). Every
# Physics 1 sprint, with the line students see on sprints.html. The ids and titles follow the board's drill list
# (intro-physics-i/board/src/drills.js; the astronomy drills there are left out). play: the public page; a drill's timed
# sprint runs inside the drill in Moodle, so its public page is the same questions for practice (None: not public).
BOARD = 'https://board.sethhopper.com'
SPRINTS = [
    ('components', 'Components of a vector', 'Split a vector into its x and y parts.', SIMS + 'drills/components/'),
    ('circular', 'Directions in circular motion', 'Which way the velocity, acceleration and net force point on a circle.', SIMS + 'drills/circular/'),
    ('forces', 'Which way does the force point?', 'Point each force on a free-body diagram the right way.', SIMS + 'drills/forces/'),
    ('whichidea', 'Which idea?', 'Pick the idea that answers a situation most directly. No calculating.', SIMS + 'drills/whichidea/'),
    ('motiongraphs', 'Motion graphs', 'Draw position, velocity and acceleration graphs for a motion.', None),
    ('motion-lab', 'Motion Bench: match the graph', 'Drive the cart so its graph matches the target.', SIMS + 'motion-lab/?sprint=1'),
]
# This week's sprint, filled in by the page from the board's public answer (GET /api/now). Hidden when there is no
# sprint this week or the board cannot be reached; it takes no space while hidden. On a local preview, ?board=http://
# localhost:PORT asks a local board instead. Bridges: the banner (#sprint-banner); sprints.html: marks this week's row.
SPRINT_JS = """<script>
(function () {
  var B = %s, PLAY = %s;
  try { var q = new URLSearchParams(location.search).get('board');
    if (q && /^(localhost|127\\.0\\.0\\.1)$/.test(location.hostname) && /^http:\\/\\/(localhost|127\\.0\\.0\\.1)(:\\d+)?$/.test(q)) B = q; } catch (e) {}
  var banner = document.getElementById('sprint-banner'), rows = document.querySelectorAll('[data-sprint]');
  if (!banner && !rows.length) return;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function closes(iso) {
    var d = new Date(iso), f = function (o) { return new Intl.DateTimeFormat('en-US', Object.assign({ timeZone: 'America/New_York' }, o)).format(d); };
    var h = +f({ hour: 'numeric', hour12: false }) %% 24, m = +f({ minute: 'numeric' });
    return f({ weekday: 'long' }) + ' ' + (h %% 12 || 12) + (m ? ':' + (m < 10 ? '0' : '') + m : '') + (h < 12 ? ' a.m.' : ' p.m.');
  }
  var ctl = window.AbortController ? new AbortController() : null;
  setTimeout(function () { if (ctl) ctl.abort(); }, 4000);
  fetch(B + '/api/now', ctl ? { signal: ctl.signal } : {}).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
    if (!d || !d.event || !(d.open || d.practice) || !d.event.title) return;
    var e = d.event, open = !!d.open, when = open && e.closes ? 'closes ' + closes(e.closes) : '';
    if (banner) {
      var play = PLAY[e.drill];
      banner.innerHTML = '<span>This week\u2019s Weekly Sprint: <b>' + esc(e.title) + '</b>' + (open ? (when ? ' · ' + when : '') : ' closed. Practice it any time') + (open && when ? '' : '.') + '</span> ' +
        (play ? '<a href="' + esc(play) + '" target="_blank" rel="noopener">Play</a>' : '<span class="sb-m">Play it in Moodle</span>') + ' <a href="sprints.html">All sprints</a>';
      banner.hidden = false;
    }
    rows.forEach(function (row) {
      if (row.getAttribute('data-sprint') !== e.drill) return;
      row.classList.add('now');
      var t = row.querySelector('.when'); if (t) t.textContent = open ? 'This week' + (when ? ' · ' + when : '') : 'This week · closed';
    });
  }).catch(function () {});
})();
</script>""" % (json.dumps(BOARD), json.dumps({d: u for d, t, x, u in SPRINTS if u and d == 'motion-lab'} | {k[7:]: v for k, v in MOODLE.items() if k.startswith('sprint-')}))

JS = '''<script>
// "More" on a point in a know box: opens as an overlay that closes with the button, Escape or a click outside
// (Seth, 2026-12-15). Without this script it is an ordinary fold that opens in place.
document.addEventListener('click', (e) => {
  const sm = e.target.closest('details.more > summary'); if (!sm) return;
  e.preventDefault();
  const d = sm.parentElement, li = d.closest('li'), head = li && li.querySelector('b');
  let dlg = d._dlg;
  if (!dlg) {
    dlg = d._dlg = document.createElement('dialog'); dlg.className = 'more-dlg';
    const title = head ? head.textContent.replace(/[:.,]\s*$/, '') : 'More';
    dlg.innerHTML = '<form method="dialog"><button class="more-x" aria-label="Close">×</button></form><h3></h3><div class="more-body"></div>';
    dlg.querySelector('h3').innerHTML = head ? head.innerHTML.replace(/[:.,]\s*$/, '') : title;   // (with its math: t² stays t²)
    dlg.setAttribute('aria-label', title);
    const body = dlg.querySelector('.more-body'); [...d.children].forEach((c) => { if (c !== sm) body.appendChild(c); });
    dlg.addEventListener('click', (ev) => { if (ev.target === dlg) dlg.close(); });
    document.body.appendChild(dlg);
  }
  dlg.showModal();
});
// Written homework: the problems are cards; a click opens that problem under the cards, another click closes it.
document.querySelectorAll('.written').forEach((w) => {
  w.classList.add('js');
  w.addEventListener('click', (e) => {
    const c = e.target.closest('.wcard'); if (!c) return;
    const was = c.getAttribute('aria-expanded') === 'true';
    w.querySelectorAll('.wcard').forEach((x) => x.setAttribute('aria-expanded', 'false'));
    w.querySelectorAll('.wprob').forEach((x) => x.classList.remove('open'));
    if (was) return;
    c.setAttribute('aria-expanded', 'true');
    const a = w.querySelector('#wp-' + c.dataset.p); a.classList.add('open');
    const r = a.getBoundingClientRect(); if (r.top > innerHeight * 0.7) a.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  });
});
document.addEventListener('click', (e) => {
  const b = e.target.closest('button.load'); if (!b) return;
  const f = b.closest('figure.card'); f.querySelector('.slot').innerHTML = `<iframe src="${f.dataset.src}" title="${f.dataset.title || f.querySelector('b').textContent}" allowfullscreen></iframe>`;
  if (f.classList.contains('sim')) fit(f, f.querySelector('iframe'));
});
// a sim's frame height for the width it really has (data-fit: measured heights, widest first); sims rearrange and get
// taller when narrow. A live measurement (fit, same site only) replaces it.
function bucket(f) {
  if (f.dataset.live) return;
  let rows; try { rows = JSON.parse(f.dataset.fit); } catch (e) { return; }
  const w = f.querySelector('.slot').clientWidth; if (!w) return;
  const row = rows.find((r) => w >= r[0] - 1) || rows[rows.length - 1];
  f.style.setProperty('--h', row[1] + 'px');
}
document.querySelectorAll('figure.card.sim').forEach((f) => { bucket(f); try { new ResizeObserver(() => bucket(f)).observe(f); } catch (e) {} });
// size the frame to the sim's own card, so nothing is cut off and there is no grey margin (only possible on the same site)
function fit(fig, ifr) {
  const measure = () => {
    let d; try { d = ifr.contentDocument; } catch (e) { return; } if (!d || !d.body) return;
    const cards = [...d.querySelectorAll('div')].filter((e) => parseFloat(getComputedStyle(e).borderTopLeftRadius) >= 10 && e.getBoundingClientRect().width > 400);
    if (!cards.length) return;
    const r = cards.map((e) => e.getBoundingClientRect()).sort((a, b) => b.width * b.height - a.width * a.height)[0];
    fig.dataset.live = '1'; fig.style.setProperty('--h', Math.ceil(r.bottom + Math.max(r.top, 0)) + 'px');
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
# the draggable separation vector of page 36 (does nothing on a page without <figure data-sepvec>); the Bridges get it too
JS += '\n<script>\n' + open(os.path.join(HERE, 'sepvec.js'), encoding='utf-8').read() + '</script>'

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

DIG = re.compile(r'\s*(Dig deeper|Calculus)\s*[:·]?\s*', re.I)
def dig_layout(body):
    """Each Dig deeper fold (<details class="deeper"><summary>Dig deeper: title</summary><div>…</div></details>) ->
    <div class="dig-pair"><details class="dig">…</details>(the element it follows)</div>. The fold comes first so that on a
    wide screen it floats into the right margin level with the top of that element; on a narrow screen the pair is a
    flex column that shows it after the element (hw.css, "Dig deeper"). After a sim the fold stays after it (a sim can be
    wider than the text and would cover the margin). Several folds in a row share one spot. Run on the built body."""
    tree = _Tree(body)
    def summary(n): return next((k for k in n['kids'] if k['tag'] == 'summary'), None)
    def is_dig(n):
        if n['tag'] != 'details' or not {'deeper', 'calc'} & set((n['attrs'].get('class') or '').split()): return False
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
            calc = 'calc' in (d['attrs'].get('class') or '').split()   # the calculus behind an idea: same place, purple (Seth, 2026-12-15)
            out += (f'<details class="dig{" calc-dig" if calc else ""}"><summary><span class="dig-k">{"Calculus" if calc else "Dig deeper"}</span> <span class="dig-t">{title}</span></summary>'
                    f'<div class="dig-body">{inner}</div></details>')
        after = bool(prev and {'sim', 'sim-pair'} & set((prev['attrs'].get('class') or '').split()))
        a = prev['start'] if prev else digs[0]['start']
        keep = body[prev['start']:prev['end']] if prev else ''
        body = body[:a] + '<div class="dig-pair' + (' after' if after else '') + '">' + (keep + out if after else out + keep) + '</div>' + body[digs[-1]['end']:]
    return body

ZONE = {'back': 'Look back: Practice', 'ahead': 'Look ahead: Prepare', 'memorize': 'Memorize me'}   # Seth, 2026-12-15
def test_name(day):
    """'Test 1: Kinematics' -> 'Test 1' for a test day, else ''."""
    return day['title'].split(':')[0] if day['kind'].startswith('T') else ''

def study_for(k):
    """'Test 1' for a page whose next class is a test, else ''. Such a page is not a Bridge: it is the
    test's study page (Seth, 2026-12-22: nothing due and nothing graded before a test, study material instead)."""
    if k == 'final': return 'the final'      # pages/final.html: after the last class, so in no gap of the calendar (Seth, 2026-12-27)
    return test_name(DAYS[at(k) + 1]) if k in IDS[:-1] else ''

def page_name(k):
    return f'Study for {study_for(k)}' if study_for(k) else f'Bridge {k}'

def when(day): return f'{WD[day["dow"]]}, {day["d"]}'

def study_top(k):
    """The top of a study page (also used by intro-physics-i/afterclass/build.py for the same page with its problems)."""
    if k == 'final': what, day = 'The final exam', f'<b>after the last class, {when(DAYS[-1])}</b>; the date is in the exam schedule'
    else: n = DAYS[at(k) + 1]; what, day = study_for(k), f'{esc(n["title"].split(": ")[-1])}, <b>{when(n)}, in class</b>'
    return ('<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span>'
            f'<h1>Study for {study_for(k)}</h1><dl class="facts"><dt>{what}</dt><dd>{day}</dd>'
            '<dt>Graded?</dt><dd>No. Nothing on this page is due or graded.</dd></dl></div></header>')

def zone_labels(k, d, n, has_ahead):
    """The small line above each zone's heading: says in plain words which class the zone is about, with its date
    (tools/course.json). Practice works on class k (d), Prep gets ready for the next one (n)."""
    if test_name(d): back = f'after {test_name(d)} in class {k}, {when(d)}'
    else: back = f'what we did in class {k}, {when(d)}'
    ahead = f'for class {IDS[at(k) + 1]}, {when(n)}'
    return {'back': back, 'ahead': ahead, 'memorize': 'know these by heart'}

PREFIX = re.compile(r'^\s*(Look back|Look ahead)?\s*:?\s*(Practice|Prepare|Prep|Memorize me)\s*:?\s*', re.I)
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
        rows += (f'<a class="toc-z z-{a}" href="#{a}"><b>{z}</b><span>{topic(t) or "Know these by heart"}</span></a>' if z
                 else f'<a href="#{a}">{t}</a>')
    return f'<nav class="toc"><b class="toc-h">On this page</b>{rows}</nav>'

# "How to write these up" (Seth, 2026-12-29): each set scores its own three writing skills. Their names are not here: the
# set's page (pages/written/NN.html, made in the private course repository from the set's `skills:` line) carries them as
# <ol class="wskills">, with the earlier ones that are still expected (wkept) and all scored so far (wbuilt). The rule is here.
HOW_FRAME = ('<p>A physics problem is two translations: from plain language into math, and then back out. '
             'The sentence at the end is the second one: it shows that you know what your number means.</p>')
HOW_START = '<p>Start each problem from a principle or an equation, and take steps a reader can follow.</p>'
def howto(t, study):
    """The fold for one set, from its made page t. A study page (test practice, not graded) gets the skills without the points."""
    get = lambda c: (re.search(rf'<p class="{c}">(.*?)</p>', t, re.S) or ['', ''])[1].strip()
    three, kept, built = (re.search(r'<ol class="wskills">.*?</ol>', t, re.S) or [''])[0], get('wkept'), get('wbuilt')
    o = '<details class="deeper whow"><summary>How to write these up</summary><div>' + HOW_FRAME
    if study:
        o += ('<p>Test practice is not graded. <b>On the test every writing skill we have built counts:</b> ' + (built or 'the ones named on your written homework') + '.</p>')
        return o + HOW_START + '</div></details>'
    o += ('<p><b>On this set I am looking for:</b></p>' + three if three else '<p>Each set names three writing skills at its top.</p>')
    o += ('<p>Each is worth 1 point, once for the whole set. The first slip is only circled; a second slip of the same kind '
          '(say, two answers without the right unit) costs that point, and later ones cost nothing more.</p>')
    if kept: o += f'<p><b>Still expected:</b> {kept}. I circle a miss, and it costs nothing on this set.</p>'
    o += ('<p>A skill from an earlier set can be one of a later set’s three again. <b>On a test every one of them counts.</b></p>'
          '<p>Each problem is graded on its physics, out of 2 points: 12 points for the six. A problem you honestly try never scores below half a point.</p>')
    return o + HOW_START + '</div></details>'
def written_set(k, nn):
    """<!--WRITTEN:NN--> -> the week's written homework (pages/written/NN.html), the whole set on every Bridge of the
    week, as cards: one column for each class day, a card for each problem (its number, title and points). A click on a
    card opens that problem under the cards; another click closes it, so the set takes little room (Seth, 2026-12-15).
    On Bridge k the columns for classes not yet held are grayed, but their cards still open: a student may start early.
    Without the page's script every problem is shown in full. Problems only: no solutions in this repository.
    A part with data-practice (test practice: no points, not collected) is only on its "Study for Test N" page, and that
    page shows nothing else of the set. An article with data-extra (extra practice: optional, not collected) is the last card of its
    column, without a number (wp-N-x). Two sets can be on one page (Bridges 18 and 27), so every id has the set's number."""
    f = os.path.join(HERE, 'pages', 'written', nn + '.html')
    if not os.path.exists(f): return ''
    t = re.sub(r'^\s*<!--.*?-->', '', open(f, encoding='utf8').read(), flags=re.S).strip()
    m = re.match(r'<div class="written" data-set="(\d+)" data-due="([^"]*)" data-points="(\d+)">', t)
    N, study = m.group(1), bool(study_for(k))
    said = ''.join(re.findall(r'<p class="wset">.*?</p>', t, re.S))   # the values and rules every problem of the set uses
    cols, views, later, about, elsewhere = '', '', [], '', ''
    for b, day, practice, rest in re.findall(r'<div class="wpart" data-bridge="(\d+[b-z]?)" data-day="(\w+)"( data-practice="1")?>(.*?)(?=<div class="wpart"|</div>\s*</div>\s*$)', t, re.S):
        if practice and not study: elsewhere = f' Practice problems for {study_for(cid(b))}, not collected, are on the {page_name(cid(b))} page.'
        if bool(practice) != study: continue
        late = at(cid(b)) > at(k)
        if late: later.append(day)
        head, info = re.search(r'<h4 class="wpart-h">(.*?)\s*<span>(.*?)</span>', rest, re.S).groups()
        pts = info.split('·')[-1].strip()
        notes = ''.join(re.findall(r'<p class="wpart-note">.*?</p>', rest, re.S))
        if study: about, notes = about + notes, ''
        now = not study and at(cid(b)) == at(k)       # the ones for the class just held stand out (Seth, 2026-12-28)
        cols += (f'<div class="wcol{" later" if late else " now" if now else ""}"><p class="wcol-h"><b>{head}</b> <span>{pts}{" · not yet" if late else " · do these now" if now else ""}</span></p>{notes}')
        for body in re.findall(r'<article class="wprob"(?: data-extra="1")?>(.*?)</article>', rest, re.S):
            h = re.search(r'<h4>(?:Problem (\d+)|Extra practice)\.\s*(.*?)\s*<span>(.*?)</span></h4>', body, re.S)
            n, title, pp = h.group(1) or 'x', h.group(2), h.group(3)
            cols += (f'<button type="button" class="wcard" data-p="{N}-{n}" aria-expanded="false" aria-controls="wp-{N}-{n}"><small>{"Extra practice" if n == "x" else f"Problem {n}"}</small><b>{title}</b><span>{pp}</span></button>')
            note = f'<p class="wnote">This one is for after {day}\'s class. You can start it now if you like.</p>' if late else ''
            views += f'<article class="wprob" id="wp-{N}-{n}">{body.strip()}{note}</article>'
        cols += '</div>'
    if study:   # (nothing here is graded: only the three skills, not the points; and why the numbers do not start at 1)
        first = min((int(x) for x in re.findall(r'class="wcard" data-p="\d+-(\d+)"', cols)), default=1)
        before = f' Problems 1 to {first - 1} were the homework you turned in.' if first > 2 else ''
        top = f'<h3 id="written-{N}">Test practice from written homework {N}</h3>{about}<p>Choose a problem to read it.{before}</p>'
    else:
        note = (' The grayed problems are for after ' + ' and '.join(d + "'s" for d in later) + (' class.' if len(later) == 1 else ' classes.') + ' You can start them early.' if later else ' Every problem is open now.')
        top = (f'<h3 id="written-{N}">Written homework {N}</h3><p class="moodle-note">Due <b>{esc(html.unescape(m.group(2)))}</b>, on paper or as a PDF: '
               f'{m.group(3)} points for the whole set: 2 for each problem and 3 for writing skills. Choose a problem to read it.{note}{elsewhere}</p>')
    # where to hand it in: the Bridges fill this block with a QR code or a button that carries the student's name
    hand = '' if study else (f'<div class="handin" data-set="{N}" data-due="{esc(html.unescape(m.group(2)))}" data-scan="{SCAN}"><h4>Hand it in</h4>'
                             f'<p>On paper in class, or as a PDF in Written HW {N} in Moodle. <a href="{SCAN}" target="_blank" rel="noopener">Scan my pages</a></p></div>')
    return f'<div class="written">{top}{said}{howto(t, study)}<div class="wgrid">{cols}</div><div class="wview">{views}</div>{hand}</div>'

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

UNIT = {'kin': 'Kinematics', 'force': 'Forces & Newton’s laws', 'enmo': 'Energy & momentum', 'rot': 'Rotation', 'grav': 'Gravity & orbits'}
SCAN = 'https://hoppese.github.io/physics1-book/scan/'   # the homework scanner (scan/, copied from the private course repository: never edit it here)
WRITTEN_IN_BOOK = False      # True: the week's written homework shows on the book pages too, as it does on the graded Bridges

# the videos that are on YouTube: {"title": {"yt": id}}, written by the recording studio (intro-physics-ii/videos/studio), never by hand
VIDEOS = json.load(open(os.path.join(HERE, 'videos.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, 'videos.json')) else {}
def book_video(vid, title, page=None, spaces=None):
    """A video on a book page: the full video, never one that stops for questions. One still to be recorded is a quiet line
    (video_todo's marked space stays on the graded Bridges, which intro-physics-i builds with these functions).
    The page itself asks which places have their video (video-list.json, video-list.js): publishing one needs no new page."""
    t = re.sub(r'\s*[(]Seth.*?[)]$', '', title)
    if vid != 'todo': return video(vid, t)
    old = (VIDEOS.get(html.unescape(t)) or {}).get('yt'); v = spaces and spaces.video(page, title) or old and {'yt': old}
    return videospaces.wrap(spaces and spaces.id(page, title), html.unescape(t), f'<p class="vid-soon">Video to come: {t}</p>', lambda y: video(y, t), v and {'yt': v.get('book') or v['yt']})

def written_note(k, nn):
    """The public page's one line in place of the set. The Bridges it names are the pages that have the set's marker."""
    on = [cid(f[:-5]) for f in sorted(os.listdir(os.path.join(HERE, 'pages'))) if re.fullmatch(r'\d\d[b-z]?\.html', f)
          and f'<!--WRITTEN:{nn}-->' in open(os.path.join(HERE, 'pages', f), encoding='utf8').read()]
    if study_for(k): return f'<p class="moodle-note" id="written-{int(nn)}">More practice for {study_for(k)}, from written homework {int(nn)} (not collected), is on the same page in Moodle.</p>'
    brs = [str(b) for b in on if not study_for(b)]
    return f'<p class="moodle-note" id="written-{int(nn)}">Written homework {int(nn)} is on Bridges {", ".join(brs[:-1])} and {brs[-1]} in Moodle.</p>'

def part_name(h):
    """How a part of a section (an h3) is named in the contents; '' leaves out the ones every page has."""
    h = re.sub(r'^\d+[.] ', '', h); h = re.sub(r'^Try it [(]not graded[)]:? ?', 'Try it: ', h)
    return '' if h in ('The idea', 'Try it: ', 'Paddy Friday') else h

def main():
    import bookfind
    os.makedirs(OUT, exist_ok=True)
    import shutil; shutil.copy(os.path.join(HERE, 'hw.css'), os.path.join(OUT, 'hw.css'))
    for f in ('find.js', 'find.css', 'video-list.js', 'video-list.json', 'notices.json'): shutil.copy(os.path.join(HERE, f), os.path.join(OUT, f))
    if os.path.exists(os.path.join(HERE, 'calendar.json')): shutil.copy(os.path.join(HERE, 'calendar.json'), OUT)   # the course calendar's words, read by Moodle's home page
    ver = lambda f: hashlib.md5(open(os.path.join(HERE, f), 'rb').read()).hexdigest()[:8]
    FIND = f'<link rel="stylesheet" href="find.css?v={ver("find.css")}"><script defer src="find.js?v={ver("find.js")}"></script></head>'
    WATCH = f'<script defer src="video-list.js?v={ver("video-list.js")}"></script></head>'; spaces = videospaces.Spaces(HERE, 'p1', write=True)
    for t in spaces.said: print('  video places: ' + t)
    book, pages = bookfind.Book(os.path.join(HERE, 'glossary.json'), glossary.CASED, os.path.join(HERE, 'index-terms.json'), skip_sections=('outline',),
                                quiet=('memorize',), name='the Physics 1 book'), []
    if os.path.isdir(os.path.join(HERE, 'pages', 'img')): shutil.copytree(os.path.join(HERE, 'pages', 'img'), os.path.join(OUT, 'img'), dirs_exist_ok=True)   # figures added in the editor
    shutil.copytree(os.path.join(HERE, 'scan'), os.path.join(OUT, 'scan'), dirs_exist_ok=True)   # the homework scanner, as it is
    wanted, written, warns = [], 0, []
    for k, d, n in zip(IDS, DAYS, DAYS[1:]):
        kk = nn(k); src = os.path.join(HERE, 'pages', f'{kk}.html')
        if os.path.exists(src):
            body = open(src, encoding='utf8').read(); written += 1
            qm = re.search(r'<!--QUESTION:(.*?)-->', body, re.S)   # before the header comment is dropped: it may come first
            question = qm.group(1).strip() if qm else ''
            body = re.sub(r'<!--QUESTION:.*?-->', '', body, flags=re.S)
            body = body[body.index('-->') + 3:] if body.lstrip().startswith('<!--') and not re.match(r'\s*<!--\s*(SIM|VIDEO|OPENSTAX|GAME)', body) else body
            warns.extend(lint(k, body))
            body = re.sub(r'<!--WRITTEN:(\d\d)-->', lambda m: written_set(k, m.group(1)) if WRITTEN_IN_BOOK else written_note(k, m.group(1)), body)
            body = re.sub(r'<!--SIM:([\w/-]+)(\?[^>]*?)?-->', lambda m: sim(m.group(1), m.group(2) or ''), body)
            # the steps that go with a sim sit beside it on a wide screen (Seth, 2026-12-15), under it otherwise
            body = re.sub(r'(<figure class="card sim".*?</figure>)\s*(<ol class="steps">.*?</ol>)',
                          r'<div class="sim-pair">\1<div class="sim-steps"><b class="dig-k">Try this</b>\2</div></div>', body, flags=re.S)
            body = re.sub(r'<!--OPENSTAX:([\d.]+)-->', lambda m: openstax(m.group(1)), body)
            for vid, vt in re.findall(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', body):
                if vid == 'todo': wanted.append(f'{page_name(k)}: {vt}')
            body = re.sub(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', lambda m: book_video(m.group(1), m.group(2), kk, spaces), body)
            body = dig_layout(body)
            toc = re.findall(r'<section id="([^"]+)">\s*<h2>(.*?)</h2>', body)
            body = zones(body, zone_labels(k, d, n, 'id="ahead"' in body))
        else:
            question = ''
            body = ('<section id="outline"><h2>Not written yet</h2><p class="muted">Until this Bridge is written, here is what the schedule says to do before the next class.</p><ul>'
                    + (f'<li>Read OpenStax <i>University Physics</i> {readings(n["up"])}.</li>' if n['up'] else '') + '</ul></section>')
            toc = []
        # its place in the contents: the unit of the class it practices (after a test, of the class it prepares), as in Moodle's Book tab
        heads = dict(toc); name = '; '.join(topic(heads[z]) for z in ('back', 'ahead') if z in heads) or n['title'].split(': ')[-1]
        body = book.add(kk, f'{kk}.html', UNIT[(n if test_name(d) else d)['unit']], name, body, num=page_name(k), note=f'{study_for(k)} {n["dow"]} {n["d"]}' if study_for(k) else f'due {n["dow"]} {n["d"]}',
                        zones={'back': 'Practice', 'ahead': 'Prep', 'memorize': 'Memorize me'}, sub=part_name)
        cm = MOODLE.get(f'hw{kk}')
        go = (f'<a class="go" href="{esc(cm)}" target="_blank" rel="noopener">Open the Bridge {k} quiz on Moodle ↗</a>' if cm else
              '')
        before, then = IDS[at(k) - 1] if at(k) else None, IDS[at(k) + 1]
        prev_ = f'<a href="{nn(before)}.html">‹ {page_name(before)}</a>' if before else '<span></span>'
        next_ = f'<a href="{nn(then)}.html">{page_name(then)} ›</a>' if then != IDS[-1] else '<span></span>'
        o = HEAD.format(title=f'{page_name(k)} · Physics 1', desc=esc(f'After {d["title"]}, before {n["title"]}.'))
        o += study_top(k) if study_for(k) else ('<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span>'
              f'<h1>Bridge {k}</h1><dl class="facts"><dt>After</dt><dd>{esc(d["title"])} ({WD[d["dow"]]}, {esc(d["d"])})</dd>'
              f'<dt>Before</dt><dd>{esc(n["title"])}</dd><dt>Due</dt><dd><b>{WD[n["dow"]]}, {esc(n["d"])}, at the start of class</b></dd></dl>'
              + (f'<p class="bigq"><b>The question</b> {question}</p>' if question else '') + f'{go}</div></header>')
        o += '<main class="in"><p class="sprint-banner" id="sprint-banner" hidden></p>' + (toc_html(toc) if toc else '')
        o += body + f'<p class="nav">{prev_}<a href="index.html">Contents</a>{next_}</p></main>{JS}{SPRINT_JS}</body></html>\n'
        pages.append((f'{kk}.html', glossary.glossary(o, page_name(k))))
    # optional pages (pages/optional-*.html): in the book only, after the course's own pages. In no Bridge, on no test, worth no points (Seth, 2026-12-27)
    # and before them the study page for the final exam (pages/final.html): it comes after the last class, so no gap of the calendar holds it
    for f in ['final.html'] + sorted(x for x in os.listdir(os.path.join(HERE, 'pages')) if re.fullmatch(r'optional-[\w-]+\.html', x)):
        raw = open(os.path.join(HERE, 'pages', f), encoding='utf8').read(); id = f[:-5]; final = id == 'final'
        title, question = (m.group(1).strip() if (m := re.search(rf'<!--{k}:(.*?)-->', raw, re.S)) else page_name(id) for k in ('TITLE', 'QUESTION'))
        body = raw[raw.index('<section'):]; warns.extend(w.replace('homework ', '') for w in lint(id, body) if 'no Memorize me' not in w)
        body = re.sub(r'<!--SIM:([\w/-]+)(\?[^>]*?)?-->', lambda m: sim(m.group(1), m.group(2) or ''), body)
        body = re.sub(r'(<figure class="card sim".*?</figure>)\s*(<ol class="steps">.*?</ol>)', r'<div class="sim-pair">\1<div class="sim-steps"><b class="dig-k">Try this</b>\2</div></div>', body, flags=re.S)
        body = re.sub(r'<!--OPENSTAX:([\d.]+)-->', lambda m: openstax(m.group(1)), body)
        body = dig_layout(re.sub(r'<!--VIDEO:([\w-]+)\|([^>]*?)-->', lambda m: book_video(m.group(1), m.group(2), id, spaces), body))
        body = re.sub(r'<!--.*?-->', '', body, flags=re.S); toc = re.findall(r'<section id="([^"]+)">\s*<h2>(.*?)</h2>', body)
        if final:
            body = zones(body, dict.fromkeys(ZONE, 'know these by heart')); body = book.add(id, f, 'The final exam', title, body, num=title, zones={'memorize': 'Memorize me'}, sub=part_name)
        else: body = book.add(id, f, 'Optional: not graded, not on tests', title, body, num='Optional', note='not on a test', sub=part_name)
        o = HEAD.format(title=f'{title} · Physics 1', desc='What the final covers, and how to practice for it.') + study_top(id) if final else HEAD.format(title=f'Optional: {title} · Physics 1', desc=esc(f'An optional page: {title}.')) + ('<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span>'
             f'<h1>Optional: {title}</h1><dl class="facts"><dt>Graded?</dt><dd>No. Nothing here is due, graded or on a test. It is here for anyone who wants more.</dd></dl><p class="bigq"><b>The question</b> {question}</p></div></header>')
        o += '<main class="in">' + toc_html(toc) + body + f'<p class="nav"><span></span><a href="index.html">Contents</a><span></span></p></main>{JS}</body></html>\n'
        pages.append((f, glossary.glossary(o, title if final else f'Optional: {title}')))
    # the strip on every page names every page, so the pages are written once all are known
    for ch, (f, o) in zip(book.chs, pages):
        open(os.path.join(OUT, f), 'w', encoding='utf8').write((o.replace('</head>', WATCH, 1) if 'class="vspace"' in o else o).replace('</head>', FIND, 1).replace('<body>', '<body>' + book.bar(ch), 1))
    def front(f, title, desc, h1, lead, body, page):
        o = HEAD.format(title=title, desc=desc).replace('</head>', FIND, 1) + book.bar(page=page)
        o += f'<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span><h1>{h1}</h1><p class="how">{lead}</p></div></header><main class="in">{body}</main></body></html>\n'
        open(os.path.join(OUT, f), 'w', encoding='utf8').write(o)
    front('index.html', 'The Physics 1 book', 'The contents of the Physics 1 book: every page and section.', 'The Physics 1 book',
          'Every page is open all term. Browse the contents, look a word up in the <a href="book-index.html">index</a>, or search. <a href="sprints.html">All Weekly Sprints</a>', book.contents(), 'contents')
    front('book-index.html', 'Index · Physics 1 book', 'The index of the Physics 1 book: every term, with the sections that explain it.', 'Index',
          'Each term links to the sections that explain it. Prep introduces a topic; the next Bridge’s Practice works on it.', book.index(), 'index')
    open(os.path.join(OUT, 'search.json'), 'w', encoding='utf8').write(book.search_json())
    # every Weekly Sprint (no answers, nothing graded here)
    o = HEAD.format(title='Weekly Sprints · Physics 1', desc='Every Weekly Sprint, to play any time.')
    o += ('<header class="top"><div class="in"><span class="crumb">Physics 1 · Spring 2027</span><h1>Weekly Sprints</h1>'
          '<p class="how">Play any sprint any time for practice. Badges and extra credit come only from this week’s sprint, before Friday 5 p.m.</p></div></header>'
          '<main class="in"><ul class="sprints">')
    for d, t, x, u in SPRINTS:
        u = MOODLE.get('sprint-' + d) or u
        o += (f'<li data-sprint="{esc(d)}"><div><b>{esc(t)}</b> <small class="when"></small><br><span class="muted">{esc(x)}</span></div>'
              + (f'<a class="play" href="{esc(u)}" target="_blank" rel="noopener">Play</a>' if u else '<span class="play off">In Moodle</span>') + '</li>')
    o += '</ul><p class="muted">The timed sprint for badges runs inside Moodle. A Play link here gives the same questions for practice.</p>'
    o += f'<p class="nav"><span></span><a href="index.html">Contents</a><span></span></p></main>{SPRINT_JS}</body></html>\n'
    open(os.path.join(OUT, 'sprints.html'), 'w', encoding='utf8').write(o)
    print(f'Bridges: {len(DAYS) - 1} pages, {written} written -> {OUT}')
    print(book.report())
    if wanted: print('  videos wanted:\n    ' + '\n    '.join(wanted))
    if warns: print('  STYLE:\n' + '\n'.join(warns))

main()
