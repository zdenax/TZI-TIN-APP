#!/usr/bin/env python3
"""Vygeneruje banku přednášky 3. 12. 2026: banky/10-2026-12-03.json (id 10-N), základy syntaktické analýzy
(BNF, EBNF, analýza shora dolů a zdola nahoru, expanze, krácení, redukce, analytická gramatika, zásobníkový
automat sestrojený z gramatiky, LL a LR gramatiky, příklad z tabule S → A+S | A, A → B*A | B, B → (S) | x).

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).

Obsah je jen to, co bylo na přednášce 3. 12. 2026 (vault TZI1: Prednasky/2026-12-03-syntakticka-analyza).
LL(1), FIRST/FOLLOW a rozkladové tabulky se teprve budou probírat, proto tu nejsou.
Ke kontrole: Chytil, Automaty a gramatiky (BNF s. 122, analytická gramatika Def. 3.1.8 s. 123–124,
čl. 4.3 s. 159–160, Věta 4.5.1 s. 172, čl. 4.6 s. 183–185) a Habiballa, GRAJA (čl. 7.2–7.5 s. 114–119,
čl. 8.1 s. 120). Odkazy jsou jen ve vysvětlení a řešení, ne v textu otázky ani v možnostech (hlídá ZAKAZ).
Výpočty (levá derivace, výpočet zásobníkového automatu, slepá větev, počty instrukcí, jazyk EBNF výrazu)
se tu počítají simulací, ne ručně v JSON; jazyk automatu se porovná s jazykem gramatiky na všech slovech do délky 7.
Pořadí otázek = výuková posloupnost (pojmy → teorie → výroky ke zkoušce → příklady).
Zapisuje se JEN banky/10-2026-12-03.json.
Spuštění:  python3 build_bank_10.py
"""
import itertools
import json
import random
import re
from collections import Counter
from pathlib import Path

from build_bank_6 import build

HERE = Path(__file__).parent
CHECKS = 0
P = "Přednáška 3. 12."
YN = "ano nebo ne (bez tečky)"
ZK = "Ke zkoušce: vyučující řekl, že tohle chce slyšet."


def check(cond, msg=""):
    global CHECKS
    assert cond, msg
    CHECKS += 1


# ── gramatika z tabule a zásobníkový automat podle konstrukce (jediný stav q, vrchol zásobníku vlevo) ──

RULES = [("S", "A+S"), ("S", "A"), ("A", "B*A"), ("A", "B"), ("B", "(S)"), ("B", "x")]  # pravidla 1–6
NONTERM = {"S", "A", "B"}
SIGMA = "x*+()"
KRACENI = {"x": 7, "*": 8, "+": 9, "(": 10, ")": 11}  # instrukce δ(q, a, a) = {(q, e)}
TABULE = {"x": 7, "*": 8}  # automat z tabule: krácení jen pro x a *


def instrukce(rules=RULES, krac=KRACENI):
    """Instrukce automatu jako {číslo: (čtu, vrchol, náhrada)}; čtu = "" je e-krok (expanze)."""
    ins = {n: ("", l, r) for n, (l, r) in enumerate(rules, 1)}
    ins.update({n: (a, a, "") for a, n in krac.items()})
    return ins


def kroky(w, st, ins):
    """Všechny bezprostředně následující situace (číslo instrukce, w′, zásobník′); mění se jen vrchol st[0]."""
    out = []
    if not st:
        return out
    for n, (cte, vrch, nahr) in sorted(ins.items()):
        if vrch == st[0] and (cte == "" or w[:1] == cte):
            out.append((n, w[len(cte):], nahr + st[1:]))
    return out


def vypocty(w, ins=None, st="S"):
    """Všechny přijímající výpočty prázdným zásobníkem: seznamy [(instrukce, w, zásobník), …].
    Žádné pravidlo nemá prázdnou pravou stranu, každý symbol zásobníku dá aspoň jeden terminál, proto
    zásobník delší než zbytek vstupu už nepřijme (ořezání, výpočet je pak konečný)."""
    ins = ins or instrukce()
    hotove = []

    def go(w, st, path):
        if not w and not st:
            hotove.append(path)
            return
        if len(st) > len(w):
            return
        for n, w2, s2 in kroky(w, st, ins):
            go(w2, s2, path + [(n, w2, s2)])

    go(w, st, [])
    return hotove


def jazyk(n):
    """Nezávisle na automatu: všechna slova gramatiky do délky n (odvozování všech větných forem, ne jen levých)."""
    slova, fronta, videno = set(), ["S"], {"S"}
    while fronta:
        f = fronta.pop()
        if not any(c in NONTERM for c in f):
            slova.add(f)
            continue
        for i, c in enumerate(f):
            for l, r in RULES:
                if l == c:
                    g = f[:i] + r + f[i + 1:]
                    if len(g) <= n and g not in videno:  # bez e-pravidel se větná forma nezkracuje
                        videno.add(g)
                        fronta.append(g)
    return slova


def leva_derivace(w):
    """Čísla pravidel všech levých derivací S ⇒* w (prohledávání, větná forma nejvýš |w| symbolů)."""
    out, todo = [], [("S", [])]
    while todo:
        f, used = todo.pop()
        i = next((k for k, c in enumerate(f) if c in NONTERM), None)
        if i is None:
            if f == w:
                out.append(used)
            continue
        if f[:i] != w[:i]:  # hotová část vlevo už musí souhlasit se slovem
            continue
        for n, (l, r) in enumerate(RULES, 1):
            g = f[:i] + r + f[i + 1:]
            if l == f[i] and len(g) <= len(w):
                todo.append((g, used + [n]))
    return out


def sit(w, st):
    return f"(q, {w or 'e'}, {st or 'e'})"


def stopa(w, path):
    return " ⊢ ".join([sit(w, "S")] + [f"({n}) {sit(w2, s2)}" for n, w2, s2 in path]).replace(" ⊢ (", " ⊢(", )


def ebnf_slova(casti):
    """Slova výrazu složeného z částí (řetězec, n, m) = {řetězec}ₙᵐ; [α] = (α, 0, 1), samotné α = (α, 1, 1)."""
    out = {""}
    for s, n, m in casti:
        out = {u + s * k for u in out for k in range(n, m + 1)}
    return out


def verify():
    # automat podle konstrukce rozpoznává prázdným zásobníkem právě jazyk gramatiky (všechna slova do délky 7)
    L = jazyk(7)
    for n in range(1, 8):
        for t in itertools.product(SIGMA, repeat=n):
            w = "".join(t)
            check(bool(vypocty(w)) == (w in L), w)
    check({"x*x", "x+x", "(x)", "x*(x+x)"} <= L)
    # automat z tabule (8 instrukcí) přijme z nich jen x*x, úplný (11 instrukcí) všechna
    tab = instrukce(krac=TABULE)
    check(len(tab) == 8 and len(instrukce()) == 11)
    for w in ("x*x", "x+x", "(x)", "x*(x+x)"):
        check(bool(vypocty(w, tab)) == (w == "x*x") and bool(vypocty(w)), w)
    # gramatika je jednoznačná: každé slovo do délky 7 má jedinou levou derivaci i jediný přijímající výpočet
    for w in L:
        check(len(leva_derivace(w)) == 1 and len(vypocty(w)) == 1, w)


def bank():
    # ── výpočty ──
    (run,) = vypocty("x*x")
    instr = "".join(str(n) for n, _, _ in run)
    (der,) = leva_derivace("x*x")
    check(instr == "23678467" and der == [2, 3, 6, 4, 6])
    check([n for n, _, _ in run if n <= 6] == der, "expanze jdou v pořadí levé derivace")
    n_exp, n_krac = sum(n <= 6 for n, _, _ in run), sum(n > 6 for n, _, _ in run)
    check((n_exp, n_krac) == (5, 3) and n_krac == len("x*x"))
    ins = instrukce()
    # situace po 2. kroku (q, x*x, B*A): jediný krok, který může vést k přijetí, je instrukce 6
    check(run[1][1:] == ("x*x", "B*A"))
    nasl = kroky("x*x", "B*A", ins)
    check([(n, w, s) for n, w, s in nasl] == [(5, "x*x", "(S)*A"), (6, "x*x", "x*A")])
    check(not vypocty("x*x", st="(S)*A") and vypocty("x*x", st="x*A"))
    po6 = sit(*nasl[1][1:])
    # z (q, *x, *A) vede jediný krok
    (k1,) = kroky("*x", "*A", ins)
    check(k1 == (8, "x", "A"))
    po8 = sit(k1[1], k1[2])
    # krok z tabule (q, x*x, B*A) ⊢⁴ (q, x*x, B*B) neexistuje: automat mění jen vrchol B
    check(("x*x", "B*B") not in [(w, s) for _, w, s in nasl])
    # slepá větev: v kroku 2 zvolit A → B
    w, s = "x*x", "A"
    for n in (4, 6, 7):
        (w, s), = [(w2, s2) for m, w2, s2 in kroky(w, s, ins) if m == n]
    check((w, s) == ("*x", "") and not kroky(w, s, ins))
    slepa = sit(w, s)
    # x+x a (x)
    (run_plus,) = vypocty("x+x")
    (der_plus,) = leva_derivace("x+x")
    check(der_plus == [1, 4, 6, 2, 4, 6] and [n for n, _, _ in run_plus if n <= 6] == der_plus)
    (run_zav,) = vypocty("(x)")
    check(len(run_zav) == 9 and sum(n <= 6 for n, _, _ in run_zav) == 6)
    # EBNF
    check(ebnf_slova([("α", 1, 3)]) == {"α", "αα", "ααα"})
    eb = ebnf_slova([("a", 0, 1), ("b", 1, 1), ("c", 0, 2)])
    check(eb == {"b", "bc", "bcc", "ab", "abc", "abcc"})
    cislice = "0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9".split(" | ")

    G = ("Gramatika: Π = {S, A, B}, Σ = {x, *, +, (, )}, pravidla (1) S → A+S, (2) S → A, (3) A → B*A, "
         "(4) A → B, (5) B → (S), (6) B → x. Počáteční symbol je S, * je terminál (násobení).")
    NUM = ("Instrukce 1–6 jsou expanze podle pravidel 1–6, instrukce 7–11 krácení δ(q, a, a) = {(q, e)} "
           "pro x, *, +, (, ).")
    SIT = "situace bez mezer jako (q,zbytek,zásobník), vrchol vlevo, prázdné = e"
    K = "Chytil, Věta 4.5.1 a důkaz, s. 172–173."
    BNF = "Chytil, s. 122 (BNF); GRAJA, čl. 7.2, s. 114."
    EB = "GRAJA, čl. 7.2, s. 114 (Chytil EBNF nemá)."
    SA = "GRAJA, čl. 7.4–7.5, s. 115–118; Chytil, čl. 4.3 a 4.6, s. 159–160 a 183–185."
    LL = "GRAJA, čl. 7.5, s. 118–119 (souhlasí s rukopisem)."

    # ── 1. pojmy ──
    pojmy = [
        ("Co je Backusova–Naurova forma (BNF)?",
         ["Zápis bezkontextové gramatiky, který se blíží spíš zápisu programu.",
          "Normální tvar bezkontextové gramatiky, kde pravidla mají dva neterminály.",
          "Zásobníkový automat, který rozhoduje o slovech programovacího jazyka.",
          "Algoritmus, který k danému slovu najde jeho derivační strom."],
         [0], f"Pravidla jsou stejná jako v gramatice, mění se jen zápis. {BNF} {P}"),
        ("Jak se v BNF zapisuje neterminál?",
         ["Slovem v lomených závorkách, např. ⟨číslice⟩.",
          "Velkým písmenem, např. C, stejně jako v gramatice.",
          "Slovem v hranatých závorkách, např. [číslice].",
          "Slovem ve složených závorkách, např. {číslice}."],
         [0], f"Hranaté a složené závorky mají význam až v rozšířené BNF (EBNF). {BNF} {P}"),
        ("Co v BNF znamená znak := (někde psaný ::=)?",
         ["Totéž co šipka → v pravidle gramatiky.",
          "Totéž co ⇒, jeden krok odvození slova.",
          "Přiřazení hodnoty proměnné jako v programu.",
          "Totéž co ⇒*, odvození v libovolném počtu kroků."],
         [0], f"⟨X⟩ := α znamená pravidlo X → α. Na přednášce :=, Chytil v příkladu píše ::=, význam je stejný. {BNF} {P}"),
        ("Jak se v BNF zapíšou pravidla X → α₁, X → α₂, X → α₃?",
         ["Jedním zápisem ⟨X⟩ := α₁ | α₂ | α₃.",
          "Třemi zápisy ⟨X⟩ := α₁, ⟨X⟩ := α₂, ⟨X⟩ := α₃.",
          "Jedním zápisem ⟨X⟩ := α₁α₂α₃ za sebou.",
          "Jedním zápisem ⟨X⟩ := {α₁, α₂, α₃}."],
         [0], f"Pravidla se stejnou levou stranou se spojí, pravé strany oddělí svislítko. {BNF} {P}"),
        ("Co znamená v rozšířené BNF (EBNF) zápis {α}?",
         ["α se na tom místě vyskytuje libovolněkrát, i nulakrát.",
          "α se na tom místě vyskytuje právě jednou, ne víckrát.",
          "α se na tom místě vyskytuje aspoň jednou, ale libovolněkrát.",
          "α se na tom místě může, ale nemusí vyskytnout."],
         [0], f"Odpovídá operaci iterace. „Může, ale nemusí“ je [α]. {EB} {P}"),
        ("Co znamená v EBNF zápis {α}ₙᵐ?",
         ["α se vyskytuje nejméně n× a nejvýše m×.",
          "α se vyskytuje přesně n·m×.",
          "α se vyskytuje nejméně m× a nejvýše n×.",
          "α se vyskytuje n× nebo m×, nic mezi tím."],
         [0], f"Odpovídá mocnině od n do m. {EB} {P}"),
        ("Čemu je v EBNF rovno [α]?",
         ["{α}₀¹, α se může, ale nemusí vyskytnout.",
          "{α}₁¹, α se vyskytuje vždy právě jednou.",
          "{α}₀, α se vyskytuje libovolněkrát, i nulakrát.",
          "{α}₁, α se vyskytuje aspoň jednou."],
         [0], f"[α] je nepovinná část. {EB} {P}"),
        ("Čemu odpovídá zápis ⟨A⟩ := {α}₁³?",
         ["⟨A⟩ := α | αα | ααα",
          "⟨A⟩ := e | α | αα | ααα",
          "⟨A⟩ := α | ααα",
          "⟨A⟩ := αα | ααα"],
         [0], f"Nejméně 1×, nejvýše 3×. Příklad z přednášky. Ověřeno výčtem. {P}"),
        ("Co je syntaktická analýza (podle dané bezkontextové gramatiky)?",
         ["Hledání derivačního stromu k danému slovu.",
          "Generování všech slov jazyka dané gramatiky.",
          "Převod gramatiky do zápisu v BNF.",
          "Hledání gramatiky k danému zásobníkovému automatu."],
         [0], f"Úkolem je rozhodnout, jestli slovo patří do jazyka, a když ano, najít jeho derivační strom "
              f"(stejně dobře levou derivaci). Chytil, čl. 4.3, s. 159–160. {P}"),
        ("Co je expanze?",
         ["Přepis neterminálu na pravou stranu jeho pravidla.",
          "Nahrazení pravé strany pravidla jejím neterminálem.",
          "Přečtení terminálu, který je zároveň na zásobníku.",
          "Přidání dalšího pravidla do gramatiky."],
         [0], f"Neterminál se „rozšíří“ na řetězec podle pravidla. Tak se postupuje shora dolů. "
              f"GRAJA, čl. 7.4, s. 115. {P}"),
        ("Co je krácení?",
         ["Terminál nahoře se shoduje se čteným znakem: přečíst a sundat.",
          "Neterminál nahoře se sundá a místo něj se položí pravá strana pravidla.",
          "Pravá strana pravidla nahoře se nahradí jeho levou stranou.",
          "Ze vstupu se přečte znak a položí se na vrchol zásobníku."],
         [0], f"„Odškrtnutí“ hotového terminálu proti vstupu; hlava jde o 1 dál. Termín podle Chytila, "
              f"čl. 4.6, s. 184. {P}"),
        ("Co je redukce?",
         ["Řetězec nahoře je pravou stranou pravidla, nahradí se levou stranou.",
          "Neterminál nahoře se nahradí pravou stranou některého jeho pravidla.",
          "Terminál nahoře se shoduje se vstupem, přečte se a sundá.",
          "Z gramatiky se odstraní pravidla a neterminály, které nejdou použít."],
         [0], f"Opak expanze: řetězce zjednodušujeme na neterminály. Tak se postupuje zdola nahoru. "
              f"GRAJA, čl. 7.5, s. 117; Chytil, s. 184. {P}"),
        ("Co je analytická gramatika?",
         ["Gramatika s pravidly obráceně; slovo patří do jazyka, když w ⇒* S.",
          "Gramatika, ve které má každý neterminál nejvýš jedno přepisovací pravidlo.",
          "Gramatika zapsaná v BNF, neterminály v lomených závorkách.",
          "Gramatika, jejíž pravidla mají nalevo jen jeden neterminál."],
         [0], f"Obrácením šipek z každé (generativní) gramatiky dostaneme analytickou se stejným jazykem. "
              f"Používá se při analýze zdola nahoru. Chytil, Def. 3.1.8, s. 123–124. {P}"),
        ("Čím se liší levá a pravá derivace?",
         ["Levá přepisuje vždy nejlevější neterminál, pravá nejpravější.",
          "Levá skládá slovo zleva doprava, pravá ho čte zprava doleva.",
          "Levá používá pravidla podle čísel vzestupně, pravá sestupně.",
          "Levá začíná od S, pravá začíná od slova a končí v S."],
         [0], f"Obě začínají od S a končí slovem; liší se jen tím, který neterminál se v kroku přepíše. "
              f"Chytil, s. 160. {P}"),
        ("Co u zkratek LL a LR vyjadřuje první písmeno?",
         ["Směr čtení analyzovaného slova (L = zleva doprava).",
          "Typ derivace, kterou analýza dá (L = levá).",
          "Počet znaků vstupu, o které se analýza dívá dopředu.",
          "Jazyk, ve kterém je analyzátor napsaný."],
         [0], f"L = left-to-right, R = right-to-left. {LL} {P}"),
        ("Co u zkratek LL a LR vyjadřuje druhé písmeno?",
         ["Typ derivace, kterou analýza dá (L levá, R pravá).",
          "Směr čtení analyzovaného slova (L zleva, R zprava).",
          "Stranu, na které je vrchol zásobníku automatu.",
          "Zda analýza přijímá prázdným zásobníkem, nebo stavem."],
         [0], f"{LL} {P}"),
    ]
    ebnf_pocet = [
        ("V EBNF je ⟨X⟩ := [a] b {c}₀². Kolik různých slov tento zápis popisuje?", "číslo", str(len(eb)),
         f"[a] dvě možnosti (a nebo nic), b jednou, {{c}}₀² tři možnosti (nic, c, cc): 2 · 1 · 3 = 6 slov: "
         f"{', '.join(sorted(eb, key=lambda u: (len(u), u)))}. Ověřeno výčtem. {EB}"),
    ]

    # ── 2. teorie na pojmech ──
    teorie = [
        ("Odkud začíná analýza shora dolů a jak staví derivační strom?",
         ["Od počátečního neterminálu S, strom od kořene k listům.",
          "Od analyzovaného slova, strom od listů ke kořeni.",
          "Od počátečního neterminálu S, strom od listů ke kořeni.",
          "Od analyzovaného slova, strom od kořene k listům."],
         [0], f"Postupné dopředné odvozování na zásobníku od S. {SA} {P}"),
        ("Odkud začíná analýza zdola nahoru a jak staví derivační strom?",
         ["Od analyzovaného slova, strom od listů ke kořeni.",
          "Od počátečního neterminálu S, strom od kořene k listům.",
          "Od analyzovaného slova, strom od kořene k listům.",
          "Od počátečního neterminálu S, strom od listů ke kořeni."],
         [0], f"Postupné zpětné odvozování: symboly se vkládají do zásobníku a pravé strany pravidel se "
              f"redukují na neterminály. {SA} {P}"),
        ("Který krok je hlavní při analýze shora dolů a který zdola nahoru?",
         ["Shora dolů expanze, zdola nahoru redukce.",
          "Shora dolů redukce, zdola nahoru expanze.",
          "V obou expanze, liší se jen směrem čtení.",
          "V obou redukce, liší se jen směrem čtení."],
         [0], f"Expanze: neterminál → pravá strana. Redukce: pravá strana → neterminál. Krácení (shora) "
              f"odpovídá při analýze zdola přesunu symbolu do zásobníku. {SA} {P}"),
        ("Kdy je slovo přijato při analýze shora dolů?",
         ["Slovo je přečtené a zásobník je prázdný.",
          "Slovo je přečtené a na zásobníku zbylo jen S.",
          "Zásobník je prázdný, i když část slova zbývá.",
          "Na zásobníku je celé slovo v obráceném pořadí."],
         [0], f"Nezbude nic ke srovnání ani ve slově, ani na zásobníku. {SA} {P}"),
        ("Kdy je slovo přijato při analýze zdola nahoru?",
         ["Slovo je přečtené a na zásobníku zbylo jen S.",
          "Slovo je přečtené a zásobník je prázdný.",
          "Na zásobníku je S, i když část slova zbývá.",
          "Na zásobníku je celé přečtené slovo a pod ním symbol S."],
         [0], f"Analýza začíná s prázdným zásobníkem a slovo se celé zredukuje na S. {SA} {P}"),
        ("Jakou derivaci vytváří analýza shora dolů?",
         ["Levou derivaci, od S ke slovu.",
          "Pravou derivaci, od S ke slovu.",
          "Pravou derivaci pozpátku, od slova k S.",
          "Levou derivaci pozpátku, od slova k S."],
         [0], f"Analýza shora „není ve své podstatě nic jiného než vytváření levé derivace“ s kontrolou "
              f"začátku slova. Chytil, čl. 4.3, s. 160. {P}"),
        ("Jak vypadá zásobníkový automat, který se ke gramatice (Π, Σ, S, P) sestrojí pro analýzu shora dolů?",
         ["({q}, Σ, Π ∪ Σ, δ, q, S, ∅)",
          "({q}, Σ, Π, δ, q, S, ∅)",
          "({q, q_f}, Σ, Π ∪ Σ, δ, q, S, {q_f})",
          "({q}, Σ, Π ∪ Σ, δ, q, Z₀, {q})"],
         [0], f"Jediný stav, Γ = Π ∪ Σ (na zásobník jdou pravé strany pravidel), Z₀ = S, F = ∅ (přijímá "
              f"prázdným zásobníkem). {K} {P}"),
        ("Proč je automat sestrojený z gramatiky obecně nedeterministický?",
         ["Neterminál mívá víc pravidel, automat si musí jedno vybrat.",
          "Má jediný stav, takže všechny přechody vedou do téhož stavu.",
          "Expanze vstup nečte, kdežto krácení vstup čte.",
          "Přijímá prázdným zásobníkem, ne koncovým stavem."],
         [0], f"Slovo je přijato, když aspoň jedna cesta skončí s přečteným slovem a prázdným zásobníkem; "
              f"špatná volba jen ukončí jednu větev. {K} {P}"),
        ("Co je klíčový problém analýzy shora dolů?",
         ["Rozhodnout, které pravidlo použít, má-li neterminál víc možností.",
          "Rozhodnout, který terminál ze vstupu přečíst jako úplně první.",
          "Rozhodnout, kdy je zásobník plný a výpočet se musí zastavit.",
          "Rozhodnout, kterou pravou stranu na zásobníku zredukovat."],
         [0], f"Speciální typy gramatik proto mají omezení, která zabrání nejednoznačnosti při volbě pravidla "
              f"u stejného neterminálu. Jak volit, bude příště. GRAJA, čl. 8.1, s. 120. {P}"),
    ]

    # ── 3. výroky ke zkoušce ──
    zkouska = [
        ("V čem spočívá syntaktická analýza shora (dolů)?",
         ["K gramatice sestrojíme ZA, který o každém slově rozhodne, zda ho rozpozná.",
          "K automatu sestrojíme gramatiku, která vygeneruje všechna jím přijatá slova.",
          "Ke slovu sestrojíme gramatiku, která generuje právě toto jedno slovo.",
          "K gramatice sestrojíme konečný automat, který přijme její jazyk."],
         [0], f"{ZK} Když automat slovo rozpozná, je slovo generovatelné tou gramatikou. {K} {P}"),
        ("Co znamená zkratka LL?",
         ["Čtení zleva doprava, levá derivace (analýza shora dolů).",
          "Čtení zleva doprava, pravá derivace (analýza zdola nahoru).",
          "Čtení zprava doleva, levá derivace (analýza shora dolů).",
          "Levý zásobník a levá derivace (analýza zdola nahoru)."],
         [0], f"{ZK} 1. písmeno = směr čtení, 2. písmeno = typ derivace. {LL} {P}"),
        ("Co znamená zkratka LR?",
         ["Čtení zleva doprava, pravá derivace (analýza zdola nahoru).",
          "Čtení zleva doprava, levá derivace (analýza shora dolů).",
          "Čtení zprava doleva, pravá derivace (analýza shora dolů).",
          "Čtení zprava doleva, levá derivace (analýza zdola nahoru)."],
         [0], f"{ZK} {LL} {P}"),
        ("Kdy se v praxi použijí LL gramatiky?",
         ["Když analyzátor (překladač) píšeme ručně, jsou přehlednější.",
          "Když analyzátor generuje hotový nástroj, jsou silnější.",
          "Když jazyk nejde zapsat žádnou LR gramatikou.",
          "Když se slovo musí číst zprava doleva."],
         [0], f"{ZK} Jsou ovšem slabší: některé jazyky, které LR gramatiky umí, vyjádřit neumí. {LL} {P}"),
        ("Kdy se v praxi použijí spíš LR gramatiky?",
         ["S hotovým nástrojem, který analyzátor vygeneruje automaticky.",
          "Při ručním psaní analyzátoru, protože jsou přehlednější.",
          "Jen u regulárních jazyků, na bezkontextové nestačí.",
          "Jen u jazyků, které nejde zapsat bezkontextově."],
         [0], f"{ZK} LR umí víc jazyků než LL, ale vzniklé analyzátory jsou méně přehledné (to jen GRAJA). {LL} {P}"),
        ("Jak se LL a LR gramatiky liší ve vyjadřovací síle?",
         ["LL jsou slabší: některé jazyky, které LR umí, vyjádřit neumí.",
          "LR jsou slabší: některé jazyky, které LL umí, vyjádřit neumí.",
          "Jsou stejně silné, liší se jen přehledností.",
          "LL umí všechny bezkontextové jazyky, LR jen regulární."],
         [0], f"{ZK} {LL} {P}"),
        ("Co dělá nástroj ANTLR, uvedený na přednášce jako příklad hotového nástroje?",
         ["Z gramatiky vygeneruje analyzátor jazyka, který gramatika definuje.",
          "Z hotového analyzátoru jazyka zpětně vygeneruje jeho gramatiku v BNF.",
          "Převede gramatiku do Chomského normální formy.",
          "Pro dané slovo vypíše všechny jeho derivace."],
         [0], "Čte gramatiku a generuje analyzátor. Pozor: ANTLR sám analyzuje shora dolů (ANTLR 3 LL(*), "
              "ANTLR 4 ALL(*)), není to příklad LR nástroje; typické LR generátory jsou yacc a GNU Bison "
              "(z obecné znalosti, neověřeno zdrojem). Parr, Fisher, PLDI 2011; Parr, Harwell, Fisher, OOPSLA 2014. "
              f"{P}"),
    ]
    zkouska_reveal = [
        ("Vysvětli, v čem spočívá syntaktická analýza shora dolů a kdy je slovo generovatelné gramatikou.",
         "K dané gramatice sestrojíme zásobníkový automat, který dokáže analyzovat každé slovo a rozhodnout, "
         "jestli ho rozpozná, nebo nerozpozná. Když ho rozpozná, je slovo generovatelné tou gramatikou.\n"
         "Automat: ℳ = ({q}, Σ, Π ∪ Σ, δ, q, S, ∅), expanze δ(q, e, D) = {(q, η); D → η ∈ P}, krácení "
         "δ(q, a, a) = {(q, e)}. Rozpoznává prázdným zásobníkem, N(ℳ) = L(𝒢). Výpočet kopíruje levou derivaci.\n"
         f"{ZK} {K} {P}"),
        ("Vysvětli, co znamenají písmena ve zkratkách LL a LR a kde se který typ gramatik používá v praxi.",
         "1. písmeno = způsob čtení slova (L zleva doprava, R zprava doleva). 2. písmeno = typ derivace, kterou "
         "analýza dá (L levá, R pravá).\n"
         "LL: čtu zleva, levá derivace, analýza shora dolů. LR: čtu zleva, pravá derivace, analýza zdola nahoru.\n"
         "Praxe: analyzátor ručně → přehlednější LL gramatiky, jsou ale slabší (některé jazyky, které LR umí, "
         "neumí). Hotové automatizované nástroje (generují analyzátor automaticky) → spíš LR gramatiky.\n"
         f"{ZK} Vyučující: „to je to, co musíte umět, to co budu zkoušet“. {LL} {P}"),
    ]

    # ── 4. příklady z tabule ──
    priklady_pocet = [
        (f"{G} Kolik instrukcí má zásobníkový automat sestrojený z této gramatiky? (Každou dvojici "
         f"v δ(q, e, D) počítej zvlášť.)", "číslo", str(len(ins)),
         "6 expanzí (jedna za každé pravidlo) + 5 krácení (jedno za každý terminál x, *, +, (, )) = 11. "
         f"Ověřeno: automat s 11 instrukcemi přijímá právě slova gramatiky (všechna slova do délky 7). {K} {P}"),
    ]
    proc8 = [
        ("Na tabuli měl automat pro gramatiku s terminály x, *, +, (, ) jen 8 instrukcí: 6 expanzí a krácení "
         "pro x a *. Proč to pro slovo x*x stačilo?",
         ["Ve slově jsou jen x a *, krácení pro +, (, ) by se nepoužilo.",
          "Krácení pro +, (, ) zastoupí expanze pravidel 1 a 5.",
          "Ke slovu x*x stačí šest expanzí, krácení není potřeba.",
          "Krácení se píše jen pro terminály, které jsou v prvním pravidle."],
         [0], "Úplný automat podle konstrukce má krácení pro každý terminál (11 instrukcí). Ověřeno simulací: "
              f"s 8 instrukcemi se z x*x, x+x, (x), x*(x+x) přijme jen x*x, s 11 všechna. {P}"),
    ]
    priklady = [
        (f"{G} Zapiš instrukci δ(q, e, A) automatu sestrojeného z této gramatiky.",
         "množina dvojic v pořadí čísel pravidel, např. {(q,ab),(q,c)}", "{(q,B*A),(q,B)}",
         f"Expanze za pravidla 3 a 4 (A → B*A, A → B). Z tabule obdobně δ(q, e, S) = {{(q, A+S), (q, A)}}. {K} {P}"),
        (f"{G} Napiš čísla pravidel levé derivace S ⇒* x*x.", "čísla pravidel v pořadí, bez mezer, např. 312",
         "".join(map(str, der)),
         f"S ⇒ A (2) ⇒ B*A (3) ⇒ x*A (6) ⇒ x*B (4) ⇒ x*x (6). Je jediná. Ověřeno prohledáním. {P}"),
        (f"{G} {NUM} Výpočet nad x*x je v situaci (q, x*x, B*A). Napiš situaci po dalším kroku, který vede "
         f"k přijetí.", SIT, po6.replace(" ", ""),
         "Nahoře je B, na pásce x, ne závorka: expanze 6 (B → x), hlava stojí. Instrukce 5 by dala nahoru "
         f"závorku a tahle větev slovo nepřijme. Ověřeno simulací. {P}"),
        (f"{G} {NUM} Napiš čísla instrukcí výpočtu, který přijme slovo x*x.",
         "čísla instrukcí v pořadí, bez mezer", instr,
         f"{stopa('x*x', run)}. Expanze 2, 3, 6, 4, 6 jdou v pořadí levé derivace, krácení 7, 8, 7 jsou tři, "
         f"jedno za každý znak slova. Ověřeno simulací. {P}"),
        (f"{G} {NUM} Výpočet nad x*x v situaci (q, x*x, A) zvolí instrukci 4 (A → B) a dál pokračuje, jak "
         f"jen to jde. V jaké situaci se zasekne?", SIT, slepa.replace(" ", ""),
         f"(q, x*x, A) ⊢(4) (q, x*x, B) ⊢(6) (q, x*x, x) ⊢(7) {slepa}. Zásobník je prázdný, ale na pásce "
         f"zbývá *x, tahle větev slovo nepřijme. Slovo je přesto přijato, protože jiná větev (instrukce 3) "
         f"skončí s přečtenou páskou a prázdným zásobníkem. Ověřeno simulací. {P}"),
    ]
    krok4 = [
        ("Na tabuli byl ve výpočtu automatu z gramatiky krok (q, x*x, B*A) ⊢ (q, x*x, B*B) podle pravidla A → B. "
         "Proč to není krok automatu?",
         ["Automat mění jen vrchol zásobníku a nahoře je B, ne A.",
          "Pravidlo A → B automat použít nesmí, je to jen derivace.",
          "Před expanzí musí automat přečíst ze vstupu znak x.",
          "Ve slově x*x se pravidlo A → B nikde nepoužije."],
         [0], "Jako derivace (ne levá) je B*A ⇒ B*B v pořádku, automat ale musí nejdřív zpracovat B (B → x, "
              "krácení x a *) a až pak přepsat A. Proto jeho výpočet jde levou derivací. Ověřeno simulací: "
              f"z (q, x*x, B*A) vedou jen kroky na (q, x*x, (S)*A) a (q, x*x, x*A). {K} {P}"),
    ]
    dalsi = [
        (f"{G} {NUM} Kolik kroků má výpočet automatu, který přijme slovo (x)?", "číslo", str(len(run_zav)),
         f"{stopa('(x)', run_zav)}. 6 expanzí (levá derivace 2, 4, 5, 2, 4, 6) + 3 krácení (jedno za každý "
         f"znak). Ověřeno simulací. {P}"),
    ]
    reveal = [
        (f"{G} Sestroj automat, který rozpoznává jazyk této gramatiky prázdným zásobníkem, a zapiš jeho výpočet "
         f"nad x*x. U každého kroku řekni, proč je to expanze, nebo krácení.",
         "\n".join(
             ["ℳ = ({q}, {x, *, +, (, )}, {S, A, B, x, *, +, (, )}, δ, q, S, ∅)",
              "Expanze: δ(q, e, S) = {(q, A+S), (q, A)}, δ(q, e, A) = {(q, B*A), (q, B)}, "
              "δ(q, e, B) = {(q, (S)), (q, x)} (instrukce 1–6).",
              "Krácení: δ(q, a, a) = {(q, e)} pro a = x, *, +, (, ) (instrukce 7–11).",
              "Výpočet (vrchol vlevo):"]
             + [f"{i}. {sit(*((run[i - 2][1], run[i - 2][2]) if i > 1 else ('x*x', 'S')))} ⊢({n}) {sit(w, s)}"
                for i, (n, w, s) in enumerate(run, 1)]
             + ["Nahoře neterminál → expanze (hlava stojí): kroky 1 (ve slově není +, proto S → A), 2 (je tam *, "
                "proto A → B*A), 3 a 7 (na pásce x, proto B → x), 6 (další * nepřijde, proto A → B).",
                "Nahoře terminál shodný se čteným znakem → krácení (hlava o 1 dál): kroky 4, 5, 8.",
                f"Konec (q, e, e): páska přečtená, zásobník prázdný, x*x ∈ N(ℳ). Ověřeno simulací. {K} {P}"])),
    ]
    check(len(run) == 8)
    return [("choice", pojmy[:8]), ("input", ebnf_pocet), ("choice", pojmy[8:]), ("choice", teorie), ("choice", zkouska),
            ("reveal", zkouska_reveal), ("input", priklady_pocet), ("choice", proc8), ("input", priklady),
            ("choice", krok4), ("input", dalsi), ("reveal", reveal)]


ZAKAZ = re.compile(r"Vět[aěuy]|Def\.|Lemma|Pozn\.|Př\. ?\d|\bs\. \d|bude u zkoušky|Chytil|GRAJA|Habiballa|"
                   r"otázka ke zkoušce|ke zkoušce|z přednášky")


def write(groups, prefix, name, title, seed):
    qs, longest = build(groups, random.Random(seed), prefix)
    for i, q in enumerate(qs, 1):
        q["number"], q["id"] = i, f"{prefix}-{i}"
        check(not ZAKAZ.search(q["text"] + "".join(q.get("options", {}).values())), f"{q['id']}: odkaz na knihu nebo metapoznámka")
    other = {q["id"] for p in (HERE / "banky").glob("*.json") if p.name != name
             for q in json.loads(p.read_text(encoding="utf-8"))["questions"]}
    check(not {q["id"] for q in qs} & other, "id otázek musí být unikátní napříč přednáškami")
    path = HERE / "banky" / name
    path.write_text(json.dumps({"title": title, "lecture": 10, "date": "2026-12-03", "questions": qs},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    c = Counter("reveal" if q.get("reveal") else q["type"] for q in qs)
    print(f"{name}: {len(qs)} otázek ({c['choice']} výběrových, {c['input']} na výsledek, {c['reveal']} na rozbor), "
          f"správná nejdelší {longest}×")


def main():
    verify()
    write(bank(), "10", "10-2026-12-03.json", "Základy syntaktické analýzy", 1203)
    print(f"kontrol (assert): {CHECKS}")


if __name__ == "__main__":
    main()
