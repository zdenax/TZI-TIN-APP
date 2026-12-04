#!/usr/bin/env python3
"""Vygeneruje banku 8. přednášky (19. 11. 2026) do banky/08-2026-11-19.json (id 8-N):
zásobníkové automaty (definice jako sedmice, přechodová funkce a změna zásobníku, e-krok, δ = ∅, situace,
krok ⊢ a ⊢*, rozpoznávání koncovým stavem L(ℳ) a prázdným zásobníkem N(ℳ), deterministický ZA, příklady aba
z tabule, příklad 0ⁿ1ⁿ a závěr přednášky o obou způsobech přijímání).

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).

Obsah je jen to, co je ve výpiscích přednášky 19. 11. 2026 (vault TZI1: Prednasky/2026-11-19-zasobnikove-automaty),
včetně označených doplňků „Doplněno z Claude“ ověřených proti Chytilovi (Automaty a gramatiky, kap. 4.4,
s. 164–171). Látka z calloutu „Nad rámec přednášky“ (Lemma 4.4.6, Def. 4.4.10, věty čl. 4.5) se nepoužívá.
Z úloh z Barilly (vyučující je nezadal) je jen nedeterministický automat pro {wwᴿ} (Chytil, Př. 4.4.5), přidán
4. 12. 2026 na žádost uživatele, aby banka měla aspoň jeden výpočet s volbou (ostatní příklady jsou deterministické).
Odkazy na čísla definic, lemmat a stran jsou jen ve vysvětlení a řešení, ne v textu otázky ani v možnostech
(hlídá ZAKAZ). Kroky, obsah zásobníku, přijetí slov, jazyky a determinismus se počítají simulací všech výpočtů
a ověřují nezávisle (předpis jazyka, hodnoty z výpisků), ne ručně v JSON. Skript hlídá i délku možností
(správná nesmí být poznat podle délky, build v build_bank_6.py).
Pořadí otázek = výuková posloupnost, seznam PORADI (stará čísla ve skriptu → pořadí v bance).
Zapisuje se JEN banky/08-2026-11-19.json.
Spuštění:  python3 build_bank_8.py
"""
import itertools
import json
import random
import re
from collections import Counter, deque
from pathlib import Path

from build_bank_6 import build

HERE = Path(__file__).parent
NAME = "08-2026-11-19.json"
CHECKS = 0
P = "Přednáška 19. 11."
YN = "ano nebo ne (bez tečky)"
ST = "obsah zásobníku, vrchol vlevo, např. ABZ"
K1 = "Chytil, Def. 4.4.1 a poznámky za ní, s. 164 (ověřeno podle skenu)."
K2 = "Chytil, Def. 4.4.2, s. 165–166 (ověřeno podle skenu)."
K4 = "Chytil, Def. 4.4.4, s. 166–167 (ověřeno podle skenu)."
K7 = "Chytil, Def. 4.4.7, s. 170 (ověřeno podle skenu)."
K8 = "Chytil, Lemma 4.4.8 a důkaz, s. 170–171 (ověřeno podle skenu)."
K9 = "Chytil, Pozn. 4.4.9, s. 171 (ověřeno podle skenu)."


def check(cond, msg=""):
    global CHECKS
    assert cond, msg
    CHECKS += 1


# ── zásobníkový automat: pravidlo = (q, a nebo "", X, q′, η), symboly jednopísmenné, vrchol zásobníku vlevo ──

def moves(rules, sit):
    """Všechny kroky ze situace: [(číslo pravidla od 1, nová situace)]. Prázdný zásobník: žádný krok."""
    q, w, st = sit
    if not st:
        return []
    return [(n, (p, w[1:] if a else w, eta + st[1:])) for n, (r, a, X, p, eta) in enumerate(rules, 1)
            if r == q and X == st[0] and (a == "" or w[:1] == a)]


def reach(rules, q0, z0, w, limit=40):
    """Všechny situace dosažitelné z počáteční (q0, w, z0), tj. relace ⊢* (včetně nula kroků)."""
    seen, todo = {(q0, w, z0)}, deque([(q0, w, z0)])
    while todo:
        for _, s in moves(rules, todo.popleft()):
            if s not in seen and len(s[2]) <= limit:
                seen.add(s)
                todo.append(s)
    return seen


def acc_final(rules, q0, z0, F, w):
    return any(r == "" and q in F for q, r, _ in reach(rules, q0, z0, w))


def acc_empty(rules, q0, z0, w):
    return any(r == "" and st == "" for _, r, st in reach(rules, q0, z0, w))


def det_run(rules, q0, z0, w):
    """Výpočet deterministického automatu: [(č. pravidla, situace po kroku)]; v každé situaci nejvýš jeden krok."""
    sit, out = (q0, w, z0), []
    while True:
        m = moves(rules, sit)
        check(len(m) <= 1, f"víc kroků ze situace {sit}")
        if not m:
            return out
        sit = m[0][1]
        out.append(m[0])


def deterministic(rules, sigma):
    """Obě podmínky deterministického ZA přímo podle definice (nezávisle na det_run)."""
    hodnoty = Counter((q, a, X) for q, a, X, _, _ in rules)
    podm2 = all(v <= 1 for v in hodnoty.values())
    podm1 = all(not any((q, b, X) in hodnoty for b in sigma) for q, a, X in hodnoty if a == "")
    return podm1 and podm2


def words(alpha, n):
    return ["".join(t) for k in range(n + 1) for t in itertools.product(alpha, repeat=k)]


SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def sit_txt(s, z0="Z"):
    """Situace pro text: q1 → q₁, dno zásobníku Z → Z₀ (u příkladů aba), prázdné slovo e."""
    q, w, st = s
    return f"({q[0] + q[1:].translate(SUB)}, {w or 'e'}, {st.replace('Z', z0) or 'e'})"


# Příklady z tabule nad slovem aba (Z = Z₀). Příklad 1 přijímá koncovým stavem, příklad 2 prázdným zásobníkem.
R1 = [("q0", "a", "Z", "q0", "AZ"), ("q0", "b", "A", "q1", "B"), ("q1", "a", "B", "q2", "A")]
R2 = [("q0", "a", "Z", "q0", "A"), ("q0", "b", "A", "q1", "B"), ("q1", "a", "B", "q2", "")]
# Příklad {0ⁿ1ⁿ; n ≥ 1} z výpisků (Chytil, Pozn. 4.4.9 bod 2), prázdným zásobníkem.
R01 = [("q1", "0", "Z", "q1", "AZ"), ("q1", "0", "A", "q1", "AA"), ("q1", "1", "A", "q2", ""),
       ("q2", "1", "A", "q2", ""), ("q2", "", "Z", "q2", "")]

A1 = ("Zásobníkový automat: Q = {q₀, q₁, q₂}, Σ = {a, b}, Γ = {Z₀, A, B}, F = {q₂}, pravidla "
      "(1) δ(q₀, a, Z₀) = (q₀, AZ₀), (2) δ(q₀, b, A) = (q₁, B), (3) δ(q₁, a, B) = (q₂, A).")
A2 = ("Zásobníkový automat: Q = {q₀, q₁, q₂}, Σ = {a, b}, Γ = {Z₀, A, B}, F = ∅, pravidla "
      "(1) δ(q₀, a, Z₀) = (q₀, A), (2) δ(q₀, b, A) = (q₁, B), (3) δ(q₁, a, B) = (q₂, e).")
A01 = ("Zásobníkový automat: Q = {q₁, q₂}, Σ = {0, 1}, Γ = {Z, A}, počáteční stav q₁, Z₀ = Z, F = ∅, pravidla "
       "(1) δ(q₁, 0, Z) = {(q₁, AZ)}, (2) δ(q₁, 0, A) = {(q₁, AA)}, (3) δ(q₁, 1, A) = {(q₂, e)}, "
       "(4) δ(q₂, 1, A) = {(q₂, e)}, (5) δ(q₂, e, Z) = {(q₂, e)}.")
# Nedeterministický příklad {wwᴿ; w ∈ {0, 1}*} prázdným zásobníkem (Chytil, Př. 4.4.5, s. 167; ve výpiscích jako
# Úloha 2 z Barilly). Číslo pravidla = číslo hodnoty δ jako ve výpiscích; hodnoty 3 a 6 mají dvě dvojice.
WW = [("p", "0", "A", [("p", "BA")]), ("p", "1", "A", [("p", "CA")]), ("p", "0", "B", [("p", "BB"), ("q", "")]),
      ("p", "0", "C", [("p", "BC")]), ("p", "1", "B", [("p", "CB")]), ("p", "1", "C", [("p", "CC"), ("q", "")]),
      ("q", "0", "B", [("q", "")]), ("q", "1", "C", [("q", "")]), ("p", "", "A", [("q", "")]), ("q", "", "A", [("q", "")])]
RWW = [(q, a, X, p, eta) for q, a, X, vals in WW for p, eta in vals]  # plochý seznam pro moves()
CISLO_WW = [n for n, (_, _, _, vals) in enumerate(WW, 1) for _ in vals]  # pořadí v RWW → číslo pravidla
A_WW = ("Zásobníkový automat: Q = {p, q}, Σ = {0, 1}, Γ = {A, B, C}, počáteční stav p, Z₀ = A, F = ∅, pravidla "
        + ", ".join(f"({n}) δ({q}, {a or 'e'}, {X}) = {{{', '.join(f'({p}, {e or chr(101)})' for p, e in vals)}}}"
                    for n, (q, a, X, vals) in enumerate(WW, 1)) + ".")


def verify():
    # příklad 1: L(ℳ) = {aba}, N(ℳ) = ∅; příklad 2: N(ℳ) = {aba}, L(ℳ) = ∅ (F = ∅); oba deterministické
    W = words("ab", 8)
    check({w for w in W if acc_final(R1, "q0", "Z", {"q2"}, w)} == {"aba"})
    check({w for w in W if acc_empty(R1, "q0", "Z", w)} == set())
    check({w for w in W if acc_empty(R2, "q0", "Z", w)} == {"aba"})
    check({w for w in W if acc_final(R2, "q0", "Z", set(), w)} == set())
    check(deterministic(R1, "ab") and deterministic(R2, "ab"))
    # výpočty nad aba přesně jako na tabuli (situace opsané z výpisků)
    check([sit_txt(s, "Z₀") for _, s in det_run(R1, "q0", "Z", "aba")] == ["(q₀, ba, AZ₀)", "(q₁, a, BZ₀)", "(q₂, e, AZ₀)"])
    check([sit_txt(s, "Z₀") for _, s in det_run(R2, "q0", "Z", "aba")] == ["(q₀, ba, A)", "(q₁, a, B)", "(q₂, e, e)"])
    # 0ⁿ1ⁿ: prázdným zásobníkem přijme právě 0ⁿ1ⁿ, n ≥ 1 (nezávislý předpis jazyka), deterministický
    for w in words("01", 10):
        n = len(w) // 2
        check(acc_empty(R01, "q1", "Z", w) == (n >= 1 and w == "0" * n + "1" * n), w)
    check(deterministic(R01, "01"))
    # výpočet nad 0011 jako ve výpiscích
    check([sit_txt(s) for _, s in det_run(R01, "q1", "Z", "0011")]
          == ["(q₁, 011, AZ)", "(q₁, 11, AAZ)", "(q₂, 1, AZ)", "(q₂, e, Z)", "(q₂, e, e)"])
    # wwᴿ: prázdným zásobníkem přijme právě palindromy sudé délky (nezávislý předpis), není deterministický
    for w in words("01", 8):
        check(acc_empty(RWW, "p", "A", w) == (len(w) % 2 == 0 and w == w[::-1]), w)
    check(not deterministic(RWW, "01"))
    check(A_WW.endswith("(3) δ(p, 0, B) = {(p, BB), (q, e)}, (4) δ(p, 0, C) = {(p, BC)}, (5) δ(p, 1, B) = {(p, CB)}, "
                        "(6) δ(p, 1, C) = {(p, CC), (q, e)}, (7) δ(q, 0, B) = {(q, e)}, (8) δ(q, 1, C) = {(q, e)}, "
                        "(9) δ(p, e, A) = {(q, e)}, (10) δ(q, e, A) = {(q, e)}."), A_WW)
    # přijímající výpočet nad 01011010 jako ve výpiscích (pravidla 1, 5, 4, 5, 6, 7, 8, 7, 10)
    check([CISLO_WW[n - 1] for n, _ in prijimajici(RWW, "p", "A", "01011010")] == [1, 5, 4, 5, 6, 7, 8, 7, 10])


def prijimajici(rules, q0, z0, w, limit=40):
    """Jediný výpočet, který w přečte a vyprázdní zásobník: [(pořadí pravidla v rules od 1, situace po kroku)]."""
    cesty, todo = [], [((q0, w, z0), [])]
    while todo:
        sit, cesta = todo.pop()
        if sit[1] == "" and sit[2] == "":
            cesty.append(cesta)
        for n, s in moves(rules, sit):
            if len(s[2]) <= limit:
                todo.append((s, cesta + [(n, s)]))
    check(len(cesty) == 1, f"přijímajících výpočtů nad {w}: {len(cesty)}")
    return cesty[0]


def vypocet(rules, w, z0="Z", q0="q0"):
    run = det_run(rules, q0, "Z", w)
    sits = [(q0, w, "Z")] + [s for _, s in run]
    return run, " ⊢ ".join(sit_txt(s, z0) for s in sits)


def bank():
    run1, tr1 = vypocet(R1, "aba", "Z₀")
    run2, tr2 = vypocet(R2, "aba", "Z₀")
    run_ab, tr_ab = vypocet(R1, "ab", "Z₀")
    run_abb, tr_abb = vypocet(R1, "abb", "Z₀")
    run0011, tr0011 = vypocet(R01, "0011", q0="q1")
    run6, tr6 = vypocet(R01, "000111", q0="q1")
    run001, tr001 = vypocet(R01, "001", q0="q1")
    check(len(run6) == 7 and run_abb[-1][1] == ("q1", "b", "BZ") and not moves(R1, run_abb[-1][1]))  # δ(q₁, b, B) = ∅

    # — zásobník: jak instrukce mění obsah (η nahradí vrchol), nezávisle podle tabulky pop/push/výměna —
    def po(stack, eta):
        return eta + stack[1:]

    pop, push, vym = po("AAZ", ""), po("AZ", "BA"), po("AZ", "B")
    check(pop == "AAZ"[1:] and push == "B" + "AZ" and vym == "B" + "AZ"[1:])
    check(po("AZ", "A") == "AZ")  # η = X: beze změny

    # — krok se čtením a e-krok na konkrétní situaci —
    k_read = moves([("q", "0", "A", "p", "AA")], ("q", "011", "AZ"))
    k_e = moves([("q", "", "Z", "p", "AZ")], ("q", "10", "Z"))
    check(k_read == [(1, ("p", "11", "AAZ"))] and k_e == [(1, ("p", "10", "AZ"))])
    check(("q", "10", "AZ") in reach([("q", "1", "A", "p", "")], "q", "AZ", "10"))  # ⊢* je reflexivní

    # — determinismus malých automatů —
    DA = [("q", "0", "Z", "q", "AZ"), ("q", "", "Z", "p", "")]
    DC = [("q", "", "Z", "p", ""), ("p", "0", "Z", "p", "AZ")]
    check(not deterministic(DA, "01") and deterministic(DC, "01"))
    check(len(moves(DA, ("q", "0", "Z"))) == 2)  # e-krok i čtení: dvě možnosti

    pojmy = [
        ("Co je zásobníkový automat?",
         ["Konečný automat se zásobníkem, ze kterého čte a do kterého píše jen nahoře.",
          "Konečný automat s páskou, na kterou smí zapisovat a hlavou jezdit oběma směry.",
          "Konečný automat se zásobníkem, ze kterého smí číst libovolný uložený symbol.",
          "Konečný automat, který si pamatuje celé přečtené slovo v jednom ze svých stavů."],
         [0], f"Zásobník je paměť přístupná jen na vrcholu. Páska s pohybem oběma směry je Turingův stroj. {K1} {P}"),
        ("Zásobníkový automat je sedmice ℳ = (Q, Σ, Γ, δ, q₀, Z₀, F). Čím se liší Σ a Γ?",
         ["Σ je vstupní abeceda (čte se z pásky), Γ zásobníková (smí být v zásobníku).",
          "Σ je zásobníková abeceda (smí být v zásobníku), Γ vstupní (čte se z pásky).",
          "Σ je vstupní abeceda (čte se z pásky), Γ množina všech slov nad Σ, i e.",
          "Σ a Γ jsou totéž, jen se Γ používá, když automat čte e místo symbolu."],
         [0], f"Q stavy, Σ vstupy, Γ zásobníková abeceda, δ přechodová funkce, q₀ počáteční stav, Z₀ počáteční "
              f"zásobníkový symbol, F koncové stavy. Γ a Σ mohou mít společné symboly, ale jsou to dvě abecedy. {K1} {P}"),
        ("Co je v sedmici zásobníkového automatu Z₀?",
         ["Počáteční zásobníkový symbol: na začátku je v zásobníku jen on.",
          "Počáteční stav automatu: v něm výpočet nad slovem začíná.",
          "Symbol prázdného zásobníku: objeví se, když se zásobník vyprázdní.",
          "Symbol ze vstupu, který musí automat přečíst jako úplně první."],
         [0], f"Z₀ ∈ Γ. Počáteční stav je q₀ ∈ Q; prázdný zásobník se zapisuje e, žádný symbol pro něj není. {K1} {P}"),
        ("Jaký je definiční obor přechodové funkce δ zásobníkového automatu?",
         ["Q × (Σ ∪ {e}) × Γ: stav, vstupní symbol nebo e, vrchol zásobníku.",
          "Q × Σ × Γ: stav, vstupní symbol a vrchol zásobníku, e nikdy.",
          "Q × (Σ ∪ {e}): stav a vstupní symbol nebo e, zásobník nehraje roli.",
          "Q × Γ*: stav a celý obsah zásobníku, vstup se do δ nezapočítává."],
         [0], f"δ : Q × (Σ ∪ {{e}}) × Γ → 𝒫(Q × Γ*). e na místě vstupu = krok bez čtení. Do δ vstupuje jen vrchol, "
              f"ne celý zásobník. {K1} {P}"),
        ("Co je hodnotou δ(q, a, X), když δ : Q × (Σ ∪ {e}) × Γ → 𝒫(Q × Γ*)?",
         ["Množina dvojic (stav, slovo z Γ*); může mít víc prvků, nebo žádný.",
          "Jediná dvojice (stav, slovo z Γ*); každá trojice ji má právě jednu.",
          "Množina stavů, do kterých automat může přejít; zásobník se nemění.",
          "Jediný stav q′, do kterého automat přejde, zásobník se nemění."],
         [0], f"𝒫 je potenční množina, hodnotou je tedy podmnožina Q × Γ*. Chytil navíc požaduje, aby byla konečná "
              f"(zápis 𝒫(Q × Γ*) to sám neříká). {K1} {P}"),
        ("Co znamená Γ* u zásobníkového automatu?",
         ["Všechna konečná slova nad zásobníkovou abecedou, i e.",
          "Všechna konečná slova nad zásobníkovou abecedou, kromě e.",
          "Všechna konečná slova nad vstupní abecedou, i prázdné e.",
          "Všechny symboly zásobníkové abecedy kromě symbolu Z₀."],
         [0], f"Slovo η ∈ Γ*, kterým se nahrazuje vrchol, smí být i e (pak se vrchol jen odebere). Jak číst značení. {P}"),
        ("Čím se liší přechodová funkce zásobníkového automatu od přechodové funkce konečného automatu?",
         ["Má navíc argument vrchol zásobníku, smí číst e a vrací množinu dvojic.",
          "Má navíc argument vrchol zásobníku, smí číst e a vrací jeden stav.",
          "Má navíc argument celý zásobník, smí číst e a vrací množinu stavů.",
          "Má stejné argumenty, jen místo jednoho stavu vrací dvojici stavů."],
         [0], "Konečný automat: δ(q, a) je jeden stav. Zásobníkový: δ(q, a, X) pro a ∈ Σ ∪ {e} je množina dvojic "
              f"(q′, η). Deterministický konečný automat je speciální případ deterministického ZA, který zásobník "
              f"nepoužívá. {K9} {P}"),
    ]
    prechod = [
        ("Co znamená (qᵢ, ηᵢ) ∈ δ(q, a, X)?",
         ["Ve stavu q, při čtení a, s X nahoře může přejít do qᵢ a X nahradit ηᵢ.",
          "Ve stavu q, při čtení a, s X nahoře musí přejít do qᵢ a nad X přidat ηᵢ.",
          "Ve stavu qᵢ, při čtení a, s ηᵢ nahoře může přejít do q a ηᵢ nahradit X.",
          "Ve stavu q, při čtení a, s X na dně může přejít do qᵢ a X nahradit ηᵢ."],
         [0], f"Chytil tomu říká, že automat vykonal instrukci (q, a, X) → (qᵢ, ηᵢ). „Může“: dvojic bývá víc. {K1} {P}"),
        ("Proč je zásobníkový automat obecně nedeterministický?",
         ["Hodnota δ(q, a, X) je množina, možností kroku může být víc.",
          "Zásobník pamatuje mnoho symbolů, takže stav není jednoznačný.",
          "δ je definována jen pro některé trojice, jinde je prázdná.",
          "Automat smí v jednom kroku přečíst víc vstupních symbolů."],
         [0], f"Víc dvojic v jedné hodnotě δ = víc možných kroků. δ = ∅ znamená jen, že krok není; krok čte nejvýš "
              f"jeden symbol. {K1} {P}"),
        ("Instrukce nahradí vrchní symbol X slovem η. Kde v zásobníku skončí první symbol slova η?",
         ["Nahoře, na vrcholu zásobníku.",
          "Dole, na dně zásobníku pod Z₀.",
          "Hned pod původním symbolem X.",
          "Na místě, kde bylo dno Z₀."],
         [0], f"První symbol ηᵢ je nahoře, druhý zleva je druhý shora atd. Zásobník se píše vodorovně, vrchol vlevo. "
              f"{K1} {P}"),
        ("Vrchní symbol X se při každém kroku nahrazuje slovem η. Jak instrukce nechá zásobník beze změny?",
         ["Vloží zpátky stejný symbol: η = X.",
          "Použije prázdné slovo: η = e.",
          "Přidá nad X dno Z₀ ještě jednou: η = Z₀X.",
          "Nijak, zásobník se vždy změní."],
         [0], f"η = e by X odebralo (pop), η = YX přidá Y (push), η = Y vymění vrchol. {K1} {P}"),
    ]
    zasobnik = [
        ("Instrukce (q′, e) ∈ δ(q, 0, A), v zásobníku je AAZ (vrchol vlevo). Co bude v zásobníku po jejím vykonání?",
         ST, pop, f"η = e: vrchní A se odebere (pop), zbude {pop}. {K1} {P}"),
        ("Instrukce (q′, BA) ∈ δ(q, 0, A), v zásobníku je AZ (vrchol vlevo). Co bude v zásobníku po jejím vykonání?",
         ST, push, f"A se nahradí slovem BA, první symbol B je nahoře: nad A přibude B (push), tedy {push}. {K1} {P}"),
        ("Instrukce (q′, B) ∈ δ(q, 0, A), v zásobníku je AZ (vrchol vlevo). Co bude v zásobníku po jejím vykonání?",
         ST, vym, f"A se nahradí slovem B: vrchol se vymění, pod ním zůstane Z, tedy {vym}. {K1} {P}"),
    ]
    ekrok = [
        ("Co udělá krok podle instrukce z δ(q, e, X)?",
         ["Nic nepřečte, hlava stojí; změní stav a vrchní X nahradí slovem η.",
          "Přečte jeden symbol, hlava se posune; změní stav a X nahradí slovem η.",
          "Nic nepřečte, hlava stojí; změní jen stav, zásobník se nezmění.",
          "Přečte prázdné slovo e ze vstupu a vyprázdní celý zásobník."],
         [0], f"e-krok: vstup zůstává stejný, změní se jen stav a zásobník. {K1} {P}"),
        ("Co znamená δ(q, a, X) = ∅?",
         ["δ tu není definováno: pro tuto trojici krok nevede, výpočet skončí.",
          "Automat tu udělá e-krok: nic nepřečte a zásobník nechá beze změny.",
          "Automat tu vyprázdní zásobník a slovo tím přijme prázdným zásobníkem.",
          "Automat smí z této trojice přejít do libovolného stavu z množiny Q."],
         [0], f"Hodnoty ∅ se v zadání δ vynechávají a říká se, že δ není definováno. V jistých situacích tedy "
              f"automat nemůže pokračovat ve výpočtu. Chytil, s. 165 (ověřeno podle skenu). {P}"),
    ]
    situace = [
        ("Co udává situace (q, w, η) zásobníkového automatu?",
         ["Stav, úsek vstupu, který zbývá projít, a obsah zásobníku.",
          "Stav, úsek vstupu, který už přečetl, a obsah zásobníku.",
          "Stav, celé vstupní slovo a symbol na vrcholu zásobníku.",
          "Stav, úsek vstupu, který zbývá projít, a vrchol zásobníku."],
         [0], f"q ∈ Q, w ∈ Σ*, η ∈ Γ* (vrchol vlevo). V jiných textech se situaci říká konfigurace. {K2} {P}"),
        ("Jak vypadá počáteční situace zásobníkového automatu nad slovem w?",
         ["(q₀, w, Z₀): stav q₀, celé slovo w, v zásobníku jen Z₀.",
          "(q₀, e, Z₀): stav q₀, slovo už přečtené, v zásobníku Z₀.",
          "(q₀, w, e): stav q₀, celé slovo w, zásobník prázdný.",
          "(Z₀, w, q₀): vrchol Z₀, celé slovo w, v zásobníku q₀."],
         [0], f"Na začátku výpočtu obsahuje zásobník pouze Z₀. {K1} {P}"),
    ]
    krok_t = [
        ("Co je krok (q, aw, Yη) ⊢ (q′, w, νη)?",
         ["Jedno použití jednoho pravidla: (q′, ν) ∈ δ(q, a, Y).",
          "Jedno použití všech pravidel, která jde v q použít.",
          "Řetěz několika použití pravidel z δ za sebou, i žádné.",
          "Jedno použití jednoho pravidla: (q, a) ∈ δ(q′, ν, Y)."],
         [0], f"Čte se „situace (q, aw, Yη) vede bezprostředně k (q′, w, νη)“. Řetěz kroků je ⊢*. {K2} {P}"),
        ("Na co se krok zásobníkového automatu dívá, když vybírá pravidlo?",
         ["Na stav, první symbol zbytku vstupu a vrchol zásobníku.",
          "Na stav, celý zbytek vstupu a celý obsah zásobníku.",
          "Na stav, poslední symbol vstupu a vrchol zásobníku.",
          "Na stav, první symbol zbytku vstupu a dno zásobníku."],
         [0], f"Tahle trojice je argument δ. Zbytek vstupu w ani zbytek zásobníku η do δ nevstupují a krokem se "
              f"nemění. {K2} {P}"),
        ("V definici kroku (q, aw, Yη) ⊢ (q′, w, νη) je a ∈ Σ ∪ {e}. Co se stane při a = e?",
         ["Je to e-krok: páska se nemění, změní se stav a vrchol.",
          "Je to krok se čtením: přečte se první symbol slova w.",
          "Je to konec výpočtu: slovo je přečtené až do konce.",
          "Je to e-krok: páska se nemění, zásobník se vyprázdní."],
         [0], f"(q, w, Yη) ⊢ (q′, w, νη) pro (q′, ν) ∈ δ(q, e, Y). V rukopisu bylo a ∈ Σ, kniha má a ∈ Σ ∪ {{e}}. {K2} {P}"),
    ]
    krok_i = [
        ("Instrukce (p, AA) ∈ δ(q, 0, A). Situace (q, 011, AZ) vede jedním krokem k situaci (p, 11, ?). "
         "Co je na místě otazníku?", ST, k_read[0][1][2],
         f"(q, 011, AZ) ⊢ (p, 11, AAZ): přečte 0, vrchol A se nahradí AA, pod ním zůstane Z. Ověřeno simulací. {K2} {P}"),
        ("Instrukce (p, AZ) ∈ δ(q, e, Z). Situace (q, 10, Z) vede jedním krokem k situaci (p, ?, AZ). "
         "Co je na místě otazníku (zbytek vstupu)?", "slovo, např. 0110", k_e[0][1][1],
         f"e-krok nic nečte: (q, 10, Z) ⊢ (p, 10, AZ): Z se nahradí AZ. Ověřeno simulací. {K2} {P}"),
    ]
    vic_t = [
        ("Co znamená E ⊢* E′ pro situace zásobníkového automatu?",
         ["Z E se do E′ dá dojít konečně mnoha kroky ⊢, i nula.",
          "Z E se do E′ dá dojít právě jedním krokem ⊢ a dál ne.",
          "Z E se do E′ dá dojít a E′ má prázdný zásobník.",
          "Z E se do E′ dá dojít nekonečně mnoha kroky ⊢."],
         [0], f"E = E₁ ⊢ E₂ ⊢ … ⊢ Eₙ = E′, nebo E = E′ (nula kroků). {K2} {P}"),
        ("Proč ze situace s prázdným zásobníkem už žádný krok nevede?",
         ["Každý krok potřebuje vrchní symbol Y, a ten tam není.",
          "Prázdný zásobník znamená, že je celé slovo přečtené.",
          "Automat je pak vždy v koncovém stavu a tam končí.",
          "Vede jen e-krok, který do zásobníku vrátí Z₀."],
         [0], f"Žádnou instrukci nejde použít, ani e-krok (i ten má v argumentu vrchol). Chytil, Pozn. 4.4.3, s. 166. {P}"),
    ]
    vic_i = [
        ("Platí (q, 10, AZ) ⊢* (q, 10, AZ)?", YN, "ano",
         f"Ano, relace ⊢* dovoluje i nula kroků (E = E′). {K2} {P}"),
    ]
    rozp = [
        ("Kdy je slovo w přijato koncovým stavem (w ∈ L(ℳ))?",
         ["Výpočet přečte w celé a skončí v koncovém stavu, zásobník je libovolný.",
          "Výpočet přečte w celé a skončí s prázdným zásobníkem, stav je libovolný.",
          "Výpočet se dostane do koncového stavu, i když z w ještě něco zbývá.",
          "Výpočet přečte w celé a skončí v koncovém stavu s prázdným zásobníkem."],
         [0], f"L(ℳ) = {{w; (q₀, w, Z₀) ⊢* (q, e, η) pro nějaké q ∈ F a η ∈ Γ*}}. {K4} {P}"),
        ("Kdy je slovo w přijato prázdným zásobníkem (w ∈ N(ℳ))?",
         ["Výpočet přečte w celé a skončí s prázdným zásobníkem, stav je libovolný.",
          "Výpočet přečte w celé a skončí v některém koncovém stavu, zásobník je libovolný.",
          "Výpočet vyprázdní zásobník, i když z w ještě něco zbývá nepřečteno.",
          "Výpočet přečte w celé a v zásobníku zbude jen počáteční symbol Z₀."],
         [0], f"N(ℳ) = {{w; (q₀, w, Z₀) ⊢* (q, e, e) pro nějaké q ∈ Q}}. {K4} {P}"),
        ("V definici L(ℳ) končí výpočet situací (q, e, η). Co říká e na druhém místě?",
         ["Celé vstupní slovo je přečtené, nic nezbývá.",
          "Zásobník je na konci výpočtu úplně prázdný.",
          "Poslední krok výpočtu byl krok bez čtení.",
          "Automat přijímá jen prázdné vstupní slovo."],
         [0], f"Druhá složka situace je zbytek vstupu; e na třetím místě (N(ℳ)) je prázdný zásobník. {K4} {P}"),
        ("Nad slovem w má zásobníkový automat víc výpočtů. Kdy w patří do N(ℳ)?",
         ["Když aspoň jeden výpočet přečte w celé a skončí s prázdným zásobníkem.",
          "Když všechny výpočty přečtou w celé a skončí s prázdným zásobníkem.",
          "Když aspoň jeden výpočet skončí s prázdným zásobníkem, i před koncem w.",
          "Když právě jeden výpočet přečte w celé a skončí s prázdným zásobníkem."],
         [0], f"V definici je „pro nějaké q“: stačí jeden přijímající výpočet, ostatní větve mohou skončit jinak. "
              f"{K4} {P}"),
        ("Proč se u automatu, který přijímá prázdným zásobníkem, obvykle klade F = ∅?",
         ["Při přijímání prázdným zásobníkem na stavu nezáleží.",
          "Automat s F = ∅ přijme každé slovo, které přečte celé.",
          "Koncový stav by zásobník vyprázdnil předčasně.",
          "Bez koncových stavů automat nikdy neudělá e-krok."],
         [0], f"Množina F je při rozpoznávání prázdným zásobníkem nepodstatná. Koncovým stavem by takový automat "
              f"nepřijal nic, L(ℳ) = ∅. Chytil, s. 167 (ověřeno podle skenu). {P}"),
    ]
    det_t = [
        ("Co požaduje podmínka 2 deterministického zásobníkového automatu?",
         ["Každé δ(q, a, Z), a ∈ Σ ∪ {e}, má nejvýš jeden prvek.",
          "Každé δ(q, a, Z), a ∈ Σ ∪ {e}, má právě jeden prvek.",
          "Každé δ(q, e, Z) je prázdné, automat e-kroky nedělá.",
          "Každé δ(q, a, Z), a ∈ Σ, má aspoň jeden prvek."],
         [0], f"„Nejvýš jeden“: δ(q, a, Z) = ∅ je dovoleno. {K7} {P}"),
        ("Jak správně zní podmínka 1 deterministického zásobníkového automatu?",
         ["Je-li δ(q, e, Z) ≠ ∅, je δ(q, a, Z) = ∅ pro každé a ∈ Σ.",
          "Je-li δ(q, e, Z) = ∅, je δ(q, a, Z) = ∅ pro každé a ∈ Σ.",
          "Je-li δ(q, e, Z) ≠ ∅, je δ(q, a, Z) ≠ ∅ pro každé a ∈ Σ.",
          "Je-li δ(q, a, Z) = ∅ pro každé a ∈ Σ, je δ(q, e, Z) ≠ ∅."],
         [0], f"V rukopisu bylo „= ∅“, kniha má „≠ ∅“: má-li automat pro (q, Z) e-krok, nesmí mít pro tutéž "
              f"dvojici krok se čtením. {K7} {P}"),
        ("Jaký nedeterminismus vylučuje podmínka 1 deterministického zásobníkového automatu?",
         ["Volbu mezi e-krokem a krokem se čtením pro tentýž stav a vrchol.",
          "Volbu mezi dvěma dvojicemi v jedné hodnotě δ(q, a, Z), a ∈ Σ.",
          "Volbu mezi dvěma stavy, do kterých jde přejít bez čtení vstupu.",
          "Volbu mezi přijetím koncovým stavem a prázdným zásobníkem."],
         [0], f"V určité situaci by šlo pokračovat buď e-krokem, nebo krokem se čtením následujícího symbolu. "
              f"Dvě dvojice v jedné hodnotě zakazuje podmínka 2. {K7} {P}"),
        ("Smí mít deterministický zásobníkový automat e-krok?",
         ["Ano, když pro tentýž stav a vrchol nemá žádný krok se čtením.",
          "Ne, deterministický automat musí v každém kroku číst vstup.",
          "Ano, ale jen jeden e-krok v celém automatu, na konci výpočtu.",
          "Ne, e-krok je vždy volba navíc, a tedy nedeterminismus."],
         [0], f"Podmínka 1 e-krok nezakazuje, jen nesmí konkurovat čtení. Např. δ(q, e, Z) = {{(p, e)}} spolu "
              f"s δ(p, 0, Z) = {{(p, AZ)}} podmínky splňuje. {K7} {P}"),
        ("Co plyne z obou podmínek deterministického zásobníkového automatu dohromady?",
         ["V každé situaci má automat nejvýš jeden možný krok.",
          "V každé situaci má automat právě jeden možný krok.",
          "Automat přijme každé slovo, které dokáže přečíst celé.",
          "Automat nikdy neskončí s prázdným zásobníkem."],
         [0], f"Podmínka 2 zakazuje volbu mezi víc pravidly, podmínka 1 volbu „číst, nebo nečíst“. Žádný krok "
              f"(δ = ∅) je dovolen. {K7} {P}"),
    ]
    det_i = [
        ("Zásobníkový automat nad Σ = {0, 1} má jen instrukce δ(q, 0, Z) = {(q, AZ)} a δ(q, e, Z) = {(p, e)}. "
         "Je deterministický?", YN, "ano" if deterministic(DA, "01") else "ne",
         f"Ne: pro (q, Z) má e-krok i krok se čtením 0, podmínka 1 neplatí. Ze situace (q, 0, Z) vedou dva kroky. "
         f"Ověřeno programem. {K7} {P}"),
        ("Zásobníkový automat nad Σ = {0, 1} má jen instrukce δ(q, e, Z) = {(p, e)} a δ(p, 0, Z) = {(p, AZ)}. "
         "Je deterministický?", YN, "ano" if deterministic(DC, "01") else "ne",
         f"Ano: e-krok je pro dvojici (q, Z), krok se čtením pro (p, Z), každá hodnota má jeden prvek. "
         f"Ověřeno programem. {K7} {P}"),
    ]
    pr1_t = [
        ("Hodnoty δ se často píšou bez množinových závorek, např. δ(q₀, a, Z₀) = (q₀, AZ₀). Co ten zápis znamená?",
         ["δ(q₀, a, Z₀) = {(q₀, AZ₀)}; ostatní nenapsané hodnoty jsou ∅.",
          "δ(q₀, a, Z₀) = {(q₀, AZ₀)}; ostatní nenapsané hodnoty jsou e.",
          "δ(q₀, a, Z₀) obsahuje (q₀, AZ₀) a ještě další, nenapsané dvojice.",
          "δ(q₀, a, Z₀) je jediný stav q₀; AZ₀ je slovo, které se přečte."],
         [0], f"Jednoprvková množina psaná bez závorek, tak to dělá i Chytil (s. 171). Nenapsané hodnoty se "
              f"vynechávají, protože jsou ∅ (s. 165). {P}"),
    ]
    pr1_i = [
        (f"{A1} Přijme tento automat slovo aba prázdným zásobníkem?", YN,
         "ano" if acc_empty(R1, "q0", "Z", "aba") else "ne",
         f"{tr1}. Zásobník není prázdný a další krok nevede. Žádné pravidlo neodebírá, N(ℳ) = ∅. Koncovým "
         f"stavem je aba přijato (q₂ ∈ F). Ověřeno simulací do délky 8. {P}"),
        (f"{A1} Přijme tento automat slovo ab koncovým stavem?", YN,
         "ano" if acc_final(R1, "q0", "Z", {"q2"}, "ab") else "ne",
         f"{tr_ab}. Slovo je přečtené, ale q₁ ∉ F; jiný výpočet automat nemá. L(ℳ) = {{aba}}. Ověřeno simulací. {P}"),
        (f"{A1} Kolik kroků udělá automat nad slovem abb, než se výpočet zastaví?", "číslo", str(len(run_abb)),
         f"{tr_abb}. Pro (q₁, b, B) žádné pravidlo není, δ(q₁, b, B) = ∅, výpočet skončí a abb přijato není. "
         f"Ověřeno simulací. {P}"),
        (f"{A1} Je tento automat deterministický?", YN, "ano" if deterministic(R1, "ab") else "ne",
         f"Každá hodnota δ má jednu dvojici a e-krok tu žádný není, obě podmínky platí. Ověřeno programem. {K7} {P}"),
    ]
    pr2_i = [
        (f"{A2} Co je v zásobníku po druhém kroku výpočtu nad slovem aba?", "obsah zásobníku, vrchol vlevo",
         run2[1][1][2],
         f"{tr2}. Pravidlo 1 Z₀ nahradí A, pravidlo 2 vymění A za B. Ověřeno simulací. {P}"),
    ]
    pr2_t = [
        ("Dva automaty nad slovem aba: v prvním δ(q₀, a, Z₀) = (q₀, AZ₀), ve druhém δ(q₀, a, Z₀) = (q₀, A). "
         "Čím se ta pravidla liší?",
         ["V prvním se A přidá nad Z₀, ve druhém A nahradí Z₀.",
          "V prvním A nahradí Z₀, ve druhém se A přidá nad Z₀.",
          "V prvním se A přidá pod Z₀, ve druhém A nahradí Z₀.",
          "V obou se A přidá nad Z₀, liší se jen způsob zápisu."],
         [0], f"Vrchol se vždy nahrazuje slovem η a první symbol η je nahoře: AZ₀ = push A, A = výměna. Proto ve "
              f"druhém může zásobník na konci zůstat prázdný (pravidlo 3 pak B odebere). {K1} {P}"),
        ("Automat přijímající prázdným zásobníkem skončí nad aba v situaci (q₂, e, e). Proč se k ní píše q₂ ∈ Q, "
         "a ne q₂ ∈ F?",
         ["U přijímání prázdným zásobníkem stačí libovolný stav z Q.",
          "Stav q₂ je koncový, F se ale u tohoto automatu nezapisuje.",
          "U přijímání prázdným zásobníkem musí být stav mimo F.",
          "Stav q₂ je počáteční, a ten do F nikdy nepatří."],
         [0], f"N(ℳ): (q₀, w, Z₀) ⊢* (q, e, e) pro nějaké q ∈ Q. Tento automat má F = ∅. {K4} {P}"),
    ]
    zaver = [
        ("Co lze sestrojit ke každému deterministickému zásobníkovému automatu ℳ₁?",
         ["Automat ℳ₂, který koncovým stavem rozpozná jazyk N(ℳ₁).",
          "Automat ℳ₂, který prázdným zásobníkem rozpozná jazyk L(ℳ₁).",
          "Konečný automat, který rozpozná jazyk N(ℳ₁) automatu ℳ₁.",
          "Automat ℳ₂ s jediným stavem, který rozpozná jazyk L(ℳ₁)."],
         [0], f"N(ℳ₁) = L(ℳ₂). Chytil navíc říká, že ℳ₂ je také deterministický (v rukopisu to není). {K8} {P}"),
        ("Co platí o regulárních jazycích a deterministických zásobníkových automatech?",
         ["Některý regulární jazyk žádný deterministický ZA prázdným zásobníkem nerozpozná.",
          "Každý regulární jazyk rozpozná nějaký deterministický ZA prázdným zásobníkem.",
          "Žádný regulární jazyk deterministický ZA prázdným zásobníkem nerozpozná.",
          "Každý regulární jazyk rozpozná deterministický ZA jen prázdným zásobníkem."],
         [0], f"Druhé tvrzení závěru přednášky. Příklad je konečný jazyk {{a, aa}}. {K8} {P}"),
        ("Deterministický ZA přijme slovo v prázdným zásobníkem. Proč pak prázdným zásobníkem nepřijme "
         "žádné delší slovo vu (u ≠ e)?",
         ["Po přečtení v má prázdný zásobník a odtud žádný krok nevede.",
          "Po přečtení v je v koncovém stavu a odtud žádný krok nevede.",
          "Po přečtení v má v zásobníku jen Z₀ a ten nesmí odebrat.",
          "Po přečtení v musí udělat e-krok, který slovo u přeskočí."],
         [0], f"Výpočet nad vu začíná stejně jako nad v (jediná možnost), po v se zásobník vyprázdní a zbytek u už "
              f"nedočte. Proto {{a, aa}} prázdným zásobníkem deterministicky rozpoznat nejde. {K8} {P}"),
    ]
    n01_t = [
        ("Jak deterministický automat pro {0ⁿ1ⁿ; n ≥ 1} pozná, že je jedniček stejně jako nul?",
         ["Za každou 0 dá do zásobníku A, za každou 1 jedno A odebere, nakonec odebere dno.",
          "Za každou 0 přejde do dalšího stavu, za každou 1 o stav zpět, nakonec je zase v q₁.",
          "Za každou 0 i 1 dá do zásobníku A, nakonec porovná počet A s délkou slova.",
          "Za každou 0 dá do zásobníku A, za každou 1 také A, nakonec odebere dvojice AA."],
         [0], f"Když po jedničkách zbude jen dno Z, e-krok δ(q₂, e, Z) = {{(q₂, e)}} ho odebere a zásobník je "
              f"prázdný. Stavy počítat neumí, je jich konečně mnoho. {K9} {P}"),
        ("Automat pro {0ⁿ1ⁿ} má e-krok δ(q₂, e, Z) = {(q₂, e)}. Proč přesto splňuje podmínku 1 determinismu?",
         ["Pro dvojici (q₂, Z) nemá žádný krok se čtením.",
          "Podmínka 1 se týká jen kroků se čtením vstupu.",
          "e-krok je v automatu jen jeden, a to nevadí.",
          "Pro dvojici (q₂, A) nemá žádný krok se čtením."],
         [0], f"δ(q₂, 0, Z) = δ(q₂, 1, Z) = ∅, e-krok tedy nekonkuruje čtení. Kroky se čtením v q₂ jsou jen s A "
              f"nahoře. Ověřeno programem. {K7} {P}"),
        ("Co ukazuje automat pro {0ⁿ1ⁿ; n ≥ 1} o deterministických ZA a regulárních jazycích?",
         ["Deterministický ZA prázdným zásobníkem rozpozná i jazyk, který regulární není.",
          "Deterministický ZA prázdným zásobníkem rozpozná jen jazyky, které jsou regulární.",
          "Deterministický ZA koncovým stavem rozpozná i jazyk, který bezkontextový není.",
          "Konečný automat rozpozná i jazyk 0ⁿ1ⁿ, když mu přidáme jeden e-krok navíc."],
         [0], f"0ⁿ1ⁿ regulární není, a přesto ho deterministický ZA prázdným zásobníkem rozpozná; {{a, aa}} je "
              f"regulární a nerozpozná. Třídy jsou nesrovnatelné inkluzí. ZA umí víc než konečný automat. {K9} {P}"),
    ]
    n01_i = [
        (f"{A01} Napiš čísla pravidel výpočtu nad slovem 0011.", "čísla pravidel v pořadí použití, bez mezer",
         "".join(str(n) for n, _ in run0011),
         f"{tr0011}. Celé slovo přečtené a zásobník prázdný, 0011 ∈ N(ℳ). Ověřeno simulací. {P}"),
        (f"{A01} Co je v zásobníku po přečtení 000 ve slově 000111?", ST, run6[2][1][2],
         f"Každá 0 přidá A: (q₁, 000111, Z) ⊢ (q₁, 00111, AZ) ⊢ (q₁, 0111, AAZ) ⊢ (q₁, 111, AAAZ). "
         f"Celý výpočet: {tr6}, {len(run6)} kroků. Ověřeno simulací. {P}"),
        (f"{A01} Co je v zásobníku, když se výpočet nad slovem 001 zastaví?", ST, run001[-1][1][2],
         f"{tr001}. Ze situace (q₂, e, AZ) žádné pravidlo nevede (e-krok jen se Z nahoře), zásobník není prázdný, "
         f"001 přijato není. Ověřeno simulací. {P}"),
        (f"{A01} Přijme tento automat prázdné slovo e?", YN, "ano" if acc_empty(R01, "q1", "Z", "") else "ne",
         f"Výpočet začne a skončí v (q₁, e, Z): δ(q₁, e, Z) = ∅, zásobník neprázdný. Jazyk má n ≥ 1. "
         f"Ověřeno simulací. {P}"),
        (f"{A01} Je tento automat deterministický?", YN, "ano" if deterministic(R01, "01") else "ne",
         f"Každá hodnota má jeden prvek a jediný e-krok je pro (q₂, Z), pro kterou krok se čtením není. "
         f"Ověřeno programem. {K7} {P}"),
    ]
    check([q[2] for q in pr1_i] == ["ne", "ne", "2", "ano"] and [q[2] for q in pr2_i] == ["B"])
    check([q[2] for q in n01_i] == ["12345", "AAAZ", "AZ", "ne", "ano"])
    check([q[2] for q in det_i] == ["ne", "ano"] and [q[2] for q in krok_i] == ["AAZ", "10"])

    reveal = [
        ("Napiš definici zásobníkového automatu: sedmici, význam všech složek a tvar přechodové funkce.",
         "ℳ = (Q, Σ, Γ, δ, q₀, Z₀, F)\n"
         "Q konečná neprázdná množina stavů, Σ vstupní abeceda, Γ zásobníková abeceda,\n"
         "q₀ ∈ Q počáteční stav, Z₀ ∈ Γ počáteční zásobníkový symbol (na začátku je v zásobníku jen on),\n"
         "F ⊆ Q množina koncových stavů,\n"
         "δ : Q × (Σ ∪ {e}) × Γ → 𝒫(Q × Γ*) (konečné podmnožiny).\n"
         "(qᵢ, ηᵢ) ∈ δ(q, a, X): ve stavu q, při čtení a (nebo bez čtení, a = e), s X nahoře může přejít do qᵢ "
         f"a X nahradit ηᵢ; první symbol ηᵢ je pak nahoře. δ = ∅: krok není. {K1} {P}"),
        ("Definuj situaci, krok ⊢, relaci ⊢* a oba jazyky L(ℳ) a N(ℳ) zásobníkového automatu.",
         "Situace (q, w, η): stav, zbývající vstup, obsah zásobníku (vrchol vlevo); počáteční (q₀, w, Z₀).\n"
         "Krok: (q, aw, Yη) ⊢ (q′, w, νη), jestliže (q′, ν) ∈ δ(q, a, Y), a ∈ Σ ∪ {e}.\n"
         "E ⊢* E′: řetěz kroků E = E₁ ⊢ … ⊢ Eₙ = E′, nebo E = E′. Z prázdného zásobníku krok nevede.\n"
         "L(ℳ) = {w; (q₀, w, Z₀) ⊢* (q, e, η) pro nějaké q ∈ F, η ∈ Γ*}: přečteno + koncový stav.\n"
         "N(ℳ) = {w; (q₀, w, Z₀) ⊢* (q, e, e) pro nějaké q ∈ Q}: přečteno + prázdný zásobník, obvykle F = ∅.\n"
         f"{K2} {K4} {P}"),
        (f"{A1} Odkrokuj slovo aba a rozhodni, jestli je přijato koncovým stavem.",
         f"{tr1}\n"
         "krok 1: pravidlo 1, přečte a, nad Z₀ přidá A (push)\n"
         "krok 2: pravidlo 2, přečte b, A vymění za B\n"
         "krok 3: pravidlo 3, přečte a, B vymění za A\n"
         "Celé slovo přečteno a q₂ ∈ F, tedy aba ∈ L(ℳ). V zásobníku zůstalo AZ₀, na tom u koncového stavu "
         f"nezáleží; prázdným zásobníkem by aba přijato nebylo. Ověřeno simulací: L(ℳ) = {{aba}}, N(ℳ) = ∅. {P}"),
        (f"{A2} Odkrokuj slovo aba a rozhodni, jestli je přijato prázdným zásobníkem.",
         f"{tr2}\n"
         "krok 1: pravidlo 1, přečte a, Z₀ nahradí A\n"
         "krok 2: pravidlo 2, přečte b, A vymění za B\n"
         "krok 3: pravidlo 3, přečte a, B odebere (pop), zásobník je prázdný\n"
         "Celé slovo přečteno a zásobník prázdný, tedy aba ∈ N(ℳ); stav stačí libovolný (q₂ ∈ Q). "
         f"Ověřeno simulací: N(ℳ) = {{aba}}, L(ℳ) = ∅. {P}"),
        (f"{A01} Odkrokuj slovo 0011, u každého kroku napiš číslo pravidla a vysvětli, proč automat přijímá "
         f"právě 0ⁿ1ⁿ.",
         f"{tr0011}\n"
         "pravidlo 1: první 0, nad Z přidá A; pravidlo 2: další 0, přidá A;\n"
         "pravidlo 3: první 1, odebere A a přejde do q₂; pravidlo 4: další 1, odebere A;\n"
         "pravidlo 5: e-krok, zbylo jen dno Z, odebere ho.\n"
         "Za každou 0 jedno A, za každou 1 jedno A pryč: zásobník se vyprázdní, právě když je jedniček stejně jako "
         "nul a nuly jsou před jedničkami (0 v q₂ nemá pravidlo). Prázdné slovo přijato není (n ≥ 1). "
         f"Ověřeno simulací pro všechna slova do délky 10. {K9} {P}"),
        ("Vyslov obě tvrzení o deterministických ZA, prázdném zásobníku a koncovém stavu a vysvětli druhé z nich.",
         "1. Ke každému deterministickému ZA ℳ₁ lze sestrojit ZA ℳ₂ (podle knihy také deterministický) "
         "takový, že N(ℳ₁) = L(ℳ₂).\n"
         "2. Existuje regulární jazyk, který není rozpoznatelný žádným deterministickým ZA pomocí prázdného "
         "zásobníku.\n"
         "Proč 2: ze situace s prázdným zásobníkem krok nevede. Přijme-li deterministický automat v prázdným "
         "zásobníkem, výpočet nad vu jde stejně, po v vyprázdní zásobník a zbytek u nedočte. Jazyk {a, aa} "
         f"je regulární, ale přijmout a i aa prázdným zásobníkem deterministicky nejde. {K8} {P}"),
    ]
    # — nedeterministický výpočet: {wwᴿ} (Chytil, Př. 4.4.5), přidáno 4. 12. na konec, pořadí řeší PORADI —
    def pr_txt(n):  # pořadí v RWW → „pravidlo 6: (q, e)“ (hodnoty 3 a 6 mají dvě dvojice)
        _, _, _, p, eta = RWW[n - 1]
        return f"pravidlo {CISLO_WW[n - 1]}: ({p}, {eta or 'e'})"

    acc0110 = prijimajici(RWW, "p", "A", "0110")
    sits0110 = [("p", "0110", "A")] + [s for _, s in acc0110]
    po01 = next(s for s in sits0110 if s[1] == "10")
    prechod_q = next(i for i, (_, s) in enumerate(acc0110, 1) if s[0] == "q")
    kroky_00 = moves(RWW, ("p", "00", "BA"))
    check([CISLO_WW[n - 1] for n, _ in acc0110] == [1, 5, 6, 7, 10] and po01 == ("p", "10", "CBA") and prechod_q == 3)
    check(len(kroky_00) == 2 and {CISLO_WW[n - 1] for n, _ in kroky_00} == {3})
    check(acc_empty(RWW, "p", "A", "0110") and not acc_empty(RWW, "p", "A", "0101"))
    # odbočky z přijímajícího výpočtu: každá jiná volba vede jen k nepřijetí (ověřeno prohledáním všech výpočtů)
    odbocky = []
    for sit, (n_ok, _) in zip(sits0110, acc0110):
        for n, s in moves(RWW, sit):
            if n != n_ok:
                check(not any(r == "" and st == "" for _, r, st in reach(RWW, *s)), f"odbočka {s} přijímá")
                odbocky.append((sit, n, s))
    check(len(odbocky) == 2)
    sipka = " ⊢ ".join(sit_txt(s) for s in sits0110)

    nedet_t = [
        ("Automat pro {wwᴿ} (wᴿ = w pozpátku) ve stavu p čte 0, nahoře má B a δ(p, 0, B) = {(p, BB), (q, e)}. Proč tam jsou dvě dvojice?",
         ["Neví, kde je polovina slova: může dál ukládat, nebo začít porovnávat.",
          "Jedna dvojice je pro čtení 0, druhá pro e-krok bez čtení vstupu.",
          "Automat použije obě dvojice najednou a zásobník se tím rozdvojí.",
          "Druhá dvojice je záložní a použije se, jen když první selže."],
         [0], "Polovinu slova ze vstupu nepozná, proto ji „hádá“: (p, BB) ukládá dál, (q, e) začne odebírat a "
              "porovnávat. Obě dvojice čtou 0; e-krok by byl v δ(p, e, B). Chytil, Př. 4.4.5, s. 167–168 "
              f"(ověřeno podle skenu). {P}"),
        ("Výpočet nedeterministického ZA nad slovem w se zasekne, protože zvolil špatnou z možností. Co z toho plyne "
         "pro w ∈ N(ℳ)?",
         ["Nic: rozhoduje, jestli existuje jiný výpočet, který w přijme.",
          "w ∉ N(ℳ), jeden nepřijímající výpočet slovo vždy vyřadí.",
          "w ∈ N(ℳ), jen když přijmou i všechny ostatní výpočty.",
          "Automat se vrátí k místu volby a pokračuje druhou možností."],
         [0], "Slovo je přijato, když aspoň jeden výpočet přečte w celé a vyprázdní zásobník. Špatné volby nevadí. "
              "Automat se nevrací, je to jen jiný výpočet ze stejné počáteční situace (zkoušet všechny větve je "
              f"pohled zvenku). {K4} {P}"),
    ]
    nedet_i = [
        (f"{A_WW} Kolik různých kroků vede ze situace (p, 00, BA)?", "číslo", str(len(kroky_00)),
         f"Nahoře B, čte se 0, stav p: hodnota 3 má dvě dvojice, (p, 00, BA) ⊢ {sit_txt(kroky_00[0][1])} i "
         f"(p, 00, BA) ⊢ {sit_txt(kroky_00[1][1])}. e-krok pro (p, B) není. Ověřeno programem. "
         f"Chytil, Př. 4.4.5, s. 167 (ověřeno podle skenu)."),
        (f"{A_WW} Přijme tento automat slovo 0110 prázdným zásobníkem?", YN, "ano",
         f"Ano, existuje přijímající výpočet: {sipka}. Ostatní výpočty se zaseknou, ale stačí jeden. "
         f"Prázdným zásobníkem přijme právě palindromy sudé délky, ověřeno simulací do délky 8."),
        (f"{A_WW} Přijme tento automat slovo 0101 prázdným zásobníkem?", YN, "ne",
         "Ne: 0101 není tvaru wwᴿ (pozpátku je 1010). Ať automat „hádá“ polovinu kdekoli, porovnání selže, žádný "
         "výpočet zásobník nevyprázdní. Ověřeno prohledáním všech výpočtů."),
        (f"{A_WW} Co je v zásobníku přijímajícího výpočtu nad 0110 po přečtení 01?", ST, po01[2],
         f"{sipka}. Ve stavu p se 0 uloží jako B a 1 jako C (nad A), po 01 je zásobník CBA. Ověřeno simulací."),
        (f"{A_WW} V kolikátém kroku přijímajícího výpočtu nad 0110 automat přejde z p do q?", "číslo",
         str(prechod_q),
         f"{sipka}. Krok {prechod_q}: čte druhou 1, nahoře C, z hodnoty 6 zvolí (q, e) = „jsem v polovině“, "
         "C odebere. Ověřeno simulací."),
    ]
    nedet_r = [
        (f"{A_WW} Odkrokuj slovo 0110: napiš přijímající výpočet s čísly pravidel a u situací, kde má automat "
         "na výběr, i kam vede jiná volba.",
         f"{sipka}\n"
         + "\n".join(f"krok {i}: {pr_txt(n)}" for i, (n, _) in enumerate(acc0110, 1)) + "\n"
         + "\n".join(f"jiná volba ze {sit_txt(sit)}: {pr_txt(n)} ⊢ {sit_txt(s)}, odtud žádný výpočet nepřijme"
                     for sit, n, s in odbocky) + "\n"
         "Slovo je přečtené a zásobník prázdný, tedy 0110 ∈ N(ℳ): stačí jeden přijímající výpočet. "
         "Automat je nedeterministický (hodnoty 3 a 6 mají dvě dvojice, pro (p, A) je e-krok i čtení). "
         "Ověřeno prohledáním všech výpočtů. Chytil, Př. 4.4.5, s. 167–168 (ověřeno podle skenu)."),
    ]
    return [("choice", pojmy), ("choice", prechod), ("input", zasobnik), ("choice", ekrok), ("choice", situace),
            ("choice", krok_t), ("input", krok_i), ("choice", vic_t), ("input", vic_i), ("choice", rozp),
            ("choice", det_t), ("input", det_i), ("choice", pr1_t), ("input", pr1_i), ("input", pr2_i),
            ("choice", pr2_t), ("choice", zaver), ("choice", n01_t[:1]), ("input", n01_i),
            ("choice", n01_t[1:]), ("reveal", reveal),
            ("choice", nedet_t), ("input", nedet_i), ("reveal", nedet_r)]


# Výuková posloupnost (4. 12. 2026): čísla = pořadí otázek ve skriptu (1–63 původní id, 64– wwᴿ).
# Konkrétní instrukce a zásobník dřív než formální definiční obor δ; celý výpočet (aba) a nedeterminismus
# dřív než podmínky determinismu; 0ⁿ1ⁿ před závěrem přednášky. Po přečíslování přemapovat progress.json v CT 119.
PORADI = [
    # co je ZA, sedmice, instrukce a jak mění zásobník
    1, 2, 3, 8, 10, 11, 12, 13, 14, 15, 16,
    # formálně: definiční obor a hodnota δ, Γ*, rozdíl proti KA, proč nedeterministický
    4, 5, 6, 7, 9,
    # situace a krok ⊢
    17, 18, 19, 20, 21, 22, 23,
    # ⊢*, přijímání L(ℳ) a N(ℳ)
    24, 25, 26, 27, 28, 29, 30, 31,
    # příklady aba (zápis bez závorek, výpočty, koncový stav vs. prázdný zásobník)
    39, 40, 41, 42, 44, 45, 46,
    # nedeterministický výpočet: wwᴿ
    64, 65, 66, 67, 68, 69, 70,
    # deterministický ZA
    32, 33, 34, 35, 36, 37, 38, 43,
    # 0ⁿ1ⁿ
    50, 51, 52, 53, 54, 55, 56,
    # závěr přednášky: prázdný zásobník vs. koncový stav
    47, 48, 49, 57,
    # rozbor
    58, 59, 60, 61, 71, 62, 63,
]


# čísla vět, definic a stran z knihy a metapoznámky v textu otázky ani v možnostech nesmí být
ZAKAZ = re.compile(r"Vět|Def\.|Lemma|Pozn\.|Př\. ?\d|\bs\. ?\d|bude u zkoušky|bude zkoušet|Chytil|Barill|"
                   r"otázka ke zkoušce|přednášk|tabul")


def write(groups):
    qs, longest = build(groups, random.Random(1119), "8")
    check(sorted(PORADI) == list(range(1, len(qs) + 1)), "PORADI: chybí nebo přebývá číslo")
    qs = [qs[n - 1] for n in PORADI]  # možnosti se míchají před přeřazením, pořadí A–D se tím nemění
    for i, q in enumerate(qs, 1):
        q["number"], q["id"] = i, f"8-{i}"
        check(not ZAKAZ.search(q["text"] + "".join(q.get("options", {}).values())), f"{q['id']}: odkaz na knihu nebo metapoznámka")
        check("_" not in q["text"] + "".join(q.get("options", {}).values()), f"{q['id']}: podtržítko by fmt změnil na index")
    other = {q["id"] for p in (HERE / "banky").glob("*.json") if p.name != NAME
             for q in json.loads(p.read_text(encoding="utf-8"))["questions"]}
    check(not {q["id"] for q in qs} & other, "id otázek musí být unikátní napříč přednáškami")
    (HERE / "banky" / NAME).write_text(json.dumps({"title": "Zásobníkové automaty", "lecture": 8, "date": "2026-11-19",
                                                   "questions": qs}, ensure_ascii=False, indent=1), encoding="utf-8")
    c = Counter("reveal" if q.get("reveal") else q["type"] for q in qs)
    print(f"{NAME}: {len(qs)} otázek ({c['choice']} výběrových, {c['input']} na výsledek, {c['reveal']} na rozbor), "
          f"správná nejdelší {longest}×, kontrol (assert): {CHECKS}")


if __name__ == "__main__":
    verify()
    write(bank())
