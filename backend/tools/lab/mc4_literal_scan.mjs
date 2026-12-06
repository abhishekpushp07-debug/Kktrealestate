// MC4-r1 (Q-208): every text literal in frontend/src (toasts, empty states, titles, placeholders, labels that only
// appear on an action) run through the Standard English wording layer; any forbidden word left (any case) is a finding.
// node tools/lab/mc4_literal_scan.mjs /app/frontend/src /tmp/literals.json
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [src, out] = process.argv.slice(2);
const tmp = path.join(fs.mkdtempSync("/tmp/mc4lit-"), "wording.mjs");
fs.copyFileSync(path.join(src, "lib/wording.js"), tmp);
const W = await import(pathToFileURL(tmp).href);
W.applyWording({
  wording: "standard_english",
  company_display_name: "Acme Homes",
});

const FORBIDDEN = /\bP5\b|\bRoznamcha\b|\bCounter\b|\bKKT\b|[\u0900-\u097F]+/i;
// all-lowercase, no spaces: a key / route / stored code, never shown — but not a stylised title like "roznamcha."
const CODE = /^(?![a-z]+\.$)[a-z0-9_/:?=&{}$.@-]+$/;
const EXPR = /[()=]|\w\.\w|,$/; // an expression / dotted key caught by the text heuristics, not words
const LIT = /"((?:[^"\\\n]|\\.)*)"|'((?:[^'\\\n]|\\.)*)'|`((?:[^`\\]|\\.)*)`/g;
const JSX = />([^<>{}\n]*[A-Za-z][^<>{}\n]*)</g;
const SKIP = ["components/ui/", "lib/wording.js"];
const HINDI_OK = ["templates", "Templates", "hindi", "Hindi", "lang"]; // the Hindi message templates / language pick

const shown = [];
const codes = [];
let files = 0;
let pieces = 0;
const walk = (d) =>
  fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(d, e.name);
    return e.isDirectory() ? walk(p) : /\.jsx?$/.test(e.name) ? [p] : [];
  });
for (const f of walk(src)) {
  const rel = path.relative(src, f);
  if (SKIP.some((s) => rel.startsWith(s) || rel === s)) continue;
  files += 1;
  const lines = fs.readFileSync(f, "utf8").split("\n");
  lines.forEach((line, i) => {
    const s = line.trim();
    if (
      s.startsWith("//") ||
      s.startsWith("*") ||
      s.startsWith("/*") ||
      s.startsWith("import ")
    )
      return;
    const found = [];
    for (const m of line.matchAll(LIT))
      found.push((m[1] ?? m[2] ?? m[3]).replace(/\$\{[^}]*\}/g, ""));
    for (const m of line.matchAll(JSX)) found.push(m[1]);
    if (/^[^<>{}"'`]*[A-Za-z][^<>{}"'`]*$/.test(s) && !/[=;(]$/.test(s))
      found.push(s); // multi-line JSX text
    for (const t of found) {
      if (!FORBIDDEN.test(t)) continue;
      pieces += 1;
      const after = W.std(t);
      const m = after.match(FORBIDDEN);
      if (!m) continue;
      if (
        /[\u0900-\u097F]/.test(m[0]) &&
        HINDI_OK.some((h) => rel.includes(h) || line.includes(h))
      )
        continue;
      const hit = {
        at: `${rel}:${i + 1}`,
        word: m[0],
        text: t.slice(0, 120),
        after: after.slice(0, 120),
      };
      (CODE.test(t.trim()) || EXPR.test(t.trim()) ? codes : shown).push(hit);
    }
  });
}
fs.writeFileSync(
  out,
  JSON.stringify({ files, pieces_with_words: pieces, shown, codes }, null, 1),
);
console.log(
  `files ${files} · literals with a word ${pieces} · forbidden left shown ${shown.length} · codes ${codes.length}`,
);
process.exit(shown.length ? 1 : 0);
