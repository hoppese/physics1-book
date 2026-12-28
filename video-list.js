// video-list.js: a book page asks, when it opens, which of its video places have a video by now (video-list.json, beside the site's first page), so a new video needs
// no new page. The same file in physics1-book, physics2-book and astro-book: change one, copy it to the others. In the book a video plays straight through: the
// stops in the list are for the Bridges. If the list cannot be read, the page shows what it was built with (data-built).
(function () {
  'use strict';
  const here = document.currentScript, spaces = [...document.querySelectorAll('.vspace[data-space]')];
  if (!spaces.length || !here) return;
  const okId = (v) => typeof v === 'string' && /^[\w-]{11}$/.test(v);
  const show = (videos) => { for (const s of spaces) {
    let e = null; try { e = videos ? videos[s.dataset.space] : JSON.parse(s.dataset.built || 'null'); } catch (x) { /* as built */ }
    const t = s.querySelector('template.vs-card'); if (!e || !okId(e.yt) || !t) continue;
    const yt = okId(e.book) ? e.book : e.yt;     // a video with a question slide has a version of its own for the book, without that slide
    s.innerHTML = t.innerHTML.split('YT0YT0YT0YT').join(yt);
    // (the astronomy chapters' own card has no script of its own)
    s.querySelector('.vid-load')?.addEventListener('click', (ev) => { const f = document.createElement('iframe'); f.src = 'https://www.youtube-nocookie.com/embed/' + yt; f.title = s.dataset.title; f.allowFullscreen = true; f.style.cssText = 'width:100%;aspect-ratio:16/9;border:0'; ev.target.parentNode.replaceChildren(f); });
  } };
  const stop = new AbortController(), timer = setTimeout(() => stop.abort(), 6000);
  fetch(new URL('video-list.json', here.src) + '?t=' + Math.floor(Date.now() / 300000), { signal: stop.signal })
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((j) => { if (j.v !== 1 || typeof j.videos !== 'object') throw new Error('not a list'); show(j.videos); })
    .catch((e) => { console.warn('video list: shown as built', e); show(null); }).finally(() => clearTimeout(timer));
})();
