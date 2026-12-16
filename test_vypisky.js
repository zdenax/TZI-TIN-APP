// Kontrola výpisků: vypisky/vypisky.json se načte, sekce mají nadpis, id a tělo, v textu nezůstal LaTeX ani wikilinky,
// banka existuje a AI doplnění zůstala označená. Spuštění: node test_vypisky.js
const fs = require('fs');
const path = require('path');

const banks = JSON.parse(fs.readFileSync(path.join(__dirname, 'vypisky', 'vypisky.json'), 'utf8')).banks;
let chyby = 0;
const chyba = msg => { console.log('CHYBA ' + msg); chyby++; };

for (const [stem, d] of Object.entries(banks)) {
  if (!fs.existsSync(path.join(__dirname, 'banky', stem + '.json'))) chyba(`${stem}: banka v banky/ neexistuje`);
  if (!d.title || !d.date || !d.source || !d.sections.length) chyba(`${stem}: chybí title, date, source nebo sekce`);
  const ids = new Set();
  for (const [i, s] of d.sections.entries()) {
    const jenPodsekce = d.sections[i + 1]?.level > s.level; // nadpis, pod kterým jsou rovnou podnadpisy
    if (!s.heading || !s.id || (!s.body && !jenPodsekce)) chyba(`${stem}: sekce „${s.heading}“ bez nadpisu, id nebo těla`);
    if (ids.has(s.id)) chyba(`${stem}: duplicitní id ${s.id}`);
    ids.add(s.id);
    for (const [re, co] of [[/\$/, '$'], [/\\[A-Za-z]/, 'příkaz LaTeXu'], [/\[\[|\]\]/, 'wikilink'], [/!\[/, 'vložený soubor'], [/<\/?small>/, 'HTML <small>'], [/```/, 'blok kódu']])
      if (re.test(s.heading + s.body)) chyba(`${stem}: „${s.heading}“ obsahuje ${co}`);
  }
  // novější výpisky (od 3. 12.) značí doplnění z AI 🤖 s poznámkou pod čarou místo „Doplněno z Claude“
  if (!d.sections.some(s => s.body.includes('Doplněno z Claude') || s.body.includes('🤖'))) chyba(`${stem}: chybí označení „Doplněno z Claude“ ani 🤖 (zdroj ho obsahuje)`);
  console.log(`${stem}: ${d.sections.length} sekcí`);
}
// md.js: hvězdička jako značka (Γ*, ⊢*, x*x) nesmí otevřít kurzívu, *Příklad:* ano
{
  const vm = require('vm'), ctx = {}; vm.createContext(ctx);
  for (const f of ['ui/fmt.js', 'ui/md.js']) vm.runInContext(fs.readFileSync(path.join(__dirname, f), 'utf8'), ctx);
  const g = t => vm.runInContext('gInline', ctx)(t);
  for (const [vstup, cekam] of [['**Γ*** jsou slova, η ∈ Γ* se', '<b>Γ</b>* jsou slova, η ∈ Γ* se'],
    ['(q, x*x, B*A) ⊢* (q, *x, *A)', '(q, x*x, B*A) ⊢* (q, *x, *A)'], ['*Příklad:* a ⇒* b', '<i>Příklad:</i> a ⇒* b']])
    if (g(vstup) !== cekam) chyba(`md.js kurzíva: „${vstup}“ → „${g(vstup)}“`);
  if (g('\ue000a\ue001 \ue002b\ue003') !== '<u>a</u> <small>b</small>') chyba('md.js: podtržení nebo drobný text');
  if (vm.runInContext('mdRender', ctx)('- a\n  - b\n- c') !== '<ul><li>a<ul><li>b</li></ul></li><li>c</li></ul>') chyba('md.js: vnořená odrážka');
}
// cvičení: stejné kontroly textu, banka existuje, id sekcí jsou unikátní
const cv = path.join(__dirname, 'vypisky', 'cviceni.json');
if (fs.existsSync(cv)) for (const [id, d] of Object.entries(JSON.parse(fs.readFileSync(cv, 'utf8')).seminars)) {
  if (d.bank && !fs.existsSync(path.join(__dirname, 'banky', d.bank + '.json'))) chyba(`cvičení ${id}: banka ${d.bank} neexistuje`);
  if (!d.title || !d.date || !d.source || !d.sections.length) chyba(`cvičení ${id}: chybí title, date, source nebo sekce`);
  const ids = new Set();
  for (const s of d.sections) {
    if (!s.heading || !s.id || (!s.body && s.level !== 2)) chyba(`cvičení ${id}: sekce „${s.heading}“ bez nadpisu, id nebo těla`);
    if (ids.has(s.id)) chyba(`cvičení ${id}: duplicitní id ${s.id}`);
    ids.add(s.id);
    for (const [re, co] of [[/\$/, '$'], [/\\[A-Za-z]/, 'příkaz LaTeXu'], [/\[\[|\]\]/, 'wikilink'], [/!\[/, 'vložený soubor'], [/<\/?small>/, 'HTML <small>'], [/```/, 'blok kódu']])
      if (re.test(s.heading + s.body)) chyba(`cvičení ${id}: „${s.heading}“ obsahuje ${co}`);
  }
  if (!d.sections.some(s => s.body.includes('Doplněno z Claude'))) chyba(`cvičení ${id}: chybí označení „Doplněno z Claude“`);
  console.log(`cvičení ${id}: ${d.sections.length} sekcí`);
}
console.log(chyby ? `${chyby} chyb` : 'OK');
process.exit(chyby ? 1 : 0);
