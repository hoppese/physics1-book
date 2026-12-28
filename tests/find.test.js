// The book's search, on the search.json the build just made: python3 build.py, then node --test tests/*.test.js
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const BOOK = path.join(__dirname, '..', 'site');
const F = require('../find.js'), ix = F.build(JSON.parse(fs.readFileSync(path.join(BOOK, 'search.json'), 'utf8')));
const first = (q) => (F.search(ix, q).hits[0] || {}).url;

test('the expected page comes first', () => {
  for (const [q, urls] of [['free-body diagram', ['10.html', '11.html']], ['acceleration', ['02.html']], ['momentum', ['25.html']], ['torque', ['31.html']],
    ['friction', ['13.html']], ['projectile', ['06.html']], ['buoyancy', ['optional-fluids-at-rest.html']]]) assert.ok(urls.includes(first(q)), `${q}: ${first(q)}`);
});
test('beginnings and misspellings', () => {
  assert.equal(first('accelaration'), first('acceleration')); assert.equal(first('torq'), '31.html'); assert.equal(first('fricton'), '13.html');
});
test('Greek letters answer to their names', () => {
  const a = F.search(ix, 'θ').hits.map((h) => h.url + h.id), b = F.search(ix, 'theta').hits.map((h) => h.url + h.id);
  assert.ok(a.length); assert.deepEqual(a, b);
});
test('nonsense finds nothing; an empty search is quiet', () => { assert.equal(F.search(ix, 'zzqxv').hits.length, 0); assert.equal(F.search(ix, ' ').hits.length, 0); });
test('no raw LaTeX in what the results show', () => {
  for (const [, , head, text] of ix.data.sections) assert.ok(!/\\[a-zA-Z(\[]|\\\\|[{}]|\$/.test(head + text), head);
});
test('a snippet marks the match', () => {
  const p = F.snippet('Some words before it. The parallax angle is small.', ['parallax']);
  assert.deepEqual(p.filter((x) => x[1]), [['parallax', true]]);
});
