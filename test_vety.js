// Test režimu „Řekni větu“: syntaxe ui/novy.html, skrývání věty při učení a tvar banky banky/vety/vety.json.
// Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026).
// Spuštění:  node test_vety.js
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');

const html = fs.readFileSync(path.join(__dirname, 'ui/novy.html'), 'utf8');
const js = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n');
new vm.Script(js, {filename: 'ui/novy.html'});

// učení: funkce se vezmou přímo z UI (od značky po renderLearn)
const start = js.indexOf('// ── Řekni větu: učení ──'), end = js.indexOf('function renderLearn');
assert(start > 0 && end > start, 'učení v novy.html nenalezeno');
const ctx = {};
vm.runInNewContext(js.slice(start, end) + '\nthis.learnStages = learnStages; this.learnText = learnText;', ctx);
const {learnStages, learnText} = ctx;
const L = 'Slovo je ⟦rozpoznáno⟧ konečným automatem, když je ⟦celé přečteno⟧.\nL(A) = {w}';
assert.deepStrictEqual([...learnStages({learn: L})], [0, 1, 2]);
assert.deepStrictEqual([...learnStages({learn: 'bez klíčových slov'})], [0, 2]); // bez tučných slov se skrývání slov přeskočí
assert.strictEqual(learnText(L, 0), 'Slovo je rozpoznáno konečným automatem, když je celé přečteno.\nL(A) = {w}');
assert.strictEqual(learnText(L, 1), 'Slovo je […] konečným automatem, když je […].\nL(A) = {w}');
assert.strictEqual(learnText(L, 2), 'Slovo je rozpoznáno …\n…');

// banka
const bank = JSON.parse(fs.readFileSync(path.join(__dirname, 'banky/vety/vety.json'), 'utf8')).questions;
const other = new Set();
for (const f of fs.readdirSync(path.join(__dirname, 'banky')).filter(f => f.endsWith('.json')))
  for (const q of JSON.parse(fs.readFileSync(path.join(__dirname, 'banky', f), 'utf8')).questions) other.add(q.id);
const ids = new Set();
for (const q of bank) {
  assert(q.type === 'input' && q.reveal === true && q.veta === true, q.id);
  assert(/^v\w+-\d+$/.test(q.id) && !ids.has(q.id) && !other.has(q.id), 'id: ' + q.id); // id = klíč postupu, nesmí kolidovat
  ids.add(q.id);
  assert(q.category && q.lecture && q.text && q.solution && q.learn, q.id);
  assert(q.solution.startsWith(learnText(q.learn, 0)), 'learn ≠ solution: ' + q.id); // učí se přesně ta věta, která se pak ukáže
  assert(/Zdroj: výpisky z přednášky/.test(q.solution), q.id);
  assert(!/🤖/.test(q.solution) || /🤖 = doplněno z AI/.test(q.solution), 'neoznačený doplněk AI: ' + q.id);
}
console.log(`vety: ${bank.length} vět, ${new Set(bank.map(q => q.category)).size} přednášek, OK`);
