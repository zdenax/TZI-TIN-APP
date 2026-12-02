#!/usr/bin/env python3
"""Vygeneruje speciální sadu „Rychlokurz: gramatiky a zásobníkové automaty“ do banky/08z-rychlokurz.json (id 8z-N).

Sada se projíždí „Vše popořadě“: každá položka má pole `theory` (krátký výklad, novy.html ho ukáže
nejdřív samotné) a za ním otázku na tu látku. Pořadí = výuková posloupnost: přepis a gramatika,
úlohy ze cvičení, Chomského typy; pak zásobníkový automat, situace a krok, dva způsoby přijímání,
příklady z přednášky, determinismus a závěr přednášky; nakonec propojení gramatik a automatů a shrnutí.

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).

Obsah je jen to, co bylo na přednáškách 12. 11. 2026 (gramatiky) a 19. 11. 2026 (zásobníkové automaty)
a na cvičení 19. 11. 2026 (vault TZI1). Chytil (Automaty a gramatiky, kap. 3.1–3.3 a 4.4) slouží jen ke kontrole
správnosti; odkazy na něj jsou jen ve vysvětlení a řešení, ne v textu otázky, možnostech ani výkladu.
Všechna odvození, výpočty zásobníkových automatů, jazyky a počty kroků se tu počítají a ověřují
(prohledávání přepisů, simulace všech výpočtů ZA), ne ručně v JSON. Skript hlídá i délku možností
(správná nesmí být poznat podle délky) a zakázané odkazy na číslování z knihy v textu otázek.
Id 8z-N jsou číslovaná od 1 bez mezer podle pořadí v tomto souboru (postup k sadě se při přepisu vynuloval).
Zapisuje se JEN banky/08z-rychlokurz.json.
Spuštění:  python3 build_bank_rychlokurz.py
"""
import itertools
import json
import re
from collections import deque
from pathlib import Path

from build_bank_6 import MAX_LONGEST, MAX_RATIO

HERE = Path(__file__).parent
OUT = HERE / "banky" / "08z-rychlokurz.json"
CHECKS = 0
G12, Z19, CV = "Přednáška 12. 11.", "Přednáška 19. 11.", "Cvičení 19. 11."
RULES_HINT = "čísla pravidel v pořadí použití, bez mezer, např. 312"
RULES_HINT_SP = "čísla pravidel v pořadí použití oddělená mezerou, např. 2 10 9"
YN = "ano nebo ne (bez tečky)"


def check(cond, msg=""):
    global CHECKS
    assert cond, msg
    CHECKS += 1


# ── přepisy: slovo = řetězec, symboly jsou jednopísmenné ──

def steps(form, rules):
    """Všechny přímé přepisy: (číslo pravidla od 1, pozice, výsledek)."""
    out = []
    for i, (x, y) in enumerate(rules, 1):
        for p in range(len(form) - len(x) + 1):
            if form.startswith(x, p):
                out.append((i, p, form[:p] + y + form[p + len(x):]))
    return out


def follows(start, rules, seq, target):
    """Jde ze start dojít do target přesně posloupností pravidel seq (na nějakých místech)?"""
    forms = {start}
    for r in seq:
        forms = {z for f in forms for i, _, z in steps(f, rules) if i == r}
    return target in forms


def language(start, rules, terminals, maxlen, slack=4):
    """Terminální slova do délky maxlen odvoditelná ze start (formy omezené délkou maxlen + slack)."""
    seen, todo, out = {start}, deque([start]), set()
    while todo:
        f = todo.popleft()
        if all(c in terminals for c in f):
            if len(f) <= maxlen:
                out.add(f)
            continue
        for _, _, z in steps(f, rules):
            if len(z) <= maxlen + slack and z not in seen:
                seen.add(z)
                todo.append(z)
    return out


def min_steps(start, rules, target, limit=12):
    dist, todo = {start: 0}, deque([start])
    while todo:
        f = todo.popleft()
        if f == target:
            return dist[f]
        if dist[f] >= limit:
            continue
        for _, _, z in steps(f, rules):
            if z not in dist and len(z) <= len(target) + 2:
                dist[z] = dist[f] + 1
                todo.append(z)
    return None


# ── zásobníkový automat: delta[(q, a nebo "", X)] = [(q', slovo do zásobníku)], vrchol vlevo ──

def pda_runs(delta, q0, z0, w, limit=60):
    """Všechny dosažitelné situace (q, zbytek, zásobník) ze (q0, w, z0)."""
    start = (q0, w, z0)
    seen, todo = {start}, deque([start])
    while todo:
        q, rest, st = todo.popleft()
        if not st:
            continue  # prázdný zásobník: žádný krok
        nxt = [(p, rest, eta + st[1:]) for p, eta in delta.get((q, "", st[0]), [])]
        if rest:
            nxt += [(p, rest[1:], eta + st[1:]) for p, eta in delta.get((q, rest[0], st[0]), [])]
        for s in nxt:
            if s not in seen and len(s[2]) <= limit:
                seen.add(s)
                todo.append(s)
    return seen


def acc_final(delta, q0, z0, F, w):
    return any(r == "" and q in F for q, r, _ in pda_runs(delta, q0, z0, w))


def acc_empty(delta, q0, z0, w):
    return any(r == "" and st == "" for _, r, st in pda_runs(delta, q0, z0, w))


def pda_trace(delta, rules_order, q0, z0, w, seq):
    """Výpočet podle čísel instrukcí seq; vrátí seznam situací. rules_order[i-1] = (q, a, X, q', eta)."""
    sit = [(q0, w, z0)]
    for r in seq:
        q, a, X, p, eta = rules_order[r - 1]
        cq, rest, st = sit[-1]
        check(cq == q and st[:1] == X and (a == "" or rest[:1] == a), f"instrukce {r} nejde použít v {sit[-1]}")
        check((p, eta) in delta[(q, a, X)])
        sit.append((p, rest[1:] if a else rest, eta + st[1:]))
    return sit


def words(alpha, n):
    return ["".join(t) for k in range(n + 1) for t in itertools.product(alpha, repeat=k)]


def deterministic(delta, sigma):
    for (q, a, X), v in delta.items():
        if len(v) > 1:
            return False
        if a == "" and v and any(delta.get((q, b, X)) for b in sigma):
            return False
    return True


# ── zápis ──

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def sit_txt(s, z_names=None):
    q, rest, st = s
    q = q[0] + q[1:].translate(SUB) if len(q) > 1 and q[1:].isdigit() else q
    st = st.replace("Z0", "Z₀") if z_names is None else st
    return f"({q}, {rest or 'e'}, {st or 'e'})"


Q = []


def add(qd):
    Q.append(qd)


def choice(theory, text, correct, wrong, explanation):
    opts = dict(zip("ABCD", [correct] + wrong))
    add({"type": "choice", "theory": theory, "text": text, "options": opts, "correct": ["A"],
         "explanation": explanation})


def inp(theory, text, answer, hint, solution):
    add({"type": "input", "theory": theory, "text": text, "answer": answer, "hint": hint, "solution": solution})


def reveal(theory, text, solution):
    add({"type": "input", "reveal": True, "theory": theory, "text": text, "solution": solution})


# ════════════════ ČÁST 1: GRAMATIKY ════════════════

# — přepis a gramatika (přednáška 12. 11.) —
choice(
    "Přepisovací systém je R = (V, P): V je konečná abeceda, P konečná množina pravidel u → v (u, v ∈ V*).\n"
    "Přímý přepis u ⇒ z: ve slově u najdu levou stranu x nějakého pravidla x → y a nahradím ji pravou stranou y. "
    "Okolí zůstane: u = vxw, z = vyw. Jedno pravidlo, jednou.",
    "Co je přímý přepis u ⇒ z?",
    "Jedno použití jednoho pravidla x → y na jeden výskyt x ve slově u.",
    ["Použití všech pravidel z P najednou, každého na první výskyt v u.",
     "Nahrazení všech výskytů levé strany x ve slově u pravou stranou y.",
     "Řetěz několika použití pravidel, na jehož konci vznikne slovo z."],
    "u = vxw a z = vyw, kde x → y ∈ P. Řetěz kroků je až u ⇒* z. Chytil, Def. 3.1.2, s. 118. " + G12)

R1 = [("01", "10"), ("10", "01")]
check(follows("00110", R1, [2, 2], "00011"))
check(min_steps("00110", R1, "00011") == 2)
inp(
    "Přepis (odvození) u ⇒* z je řetěz přímých přepisů u ⇒ u₁ ⇒ … ⇒ z.\n"
    "U odvození podtrhni přepsanou část a nad ⇒ napiš číslo pravidla.",
    "Přepisovací systém: V = {0, 1}, pravidla (1) 01 → 10, (2) 10 → 01. Odvození 00110 ⇒ 00101 ⇒ 00011: "
    "napiš čísla použitých pravidel.",
    "22", RULES_HINT,
    "Oba kroky pravidlem 2 (10 → 01): nejdřív poslední dvojice 10 v 00110, pak 10 na 3.–4. místě v 00101. "
    "Chytil, Př. 3.1.3, s. 118–119. " + G12)

inp(
    "Odvození smí mít i nula kroků: ⇒* je reflexivní, každé slovo se přepíše samo na sebe.",
    "Přepisovací systém: V = {0, 1}, pravidla (1) 01 → 10, (2) 10 → 01. Platí 0110 ⇒* 0110?",
    "ano", YN,
    "Ano, odvození bez kroku je dovolené, ⇒* je reflexivní a tranzitivní uzávěr ⇒. Chytil, s. 118. " + G12)
check(follows("0110", R1, [], "0110"))

choice(
    "Odvození je minimální, když se v něm žádné slovo neopakuje.\n"
    "Platí lemma o minimálním odvození: když u ⇒* z, existuje i minimální odvození. Úsek mezi dvěma stejnými slovy "
    "se vypustí.",
    "Kdy je odvození u₁ ⇒ u₂ ⇒ … ⇒ uₙ minimální?",
    "Když se v něm žádné slovo neopakuje.",
    ["Když má nejmenší možný počet kroků.",
     "Když se každé pravidlo použije nejvýš jednou.",
     "Když je výsledné slovo nejkratší možné."],
    "uᵢ ≠ uⱼ pro i ≠ j. Minimální odvození nemusí být nejkratší, jen se v něm nic neopakuje. "
    "Chytil, s. 118–119. " + G12)

choice(
    "Generativní gramatika je G = (Π, Σ, S, P):\n"
    "• Π neterminály (velká písmena), Σ terminály (malá písmena, číslice), Π ∩ Σ = ∅,\n"
    "• S ∈ Π počáteční symbol,\n"
    "• P pravidla α → β; levá strana α obsahuje aspoň jeden neterminál, pravá strana může být cokoli, i e.",
    "Gramatika má Π = {S, B} a Σ = {a, b}. Které pravidlo v ní NENÍ dovolené?",
    "ab → ba",
    ["aB → Ba", "S → e", "B → aSb"],
    "Levá strana ab neobsahuje žádný neterminál. aB → Ba je dovolené (B vlevo je), S → e také (pravá strana smí "
    "být prázdná). Chytil, Def. 3.1.5, s. 119. " + G12)

G7 = [("S", "aBb"), ("B", "aCc"), ("C", "bBa"), ("B", "a"), ("C", "b")]
G7TXT = ("Gramatika: Π = {S, B, C}, Σ = {a, b, c}, pravidla (1) S → aBb, (2) B → aCc, (3) C → bBa, (4) B → a, "
         "(5) C → b.")
choice(
    "Jazyk gramatiky: L(G) = {w ∈ Σ*; S ⇒* w}. Jsou to slova jen z terminálů, která jde odvodit z S.\n"
    "Slovo, ve kterém ještě je neterminál, je jen mezikrok odvození a do L(G) nepatří.",
    G7TXT + " Platí S ⇒ aBb. Patří aBb do L(G)?",
    "Ne, obsahuje neterminál B, v L(G) jsou jen slova z Σ*.",
    ["Ano, protože ho jde odvodit z počátečního symbolu S.",
     "Ano, každé slovo, které vznikne odvozením, je v L(G).",
     "Ne, protože v něm není stejný počet symbolů a a b."],
    "L(G) obsahuje jen terminální slova. aBb se odvozuje dál, např. pravidlem 4 na aab ∈ L(G). " + G12)
check(follows("S", G7, [1], "aBb") and follows("S", G7, [1, 4], "aab"))

inp(
    "V gramatice se odvozuje stejně jako v přepisovacím systému: podtrhni neterminál, který přepisuješ, "
    "a nad ⇒ napiš číslo pravidla.",
    G7TXT + " Napiš čísla pravidel odvození S ⇒* aabaacb.",
    "1234", RULES_HINT,
    "S ⇒(1) aBb ⇒(2) aaCcb ⇒(3) aabBacb ⇒(4) aabaacb. Je to jediné odvození tohoto slova (ověřeno výpočtem). " + G12)
check(follows("S", G7, [1, 2, 3, 4], "aabaacb"))
check(all(not follows("S", G7, list(s), "aabaacb") for s in itertools.product(range(1, 6), repeat=4) if list(s) != [1, 2, 3, 4]))

choice(
    "Analytická gramatika má stejné (Π, Σ, S, P), ale neterminál musí být na PRAVÉ straně pravidla "
    "a L(G) = {w ∈ Σ*; w ⇒* S}: slovo se přepisuje zpátky na S, jako při rozboru věty.\n"
    "Obrácením šipek se z generativní gramatiky stane analytická se stejným jazykem.",
    "Čím se liší analytická gramatika od generativní?",
    "Má neterminál vpravo a slovo přepisuje na S, generativní ho z S odvozuje.",
    ["Nemá počáteční symbol, slovo přijme, když z něj zmizí všechny terminály.",
     "Smí mít jen pravidla tvaru X → aY, generativní smí mít pravidla libovolná.",
     "Generuje vždy konečný jazyk, generativní gramatika i jazyk nekonečný."],
    "Generativní: neterminál vlevo, S ⇒* w. Analytická: neterminál vpravo, w ⇒* S. Chytil, Def. 3.1.8, s. 123–124. " + G12)

# — cvičení 19. 11., úloha 1: 0ⁿ1ⁿ —
G01 = [("S", "0S1"), ("S", "01")]
choice(
    "Cvičení, úloha 1: gramatika pro {0ⁿ1ⁿ; n ≥ 1}.\n"
    "Pravidlo S → 0S1 přidá najednou jednu 0 vlevo a jednu 1 vpravo, počty tedy zůstanou stejné. "
    "Pravidlo S → 01 odvození ukončí (S zmizí).\n"
    "S → e místo S → 01 by do jazyka přidalo prázdné slovo, které tam při n ≥ 1 není.",
    "Která gramatika (Π = {S}, Σ = {0, 1}) generuje přesně {0ⁿ1ⁿ; n ≥ 1}?",
    "S → 0S1, S → 01",
    ["S → 0S1, S → e", "S → 0S, S → S1, S → 01", "S → 01S, S → 01"],
    "S → e přidá prázdné slovo; 0S a S1 zvlášť rozbijí počty (vznikne 001); 01S, 01 dá slova 01, 0101, … "
    "Ověřeno výpočtem do délky 10. " + CV)
target = {"0" * n + "1" * n for n in range(1, 6)}
check(language("S", G01, "01", 10) == target)
check(language("S", [("S", "0S1"), ("S", "")], "01", 10) == target | {""})
check("001" in language("S", [("S", "0S"), ("S", "S1"), ("S", "01")], "01", 6))
check(language("S", [("S", "01S"), ("S", "01")], "01", 10) == {"01" * n for n in range(1, 6)})

inp(
    "Gramatika z úlohy 1: (1) S → 0S1, (2) S → 01. Každé použití pravidla 1 přidá jednu dvojici 0…1, pravidlo 2 dá "
    "poslední dvojici 01 doprostřed.",
    "Gramatika: Π = {S}, Σ = {0, 1}, pravidla (1) S → 0S1, (2) S → 01. Napiš čísla pravidel odvození S ⇒* 000111.",
    "112", RULES_HINT,
    "S ⇒(1) 0S1 ⇒(1) 00S11 ⇒(2) 000111. Tedy S ⇒* 000111 a 000111 ∈ L(G). " + CV)
check(follows("S", G01, [1, 1, 2], "000111"))

inp(
    "Na slovo 0ⁿ1ⁿ je potřeba (n − 1)× pravidlo 1 a jednou pravidlo 2.",
    "Gramatika: Π = {S}, Σ = {0, 1}, pravidla (1) S → 0S1, (2) S → 01. Kolik kroků má odvození slova 0000011111?",
    "5", "číslo",
    "4× pravidlo 1 a 1× pravidlo 2: S ⇒ 0S1 ⇒ 00S11 ⇒ 000S111 ⇒ 0000S1111 ⇒ 0000011111. " + CV)
check(min_steps("S", G01, "0000011111") == 5)

choice(
    "Stejný postup funguje i pro jiný poměr počtů: opakující se pravidlo přidá jednu „jednotku“ jazyka, "
    "ukončovací pravidlo dá nejkratší slovo.",
    "Jak upravit gramatiku, aby generovala {0ⁿ1²ⁿ; n ≥ 1} (za každou nulu dvě jedničky)?",
    "S → 0S11, S → 011",
    ["S → 0S1, S → 011", "S → 00S1, S → 001", "S → 0S11, S → e"],
    "Každá 0 musí přinést dvě 1 a nejkratší slovo je 011. S → 0S1 s S → 011 dá 0ⁿ1ⁿ⁺¹ (00111), 00S1 obrací poměr na 0²ⁿ1ⁿ, "
    "S → e přidá prázdné slovo. Ověřeno výpočtem do délky 12. " + CV)
check(language("S", [("S", "0S11"), ("S", "011")], "01", 12) == {"0" * n + "1" * (2 * n) for n in range(1, 5)})
check(language("S", [("S", "0S1"), ("S", "011")], "01", 12) == {"0" * n + "1" * (n + 1) for n in range(1, 6)})
check(language("S", [("S", "00S1"), ("S", "001")], "01", 12) == {"0" * (2 * n) + "1" * n for n in range(1, 5)})
check("" in language("S", [("S", "0S11"), ("S", "")], "01", 12))

reveal(
    "Na papír: odvoď sám 000111 v gramatice S → 0S1, S → 01. U každého kroku podtrhni přepisované S, nad ⇒ napiš číslo "
    "pravidla a urči v, x, w (okolí a přepsanou část). Až pak odkryj řešení.",
    "Gramatika: (1) S → 0S1, (2) S → 01. Rozepiš odvození S ⇒* 000111 po přímých přepisech (u = vxw, z = vyw).",
    "krok 1: S, v = e, x = S, w = e, pravidlo 1 → 0S1\n"
    "krok 2: 0S1, v = 0, x = S, w = 1, pravidlo 1 → 00S11\n"
    "krok 3: 00S11, v = 00, x = S, w = 11, pravidlo 2 → 000111\n"
    "S ⇒(1) 0S1 ⇒(1) 00S11 ⇒(2) 000111, tedy 000111 ∈ L(G). " + CV)

# — cvičení 19. 11., úloha 2: stejný počet a, b, c —
G3 = [("S", "SaBC"), ("S", "aBC"), ("aB", "Ba"), ("Ba", "aB"), ("aC", "Ca"), ("Ca", "aC"),
      ("BC", "CB"), ("CB", "BC"), ("B", "b"), ("C", "c")]
G3TXT = ("Gramatika pro stejný počet a, b, c: Π = {S, B, C}, Σ = {a, b, c}, pravidla (1) S → SaBC, (2) S → aBC, "
         "(3) aB → Ba, (4) Ba → aB, (5) aC → Ca, (6) Ca → aC, (7) BC → CB, (8) CB → BC, (9) B → b, (10) C → c.")
choice(
    "Cvičení, úloha 2: slova, ve kterých je stejně a, b i c, v libovolném pořadí.\n"
    "1. Počty: pravidla 1 a 2 vyrobí n trojic aBC, každá přidá jedno a, jedno B, jedno C.\n"
    "2. Pořadí: pravidla 3–8 prohazují sousední a, B, C oběma směry, takže jde dostat libovolné pořadí.\n"
    "3. Dokončení: pravidla 9 a 10 přepíšou B → b, C → c.",
    "Proč gramatika pro stejný počet a, b, c prohazuje neterminály B a C, a ne rovnou terminály b a c?",
    "Levá strana pravidla musí obsahovat neterminál, ab → ba dovolené není.",
    ["Prohazování terminálů by z gramatiky udělalo gramatiku typu 0.",
     "Terminál se v gramatice smí objevit jen na pravé straně pravidla.",
     "Pravidla s terminály vlevo by nešlo použít na slovo z Σ*."],
    "V generativní gramatice musí mít každé pravidlo vlevo neterminál; dvojice aB, aC, BC ho obsahují. Terminál vlevo "
    "být smí (aB → Ba), jen ne sám. Typ 0 gramatika je tak jako tak. Chytil, Def. 3.1.5, s. 119; gramatika je "
    "Chytilův Př. 3.1.6 bod 2, s. 120–121. " + CV)
L3 = language("S", G3, "abc", 6, slack=0)
check(L3 == {w for w in words("abc", 6) if w and w.count("a") == w.count("b") == w.count("c")})
check(len(L3) == 96)

inp(
    "Postup na krátké slovo: nejdřív pravidly 1 a 2 vyrob správný počet trojic, pak prohazuj, nakonec přepiš B a C. "
    "Prohazovat smíš jen dvojice, ve kterých je neterminál.",
    G3TXT + " Napiš čísla pravidel odvození S ⇒ aBC ⇒ aCB ⇒ CaB ⇒ caB ⇒ cab.",
    "2 7 5 10 9", RULES_HINT_SP,
    "S ⇒(2) aBC ⇒(7) aCB ⇒(5) CaB ⇒(10) caB ⇒(9) cab. " + CV)
check(follows("S", G3, [2, 7, 5, 10, 9], "cab"))

inp(
    "Nejkratší odvození: kolik trojic je ve slově, tolik pravidel 1 a 2 dohromady; každé b a c stojí jeden krok "
    "(pravidla 9 a 10); prohazuje se jen tam, kde pořadí aBC nesedí.",
    G3TXT + " Kolik kroků má nejkratší odvození slova abcabc?",
    "6", "číslo",
    "S ⇒(1) SaBC ⇒(2) aBCaBC ⇒(9) abCaBC ⇒(10) abcaBC ⇒(9) abcabC ⇒(10) abcabc. Prohazovat netřeba. Ověřeno "
    "prohledáním všech odvození. " + CV)
check(min_steps("S", G3, "abcabc") == 6)
check(follows("S", G3, [1, 2, 9, 10, 9, 10], "abcabc"))

CAA = [1, 1, 2, 7, 5, 10, 4, 9, 9, 10, 3, 10, 9]
check(follows("S", G3, CAA, "caabbcbac"))
reveal(
    "Na papír (hlavní úloha cvičení): odvoď caabbcbac. Tři trojice (1, 1, 2), pak prohazuj a přepisuj zleva. "
    "Podtrhávej a čísluj. Až pak odkryj řešení.",
    G3TXT + " Odvoď S ⇒* caabbcbac.",
    "S ⇒(1) SaBC ⇒(1) SaBCaBC ⇒(2) aBCaBCaBC\n"
    "⇒(7) aCBaBCaBC ⇒(5) CaBaBCaBC ⇒(10) caBaBCaBC\n"
    "⇒(4) caaBBCaBC ⇒(9) caabBCaBC ⇒(9) caabbCaBC\n"
    "⇒(10) caabbcaBC ⇒(3) caabbcBaC ⇒(10) caabbcBac ⇒(9) caabbcbac\n"
    "13 kroků, výsledek jen z terminálů, tedy caabbcbac ∈ L(G). Pořadí kroků je Chytilovo (Př. 3.1.6, s. 120–121), "
    "každý krok ověřen výpočtem. " + CV)

# — Chomského hierarchie (přednáška 12. 11.) —
choice(
    "Chomského rozdělení gramatik podle tvaru pravidel (X, Y ∈ Π, w ∈ Σ*):\n"
    "• typ 0 obecná: α → β, vlevo aspoň jeden neterminál,\n"
    "• typ 1 kontextová: αXβ → αγβ, γ neprázdné (jediná výjimka S → e, pak S není na žádné pravé straně),\n"
    "• typ 2 bezkontextová: X → γ (vlevo jediný neterminál, γ libovolné, i e),\n"
    "• typ 3 regulární: X → wY nebo X → w (nejvýš jeden neterminál, úplně vpravo).",
    "Jaký tvar mají pravidla bezkontextové gramatiky (typ 2)?",
    "X → γ, X ∈ Π, γ ∈ (Π ∪ Σ)*",
    ["αXβ → αγβ, X ∈ Π, γ ∈ (Π ∪ Σ)⁺", "X → wY nebo X → w, w ∈ Σ*", "α → β, α obsahuje neterminál"],
    "Vlevo jediný neterminál, přepíše se bez ohledu na okolí; pravá strana smí být i prázdná. "
    "Chytil, Def. 3.2.1 bod 3, s. 124. " + G12)

choice(
    "Kontextová gramatika (typ 1) přepíše neterminál X na neprázdné γ, ale jen když ho obklopuje α vlevo a β vpravo. "
    "Okolí α, β zůstane beze změny.",
    "Proč se gramatice typu 1 říká kontextová?",
    "Neterminál X se přepíše jen tehdy, když ho obklopuje okolí α a β.",
    ["Neterminál X se přepíše vždy, bez ohledu na to, co stojí kolem něj.",
     "Pravidla přepisují jen terminály, a to podle sousedních symbolů.",
     "Pravidla smí slovo zkracovat, když to dovolí okolí α a β."],
    "Pravidlo αXβ → αγβ: X se změní na γ v kontextu α, β. Přepis bez ohledu na okolí je typ 2 (bezkontextová). "
    "Zkracovat slovo kontextová gramatika nesmí (γ je neprázdné). Chytil, Pozn. 3.2.3 a 3.2.4, s. 125. " + G12)


def typ(left, right, N="SXYZB C".replace(" ", "")):
    """Nejvyšší typ jednoho pravidla podle Chytila, Def. 3.2.1 (bez speciálního S → e)."""
    isN = lambda c: c in N
    t = 0
    if any(isN(c) for c in left):
        for i, c in enumerate(left):
            if isN(c):
                a, b = left[:i], left[i + 1:]
                if right.startswith(a) and right.endswith(b) and len(right) - len(a) - len(b) >= 1:
                    t = 1
    if len(left) == 1 and isN(left):
        t = 2
        nn = [i for i, c in enumerate(right) if isN(c)]
        if not nn or (len(nn) == 1 and nn[0] == len(right) - 1):
            t = 3
    return t


for l, r, ans, why in [
    ("S", "0S1", "2", "vlevo jeden neterminál, ale vpravo stojí za neterminálem terminál 1, regulární tedy ne"),
    ("X", "aY", "3", "neterminál je jen jeden a úplně vpravo"),
    ("aB", "Ba", "0", "vlevo dva symboly (bezkontextové ne) a mění se obě pozice, tvar αXβ → αγβ to není"),
    ("aXb", "aYZb", "1", "X v kontextu a…b se přepíše na neprázdné YZ, okolí zůstane"),
]:
    check(typ(l, r) == int(ans), (l, r))
    inp(
        "Postup: 1) je vlevo jediný neterminál? ne → zkus typ 1 (okolí α, β zůstane, přepíše se jeden neterminál na "
        "neprázdné), jinak typ 0. 2) ano → typ 2; navíc je vpravo nejvýš jeden neterminál úplně na konci → typ 3.",
        f"X, Y, Z, B, S ∈ Π, a, b, 0, 1 ∈ Σ. Jaký je nejvyšší typ Chomského hierarchie, jehož tvar splňuje pravidlo {l} → {r}?",
        ans, "číslo 0 až 3",
        f"Typ {ans}: {why}. Chytil, Def. 3.2.1, s. 124–125. " + G12)

choice(
    "Typ gramatiky = nejvyšší typ, který splňují VŠECHNA její pravidla. Jedno „horší“ pravidlo typ sníží.",
    "Jakého typu je gramatika pro 0ⁿ1ⁿ (S → 0S1, S → 01) a gramatika pro stejný počet a, b, c "
    "(s prohazováním aB → Ba, BC → CB)?",
    "První typ 2 (bezkontextová), druhá typ 0 (obecná).",
    ["První typ 3 (regulární), druhá typ 1 (kontextová).",
     "První typ 2 (bezkontextová), druhá typ 1 (kontextová).",
     "První typ 3 (regulární), druhá typ 0 (obecná)."],
    "0ⁿ1ⁿ: obě pravidla X → γ, regulární není (v 0S1 je za S terminál). Stejný počet a, b, c: prohození aB → Ba "
    "nemá tvar αXβ → αγβ (mění se obě pozice), proto typ 0. Chytil, Def. 3.2.1, s. 124. " + CV)
check(min(typ(l, r) for l, r in G01) == 2)
check(min(typ(l, r) for l, r in G3) == 0)

choice(
    "Jazyk typu i je jazyk, který generuje nějaká gramatika typu i; 𝓛ᵢ je třída všech takových jazyků. "
    "Čím vyšší typ, tím přísnější tvar pravidel a menší třída jazyků.",
    "Jak zní Chomského hierarchie tříd jazyků?",
    "𝓛₃ ⊆ 𝓛₂ ⊆ 𝓛₁ ⊆ 𝓛₀",
    ["𝓛₀ ⊆ 𝓛₁ ⊆ 𝓛₂ ⊆ 𝓛₃", "𝓛₃ ⊆ 𝓛₁ ⊆ 𝓛₂ ⊆ 𝓛₀", "𝓛₂ ⊆ 𝓛₃ ⊆ 𝓛₁ ⊆ 𝓛₀"],
    "Regulární jazyky jsou nejmenší třída, jazyky typu 0 největší. Chytil, Tvrzení 3.2.6, s. 125. " + G12)

choice(
    "Regulární jazyky (typ 3) a konečné automaty: každý jazyk typu 3 je rozpoznatelný konečným automatem a naopak. "
    "Kleeneova věta: jazyk je regulární, právě když je rozpoznatelný konečným automatem.",
    "Co říká Kleeneova věta?",
    "Jazyk je regulární, právě když je rozpoznatelný konečným automatem.",
    ["Jazyk je bezkontextový, právě když je rozpoznatelný konečným automatem.",
     "Každý jazyk rozpoznatelný konečným automatem je bezkontextový, ne naopak.",
     "Jazyk je regulární, právě když ho generuje nějaká kontextová gramatika."],
    "Spojuje dvě věty: regulární ⇒ rozpoznatelný KA a rozpoznatelný KA ⇒ regulární. Bezkontextové jazyky "
    "konečný automat obecně nestačí. Chytil, Věta 2.3.7, s. 96; Věty 3.3.1 a 3.3.5, s. 130–132. " + G12)

# ════════════════ ČÁST 2: ZÁSOBNÍKOVÉ AUTOMATY ════════════════

choice(
    "Zásobníkový automat (ZA) = konečný automat + zásobník (čte se a píše jen nahoře). Je to sedmice "
    "ℳ = (Q, Σ, Γ, δ, q₀, Z₀, F): Q stavy, Σ vstupní abeceda, Γ zásobníková abeceda, δ přechodová funkce, "
    "q₀ počáteční stav, Z₀ ∈ Γ počáteční zásobníkový symbol, F ⊆ Q koncové stavy.",
    "Co je v sedmici zásobníkového automatu Γ?",
    "Zásobníková abeceda: symboly, které smí být v zásobníku.",
    ["Vstupní abeceda: symboly, které automat čte ze vstupu.",
     "Množina koncových stavů, ve kterých automat slovo přijme.",
     "Počáteční obsah zásobníku, než automat začne číst."],
    "Γ (gama) je zásobníková abeceda, Σ vstupní abeceda, F koncové stavy, Z₀ počáteční symbol zásobníku. "
    "Chytil, Def. 4.4.1, s. 164. " + Z19)

choice(
    "Na začátku výpočtu obsahuje zásobník jen počáteční zásobníkový symbol Z₀ a automat je ve stavu q₀.",
    "Co je v sedmici zásobníkového automatu Z₀?",
    "Počáteční zásobníkový symbol, na začátku je v zásobníku jen on.",
    ["Počáteční stav automatu, ve kterém výpočet začíná.",
     "Symbol prázdného zásobníku, objeví se po posledním kroku.",
     "Symbol, který automat musí přečíst ze vstupu jako první."],
    "Z₀ ∈ Γ. Počáteční stav je q₀ ∈ Q; prázdný zásobník se značí e, žádný symbol pro něj není. "
    "Chytil, Def. 4.4.1, s. 164. " + Z19)

choice(
    "δ : Q × (Σ ∪ {e}) × Γ → konečné podmnožiny Q × Γ*.\n"
    "δ(q, a, X) = {(q₁, η₁), …, (qₘ, ηₘ)}: ve stavu q, při čtení a, s X nahoře MŮŽE přejít do qᵢ a X nahradit "
    "slovem ηᵢ. Hodnota je MNOŽINA možností.",
    "Proč je zásobníkový automat obecně nedeterministický?",
    "δ vrací množinu dvojic (stav, slovo), možností může být víc.",
    ["Zásobník pamatuje víc symbolů, takže stav není jednoznačný.",
     "δ je definována jen pro některé trojice, jinde je prázdná.",
     "Automat smí v jednom kroku přečíst víc vstupních symbolů."],
    "Víc dvojic v jedné hodnotě δ = víc možných kroků. Nedefinovaná hodnota (∅) znamená jen, že krok není; "
    "krok čte nejvýš jeden symbol. Chytil, s. 164. " + Z19)

inp(
    "Jak se mění zásobník (zápis zleva, VRCHOL VLEVO): vrchní X se vždy nahradí slovem η.\n"
    "• η = e → X se odebere (pop),\n"
    "• η = X → beze změny,\n"
    "• η = YX → nad X přibude Y (push),\n"
    "• η = Y → X se vymění za Y.",
    "Pravidlo (q′, AZ) ∈ δ(q, 0, Z), v zásobníku je jen Z. Co je po kroku na vrcholu zásobníku?",
    "A", "jeden symbol",
    "Z se nahradí slovem AZ: první symbol slova je nahoře, tedy nahoře A, pod ním Z (push). Chytil, s. 164. " + Z19)

choice(
    "e-krok: δ(q, e, X) = {…}. Automat změní stav a vrchol zásobníku, ale nic nepřečte, hlava na pásce stojí.",
    "Co udělá krok podle (q′, e) ∈ δ(q, e, Z)?",
    "Nic nepřečte, přejde do q′ a odebere Z ze zásobníku.",
    ["Přečte jeden symbol, přejde do q′ a odebere Z ze zásobníku.",
     "Nic nepřečte, přejde do q′ a zásobník nechá beze změny.",
     "Přečte jeden symbol, přejde do q′ a zásobník nechá beze změny."],
    "e na místě vstupu = nečte se; e jako nové slovo do zásobníku = pop. Chytil, s. 165. " + Z19)

choice(
    "δ může mít hodnotu ∅. Takové hodnoty se v zadání vynechávají a říká se, že δ není definováno.",
    "Co znamená δ(q, a, X) = ∅?",
    "Pro tuto trojici není žádný krok, výpočet v té větvi skončí.",
    ["Automat v tomto kroku nic nečte a zásobník nechá beze změny.",
     "Automat vyprázdní celý zásobník a slovo tím přijme.",
     "Automat smí z této trojice přejít do libovolného stavu."],
    "V jistých situacích tedy automat nemůže pokračovat ve výpočtu. Chytil, s. 165. " + Z19)

choice(
    "Situace je trojice (q, w, η): stav, úsek vstupu, který automat ještě má projít, a obsah zásobníku (vrchol vlevo).\n"
    "Počáteční situace je (q₀, w, Z₀).",
    "Co je ve situaci (q, w, η) zásobníkového automatu druhá složka w?",
    "Úsek vstupního slova, který automat ještě nepřečetl.",
    ["Úsek vstupního slova, který automat už přečetl.",
     "Celé vstupní slovo, které automat dostal na začátku.",
     "Obsah zásobníku, vrchol je první symbol zleva."],
    "Chytil, Def. 4.4.2, s. 165–166. " + Z19)

D_EX = {("q1", "0", "A"): [("q1", "AA")]}
check(pda_trace(D_EX, [("q1", "0", "A", "q1", "AA")], "q1", "AZ", "011", [1])[-1] == ("q1", "11", "AAZ"))
inp(
    "Krok ⊢: (q, aw, Yη) ⊢ (q′, w, νη), když (q′, ν) ∈ δ(q, a, Y), a ∈ Σ ∪ {e}.\n"
    "Krok se dívá jen na tři věci: stav, první symbol zbytku vstupu, vrchol zásobníku. Zbytek vstupu w a zbytek "
    "zásobníku η se nemění.",
    "Pravidlo δ(q₁, 0, A) = {(q₁, AA)}. Situace (q₁, 011, AZ) vede jedním krokem k (q₁, 11, ?). Co je na místě otazníku "
    "(obsah zásobníku)?",
    "AAZ", "obsah zásobníku, vrchol vlevo, např. ABZ",
    "(q₁, 011, AZ) ⊢ (q₁, 11, AAZ): přečte 0 (zbude 11), vrchol A se nahradí AA, pod ním zůstane Z. "
    "Chytil, Def. 4.4.2, s. 166. " + Z19)

inp(
    "⊢* = řetěz kroků (i nula). Ze situace s PRÁZDNÝM zásobníkem už žádný krok nevede: každý krok potřebuje "
    "vrchní symbol, ani e-krok nejde.",
    "Může ze situace (q, 01, e) vést nějaký krok?",
    "ne", YN,
    "Zásobník je prázdný, není vrchol Y, žádná instrukce nejde použít. Chytil, Pozn. 4.4.3, s. 166. " + Z19)

choice(
    "Dva způsoby přijetí slova:\n"
    "• koncovým stavem: L(ℳ) = {w; (q₀, w, Z₀) ⊢* (q, e, η), q ∈ F}: celé přečteno, stav koncový, zásobník cokoli,\n"
    "• prázdným zásobníkem: N(ℳ) = {w; (q₀, w, Z₀) ⊢* (q, e, e)}: celé přečteno, zásobník prázdný, stav libovolný.",
    "Kdy je slovo přijato prázdným zásobníkem?",
    "Celé slovo je přečtené a zásobník je prázdný, stav libovolný.",
    ["Celé slovo je přečtené a automat je v některém stavu z F.",
     "Zásobník je prázdný, na nepřečteném zbytku vstupu nezáleží.",
     "Celé slovo je přečtené a v zásobníku zůstal jen symbol Z₀."],
    "N(ℳ): (q₀, w, Z₀) ⊢* (q, e, e) pro nějaké q ∈ Q. Koncový stav je druhý způsob, L(ℳ). Chytil, Def. 4.4.4, "
    "s. 166–167. " + Z19)

choice(
    "Automat je obecně nedeterministický, takže nad jedním slovem může mít víc různých výpočtů.",
    "Nad slovem w má zásobníkový automat víc výpočtů. Kdy w patří do N(ℳ)?",
    "Když aspoň jeden výpočet přečte w celé a skončí s prázdným zásobníkem.",
    ["Když všechny výpočty přečtou w celé a skončí s prázdným zásobníkem.",
     "Když aspoň jeden výpočet skončí s prázdným zásobníkem, i před koncem w.",
     "Když právě jeden výpočet přečte w celé a skončí s prázdným zásobníkem."],
    "V definici je „pro nějaké q“: stačí jeden přijímající výpočet, ostatní větve mohou skončit jinak. "
    "Chytil, Def. 4.4.4, s. 166–167. " + Z19)

choice(
    "Navrhujeme-li automat pro přijímání prázdným zásobníkem, je množina koncových stavů nepodstatná, "
    "a proto se obvykle klade F = ∅.",
    "Proč má zásobníkový automat, který přijímá prázdným zásobníkem, obvykle F = ∅?",
    "Při přijímání prázdným zásobníkem na stavu nezáleží.",
    ["Automat s F = ∅ nepřijme žádné slovo, jazyk je prázdný.",
     "F = ∅ znamená, že automat přijme každé slovo nad Σ.",
     "Koncový stav by vyprázdnil zásobník předčasně."],
    "N(ℳ) se o F nestará. F = ∅ by znamenalo prázdný jazyk jen u přijímání koncovým stavem, L(ℳ) = ∅. "
    "Chytil, s. 167. " + Z19)

# — příklady z přednášky: aba —
P1 = [("q0", "a", "Z0", "q0", "AZ0"), ("q0", "b", "A", "q1", "B"), ("q1", "a", "B", "q2", "A")]
P2 = [("q0", "a", "Z0", "q0", "A"), ("q0", "b", "A", "q1", "B"), ("q1", "a", "B", "q2", "")]


def as_delta(rs):
    d = {}
    for q, a, X, p, eta in rs:
        d.setdefault((q, a, X), []).append((p, eta))
    return d


def tok(rs):
    """Zásobník po symbolech: Z0 jako jeden znak 'Z'."""
    return [(q, a, X.replace("Z0", "Z"), p, eta.replace("Z0", "Z")) for q, a, X, p, eta in rs]


D1, D2 = as_delta(tok(P1)), as_delta(tok(P2))
check({w for w in words("ab", 8) if acc_final(D1, "q0", "Z", {"q2"}, w)} == {"aba"})
check({w for w in words("ab", 8) if acc_empty(D1, "q0", "Z", w)} == set())
check({w for w in words("ab", 8) if acc_empty(D2, "q0", "Z", w)} == {"aba"})
check(deterministic(D1, "ab") and deterministic(D2, "ab"))
T1 = pda_trace(D1, tok(P1), "q0", "Z", "aba", [1, 2, 3])
T2 = pda_trace(D2, tok(P2), "q0", "Z", "aba", [1, 2, 3])
check(T1[-1] == ("q2", "", "AZ") and T2[-1] == ("q2", "", ""))
TAB = pda_trace(D1, tok(P1), "q0", "Z", "ab", [1, 2])
check(TAB[-1] == ("q1", "", "BZ") and not acc_final(D1, "q0", "Z", {"q2"}, "ab"))
fmtsit = lambda s: sit_txt((s[0], s[1], s[2].replace("Z", "Z₀")), z_names=1)

P1TXT = ("Q = {q₀, q₁, q₂}, Σ = {a, b}, Γ = {Z₀, A, B}, F = {q₂}, pravidla (1) δ(q₀, a, Z₀) = (q₀, AZ₀), "
         "(2) δ(q₀, b, A) = (q₁, B), (3) δ(q₁, a, B) = (q₂, A).")
P2TXT = ("Q = {q₀, q₁, q₂}, Σ = {a, b}, Γ = {Z₀, A, B}, F = ∅, pravidla (1) δ(q₀, a, Z₀) = (q₀, A), "
         "(2) δ(q₀, b, A) = (q₁, B), (3) δ(q₁, a, B) = (q₂, e).")
reveal(
    "Příklad z přednášky 1 (koncový stav). Hodnoty δ se píšou bez závorek: δ(q₀, a, Z₀) = (q₀, AZ₀) "
    "znamená {(q₀, AZ₀)}, nenapsané hodnoty jsou ∅.\n"
    "Postup krokování: v každém kroku stav + první symbol zbytku + vrchol → najdi pravidlo → nová situace. "
    "Na papír si udělej tabulku krok | situace | pravidlo. Až pak odkryj.",
    "Zásobníkový automat: " + P1TXT + " Odkrokuj slovo aba a rozhodni, jestli je přijato koncovým stavem.",
    " ⊢ ".join(fmtsit(s) for s in T1) + "\n"
    "krok 1: pravidlo 1, přečte a, nad Z₀ přidá A (push)\n"
    "krok 2: pravidlo 2, přečte b, A vymění za B\n"
    "krok 3: pravidlo 3, přečte a, B vymění za A\n"
    "Celé slovo přečteno a q₂ ∈ F, tedy aba ∈ L(ℳ). V zásobníku zůstalo AZ₀, na tom u koncového stavu nezáleží. "
    "Ověřeno simulací: L(ℳ) = {aba}. " + Z19)

inp(
    "U koncového stavu na zásobníku nezáleží. U prázdného zásobníku se podívej, jestli nějaké pravidlo "
    "vůbec něco ze zásobníku odebírá.",
    "Zásobníkový automat: " + P1TXT + " Přijme tento automat slovo aba prázdným zásobníkem?",
    "ne", YN,
    "Výpočet skončí v (q₂, e, AZ₀), zásobník není prázdný a další krok nevede. Žádné pravidlo neodebírá, "
    "N(ℳ) = ∅ (ověřeno simulací do délky 8). " + Z19)

inp(
    "Slovo je přijato koncovým stavem, jen když je přečtené CELÉ a automat je přitom v koncovém stavu.",
    "Zásobníkový automat: " + P1TXT + " Přijme tento automat slovo ab koncovým stavem?",
    "ne", YN,
    " ⊢ ".join(fmtsit(s) for s in TAB) + ". Slovo je přečtené, ale q₁ ∉ F; jiný výpočet automat nemá. "
    "Ověřeno simulací: L(ℳ) = {aba}. " + Z19)

reveal(
    "Příklad z přednášky 2 (prázdný zásobník). Rozdíly proti příkladu 1: pravidlo 1 Z₀ NAHRADÍ symbolem A "
    "(nepřidává), pravidlo 3 B ODEBERE (η = e), F = ∅.\n"
    "Odkrokuj na papír, pak odkryj.",
    "Zásobníkový automat: " + P2TXT + " Odkrokuj slovo aba a rozhodni, jestli je přijato prázdným zásobníkem.",
    " ⊢ ".join(fmtsit(s) for s in T2) + "\n"
    "krok 1: pravidlo 1, přečte a, Z₀ → A\n"
    "krok 2: pravidlo 2, přečte b, A → B\n"
    "krok 3: pravidlo 3, přečte a, B → e (pop), zásobník prázdný\n"
    "Celé slovo přečteno a zásobník prázdný, tedy aba ∈ N(ℳ); stav q₂ stačí libovolný (q₂ ∈ Q). "
    "Ověřeno simulací: N(ℳ) = {aba}, L(ℳ) = ∅. " + Z19)

choice(
    "Srovnání obou příkladů: stejné Q, Σ, Γ i slovo, liší se pravidla 1 a 3 a F.",
    "Čím se liší δ(q₀, a, Z₀) = (q₀, AZ₀) z příkladu 1 a δ(q₀, a, Z₀) = (q₀, A) z příkladu 2?",
    "V příkladu 1 se A přidá nad Z₀, v příkladu 2 A nahradí Z₀.",
    ["V příkladu 1 A nahradí Z₀, v příkladu 2 se A přidá nad Z₀.",
     "V příkladu 1 se A přidá pod Z₀, v příkladu 2 A nahradí Z₀.",
     "V obou se A přidá nad Z₀, liší se jen způsob zápisu."],
    "Vrchol se vždy nahrazuje slovem η a první symbol η je nahoře: AZ₀ = push A, A = výměna. Proto v příkladu 2 "
    "může zásobník na konci zůstat prázdný. Chytil, s. 164. " + Z19)

# — determinismus a závěr přednášky —
choice(
    "Deterministický ZA splňuje dvě podmínky:\n"
    "1. Jestliže δ(q, e, Z) ≠ ∅, potom δ(q, a, Z) = ∅ pro všechna a ∈ Σ.\n"
    "2. Každé δ(q, a, Z), a ∈ Σ ∪ {e}, má nejvýš jeden prvek.\n"
    "Pak má automat v každé situaci nejvýš jeden možný krok.",
    "Co zakazuje podmínka 1 deterministického zásobníkového automatu?",
    "Volbu mezi e-krokem a krokem se čtením pro tentýž stav a vrchol.",
    ["Volbu mezi dvěma dvojicemi v jedné hodnotě δ(q, a, Z).",
     "Jakýkoli e-krok, deterministický automat musí vždy číst.",
     "Krok se čtením ze situace, ve které je zásobník prázdný."],
    "Dvě dvojice v jedné hodnotě zakazuje podmínka 2. e-krok sám o sobě dovolený je, jen nesmí konkurovat čtení. "
    "Chytil, Def. 4.4.7, s. 170. " + Z19)

inp(
    "Determinismus se ověří po pravidlech: má některá hodnota δ víc dvojic? Je pro nějakou dvojici (stav, vrchol) "
    "e-krok i krok se čtením?",
    "Zásobníkový automat: " + P1TXT + " Je tento automat deterministický?",
    "ano", YN,
    "Každá hodnota δ má jednu dvojici a e-krok tu žádný není, obě podmínky platí. Ověřeno i programem. " + Z19)

choice(
    "Závěr přednášky:\n"
    "1. Ke každému deterministickému ZA ℳ₁ lze sestrojit ZA ℳ₂ takový, že N(ℳ₁) = L(ℳ₂).\n"
    "2. Existuje regulární jazyk, který není rozpoznatelný žádným deterministickým ZA pomocí prázdného zásobníku.",
    "Co platí o deterministických zásobníkových automatech a regulárních jazycích?",
    "Některý regulární jazyk žádný deterministický ZA prázdným zásobníkem nerozpozná.",
    ["Každý regulární jazyk rozpozná nějaký deterministický ZA prázdným zásobníkem.",
     "Každý bezkontextový jazyk rozpozná nějaký deterministický ZA prázdným zásobníkem.",
     "Prázdným zásobníkem rozpozná deterministický ZA víc jazyků než koncovým stavem."],
    "Je to bod 2 závěru přednášky. U deterministických ZA je naopak silnější přijímání koncovým stavem (bod 1). "
    "Chytil, Lemma 4.4.8 a Pozn. 4.4.9, s. 170–171. " + Z19)

choice(
    "Příklad takového jazyka je {a, aa}. Připomeň si: ze situace s prázdným zásobníkem už žádný krok nevede.",
    "Proč deterministický ZA nerozpozná jazyk {a, aa} prázdným zásobníkem?",
    "Po přečtení a má prázdný zásobník a odtud už žádný krok nevede.",
    ["Po přečtení a musí být v koncovém stavu, a ten tu chybí.",
     "Jazyk {a, aa} není regulární, nezvládne ho ani konečný automat.",
     "Deterministický ZA nesmí mít e-kroky, zásobník tedy nevyprázdní."],
    "Aby přijal a, musí mít po jeho přečtení prázdný zásobník; deterministický automat má pro aa stejný začátek "
    "výpočtu, a druhé a pak už nedočte. Příklad je z Chytila, důkaz Lemmatu 4.4.8, s. 171. " + Z19)

# — propojení a shrnutí —
choice(
    "Gramatiky a automaty: regulární jazyky (typ 3) rozpoznává konečný automat, bezkontextové (typ 2) "
    "zásobníkový automat a jazyky typu 0 Turingův stroj.",
    "Které jazyky v Chomského hierarchii rozpoznávají zásobníkové automaty?",
    "Bezkontextové (typ 2)",
    ["Regulární (typ 3)", "Kontextové (typ 1)", "Obecné (typ 0)"],
    "Proto stačí ZA na {0ⁿ1ⁿ; n ≥ 1} z úlohy 1, jazyk bezkontextové gramatiky S → 0S1, S → 01. Konečný automat "
    "zvládne jen regulární jazyky (Kleeneova věta). Chytil, čl. 4.5, s. 172. " + G12)

reveal(
    "Shrnutí. Bez výpisků napiš na půl stránky: definici gramatiky a L(G), Chomského typy 0–3 s tvarem "
    "pravidel, sedmici ZA, situaci a krok ⊢, L(ℳ) vs. N(ℳ), podmínky determinismu a který automat rozpoznává "
    "který typ jazyků. Pak odkryj a porovnej.",
    "Shrň gramatiky a zásobníkové automaty z hlavy, pak porovnej.",
    "• G = (Π, Σ, S, P), pravidla s neterminálem vlevo; L(G) = {w ∈ Σ*; S ⇒* w}, jen terminální slova.\n"
    "• ⇒ = jedno pravidlo jednou, ⇒* = řetěz (i 0 kroků); u odvození podtrhávat a číslovat pravidla.\n"
    "• Typ 0 α → β; typ 1 αXβ → αγβ, γ ≠ e (výjimka S → e); typ 2 X → γ; typ 3 X → wY | w. 𝓛₃ ⊆ 𝓛₂ ⊆ 𝓛₁ ⊆ 𝓛₀.\n"
    "• Typ 3 ↔ konečný automat (Kleene), typ 2 ↔ zásobníkový automat, typ 0 ↔ Turingův stroj.\n"
    "• ZA ℳ = (Q, Σ, Γ, δ, q₀, Z₀, F), δ(q, a nebo e, X) = množina (q′, η), vrchol vlevo, X se nahradí η.\n"
    "• Situace (q, zbytek, zásobník), krok (q, aw, Yη) ⊢ (q′, w, νη); prázdný zásobník = konec.\n"
    "• L(ℳ): přečteno + koncový stav; N(ℳ): přečteno + prázdný zásobník (F = ∅); stačí jeden takový výpočet.\n"
    "• Deterministický: nejvýš 1 prvek v δ a e-krok vylučuje čtení pro stejné (q, Z).\n"
    "• Některý regulární jazyk ({a, aa}) deterministický ZA prázdným zásobníkem nerozpozná.")

# ── zápis ──
ZAKAZ = re.compile(r"Vět[aěuy]|Def\.|Lemma|Pozn\.|Př\. ?\d|\bs\. \d|bude u zkoušky|bude zkoušet|Chytil|Barill|⏱")
longest = 0
for i, q in enumerate(Q, 1):
    q["number"], q["id"] = i, f"8z-{i}"
    check(not ZAKAZ.search(q["text"] + q["theory"] + "".join(q.get("options", {}).values())), f"{q['id']}: odkaz na knihu nebo metapoznámka")
    if q["type"] == "choice":
        opts = list(q["options"].values())
        check(len(opts) == 4 and len(set(opts)) == 4 and q["correct"] == ["A"], q["id"])
        check(len(opts[0]) <= MAX_RATIO * max(map(len, opts[1:])), f"správná možnost je moc dlouhá: {q['id']}")
        longest += len(opts[0]) > max(map(len, opts[1:]))
        bad = ("druhá možnost", "A i B", "žádná z uvedených")
        check(not any(b in q["explanation"] for b in bad), q["id"])
    check("_" not in q["text"] + q["theory"], f"podtržítko by fmt změnil na index: {q['id']}")
n_choice = sum(q["type"] == "choice" for q in Q)
check(longest <= MAX_LONGEST * n_choice, f"správná možnost je nejdelší u {longest} z {n_choice}")
check(len({q["text"] for q in Q}) == len(Q), "duplicitní text otázky")

OUT.write_text(json.dumps({"title": "Rychlokurz: gramatiky a zásobníkové automaty", "lecture": 8, "date": "2026-11-19",
                           "questions": Q}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"{OUT.name}: {len(Q)} otázek ({n_choice} výběrových, správná nejdelší {longest}×), {CHECKS} kontrol OK")
