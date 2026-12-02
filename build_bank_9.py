#!/usr/bin/env python3
"""Vygeneruje dvě banky přednášky 26. 11. 2026:
  banky/09-2026-11-26.json   (id 9-N):  zásobníkové automaty a bezkontextové jazyky (zásobníkový automat
                                         s jediným stavem sestrojený z bezkontextové gramatiky, levá derivace),
  banky/09t-turinguv-stroj.json (id 9t-N): Turingův stroj (pětice, přechodová funkce, konfigurace, krok, přijetí).

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).

Obsah je jen to, co bylo na přednášce 26. 11. 2026 (vault TZI1: Prednasky/2026-11-26-za-a-bezkontextove-jazyky
a Prednasky/2026-11-26-turinguv-stroj, včetně fotek tabule) a na cvičení 26. 11. (automat pro 0ⁿ1ⁿ z gramatiky).
Chytil (Automaty a gramatiky) slouží jen ke kontrole správnosti; odkazy na čísla vět, definic a stran jsou
jen ve vysvětlení a řešení, ne v textu otázky ani v možnostech (hlídá ZAKAZ ve write).
Výpočty (levá derivace, výpočet zásobníkového automatu, kroky Turingova stroje) se tu počítají simulací,
ne ručně v JSON. Nejisté místo rukopisu (pravidlo 2 příkladu Turingova stroje) se používá jen v opraveném
znění δ(q₁, b), které jediné dává výpočet z tabule.
Pořadí otázek = výuková posloupnost (pojmy → definice → vlastnosti → příklady → rozbor).
Zapisuje se JEN banky/09-2026-11-26.json a banky/09t-turinguv-stroj.json.
Spuštění:  python3 build_bank_9.py
"""
import json
import random
import re
from collections import Counter
from pathlib import Path

from build_bank_6 import build

HERE = Path(__file__).parent
CHECKS = 0
P = "Přednáška 26. 11."
YN = "ano nebo ne (bez tečky)"


def check(cond, msg=""):
    global CHECKS
    assert cond, msg
    CHECKS += 1


# ── zásobníkový automat sestrojený z bezkontextové gramatiky: vrchol zásobníku vlevo ──

G_RULES = [("A", "aAc"), ("A", "B"), ("B", "bBc"), ("B", "")]  # pravidla 1–4 z přednášky
TERM = {"a": 5, "b": 6, "c": 7}  # instrukce typu 2: δ(q, x, x) = {(q, e)}


def za_run(w, stack="A", rules=G_RULES, term=TERM):
    """Přijímající výpočet prázdným zásobníkem: [(č. instrukce, zbylý vstup, zásobník)], nebo None."""
    nonterm = {l for l, _ in rules}

    def go(w, st, path):
        if not w and not st:
            return path
        if not st or len(st) > len(w) + 3:  # neterminál dává nejvýš dva terminály navíc, delší zásobník nepřečte
            return None
        x = st[0]
        if x in nonterm:
            for n, (l, r) in enumerate(rules, 1):
                if l == x:
                    p = go(w, r + st[1:], path + [(n, w, r + st[1:])])
                    if p:
                        return p
            return None
        if w and w[0] == x:
            return go(w[1:], st[1:], path + [(term[x], w[1:], st[1:])])
        return None

    return go(w, stack, [])


def left_derivation(w, start="A", rules=G_RULES):
    """Čísla pravidel levé derivace start ⇒* w (prohledávání, větné formy omezené délkou)."""
    todo = [(start, [])]
    while todo:
        f, used = todo.pop(0)
        if f == w:
            return used
        i = next((k for k, ch in enumerate(f) if ch.isupper()), None)
        if i is None or len(f.replace("A", "").replace("B", "")) > len(w):
            continue
        for n, (l, r) in enumerate(rules, 1):
            if l == f[i]:
                todo.append((f[:i] + r + f[i + 1:], used + [n]))
    return None


def in_lang(w):
    """Nezávislý popis jazyka gramatiky: aⁿ bᵐ cⁿ⁺ᵐ."""
    na, nb = len(w) - len(w.lstrip("a")), 0
    rest = w[na:]
    nb = len(rest) - len(rest.lstrip("b"))
    rest = rest[nb:]
    return set(rest) <= {"c"} and len(rest) == na + nb


def fmt_conf(w, st):
    return f"(q, {w or 'e'}, {st or 'e'})"


# ── Turingův stroj: konfigurace (u, q, v), hlava na prvním symbolu v, Λ = prázdné ──

def ts_step(u, q, v, delta):
    """Bezprostředně následující konfigurace podle Def. 6.1.4 (prázdné okraje doplní Λ, Pozn. 6.1.3)."""
    x = v[0] if v else "Λ"
    q2, x2, d = delta[(q, x)]
    if d == +1:
        return u + x2, q2, v[1:]
    u = u or "Λ"
    return u[:-1], q2, u[-1] + x2 + v[1:]


TS = {("q0", "a"): ("q1", "b", +1), ("q1", "b"): ("qf", "b", -1)}  # příklad z přednášky (pravidlo 2 opraveno)


def ts_run(w, delta=TS, final=("qf",), limit=50):
    conf, out = ("", "q0", w), [("", "q0", w)]
    for _ in range(limit):
        if conf[1] in final:
            return out, True
        if (conf[1], conf[2][0] if conf[2] else "Λ") not in delta:
            return out, False
        conf = ts_step(*conf, delta)
        out.append(conf)
    raise AssertionError("výpočet neskončil")


def cs(c):
    return "".join(c)


def verify():
    # zásobníkový automat: přijímá právě jazyk gramatiky (všechna slova nad {a, b, c} do délky 7)
    import itertools
    for n in range(8):
        for t in itertools.product("abc", repeat=n):
            w = "".join(t)
            check((za_run(w) is not None) == in_lang(w), w)
    check(left_derivation("bbcc") == [2, 3, 3, 4])
    # instrukce 1–4 výpočtu jdou v pořadí levé derivace
    check([n for n, _, _ in za_run("bbcc") if n <= 4] == left_derivation("bbcc"))
    # Turingův stroj: krok +1 / −1 podle Def. 6.1.4
    check(cs(ts_step("ab", "q", "cd", {("q", "c"): ("p", "z", +1)})) == "abzpd")
    check(cs(ts_step("ab", "q", "cd", {("q", "c"): ("p", "z", -1)})) == "apbzd")
    out, ok = ts_run("abb")
    check(ok and [cs(c) for c in out] == ["q0abb", "bq1bb", "qfbbb"])


def za_bank():
    run = za_run("bbcc")
    instr = "".join(str(n) for n, _, _ in run)
    trace = " ⊢ ".join([fmt_conf("bbcc", "A")] + [fmt_conf(w, s) for _, w, s in run])
    check(instr == "23636477" and len(run) == 8)
    _, w5, s5 = run[4]
    forma5 = "bbcc"[:len("bbcc") - len(w5)] + s5  # přečtená část + zásobník po 5. kroku
    check(forma5 == "bbBcc" and fmt_conf(w5, s5) == "(q, cc, Bcc)")
    G = ("Gramatika: Π = {A, B}, Σ = {a, b, c}, pravidla (1) A → aAc, (2) A → B, (3) B → bBc, "
         "(4) B → e. Počáteční symbol je A.")
    NUM = "Instrukce jsou číslované 1–4 podle pravidel a 5, 6, 7 = δ(q, a, a), δ(q, b, b), δ(q, c, c)."
    K = "Chytil, Věta 4.5.1 a důkaz, s. 172–173 (ověřeno podle skenu)."
    G01 = [("S", "0S1"), ("S", "01")]
    run01 = za_run("0011", "S", G01, {"0": 3, "1": 4})
    instr01 = "".join(str(n) for n, _, _ in run01)
    check(instr01 == "132344")
    for n in range(9):  # automat z gramatiky S → 0S1 | 01 přijímá právě 0ⁿ1ⁿ, n ≥ 1
        for t in __import__("itertools").product("01", repeat=n):
            w = "".join(t)
            ok = n >= 2 and n % 2 == 0 and w == "0" * (n // 2) + "1" * (n // 2)
            check((za_run(w, "S", G01, {"0": 3, "1": 4}) is not None) == ok, w)
    G01T = "Gramatika: Π = {S}, Σ = {0, 1}, pravidla (1) S → 0S1, (2) S → 01."

    pojmy = [
        ("Co znamená zápis pravidel A → aAc | B?",
         ["Dvě pravidla A → aAc a A → B, svislítko jen šetří řádky.",
          "Jedno pravidlo A → aAcB, svislítko odděluje části pravé strany.",
          "Pravidlo A → aAc, které se smí použít, jen když nejde A → B.",
          "Pravidlo A → aAc, kde B je počáteční symbol celé gramatiky."],
         [0], f"Čísla nad alternativami (1, 2) jsou čísla pravidel; oba zápisy znamenají totéž. {P}"),
        ("Co platí pro každý bezkontextový jazyk L?",
         ["Rozpozná ho nedeterministický ZA s jediným stavem prázdným zásobníkem.",
          "Rozpozná ho deterministický ZA s jediným stavem prázdným zásobníkem.",
          "Rozpozná ho nedeterministický ZA s jediným stavem koncovým stavem.",
          "Rozpozná ho deterministický ZA s jediným stavem koncovým stavem."],
         [0], f"Z tabule: ∀L₂ ∃ℳ: L₂ = N(ℳ). Automat se sestrojí z bezkontextové gramatiky jazyka. {K} {P}"),
        ("Kolik stavů má zásobníkový automat sestrojený z bezkontextové gramatiky?",
         ["Jediný stav q; vše potřebné nese zásobník.",
          "Jeden stav za každý neterminál gramatiky.",
          "Dva stavy: počáteční q₀ a koncový q_f.",
          "Jeden stav za každé pravidlo gramatiky."],
         [0], f"ℳ = ({{q}}, Σ, Π ∪ Σ, δ, q, S, ∅). {K} {P}"),
        ("Jakou zásobníkovou abecedu Γ má automat sestrojený z gramatiky (Π, Σ, S, P)?",
         ["Γ = Π ∪ Σ, neterminály i terminály.",
          "Γ = Π, jen neterminály gramatiky.",
          "Γ = Σ, jen terminály gramatiky.",
          "Γ = Π ∪ {Z₀}, neterminály a dno Z₀."],
         [0], f"Do zásobníku se píšou pravé strany pravidel a ty obsahují neterminály i terminály. {K} {P}"),
        ("Co je počáteční zásobníkový symbol Z₀ automatu sestrojeného z gramatiky (Π, Σ, S, P)?",
         ["Počáteční symbol gramatiky S.",
          "Nový symbol, který v gramatice není.",
          "První symbol vstupního slova.",
          "Prázdné slovo e, zásobník je prázdný."],
         [0], f"Výpočet začíná se S v zásobníku, tak jako derivace začíná od S. {K} {P}"),
        ("Jak rozpoznává jazyk zásobníkový automat sestrojený z bezkontextové gramatiky?",
         ["Prázdným zásobníkem: slovo je přečtené a zásobník prázdný.",
          "Koncovým stavem: slovo je přečtené a automat je ve stavu z F.",
          "Prázdným zásobníkem: zásobník je prázdný, i když vstup zbývá.",
          "Koncovým stavem: v zásobníku zůstal jen počáteční symbol S."],
         [0], f"Proto L = N(ℳ). Zásobník se vyprázdní, až když je celé slovo vygenerované a přečtené. {K} {P}"),
        ("Proč má zásobníkový automat sestrojený z gramatiky množinu koncových stavů F = ∅?",
         ["Přijímá prázdným zásobníkem, F je nepodstatná.",
          "S F = ∅ nepřijme žádné slovo, jazyk je prázdný.",
          "Jediný stav nesmí být počáteční i koncový zároveň.",
          "F = ∅ znamená, že přijme každé slovo nad Σ."],
         [0], f"U přijímání prázdným zásobníkem se F obvykle klade ∅ (přednáška 19. 11.). {K} {P}"),
        ("Co udělá instrukce δ(q, e, D) = {(q, η); D → η ∈ P}, je-li na vrcholu zásobníku neterminál D?",
         ["Bez čtení vstupu nahradí D pravou stranou η jednoho pravidla pro D.",
          "Přečte symbol ze vstupu a D nahradí pravou stranou η pravidla pro D.",
          "Bez čtení vstupu přidá nad D pravou stranu η jednoho pravidla pro D.",
          "Bez čtení vstupu nahradí D pravými stranami všech pravidel pro D."],
         [0], f"Instrukce typu 1, krok bez čtení (e-krok). První symbol η je pak nový vrchol. {K} {P}"),
        ("Co udělá instrukce δ(q, a, a) = {(q, e)} pro terminál a ∈ Σ?",
         ["Je-li a na vrcholu i na vstupu, přečte ho a z vrcholu odebere.",
          "Je-li a na vrcholu i na vstupu, přečte ho a nad vrchol přidá a.",
          "Je-li a na vrcholu, odebere ho a vstup přitom vůbec nečte.",
          "Je-li a na vstupu, přečte ho a zásobník nechá beze změny."],
         [0], f"Instrukce typu 2: „odškrtnutí“ už vygenerovaného terminálu proti vstupu. Neshoduje-li se vrchol se "
              f"vstupem, tahle větev výpočtu končí. {K} {P}"),
    ]
    pocet = [
        (f"{G} Kolik instrukcí vznikne konstrukcí zásobníkového automatu z této gramatiky? "
         f"(Každou dvojici v δ(q, e, D) počítej zvlášť.)", "číslo", "7",
         "Typ 1: jedna dvojice za každé pravidlo, δ(q, e, A) = {(q, aAc), (q, B)}, δ(q, e, B) = {(q, bBc), (q, e)}. "
         "Typ 2: jedna za každý terminál, δ(q, a, a), δ(q, b, b), δ(q, c, c), vše = {(q, e)}. Celkem 4 + 3 = 7. "
         f"{P}"),
    ]
    nedet = [
        ("Proč je zásobníkový automat sestrojený z gramatiky obecně nedeterministický?",
         ["Pro jeden neterminál bývá víc pravidel, δ(q, e, D) má pak víc dvojic.",
          "Má jediný stav, takže z něj vede víc přechodů zpátky do stejného stavu.",
          "Instrukce typu 1 vstup nečtou, kdežto instrukce typu 2 vstup čtou.",
          "F = ∅, takže automat neví, ve kterém kroku má výpočet ukončit."],
         [0], "Automat si „vybírá“, kterým pravidlem neterminál přepíše; přijme, když aspoň jedna volba vede "
              "k prázdnému zásobníku. Typ 1 a typ 2 si nekonkurují: typ 1 jde jen s neterminálem nahoře, typ 2 jen "
              f"s terminálem. {K} {P}"),
        ("Co je levá derivace?",
         ["Odvození, které v každém kroku přepíše nejlevější neterminál.",
          "Odvození, které v každém kroku přepíše nejpravější neterminál.",
          "Odvození, které používá pravidla v pořadí jejich čísel.",
          "Odvození, které slovo skládá od posledního písmene k prvnímu."],
         [0], f"A ⇒ B ⇒ bBc ⇒ bbBcc ⇒ bbcc: ve větné formě je vždy jen jeden neterminál, je tedy i nejlevější. "
              f"Chytil, s. 172–173. {P}"),
    ]
    derivace = [
        (f"{G} Levá derivace A ⇒* bbcc: napiš čísla použitých pravidel.",
         "čísla pravidel v pořadí použití, bez mezer, např. 312", "2334",
         f"A ⇒ B (2) ⇒ bBc (3) ⇒ bbBcc (3) ⇒ bbcc (4). Ověřeno výpočtem. {P}"),
    ]
    vypocet = [
        ("Čemu odpovídá výpočet zásobníkového automatu sestrojeného z bezkontextové gramatiky?",
         ["Levé derivaci: krok typu 1 přepíše nejlevější neterminál.",
          "Pravé derivaci: krok typu 1 přepíše nejpravější neterminál.",
          "Derivaci pozpátku: od vstupního slova zpět k symbolu S.",
          "Libovolné derivaci: krok typu 1 přepíše kterýkoli neterminál."],
         [0], "Neterminál na vrcholu je nejlevější nepřečtený symbol. Přečtená část vstupu + obsah zásobníku je "
              f"vždy jedna větná forma levé derivace. {K} {P}"),
    ]
    priklady = [
        (f"{G} {NUM} Kolik kroků má výpočet automatu, který přijme slovo bbcc?", "číslo", "8",
         f"{trace}. Čtyři kroky typu 1 (pravidla derivace) a čtyři typu 2 (jeden na každé písmeno). "
         f"Ověřeno simulací. {P}"),
        (f"{G} {NUM} Napiš čísla instrukcí výpočtu, který přijme slovo bbcc.", "čísla instrukcí v pořadí, bez mezer",
         instr,
         f"{trace}. Instrukce 1–4 jdou v pořadí levé derivace (2, 3, 3, 4). Na tabuli jsou poslední dva kroky "
         f"označené jako 4, správně je 7 (na vrcholu je c). Ověřeno simulací. {P}"),
        (f"{G} Výpočet automatu nad bbcc je po pěti krocích v situaci (q, cc, Bcc). Které slovo levé derivace A ⇒* bbcc "
         f"jí odpovídá? (Přečtená část vstupu + obsah zásobníku.)", "slovo bez mezer, např. aAc", forma5,
         f"Přečteno bb, v zásobníku Bcc, dohromady bbBcc, třetí slovo derivace A ⇒ B ⇒ bBc ⇒ bbBcc ⇒ bbcc. "
         f"Ověřeno simulací. {P}"),
        (f"{G} Přijme zásobníkový automat sestrojený z této gramatiky slovo abcc?", YN,
         "ano" if za_run("abcc") else "ne",
         "Ano: A ⇒ aAc ⇒ aBc ⇒ abBcc ⇒ abcc, tedy pravidla 1, 2, 3, 4, a automat výpočet napodobí. "
         f"Jazyk gramatiky je aⁿbᵐcⁿ⁺ᵐ. Ověřeno simulací. {P}"),
        (f"{G} Přijme zásobníkový automat sestrojený z této gramatiky slovo abc?", YN,
         "ano" if za_run("abc") else "ne",
         "Ne: každé a i každé b přidá jedno c, takže c musí být tolik, kolik je a a b dohromady (abcc). "
         f"Žádná volba instrukcí nevede k prázdnému zásobníku. Ověřeno simulací. {P}"),
        (f"{G01T} Kolik instrukcí má zásobníkový automat sestrojený z této gramatiky? "
         f"(Každou dvojici v δ(q, e, S) počítej zvlášť.)", "číslo", "4",
         "Typ 1: δ(q, e, S) = {(q, 0S1), (q, 01)}, dvě dvojice. Typ 2: δ(q, 0, 0) = {(q, e)}, δ(q, 1, 1) = {(q, e)}. "
         "Celkem 4. Cvičení 26. 11."),
        (f"{G01T} Instrukce 1, 2 jsou podle pravidel, 3 = δ(q, 0, 0), 4 = δ(q, 1, 1). Napiš čísla instrukcí "
         f"výpočtu, který přijme slovo 0011.", "čísla instrukcí v pořadí, bez mezer", instr01,
         "(q, 0011, S) ⊢(1) (q, 0011, 0S1) ⊢(3) (q, 011, S1) ⊢(2) (q, 011, 011) ⊢(3) (q, 11, 11) ⊢(4) (q, 1, 1) "
         "⊢(4) (q, e, e). Kopíruje levou derivaci S ⇒ 0S1 ⇒ 0011. Ověřeno simulací. Cvičení 26. 11."),
    ]
    check(priklady[3][2] == "ano" and priklady[4][2] == "ne")
    reveal = [
        (f"{G} Zapiš výpočet automatu nad slovem bbcc krok po kroku a u každého kroku vysvětli, "
         f"proč je použita právě ta instrukce.",
         "\n".join(
             [f"Vrchol zásobníku je vlevo. Situace (q, zbylý vstup, zásobník)."]
             + [f"{i}. {fmt_conf(*( (run[i-2][1], run[i-2][2]) if i > 1 else ('bbcc', 'A')))} ⊢({n}) {fmt_conf(w, s)}"
                for i, (n, w, s) in enumerate(run, 1)]
             + ["Krok 1: vstup začíná b; pravidlo 1 by dalo navrch a, které se s b nikdy neshoduje, proto pravidlo 2.",
                "Kroky 2 a 4: B → bBc, protože vstup začíná b.",
                "Krok 6: vstup začíná c, pravidlo 3 by dalo navrch b, proto B → e.",
                "Kroky 3, 5, 7, 8: na vrcholu terminál shodný se vstupem, přečíst a odebrat (6, 6, 7, 7).",
                f"Konec (q, e, e): slovo přečtené, zásobník prázdný, bbcc ∈ N(ℳ). Ověřeno simulací. {P}"])),
        (f"{G01T} Sestroj zásobníkový automat, který rozpoznává jazyk této gramatiky prázdným zásobníkem, "
         f"a zapiš jeho výpočet nad slovem 0011.",
         "ℳ = ({q}, {0, 1}, {S, 0, 1}, δ, q, S, ∅)\n"
         "Typ 1: δ(q, e, S) = {(q, 0S1), (q, 01)}\n"
         "Typ 2: δ(q, 0, 0) = {(q, e)}, δ(q, 1, 1) = {(q, e)}\n"
         "Výpočet: (q, 0011, S) ⊢ (q, 0011, 0S1) ⊢ (q, 011, S1) ⊢ (q, 011, 011) ⊢ (q, 11, 11) ⊢ (q, 1, 1) ⊢ (q, e, e)\n"
         "Na vrcholu S má automat dvě možnosti; v prvním kroku musí zvolit 0S1, ve třetím 01. Kdyby hned zvolil 01, "
         "po přečtení 01 by měl prázdný zásobník a na vstupu by zbylo 11. Přijato, protože aspoň jedna větev skončí "
         "s přečteným vstupem a prázdným zásobníkem. Ověřeno simulací. Cvičení 26. 11."),
    ]
    return [("choice", pojmy), ("input", pocet), ("choice", nedet), ("input", derivace), ("choice", vypocet),
            ("input", priklady), ("reveal", reveal)]


def ts_bank():
    D = "Chytil, Def. 6.1.1, s. 261 (ověřeno podle skenu)."
    K = "Chytil, Def. 6.1.4, s. 261–262 (ověřeno podle skenu)."
    model = [
        ("Z čeho se skládá Turingův stroj?",
         ["Z řídicí jednotky se stavy a pásky, kterou hlava čte i přepisuje.",
          "Z řídicí jednotky, vstupní pásky jen pro čtení a zásobníku.",
          "Z řídicí jednotky a pásky, kterou hlava čte jen zleva doprava.",
          "Z řídicí jednotky bez stavů a pásky, na kterou se smí zapisovat."],
         [0], f"Hlava čte vždy jedno políčko, může ho přepsat a posunout se doleva i doprava. Vstupní páska jen pro "
              f"čtení a zásobník má zásobníkový automat. Chytil, čl. 6.1, s. 260. {P}"),
        ("Turingův stroj je pětice ℳ = (Q, Σ, δ, q₀, F). Co je Σ?",
         ["Konečná množina symbolů, které mohou být na pásce.",
          "Vstupní abeceda, kterou stroj smí jen číst, ne psát.",
          "Konečná množina stavů řídicí jednotky stroje.",
          "Množina všech slov, která stroj přijímá."],
         [0], f"Σ = {{x₁, …, xₙ}} je konečná neprázdná množina symbolů stroje; patří do ní i prázdný symbol. {D} {P}"),
        ("Turingův stroj je pětice ℳ = (Q, Σ, δ, q₀, F). Co je F?",
         ["Množina koncových stavů, F ⊆ Q.",
          "Prázdný symbol pásky, F ∈ Σ.",
          "Počáteční stav stroje, F ∈ Q.",
          "Množina přijatých slov, F ⊆ Σ*."],
         [0], f"Q stavy, Σ symboly stroje, δ přechodová funkce, q₀ počáteční stav, F koncové stavy. {D} {P}"),
        ("Co znamená δ(q, x) = (q′, x′, d) u Turingova stroje?",
         ["Ve stavu q na políčku s x zapíše x′, přejde do q′ a posune se o d.",
          "Ve stavu q na políčku s x′ zapíše x, přejde do q′ a posune se o d.",
          "Ve stavu q se posune o d, tam zapíše x′ a přejde do stavu q′.",
          "Ve stavu q na políčku s x zapíše x′, přejde do q′ a zůstane stát."],
         [0], f"Nejdřív přepíše čtené políčko a změní stav, potom se posune. Posun je vždy ±1. {D} {P}"),
        ("Co u Turingova stroje znamená posun d = +1 a d = −1?",
         ["+1 je posun o políčko doprava, −1 o políčko doleva.",
          "+1 je posun o políčko doleva, −1 o políčko doprava.",
          "+1 symbol na pásku přidá, −1 symbol z pásky smaže.",
          "+1 přejde do dalšího stavu, −1 do předchozího stavu."],
         [0], f"„… a potom se posune o d políček doprava.“ {D} {P}"),
        ("Co znamená symbol Λ na pásce Turingova stroje?",
         ["Prázdné políčko pásky.",
          "Prázdné slovo e délky nula.",
          "Koncový stav, ve kterém stroj zastaví.",
          "Značku začátku vstupního slova."],
         [0], f"Λ je symbol na políčku, e je slovo bez symbolů. Chytil místo Λ píše b, s. 261. {P}"),
        ("Turingův stroj má symbol x pod hlavou nechat beze změny. Jak vypadá jeho instrukce?",
         ["Přepíše ho stejným symbolem: δ(q, x) = (q′, x, d).",
          "Zápis vynechá a jen se posune: δ(q, x) = (q′, d).",
          "Zapíše na políčko prázdný symbol: δ(q, x) = (q′, Λ, d).",
          "Přepíše ho stejným symbolem a stojí: δ(q, x) = (q′, x, 0)."],
         [0], f"Políčko, na kterém stojí, musí vždy přepsat; posun je vždy −1 nebo +1, nula není dovolená. {P}"),
    ]
    delta = [
        ("Jaký je definiční obor přechodové funkce Turingova stroje?",
         ["(Q − F) × Σ: nekoncový stav a symbol.",
          "Q × Σ: libovolný stav a libovolný symbol.",
          "(Q − F) × Σ × {−1, +1}: stav, symbol a směr.",
          "F × Σ: koncový stav a symbol pod hlavou."],
         [0], f"δ: (Q − F) × Σ → Q × Σ × {{−1, +1}} je parciální funkce; směr je v hodnotě, ne v argumentu. {D} {P}"),
        ("Proč je v definici Turingova stroje δ: (Q − F) × Σ → … právě Q − F?",
         ["Z koncového stavu nevede přechod, výpočet v okamžiku přijetí skončí.",
          "V koncovém stavu stroj nesmí číst, páska je v něm už celá prázdná.",
          "Stroj nesmí začít v koncovém stavu, proto počáteční stav q₀ ∉ F.",
          "Aby δ byla totální, tedy definovaná pro každý stav a symbol."],
         [0], f"Chytil, s. 268: „Podle definice 6.1.1 není z takového stavu další přechod definován, a výpočet "
              f"proto v okamžiku přijetí končí.“ (ověřeno podle skenu). {P}"),
    ]
    konf = [
        ("Co popisuje konfigurace uqv Turingova stroje (u, v ∈ Σ*, q ∈ Q)?",
         ["Na pásce je uv, stav je q a hlava čte první symbol slova v.",
          "Na pásce je uv, stav je q a hlava čte poslední symbol slova u.",
          "Na pásce je jen v, stav je q a slovo u už stroj z pásky smazal.",
          "Na pásce je uqv a q je symbol, který hlava právě teď čte."],
         [0], f"Ostatní políčka jsou prázdná. Chytil, Def. 6.1.2, s. 261 (ověřeno podle skenu). {P}"),
        ("Konfigurace K = uyqxv a δ(q, x) = (q′, x′, +1). Která konfigurace bezprostředně následuje po K?",
         ["uyx′q′v", "uq′yx′v", "uyq′x′v", "uyxq′v"],
         [0], f"Při +1 se stav zapíše za přepsaný symbol, hlava je na prvním symbolu v. {K} {P}"),
        ("Konfigurace K = uyqxv a δ(q, x) = (q′, x′, −1). Která konfigurace bezprostředně následuje po K?",
         ["uq′yx′v", "uyx′q′v", "uyq′x′v", "q′uyx′v"],
         [0], f"Při −1 se stav zapíše před y, hlava je na y. {K} {P}"),
        ("Proč se v definici bezprostředně následující konfigurace píše K = uyqxv se symbolem y vlevo od hlavy?",
         ["Při posunu −1 se hlava přesune na y, musí být kam couvnout.",
          "y je symbol pod hlavou, který stroj v tomto kroku přepíše.",
          "y je nový symbol, který stroj zapíše na místo symbolu x.",
          "y označuje stav, do kterého stroj po tomto kroku přejde."],
         [0], f"Pod hlavou je x, vlevo od něj y. {K} {P}"),
    ]
    krok = [
        ("Konfigurace K = ab q cd (u = a, y = b, x = c, v = d) a δ(q, c) = (p, z, +1). "
         "Napiš konfiguraci bezprostředně následující po K.", "konfigurace bez mezer, např. abqcd",
         cs(ts_step("ab", "q", "cd", {("q", "c"): ("p", "z", +1)})),
         f"uyx′q′v = a b z p d: c přepsáno na z, hlava doprava na d. Ověřeno výpočtem. {P}"),
        ("Konfigurace K = ab q cd (u = a, y = b, x = c, v = d) a δ(q, c) = (p, z, −1). "
         "Napiš konfiguraci bezprostředně následující po K.", "konfigurace bez mezer, např. abqcd",
         cs(ts_step("ab", "q", "cd", {("q", "c"): ("p", "z", -1)})),
         f"uq′yx′v = a p b z d: c přepsáno na z, hlava doleva na b. Ověřeno výpočtem. {P}"),
    ]
    vyp = [
        ("Co znamená E ⊢*ℳ E′ u Turingova stroje?",
         ["Z E se do E′ dá dojít konečným počtem kroků, i nulovým.",
          "E′ následuje po E bezprostředně, tedy právě jedním krokem.",
          "Z E se do E′ dá dojít a E′ musí být koncová konfigurace.",
          "E a E′ jsou stejné konfigurace, stroj se už zastavil."],
         [0], f"Existují E₁, …, Eₘ, E₁ = E, Eₘ = E′, Eᵢ ⊢ Eᵢ₊₁: reflexivní a tranzitivní uzávěr relace ⊢ℳ. "
              f"Chytil, s. 262. {P}"),
        ("Jak vypadá počáteční konfigurace Turingova stroje?",
         ["q₀w, kde w ∈ (Σ − {Λ})*",
          "wq₀, kde w ∈ (Σ − {Λ})*",
          "q₀w, kde w ∈ Σ* i s Λ",
          "uqv, kde u, v ∈ Σ* a q ∈ F"],
         [0], f"Stav q₀, hlava na prvním symbolu vstupu, vstupní slovo bez prázdných políček. Chytil, s. 262 "
              f"(ověřeno podle skenu). {P}"),
        ("Jak vypadá koncová konfigurace Turingova stroje?",
         ["uqv, kde u, v ∈ Σ* a q ∈ F",
          "uqv, kde v = e a q ∈ F",
          "uqv, kde u, v ∈ Σ* a q = q₀",
          "uqv s prázdnou páskou a q ∈ Q"],
         [0], f"Rozhoduje jen stav q ∈ F; hlava může být kdekoli a na pásce cokoli. Chytil, s. 262 (ověřeno podle "
              f"skenu). {P}"),
        ("Kdy Turingův stroj ℳ přijímá slovo w?",
         ["Když se z q₀w dostane do konfigurace se stavem z F.",
          "Když hlava přečte celé slovo w až do jeho konce.",
          "Když se výpočet zastaví, v libovolném stavu z Q.",
          "Když po výpočtu zůstane páska úplně prázdná."],
         [0], f"L(ℳ) = {{w ∈ (Σ − {{Λ}})*; q₀w ⊢* uqv, q ∈ F}}. Chytil, s. 262. {P}"),
    ]
    TSZ = ("Turingův stroj: Q = {q₀, q₁, q_f}, Σ = {a, b, Λ}, F = {q_f}, "
           "pravidla (1) δ(q₀, a) = (q₁, b, +1), (2) δ(q₁, b) = (q_f, b, −1).")
    out, ok = ts_run("abb")
    conf = [cs(c) for c in out]
    out2, ok2 = ts_run("bbb")
    out3, ok3 = ts_run("aab")
    check(not ok2 and len(out2) == 1 and not ok3 and [cs(c) for c in out3] == ["q0aab", "bq1ab"])
    stroj = [
        (f"{TSZ} Napiš konfiguraci po prvním kroku z počáteční konfigurace q₀abb.",
         "konfigurace bez mezer, stav jako q0, q1, qf", conf[1],
         f"q₀abb ⊢ bq₁bb: a přepsáno na b, stav q₁, hlava doprava. Ověřeno simulací. {P}"),
        (f"{TSZ} Napiš konfiguraci, ve které výpočet nad abb skončí.",
         "konfigurace bez mezer, stav jako q0, q1, qf", conf[-1],
         f"q₀abb ⊢ bq₁bb ⊢ q_f bbb: v q₁ se b přepíše na b, stav q_f, hlava doleva. Ověřeno simulací. {P}"),
        (f"{TSZ} Přijme stroj slovo abb?", YN, "ano" if ok else "ne",
         f"Ano: výpočet skončí v q_f ∈ F (koncová konfigurace q_f bbb); z q_f už δ definovaná není. "
         f"Ověřeno simulací. {P}"),
        (f"{TSZ} Přijme stroj slovo aab?", YN, "ano" if ok3 else "ne",
         "Ne: q₀aab ⊢ bq₁ab a δ(q₁, a) definovaná není, výpočet se zastaví v q₁ ∉ F. Zastavení mimo F slovo "
         f"nepřijímá. Ověřeno simulací. {P}"),
    ]
    check(conf == ["q0abb", "bq1bb", "qfbbb"] and stroj[2][2] == "ano" and stroj[3][2] == "ne")
    reveal = [
        ("Vysvětli, proč je v definici Turingova stroje δ: (Q − F) × Σ → Q × Σ × {−1, +1} právě Q − F.",
         "δ je definována jen pro nekoncové stavy; pro q ∈ F žádné δ(q, x) neexistuje. Když stroj vstoupí do "
         "koncového stavu, nemá jak pokračovat a výpočet skončí; tím je slovo přijato.\n"
         "Proč to je potřeba: stroj se může pohybovat oběma směry a páska nemá konec, takže výpočet sám od sebe "
         "skončit nemusí. Koncový stav je signál „hotovo, přijato“.\n"
         f"Chytil, s. 268: „Podle definice 6.1.1 není z takového stavu další přechod definován, a výpočet proto "
         f"v okamžiku přijetí končí.“ Na přednášce označeno jako otázka ke zkoušce. {P}"),
        (f"{TSZ} Zapiš výpočet nad abb krok po kroku a u každého kroku vysvětli, co stroj udělá.",
         "q₀abb ⊢ bq₁bb ⊢ q_f bbb\n"
         "Krok 1 (pravidlo 1): stav q₀, hlava na a; přepíše a → b, stav q₁, posun doprava (+1): uyx′q′v.\n"
         "Krok 2 (pravidlo 2): stav q₁, hlava na b; přepíše b → b (symbol zůstane, ale přepsat se musí), "
         "stav q_f, posun doleva (−1): uq′yx′v.\n"
         f"q_f ∈ F, takže q_f bbb je koncová konfigurace a abb je přijato. Ověřeno simulací. {P}"),
    ]
    return [("choice", model), ("choice", delta), ("choice", konf), ("input", krok), ("choice", vyp),
            ("input", stroj), ("reveal", reveal)]


ZAKAZ = re.compile(r"Vět[aěuy]|Def\.|Lemma|Pozn\.|Př\. ?\d|\bs\. \d|bude u zkoušky|Chytil|otázka ke zkoušce|z přednášky")


def write(groups, prefix, name, title, seed):
    qs, longest = build(groups, random.Random(seed), prefix)
    for i, q in enumerate(qs, 1):
        q["number"], q["id"] = i, f"{prefix}-{i}"
        check(not ZAKAZ.search(q["text"] + "".join(q.get("options", {}).values())), f"{q['id']}: odkaz na knihu nebo metapoznámka")
    other = {q["id"] for p in (HERE / "banky").glob("*.json") if p.name != name
             for q in json.loads(p.read_text(encoding="utf-8"))["questions"]}
    check(not {q["id"] for q in qs} & other, "id otázek musí být unikátní napříč přednáškami")
    path = HERE / "banky" / name
    path.write_text(json.dumps({"title": title, "lecture": 9, "date": "2026-11-26", "questions": qs},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    c = Counter("reveal" if q.get("reveal") else q["type"] for q in qs)
    print(f"{name}: {len(qs)} otázek ({c['choice']} výběrových, {c['input']} na výsledek, {c['reveal']} na rozbor), "
          f"správná nejdelší {longest}×")


def main():
    verify()
    write(za_bank(), "9", "09-2026-11-26.json", "Zásobníkové automaty a bezkontextové jazyky", 1126)
    write(ts_bank(), "9t", "09t-turinguv-stroj.json", "Turingův stroj", 11262)
    print(f"kontrol (assert): {CHECKS}")


if __name__ == "__main__":
    main()
