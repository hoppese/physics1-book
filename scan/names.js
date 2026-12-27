// names.js: what the link carries, and file names. No page needed (tested in node).
// Everything travels after the # of the address, which browsers never send to a server:
//   #t=Written Homework 3 & f=WH03 & p=3-4 & l=Rivera & g=Ana & d=Friday, Feb 12 & m=(the assignment's address)
//   (title, file code, the problems of this Bridge, last name, given name, when it is due, the Moodle assignment's own address).
// The address is taken only if it is an assignment at Earlham's Moodle (or on the course's private test server, which nobody outside can reach),
// so a doctored link cannot send a student to another site. A bare number is an assignment at Earlham.
export const MOODLE = 'https://moodle.earlham.edu/mod/assign/view.php?id=';
const ASSIGN = /^(?:https:\/\/moodle\.earlham\.edu|http:\/\/100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}:8080)\/mod\/assign\/view\.php\?id=\d{1,9}$/;

const tidy = (s, n = 80) => String(s ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

/** Moodle gives SCORM pages the name as "Last, First". The last comma is the divider ("Smith, Jr., Bob"). A name with no
 *  comma is split at its last space; a lone name is a first name; a part with no letter in it (people with one name are
 *  often entered with "." or "-" as the other) is left out. The student sees the result and can correct it. */
export function splitMoodleName(s) {
  const t = tidy(s, 200), part = (x) => (/\p{L}/u.test(x) ? tidy(x) : ''), c = t.lastIndexOf(','), b = t.lastIndexOf(' ');
  if (c >= 0) return { last: part(t.slice(0, c)), first: part(t.slice(c + 1)) };
  return b < 0 ? { last: '', first: part(t) } : { last: part(t.slice(b + 1)), first: part(t.slice(0, b)) };
}
/** How a name is written on the pages: "Ana Rivera". */
export const fullName = ({ first, last }) => [first, last].filter(Boolean).join(' ');
export function scanLink(base, { title = '', code = '', last = '', first = '', due = '', assign = '', problems = '' } = {}) {
  const q = new URLSearchParams();
  for (const [k, v] of [['t', title], ['f', code], ['p', problems], ['l', last], ['g', first], ['d', due], ['m', String(assign || '')]]) if (v) q.set(k, v);
  return base.split('#')[0] + '#' + q;
}
export function readLink(hash) {
  const q = new URLSearchParams(String(hash || '').replace(/^#/, '')), m = q.get('m') || '';
  return { title: tidy(q.get('t')), code: tidy(q.get('f'), 20).replace(/[^\w-]/g, ''), problems: problemList(q.get('p')), last: tidy(q.get('l')), first: tidy(q.get('g')), due: tidy(q.get('d')), assign: /^\d{1,9}$/.test(m) ? MOODLE + m : ASSIGN.test(m) ? m : '' };
}
/** What the assignment is called in Moodle's list: "Written Homework 3" is "Written HW 3" there. */
export const moodleName = (title) => String(title || '').replace(/^Written Homework (?=\d+$)/, 'Written HW ');
/** What a chosen file is, by its type and its ending. A file that says nothing is tried as a photo. */
export function fileSort({ name = '', type = '' }) {
  if (/pdf$/i.test(type) || /\.pdf$/i.test(name)) return 'pdf';
  if (/^image\//i.test(type) || /\.(jpe?g|png|hei[cf]|webp|gif|bmp|tiff?|avif)$/i.test(name)) return 'photo';
  return type || /\.\w+$/.test(name) ? 'other' : 'photo';
}
/** The sentence for a file the scanner cannot take. */
export const notUsable = (name) => `${name} is not a photo or a PDF.` + (/\.(docx?|pages|odt|rtf|pptx?|key|xlsx?|numbers)$/i.test(name) ? ' Export it as a PDF, then choose that.' : ' Choose photos of your pages, or a PDF.');
const plain = (s) => String(s || '').normalize('NFD').replace(/[\u0300-\u036f'’]/g, '').split(/[^\p{L}\p{N}]+/u).filter(Boolean).map((w) => w[0].toUpperCase() + w.slice(1)).join('');
/** Problem numbers as the student or the link gives them: "1 to 2", "1, 2" and "1-2" are all "1-2" (a run); "1, 2, 4" is "1+2+4".
 *  '' when there is no number in it. */
export function problemList(s) {
  const t = tidy(s, 60).replace(/(\d+)\s*(?:-|\u2013|to|through)\s*(\d+)/gi, (all, a, b) => (+b > +a && +b - +a < 20 ? Array.from({ length: +b - +a + 1 }, (_, i) => +a + i).join(' ') : `${a} ${b}`));
  const n = [...new Set((t.match(/\d{1,2}/g) || []).map(Number).filter(Boolean))].sort((a, b) => a - b);
  return n.length > 1 && n.at(-1) - n[0] === n.length - 1 ? `${n[0]}-${n.at(-1)}` : n.join('+');
}
/** "3-4" -> "problems 3 and 4", "5-7" -> "problems 5 to 7", "2" -> "problem 2", "1+2+4" -> "problems 1, 2 and 4". */
export function problemWords(p) {
  const run = /^(\d+)-(\d+)$/.exec(p || ''); if (run) return `problems ${run[1]} ${+run[2] === +run[1] + 1 ? 'and' : 'to'} ${run[2]}`;
  const n = String(p || '').split('+').filter(Boolean); if (!n.length) return '';
  return n.length === 1 ? `problem ${n[0]}` : `problems ${n.slice(0, -1).join(', ')} and ${n.at(-1)}`;
}
/** p3-4-WedFeb10-Set03-RiveraAna-161502.pdf: which problems, the day, the set, whose, the time. The problems and the day come first because
 *  Moodle's file box on a phone shows only about 12 letters of a name; and a set's files sort by problem. The time to the second is in it, so
 *  no two files of a student ever have the same name: Moodle never has to ask whether a new one should replace an old one. */
export function fileName({ last, first, code, title, problems = '', at = new Date() }) {
  const two = (n) => String(n).padStart(2, '0'), en = (o) => at.toLocaleDateString('en-US', o);
  return [problems && `p${problems}`, en({ weekday: 'short' }) + en({ month: 'short' }) + at.getDate(), String(code || '').replace(/^WH(?=\d+$)/, 'Set') || plain(title) || 'Homework',
    plain(last) + plain(first), two(at.getHours()) + two(at.getMinutes()) + two(at.getSeconds())].filter(Boolean).join('-') + '.pdf';
}
