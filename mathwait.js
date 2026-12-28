/* Until MathJax has come (5 to 10 s on a slow line, a minute on a very slow one), an equation is a small gray bar, never its raw code. Runs inline in the
   head: it catches each piece of \( ... \) or \[ ... \] as the page is read, before it is painted, and whatever a script adds until then. Once set, the
   wrapping is gone. When MathJax cannot be loaded it is asked for again every 8 s, and a line at the bottom says "Loading the equations…".
   window.mjwOpen(): unwrap now what is set; whoever measures a formula calls it first, because a bar is narrow (afterclass/engine/dom.js, bridge_build.py).
   The same file is in physics1-book and astro-book. */
(function () {
  var RAW = /\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]/g, SKIP = 'script,style,textarea,title,svg,.mjw,mjx-container,[contenteditable],.ed-on,.tex2jax_ignore', d = document, t0 = Date.now(), ready = 0, bar = null, asked = 0;
  if (!window.MutationObserver) return;
  var css = d.createElement('style');
  css.textContent = '.mjh{visibility:hidden}.mjw{visibility:hidden;display:inline-block;width:2.4em;height:1em;overflow:hidden;white-space:nowrap;vertical-align:-.12em}.mjw::before{content:"";visibility:visible;display:block;height:.7em;margin-top:.2em;border-radius:3px;background:#8793a5;opacity:.28}.mjw.d{display:block;width:40%;margin:1em auto}';
  d.head.appendChild(css);
  // a slow line can stop in the middle of an equation: its first half has no end yet, so its place stays unseen until the rest is there
  function half(p) { var l = p.lastChild; p.classList.toggle('mjh', d.readyState === 'loading' && !!l && l.nodeType === 3 && /\\(\((?![\s\S]*\\\))|\[(?![\s\S]*\\\])|$)/.test(l.data)); if (!p.classList.length) p.removeAttribute('class'); }
  function wrap(t) {
    var p = t.parentElement, s = t.data; if (!p || (s.indexOf('\\') < 0 && !p.classList.contains('mjh')) || p.closest(SKIP)) return;
    cut(t, p, s); half(p);
  }
  function cut(t, p, s) {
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
  d.addEventListener('DOMContentLoaded', function () { d.querySelectorAll('.mjh').forEach(function (e) { e.classList.remove('mjh'); }); });
  function open(all) { d.querySelectorAll('.mjw').forEach(function (e) { if (all || e.querySelector('mjx-container')) { var p = e.parentNode; while (e.firstChild) p.insertBefore(e.firstChild, e); p.removeChild(e); } }); }
  window.mjwOpen = function () { open(false); };
  function say(on) {
    if (on && !bar && d.body) { bar = d.createElement('div'); bar.setAttribute('role', 'status'); bar.textContent = 'Loading the equations…'; bar.style.cssText = 'position:fixed;left:50%;bottom:10px;transform:translateX(-50%);z-index:50;padding:4px 12px;border-radius:12px;background:#22304a;color:#fff;font:14px/1.4 system-ui,sans-serif'; d.body.appendChild(bar); }
    if (!on && bar) { bar.remove(); bar = null; }
  }
  // the script did not come: ask again (a new script tag runs with the same settings)
  window.addEventListener('error', function (e) {
    var s = e.target; if (!s || s.tagName !== 'SCRIPT' || !/mathjax/i.test(s.src)) return;
    setTimeout(function () { var n = d.createElement('script'); n.src = s.src; d.head.appendChild(n); }, 8000);
  }, true);
  var t = setInterval(function () {
    var M = window.MathJax, left; if (!ready && M && M.startup && M.startup.promise) { ready = -1; M.startup.promise.then(function () { ready = Date.now(); }, function () { ready = Date.now(); }); }
    open(false); left = d.querySelectorAll('.mjw').length;
    say(!(ready > 0) && left > 0 && Date.now() - t0 > 12000);
    if (!(ready > 0) || Date.now() - ready < 6000) return;
    // MathJax is there: what is still in a bar is set now; what it cannot set (a mistake in the code) is shown as it is, so that it is found
    if (!left) { clearInterval(t); seen.disconnect(); } else if (!asked && M.typesetPromise) { asked = 1; M.typesetPromise([].slice.call(d.querySelectorAll('.mjw'))).then(function () { open(true); asked = 0; }, function () { open(true); asked = 0; }); }
  }, 100);
})();
