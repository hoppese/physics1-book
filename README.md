# Physics 1 book

The text of Seth Hopper's Physics 1 course site (Earlham College): one page for each gap between classes, with what to
learn, watch and try before the next class. Each page is a **Bridge** (Bridge 12 comes after class 12, before class 13)
with two parts: **Practice** (work on the class just held) and **Prep** (getting ready for the next class).
Pages 9, 20, 29 and 37 come before a test and are not Bridges: each is **Study for Test N** (what the test covers, the
foundational skills, labs). Their practice problems, with answers and solutions, are only in the course's Moodle copy.

- `pages/NN.html`: the text of each page (figures in `pages/img/`). This is what gets edited.
- `build.py`: turns the pages into the website in `site/` (`python3 build.py`). `hw.css` is the look.
- `edit/`: the in-browser editor. Double-click **Edit the book.command**, then flip the Edit switch on any page.
  Each Save is one commit in this repository, pushed to GitHub; the History button on a page shows that page's
  earlier versions and what changed in each.
- **Dig deeper** folds keep the pages short: what a curious or stuck student might want (a derivation, the why, an extra
  example) goes in `<details class="deeper"><summary>Dig deeper: title</summary><div>…</div></details>` (the editor's
  Dig deeper button), right after the paragraph or list it belongs to. It shows closed, in the right margin on a wide
  screen and as a fold on a phone; the style check skips its text. Other `details.deeper` (such as "Check your answer") stay in the text.
- **Contents, index, search.** `bookfind.py` makes them on every build, so on every Save too; nothing there is edited by hand.
  The front page is the contents by unit, `book-index.html` is the index, and the strip on every page has Contents, a search
  box (press `/`) and Index. Every page is open all term. `find.js` and `find.css` run it on the page. (The same three
  files are in astro-book: change one, copy it to the other.)
- **Index entries** come from the glossary (`glossary.json`) and from words in bold in the text. To add or remove one, edit
  `index-terms.json` (`add`, `leave_out`, `see`; its first line says how).
- **Videos in the book are full videos.** `<!--VIDEO:youtube-id|Title-->` plays straight through, with no stops. Only the graded
  Bridges in Moodle stop a video for questions; when one does, the book page uses the same id with this plain tag.
  `<!--VIDEO:todo|Title-->` is one quiet "Video to come" line until the video is recorded. Never invent an id.
- **Tests:** `python3 -m unittest discover tests` and `node --test tests/*.test.js`.
- `scan/`: the homework scanner, published at https://hoppese.github.io/physics1-book/scan/. It runs in the student's browser and
  sends nothing anywhere. A copy: its source is the private course repository (`scan/sync.py` there), so never edit it here.
- `tools/`: the class schedule and the OpenStax table of contents (section titles and links only).

Videos are linked from YouTube and OpenStax is shown in a frame from openstax.org; neither is copied here.

What is NOT here, on purpose: the graded questions and their answers. Quizzes, drills and anything else that is graded
live in the private course repository (`intro-physics-i`) and reach students through Moodle. The weekly written homework
is made from the private repository into `pages/written/` when the Bridges are built, and is not committed here
(`.gitignore`; set 1 is the exception); the book pages only say where it is (`WRITTEN_IN_BOOK` in `build.py`).
