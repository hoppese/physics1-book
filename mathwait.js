/* Until MathJax has come (5 to 10 s on a slow line), an equation is a small gray bar, not its raw code. Runs inline in the head: it catches each piece of
   \( ... \) or \[ ... \] as the page is read, before it is painted, and whatever a script adds until then. Once set, the wrapping is gone. No MathJax
   after 25 s, or it cannot be loaded: the code is shown after all. The same file is in physics1-book and astro-book. */
(function () {
  var RAW = /\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]/g, SKIP = 'script,style,textarea,title,svg,.mjw,mjx-container,[contenteditable],.ed-on,.tex2jax_ignore', d = document, t0 = Date.now(), ready = 0, off = false;
  if (!window.MutationObserver) return;
  var css = d.createElement('style');
  css.textContent = '.mjw{visibility:hidden;display:inline-block;width:2.4em;height:1em;overflow:hidden;white-space:nowrap;vertical-align:-.12em}.mjw::before{content:"";visibility:visible;display:block;height:.7em;margin-top:.2em;border-radius:3px;background:#8793a5;opacity:.28}.mjw.d{display:block;width:40%;margin:1em auto}';
  d.head.appendChild(css);
  function wrap(t) {
    var p = t.parentElement, s = t.data; if (!p || s.indexOf('\\') < 0 || p.closest(SKIP)) return;
    RAW.lastIndex = 0; if (!RAW.test(s)) return; RAW.lastIndex = 0;
    var f = d.createDocumentFragment(), at = 0, m;
    while ((m = RAW.exec(s))) { if (m.index > at) f.appendChild(d.createTextNode(s.slice(at, m.index))); var w = d.createElement('span'); w.className = m[0][1] === '[' ? 'mjw d' : 'mjw'; w.textContent = m[0]; f.appendChild(w); at = m.index + m[0].length; }
    if (at < s.length) f.appendChild(d.createTextNode(s.slice(at)));
    p.replaceChild(f, t);
  }
  function look(n) {
    if (n.nodeType === 3) return wrap(n); if (n.nodeType !== 1 || n.closest(SKIP)) return;
    var w = d.createTreeWalker(n, 4), all = []; while (w.nextNode()) all.push(w.currentNode); all.forEach(wrap);
  }
  var seen = new MutationObserver(function (l) { l.forEach(function (m) { if (m.type === 'characterData') wrap(m.target); else m.addedNodes.forEach(look); }); });
  seen.observe(d.documentElement, { childList: true, subtree: true, characterData: true });
  function open(all) { d.querySelectorAll('.mjw').forEach(function (e) { if (all || e.querySelector('mjx-container')) { var p = e.parentNode; while (e.firstChild) p.insertBefore(e.firstChild, e); p.removeChild(e); } }); }
  window.addEventListener('error', function (e) { if (e.target && e.target.tagName === 'SCRIPT' && /mathjax/i.test(e.target.src)) off = true; }, true);
  var t = setInterval(function () {
    var M = window.MathJax; if (!ready && M && M.startup && M.startup.promise) { ready = -1; M.startup.promise.then(function () { ready = Date.now(); }, function () { off = true; }); }
    open(false);
    if (off || (ready > 0 && Date.now() - ready > 6000) || (!(ready > 0) && Date.now() - t0 > 25000)) { clearInterval(t); seen.disconnect(); open(true); }
  }, 100);
})();
