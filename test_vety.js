// Test režimu „Věty a tvrzení“: syntaxe ui/novy.html, rub kartičky (vetaHtml) a tvar banky banky/vety/vety.json.
// Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026).
// Spuštění:  node test_vety.js
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');

const html = fs.readFileSync(path.join(__dirname, 'ui/novy.html'), 'utf8');
const js = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n');
new vm.Script(js, {filename: 'ui/novy.html'});
assert(!/learnMode|renderLearn|toLearn/.test(js), 'zbytek starého učení po stupních');

// rub kartičky a položka seznamu Učit se: funkce vetaHtml přímo z UI (s fmt z ui/fmt.js)
const start = js.indexOf('// ── Věty a tvrzení ──'), end = js.indexOf('function showLearn');
assert(start > 0 && end > start, 'vetaHtml v novy.html nenalezeno');
const ctx = {esc: s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'ui/fmt.js'), 'utf8') + js.slice(start, end) + '\nthis.vetaHtml = vetaHtml;', ctx);
const h = ctx.vetaHtml({learn: 'Slovo je ⟦rozpoznáno⟧, když a_1 < b.', why: 'čte znak po znaku', solution: 'x\n\nZdroj: výpisky z přednášky 5. 11. 2026.'});
assert(h.includes('<b>rozpoznáno</b>') && h.includes('a<sub>1</sub> &lt; b'), h);
assert(h.includes('<span class="why">Slovně: čte znak po znaku</span>') && h.includes('Zdroj: výpisky z přednášky 5. 11. 2026.'), h);
assert(!ctx.vetaHtml({learn: 'bez', solution: 'bez\n\nZdroj: z.'}).includes('why'), 'bez „Slovně“');

// banka
const bank = JSON.parse(fs.readFileSync(path.join(__dirname, 'banky/vety/vety.json'), 'utf8')).questions;
const other = new Set();
for (const f of fs.readdirSync(path.join(__dirname, 'banky')).filter(f => f.endsWith('.json')))
  for (const q of JSON.parse(fs.readFileSync(path.join(__dirname, 'banky', f), 'utf8')).questions) other.add(q.id);
const ids = new Set(), fronts = new Set();
for (const q of bank) {
  assert(q.type === 'input' && q.reveal === true && q.veta === true, q.id);
  assert(/^v\w+-\d+$/.test(q.id) && !ids.has(q.id) && !other.has(q.id), 'id: ' + q.id); // id = klíč postupu, nesmí kolidovat
  ids.add(q.id);
  assert(!fronts.has(q.text.toLowerCase()), 'stejný líc dvou kartiček: ' + q.text); // líc musí určit jedinou větu
  fronts.add(q.text.toLowerCase());
  assert(q.category && q.lecture && q.text && q.solution && q.learn, q.id);
  assert(q.solution.startsWith(q.learn.replace(/[⟦⟧]/g, '')), 'learn ≠ solution: ' + q.id); // rub = přesně věta z výpisků
  assert(/Zdroj: výpisky z přednášky/.test(q.solution), q.id);
  assert(!/🤖/.test(q.solution) || /🤖 = doplněno z AI/.test(q.solution), 'neoznačený doplněk AI: ' + q.id);
}
console.log(`vety: ${bank.length} vět, ${new Set(bank.map(q => q.category)).size} přednášek, OK`);
