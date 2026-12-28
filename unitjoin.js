/* A number and its unit stay on one line (Seth, 2026-12-28): "4.0 m/s" never ends a line with the 4.0. The space between them becomes one where a line cannot break,
   also in "384 million km", "10<sup>8</sup> m" and "2:30 p.m."; a short formula that ends in a number stays with the unit written after it, and a number with a unit set as a formula.
   Runs inline in the head and does whatever is on the page or is put there later (questions, feedback, hints), so nobody has to type &nbsp;. Not in the editor, in answer
   boxes, code or drawings. The same file is in physics1-book and astro-book/src; the Bridges, Kickoffs and study pages of both courses take the books' page head. */
(function () {
  var d = document, NB = '\u00a0', SKIP = 'script,style,textarea,title,svg,pre,code,.mjw,mjx-container,[contenteditable],.ed-on';
  var SYM = '(?:[kcmnμµGMd]?(?:m|g|s|N|J|W|V|A|C|T|F|L|K|Hz|Pa|rad|eV|pc|Ω)|min|h|hr|hrs|kWh|kcal|cal|mol|rpm|rev|atm|au|ly|arcmin|arcsec|lb|ft|mi)(?:[²³]|[⁻·/][\\wμΩ·/⁻¹²³()]*)*(?![\\w’\'-])|°|%';
  var WORD = '(?:(?:kilo|centi|milli|nano|micro)?(?:meter|gram|second|newton|joule|watt|pascal|kelvin|parsec|liter|calorie|radian)s?|(?:kilo|mega)?hertz|minutes?|hours?|days?|weeks?|months?|years?|decades?|centuries|degrees?|revolutions?|percent|arcminutes?|arcseconds?|light-(?:year|second|minute|hour|day)s?|kilocalories|astronomical units?|miles?|feet|Suns?|solar masses)(?!\\w)|[ap]\\.m\\.';
  var UNIT = '(?:' + SYM + '|' + WORD + ')', BIG = '(?:thousand|million|billion|trillion)', END = '[\\d⁰¹²³⁴-⁹]';
  if (!window.MutationObserver) return;
  var inside = new RegExp('(' + END + ')[ \\n]+(?=' + BIG + '\\b|' + UNIT + ')', 'g'), big = new RegExp('(' + END + '\\s' + BIG + ')[ \\n]+(?=' + UNIT + ')', 'g');
  var starts = new RegExp('^[ \\n]+(?=' + BIG + '\\b|' + UNIT + ')'), first = new RegExp('^(?:' + BIG + '\\b|' + UNIT + ')'), ends = new RegExp(END + '$'), endsSp = new RegExp(END + '[ \\n]+$'), take = new RegExp('^[ \\n\u00a0](?:' + BIG + '[ \\n\u00a0])?' + UNIT + '[.,;:?!)]*');
  function isInline(e) { return !!e && e.nodeType === 1 && /^(A|ABBR|B|EM|I|MARK|SMALL|SPAN|STRONG|SUB|SUP|U|BUTTON)$/.test(e.tagName); }
  function text(t) {
    var p = t.parentElement, s = t.data, o = s; if (!p || !/[ \n]/.test(s) || p.closest(SKIP)) return;
    o = o.replace(inside, '$1' + NB).replace(big, '$1' + NB);
    var a = t.previousSibling, b = t.nextSibling;
    if (isInline(a) && starts.test(o) && ends.test(a.textContent)) o = o.replace(/^[ \n]+/, NB).replace(new RegExp('^(' + NB + BIG + ')[ \\n]+(?=' + UNIT + ')'), '$1' + NB);
    if (isInline(b) && endsSp.test(o) && first.test(b.textContent)) o = o.replace(/[ \n]+$/, NB);
    if (o !== s) t.data = o;
  }
  // a formula is a box, and a line may break beside a box even at such a space: the two go into a span that does not break
  function span(p, nodes) { if (/flex|grid/.test(getComputedStyle(p).display)) return; var w = d.createElement('span'); w.className = 'uj'; w.style.whiteSpace = 'nowrap'; p.insertBefore(w, nodes[0]); nodes.forEach(function (n) { w.appendChild(n); }); }
  function leaf(m, last) { while (m && m.children.length) m = m.children[last ? m.children.length - 1 : 0]; return m; }
  function formula(c) {
    var p = c.parentElement, m = c.querySelector('math'), t, k, l; if (!p || !m || p.closest('.uj,.mjw,svg,[contenteditable],.ed-on') || c.getAttribute('display') === 'true') return;
    var words = m.textContent.replace(/[\u2061-\u2064]/g, ''); if (words.length > 16) return;          // a long one with its unit could be wider than a phone
    t = c.nextSibling; l = leaf(m, true);
    if (t && t.nodeType === 3 && l && /^m[no]$/.test(l.tagName.toLowerCase()) && ends.test(l.textContent) && l.parentElement.tagName.toLowerCase() !== 'msub' && (k = take.exec(t.data))) {
      if (k[0].length < t.data.length) t.splitText(k[0].length); t.data = k[0].replace(/[ \n]/g, NB); return span(p, [c, t]);
    }
    t = c.previousSibling; l = leaf(m, false);
    if (t && t.nodeType === 3 && (k = /[\d.,]+[ \n\u00a0]+$/.exec(t.data)) && l && (l.tagName.toLowerCase() === 'mtext' || l.getAttribute('mathvariant') === 'normal' || l.textContent.length > 1) && new RegExp('^' + UNIT).test(words.trim())) {
      if (k.index) t = t.splitText(k.index); t.data = t.data.replace(/[ \n]+$/, NB); span(p, [t, c]);
    }
  }
  function look(n) {
    if (n.nodeType === 3) { text(n); return; } if (n.nodeType !== 1) return;
    if (n.tagName === 'MJX-CONTAINER') { formula(n); return; } if (n.closest(SKIP)) return;
    var w = d.createTreeWalker(n, 4), all = []; while (w.nextNode()) all.push(w.currentNode); all.forEach(text);
    [].forEach.call(n.querySelectorAll('mjx-container'), formula);
  }
  new MutationObserver(function (l) { l.forEach(function (m) { if (m.type === 'characterData') text(m.target); else m.addedNodes.forEach(function (n) { if (n.isConnected) look(n); }); }); }).observe(d.documentElement, { childList: true, subtree: true, characterData: true });
  d.addEventListener('DOMContentLoaded', function () { if (d.body) look(d.body); });          // once more: a number and its unit can come in two pieces
})();
