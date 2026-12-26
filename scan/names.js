// names.js: what the link carries, and file names. No page needed (tested in node).
// Everything travels after the # of the address, which browsers never send to a server:
//   #t=Written Homework 3 & f=WH03 & l=Rivera & g=Ana & d=Monday, Feb 15 & m=12345   (title, file code, last name, given
//   name, when it is due, the number of the Moodle assignment). Only a NUMBER is taken for Moodle, never an address, so a doctored link
//   cannot send a student to another site.
export const MOODLE = 'https://moodle.earlham.edu/mod/assign/view.php?id=';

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
export function scanLink(base, { title = '', code = '', last = '', first = '', due = '', cmid = '' } = {}) {
  const q = new URLSearchParams();
  for (const [k, v] of [['t', title], ['f', code], ['l', last], ['g', first], ['d', due], ['m', String(cmid || '')]]) if (v) q.set(k, v);
  return base.split('#')[0] + '#' + q;
}
export function readLink(hash) {
  const q = new URLSearchParams(String(hash || '').replace(/^#/, '')), m = q.get('m') || '';
  return { title: tidy(q.get('t')), code: tidy(q.get('f'), 20).replace(/[^\w-]/g, ''), last: tidy(q.get('l')), first: tidy(q.get('g')), due: tidy(q.get('d')), cmid: /^\d{1,9}$/.test(m) ? m : '' };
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
/** RiveraAna-WH03.pdf */
export function fileName({ last, first, code, title }) { return `${plain(last) + plain(first) || 'Homework'}-${code || plain(title) || 'Homework'}.pdf`; }
