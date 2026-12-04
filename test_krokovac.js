// Krokovač (ui/krokovac.html): simulace automatů z AUT musí dát výpočty z výpisků 19. 11. a Domácího cvičení 9.
// Spuštění: node test_krokovac.js
const fs = require('fs'), path = require('path'), vm = require('vm');
const html = fs.readFileSync(path.join(__dirname, 'ui', 'krokovac.html'), 'utf8');
const aut = html.match(/const AUT = \{[\s\S]*?\n\};/)[0], sim = html.match(/function simulate\(\) \{[\s\S]*?\n\}/)[0];
const ctx = {}; vm.createContext(ctx);
vm.runInContext(`${aut}\nlet aut, word;\n${sim}\nthis.run = (a, w) => { aut = a; word = w; return simulate().map(x => '(' + x.s.q + ', ' + (x.s.w || 'e') + ', ' + (x.s.st.join('') || 'e') + ')'); };`, ctx);
let chyby = 0;
const ok = (a, w, cekam) => { const got = ctx.run(a, w).join(' ⊢ '); if (got !== cekam) { console.log(`CHYBA ${a} ${w}:\n  ${got}\n  čekám ${cekam}`); chyby++; } };
ok('tab', 'aba', '(q₀, aba, Z₀) ⊢ (q₀, ba, AZ₀) ⊢ (q₁, a, BZ₀) ⊢ (q₂, e, AZ₀)');
ok('u1', 'aba', '(q₀, aba, Z₀) ⊢ (q₀, ba, A) ⊢ (q₁, a, B) ⊢ (q₂, e, e)');
ok('u1', 'abb', '(q₀, abb, Z₀) ⊢ (q₀, bb, A) ⊢ (q₁, b, B)');
ok('u3', '0011', '(q₁, 0011, Z) ⊢ (q₁, 011, AZ) ⊢ (q₁, 11, AAZ) ⊢ (q₂, 1, AZ) ⊢ (q₂, e, Z) ⊢ (q₂, e, e)');
ok('u3', '0010', '(q₁, 0010, Z) ⊢ (q₁, 010, AZ) ⊢ (q₁, 10, AAZ) ⊢ (q₂, 0, AZ)');
console.log(`krokovač: chyb ${chyby}`);
process.exit(chyby ? 1 : 0);
