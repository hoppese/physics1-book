# Physics 1 book

The text of Seth Hopper's Physics 1 course site (Earlham College): one page for each gap between classes, with what to
learn, watch and try before the next class. Each page is a **Bridge** (Bridge 12 comes after class 12, before class 13)
with two parts: **Practice** (work on the class just held) and **Prep** (getting ready for the next class).

- `pages/NN.html`: the text of each page (figures in `pages/img/`). This is what gets edited.
- `build.py`: turns the pages into the website in `site/` (`python3 build.py`). `hw.css` is the look.
- `edit/`: the in-browser editor. Double-click **Edit the book.command**, then flip the Edit switch on any page.
  Each Save is one commit in this repository, pushed to GitHub; the History button on a page shows that page's
  earlier versions and what changed in each.
- **Dig deeper** folds keep the pages short: what a curious or stuck student might want (a derivation, the why, an extra
  example) goes in `<details class="deeper"><summary>Dig deeper: title</summary><div>…</div></details>` (the editor's
  Dig deeper button), right after the paragraph or list it belongs to. It shows closed, in the right margin on a wide
  screen and as a fold on a phone; the style check skips its text. Other `details.deeper` (such as "Check your answer") stay in the text.
- `tools/`: the class schedule and the OpenStax table of contents (section titles and links only).

Videos are linked from YouTube and OpenStax is shown in a frame from openstax.org; neither is copied here.

What is NOT here, on purpose: the graded questions and their answers. Quizzes, drills and anything else that is graded
live in the private course repository (`intro-physics-i`) and reach students through Moodle; each page links to its
own graded work so students have one place to go.
