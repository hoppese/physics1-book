/*
 * pdfpages.js: putting finished pages onto letter paper with a header strip. Used by BOTH
 *   scan/index.html      (the student's phone, tablet or computer)  and
 *   ../written/print.html (Seth's print-all page),
 * so a page looks the same from either side. A plain script (window.PdfPages); in node: require('./pdfpages.js').
 * PDFLib (vendor/pdf-lib.min.js) is handed in, so the parts without PDF code can be tested alone.
 */
(function (root) {
  'use strict';

  // ---------- Layout on US Letter ----------
  var LETTER = { w: 612, h: 792 };
  var HEADER = 40; // points freed at the top for the header strip
  var BOTTOM = 6;  // small bottom margin

  // The box (in points on the Letter page) where shrunken content goes.
  function contentBox() {
    return { x: 0, y: BOTTOM, w: LETTER.w, h: LETTER.h - HEADER - BOTTOM };
  }

  // Where and how to draw a source page (or image) of unrotated size W x H that has a
  // clockwise display rotation `rotate` (PDF /Rotate: 0, 90, 180, 270).
  // Landscape content is turned a quarter turn counterclockwise (its top goes to the left edge),
  // the way printers fit landscape pages on portrait paper.
  // Returns { x, y, scale, ccw, turned, drawnW, drawnH, box } for pdf-lib's drawPage/drawImage
  // (translate(x, y), rotate ccw degrees, scale), so the result fills the box, centered.
  function placement(W, H, rotate, box, opts) {
    box = box || contentBox();
    opts = opts || {};
    var r = ((Math.round((rotate || 0) / 90) * 90) % 360 + 360) % 360;
    var vw = (r === 90 || r === 270) ? H : W;
    var vh = (r === 90 || r === 270) ? W : H;
    var turned = vw > vh * 1.02;        // landscape → turn it
    var cw = (r + (turned ? 270 : 0)) % 360; // total clockwise turn
    var fw = (cw === 90 || cw === 270) ? H : W;
    var fh = (cw === 90 || cw === 270) ? W : H;
    var scale = Math.min(box.w / fw, box.h / fh);
    if (opts.maxScale) scale = Math.min(scale, opts.maxScale);
    var dw = fw * scale, dh = fh * scale;
    var x0 = box.x + (box.w - dw) / 2;
    // Sit content against the top of the box (just under the header), centered sideways.
    var y0 = box.y + (box.h - dh);
    var x, y, ccw;
    if (cw === 0) { x = x0; y = y0; ccw = 0; }
    else if (cw === 90) { x = x0; y = y0 + scale * W; ccw = -90; }
    else if (cw === 180) { x = x0 + scale * W; y = y0 + scale * H; ccw = 180; }
    else { x = x0 + scale * H; y = y0; ccw = 90; }
    return { x: x, y: y, scale: scale, ccw: ccw, turned: turned, drawnW: dw, drawnH: dh, left: x0, bottom: y0 };
  }

  // A page much taller than letter paper (a note app's endless page) is cut into pieces instead of being shrunk to
  // a ribbon. The pieces are equal and overlap a little, so a line of writing at a cut is whole on one of the two.
  var TALL = 1.75, PIECE = 1.33, OVERLAP = 0.05;   // heights as multiples of the page's width
  function pieceCount(W, H, rotate) {
    var side = ((rotate || 0) / 90) % 2 !== 0, vw = side ? H : W, vh = side ? W : H;
    return vh / vw <= TALL ? 1 : Math.ceil((vh / vw - OVERLAP) / (PIECE - OVERLAP) - 1e-9);
  }
  // box: { left, bottom, right, top } of the unrotated page. Returns the pieces from the top down, as you see them.
  function pieces(box, rotate) {
    var W = box.right - box.left, H = box.top - box.bottom, n = pieceCount(W, H, rotate), out = [];
    var r = ((rotate || 0) % 360 + 360) % 360, len = r % 180 ? W : H, ov = OVERLAP * (r % 180 ? H : W), p = (len - ov) / n + ov;
    for (var i = 0; i < n; i++) {
      var a = n === 1 ? 0 : i * (p - ov), b = n === 1 ? len : a + p;   // distance from the top, as seen
      if (r === 0) out.push({ left: box.left, right: box.right, top: box.top - a, bottom: box.top - b });
      else if (r === 180) out.push({ left: box.left, right: box.right, bottom: box.bottom + a, top: box.bottom + b });
      else if (r === 90) out.push({ bottom: box.bottom, top: box.top, left: box.left + a, right: box.left + b });
      else out.push({ bottom: box.bottom, top: box.top, right: box.right - a, left: box.right - b });
    }
    return out;
  }

  // Characters the built-in PDF font cannot draw become their plain-letter forms (Ł→L is not
  // covered by accents, so anything left over becomes "?"). canEncode(ch) says whether the font has it.
  function safeText(text, canEncode) {
    var out = '';
    var s = String(text == null ? '' : text);
    for (var i = 0; i < s.length; i++) {
      var ch = s[i];
      if (canEncode(ch)) { out += ch; continue; }
      var plain = ch.normalize ? ch.normalize('NFD').replace(/[̀-ͯ]/g, '') : '';
      var extra = { 'Ł': 'L', 'ł': 'l', 'Đ': 'D', 'đ': 'd', 'ı': 'i', 'ß': 'ss', 'Ø': 'O', 'ø': 'o', 'Æ': 'AE', 'æ': 'ae', 'Œ': 'OE', 'œ': 'oe', '’': "'", '‘': "'" };
      if (plain && plain !== ch && Array.prototype.every.call(plain, canEncode)) out += plain;
      else if (extra[ch] && Array.prototype.every.call(extra[ch], canEncode)) out += extra[ch];
      else out += '?';
    }
    return out;
  }

  // ---------- PDFs ----------
  // Ink, highlights, typed boxes and form fields that students add in iPad apps live in
  // "annotations", which page embedding would drop. Draw each visible one into the page itself.
  function flattenAnnotations(PDFLib, doc) {
    var N = PDFLib.PDFName, PDFDict = PDFLib.PDFDict, PDFRef = PDFLib.PDFRef, PDFArray = PDFLib.PDFArray;
    var ctx = doc.context;
    doc.getPages().forEach(function (page) {
      var annots;
      try { annots = page.node.Annots(); } catch (e) { return; }
      if (!annots || !annots.size()) return;
      var ops = [];
      for (var i = 0; i < annots.size(); i++) {
        try {
          var a = annots.lookup(i);
          if (!(a instanceof PDFDict)) continue;
          var sub = a.lookup(N.of('Subtype'));
          if (sub && (sub === N.of('Popup') || sub === N.of('Link'))) continue;
          var flags = a.lookup(N.of('F'));
          var f = flags ? flags.asNumber() : 0;
          if (f & 2 || f & 32) continue; // hidden, or not for viewing
          var ap = a.lookup(N.of('AP'));
          if (!(ap instanceof PDFDict)) continue;
          var nRaw = ap.get(N.of('N'));
          var nObj = ap.lookup(N.of('N'));
          var streamRef = null;
          if (nObj instanceof PDFDict && !(nObj.dict)) {
            // Appearance states (check boxes and the like): pick the current one.
            var as = a.lookup(N.of('AS'));
            if (!as) continue;
            streamRef = nObj.get(as);
          } else {
            streamRef = nRaw;
          }
          if (!(streamRef instanceof PDFRef)) continue;
          var stream = ctx.lookup(streamRef);
          if (!stream || !stream.dict) continue;
          var rect = a.lookup(N.of('Rect'), PDFArray).asRectangle();
          var bbox = stream.dict.lookup(N.of('BBox'), PDFArray).asRectangle();
          var mArr = stream.dict.lookup(N.of('Matrix'));
          var m = [1, 0, 0, 1, 0, 0];
          if (mArr instanceof PDFArray && mArr.size() === 6) {
            m = []; for (var j = 0; j < 6; j++) m.push(mArr.lookup(j).asNumber());
          }
          // Transformed bounding box of the appearance
          var pts = [[bbox.x, bbox.y], [bbox.x + bbox.width, bbox.y], [bbox.x, bbox.y + bbox.height], [bbox.x + bbox.width, bbox.y + bbox.height]]
            .map(function (p) { return [m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5]]; });
          var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
          var bx = Math.min.apply(null, xs), by = Math.min.apply(null, ys);
          var bw = Math.max.apply(null, xs) - bx, bh = Math.max.apply(null, ys) - by;
          if (!(bw > 0 && bh > 0 && rect.width > 0 && rect.height > 0)) continue;
          var sx = rect.width / bw, sy = rect.height / bh;
          var name = page.node.newXObject('FlatAnnot', streamRef);
          ops.push(
            PDFLib.pushGraphicsState(),
            PDFLib.concatTransformationMatrix(sx, 0, 0, sy, rect.x - sx * bx, rect.y - sy * by),
            PDFLib.drawObject(name),
            PDFLib.popGraphicsState()
          );
        } catch (e) { /* skip one odd annotation, keep the rest */ }
      }
      if (ops.length) {
        // Keep any loose drawing state in the original content from leaking into ours.
        var start = ctx.register(ctx.contentStream([PDFLib.pushGraphicsState()]));
        var end = ctx.register(ctx.contentStream([PDFLib.popGraphicsState()]));
        page.node.wrapContentStreams(start, end);
        page.pushOperators.apply(page, ops);
      }
    });
  }

  function cropBox(page) {
    var b = page.getCropBox ? page.getCropBox() : page.getMediaBox();
    return { left: b.x, bottom: b.y, right: b.x + b.width, top: b.y + b.height };
  }

  // ---------- Reading a PDF ----------
  var MAKER = 'Homework scanner';   // the scanner signs its PDFs with this; print.html then replaces the header

  async function openPdf(PDFLib, bytes) {
    var doc;
    try { doc = await PDFLib.PDFDocument.load(bytes, { ignoreEncryption: true, updateMetadata: false, throwOnInvalidObject: false }); }
    catch (e) { throw fail('unreadable'); }
    if (doc.isEncrypted) throw fail('locked');
    var n = 0; try { n = doc.getPageCount(); } catch (e) { throw fail('unreadable'); }
    if (!n) throw fail('empty');
    return doc;
  }
  function fail(code) { var e = new Error(code); e.code = code; return e; }

  // Copies pages of an open PDF into `out`, ready for drawItem. Returns one list of items per page (a list, because a
  // very long page becomes several). which: page numbers from 0, or nothing for all of them.
  async function pdfItems(PDFLib, out, doc, which) {
    flattenAnnotations(PDFLib, doc);
    var made = doc.getCreator() === MAKER, all = doc.getPages(), want = [], items = [];
    (which || all.map(function (_, i) { return i; })).forEach(function (i, at) {
      var page = all[i], rot = page.getRotation().angle || 0, box = cropBox(page);
      if (made) box = { left: box.left, right: box.right, bottom: box.bottom + BOTTOM, top: box.top - HEADER };
      var cuts = pieces(box, rot);
      items.push(cuts.map(function (b) {
        var it = { type: 'pdf', W: b.right - b.left, H: b.top - b.bottom, rot: rot };
        want.push({ it: it, page: page, box: b });
        return it;
      }));
    });
    // a page with nothing on it has no content to copy: it prints as an empty page
    want = want.filter(function (w) { if (w.page.node.Contents()) return true; w.it.type = 'empty'; return false; });
    // all in one call, so fonts and pictures shared by the pages are stored once
    try {
      var emb = want.length ? await out.embedPages(want.map(function (w) { return w.page; }), want.map(function (w) { return w.box; })) : [];
      want.forEach(function (w, i) { w.it.obj = emb[i]; });
    } catch (e) {
      for (var i = 0; i < want.length; i++) {
        try { want[i].it.obj = (await out.embedPages([want[i].page], [want[i].box]))[0]; } catch (e2) { want[i].it.type = 'empty'; want[i].it.lost = true; }
      }
    }
    return items;
  }

  // Makes the photos inside a PDF smaller (at most `long` pixels, about 180 to the inch on letter paper) by redrawing
  // them. Only ordinary JPEG pictures are touched; typed text, pen strokes and everything unusual stay as they are.
  // Browser only.
  async function shrinkPictures(PDFLib, doc, long) {
    long = long || 1900;
    var N = PDFLib.PDFName, of = function (s) { return N.of(s); }, ctx = doc.context, all = ctx.enumerateIndirectObjects(), n = 0;
    for (var i = 0; i < all.length; i++) {
      var o = all[i][1], d = o && o.dict; if (!(o instanceof PDFLib.PDFRawStream) || d.lookup(of('Subtype')) !== of('Image')) continue;
      try {
        var f = d.lookup(of('Filter')); if (f instanceof PDFLib.PDFArray) f = f.size() === 1 ? f.lookup(0) : null;
        var cs = d.lookup(of('ColorSpace')), icc = cs instanceof PDFLib.PDFArray && cs.lookup(0) === of('ICCBased') ? cs.lookup(1).dict.lookup(of('N')).asNumber() : 0;
        if (f !== of('DCTDecode') || d.lookup(of('ImageMask')) || d.lookup(of('Mask')) || d.lookup(of('Decode')) || !(cs === of('DeviceRGB') || cs === of('DeviceGray') || icc === 3 || icc === 1)) continue;
        var bytes = o.getContents(), im = new Image(), u = URL.createObjectURL(new Blob([withoutExif(bytes)], { type: 'image/jpeg' })), c = document.createElement('canvas'), blob;
        try {
          im.src = u; await im.decode();
          var k = Math.min(1, long / Math.max(im.naturalWidth, im.naturalHeight)); c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k);
          var x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height);
          blob = await new Promise(function (ok) { c.toBlob(ok, 'image/jpeg', 0.72); });
          if (!blob || blob.size > bytes.length * 0.9) continue;
          d.set(of('Width'), ctx.obj(c.width)); d.set(of('Height'), ctx.obj(c.height)); d.set(of('BitsPerComponent'), ctx.obj(8)); d.set(of('ColorSpace'), of('DeviceRGB')); d.set(of('Filter'), of('DCTDecode')); d.delete(of('DecodeParms'));
          ctx.assign(all[i][0], PDFLib.PDFRawStream.of(d, new Uint8Array(await blob.arrayBuffer()))); n++;
        } finally { URL.revokeObjectURL(u); im.src = ''; c.width = c.height = 0; }
      } catch (e) { /* this picture stays as it was */ }
    }
    return n;
  }
  // A PDF ignores the camera's "turn me" tag inside a JPEG but a browser obeys it, so the tag is cut out first.
  function withoutExif(b) {
    var parts = [b.subarray(0, 2)], i = 2;
    while (i + 4 < b.length && b[i] === 0xFF && b[i + 1] !== 0xDA) { var len = 2 + b[i + 2] * 256 + b[i + 3]; if (b[i + 1] !== 0xE1) parts.push(b.subarray(i, i + len)); i += len; }
    parts.push(b.subarray(i));
    var out = new Uint8Array(parts.reduce(function (s, p) { return s + p.length; }, 0)), at = 0;
    parts.forEach(function (p) { out.set(p, at); at += p.length; }); return out;
  }

  // ---------- Drawing ----------
  function drawItem(PDFLib, page, it) {
    var pl = placement(it.W, it.H, it.rot), deg = PDFLib.degrees(pl.ccw);
    if (it.type === 'pdf') page.drawPage(it.obj, { x: pl.x, y: pl.y, xScale: pl.scale, yScale: pl.scale, rotate: deg });
    else if (it.type === 'image') page.drawImage(it.obj, { x: pl.x, y: pl.y, width: it.W * pl.scale, height: it.H * pl.scale, rotate: deg });
  }

  function makeFonts(fontR, fontB) {
    function enc(font) {
      return function (ch) {
        try { font.encodeText(ch); font.widthOfTextAtSize(ch, 10); return true; } catch (e) { return false; }
      };
    }
    return {
      r: fontR, b: fontB,
      safeR: function (t) { return safeText(t, enc(fontR)); },
      safeB: function (t) { return safeText(t, enc(fontB)); },
    };
  }

  function fitText(font, text, size, maxW) {
    if (font.widthOfTextAtSize(text, size) <= maxW) return text;
    var t = text;
    while (t.length > 1 && font.widthOfTextAtSize(t + '...', size) > maxW) t = t.slice(0, -1);
    return t.trim() + '...';
  }

  // A name in letters the built-in PDF font lacks (Vietnamese, Chinese, Arabic) is drawn as a small picture instead.
  // Browser only; returns nothing when the font can write the name.
  async function namePicture(PDFLib, out, F, name) {
    if (F.safeB(name) === name || typeof document === 'undefined') return null;
    var c = document.createElement('canvas'), x = c.getContext('2d'), font = 'bold 48px Helvetica, Arial, sans-serif';
    x.font = font; c.width = Math.ceil(x.measureText(name).width) + 8; c.height = 68;
    x.font = font; x.fillStyle = '#000'; x.fillText(name, 4, 50);
    var img = await out.embedPng(c.toDataURL('image/png'));
    return { img: img, w: c.width / 4, h: c.height / 4, drop: 4.5 };
  }

  // h: { name, picture, title, date, k, n, blank }
  function drawHeader(PDFLib, page, F, h) {
    var W = LETTER.w, H = LETTER.h, ink = PDFLib.rgb(0, 0, 0), gray = PDFLib.rgb(0.35, 0.35, 0.35), y = H - 27, nw;
    var right = h.blank ? 'blank back' : (h.date ? h.date + '   ' : '') + 'page ' + h.k + ' of ' + h.n;
    var rw = F.r.widthOfTextAtSize(right, 10);
    if (h.picture) {
      var z = Math.min(1, (W * 0.42) / h.picture.w); nw = h.picture.w * z;
      page.drawImage(h.picture.img, { x: 23, y: y - h.picture.drop * z, width: nw, height: h.picture.h * z });
    } else {
      var nameFit = fitText(F.b, F.safeB(h.name), 12, W * 0.42);
      nw = F.b.widthOfTextAtSize(nameFit, 12);
      page.drawText(nameFit, { x: 24, y: y, size: 12, font: F.b, color: ink });
    }
    page.drawText(right, { x: W - 24 - rw, y: y, size: 10, font: F.r, color: h.blank ? gray : ink });
    var room = (W - 24 - rw - 16) - (24 + nw + 16);
    if (h.title && room > 40) {
      var tt = fitText(F.r, F.safeR(h.title), 10, room), tw = F.r.widthOfTextAtSize(tt, 10);
      var cx = Math.max(24 + nw + 16, Math.min(W / 2 - tw / 2, W - 24 - rw - 16 - tw));
      page.drawText(tt, { x: cx, y: y, size: 10, font: F.r, color: gray });
    }
    page.drawLine({ start: { x: 24, y: H - HEADER + 4 }, end: { x: W - 24, y: H - HEADER + 4 }, thickness: 0.5, color: PDFLib.rgb(0.7, 0.7, 0.7) });
  }

  var api = { LETTER: LETTER, HEADER: HEADER, BOTTOM: BOTTOM, MAKER: MAKER, contentBox: contentBox, placement: placement, pieceCount: pieceCount, pieces: pieces,
    safeText: safeText, openPdf: openPdf, pdfItems: pdfItems, shrinkPictures: shrinkPictures, withoutExif: withoutExif, drawItem: drawItem, makeFonts: makeFonts, fitText: fitText, namePicture: namePicture, drawHeader: drawHeader };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.PdfPages = api;
})(typeof window !== 'undefined' ? window : this);
