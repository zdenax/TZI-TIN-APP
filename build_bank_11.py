#!/usr/bin/env python3
"""Vygeneruje banku přednášky a cvičení 10. 12. 2026: banky/11-2026-12-10.json (id 11-N): model analýzy
shora dolů a jednoznačnost, jednoduché LL(1) gramatiky, rozkladová tabulka, algoritmus analýzy; z cvičení
zásobníkový automat z gramatiky a Turingův stroj.

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Sonnet 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).

Zdroj: vault TZI1 Prednasky/2026-12-10-analyza-shora-dolu-a-jednoznacnost.md a plátno cvičení 10. 12.
Analýza podle tabulky, výpočet zásobníkového automatu i Turingova stroje se počítají simulací.
Spuštění:  python3 build_bank_11.py
"""
import json
import random
import re
from collections import Counter
from pathlib import Path

from build_bank_6 import build

HERE = Path(__file__).parent
P = "Přednáška 10. 12."
C = "Cvičení 10. 12."

# přednáška: S → aASc | b, A → a | cSAb
RULES = {1: ("S", "aASc"), 2: ("S", "b"), 3: ("A", "a"), 4: ("A", "cSAb")}
TABLE = {(l, r[0]): (r, n) for n, (l, r) in RULES.items()}


def analyza(w):
    """Analýza podle rozkladové tabulky: (přijato, konfigurace (x, α, π))."""
    x, st, pi = w, "S", ""
    cfg = [(x, st, pi)]
    while x or st:
        if st and st[0] in "SA" and x and (st[0], x[0]) in TABLE:
            r, n = TABLE[st[0], x[0]]
            st, pi = r + st[1:], pi + str(n)
        elif st and x and st[0] == x[0]:
            x, st = x[1:], st[1:]
        else:
            return False, cfg
        cfg.append((x, st, pi))
    return True, cfg


def fmt_cfg(c):
    return "({}, {}, {})".format(*(v or "e" for v in c))


# cvičení, úloha 1: ZA z gramatiky; instrukce 1–5 expanze, 6–8 krácení
ZA = {1: ("", "S", "aBb"), 2: ("", "B", "aCc"), 3: ("", "C", "bBa"), 4: ("", "B", "a"), 5: ("", "C", "b"),
      6: ("a", "a", ""), 7: ("b", "b", ""), 8: ("c", "c", "")}


def za_vypocet(w, st="S", path=()):
    if not w and not st:
        return list(path)
    if not st or len(st) > len(w):
        return None
    for n, (cte, vrch, nahr) in ZA.items():
        if st[0] == vrch and w.startswith(cte):
            w2, s2 = w[len(cte):], nahr + st[1:]
            r = za_vypocet(w2, s2, (*path, (n, w2, s2)))
            if r:
                return r


# cvičení, úloha 2: Turingův stroj
TM = {("q₀", "c"): ("q₀", "c", 1), ("q₀", "b"): ("q₀", "b", 1), ("q₀", "a"): ("q₀", "c", 1),
      ("q₀", "Λ"): ("q₁", "Λ", -1), ("q₁", "b"): ("q_f", "b", 1), ("q₁", "c"): ("q_f", "c", 1)}


def tm_vypocet(w):
    tape, q, i, out = list(w) + ["Λ"], "q₀", 0, []
    while (q, tape[i]) in TM:
        n = list(TM).index((q, tape[i])) + 1
        q, tape[i], d = TM[q, tape[i]]
        i += d
        out.append((n, "".join(tape[:i]), q, "".join(tape[i:])))
    return q, "".join(tape), out


def bank():
    ok, cfg = analyza("acbabbc")
    assert ok and cfg[-1] == ("", "", "14232") and len(cfg) == 13
    ok2, cfg2 = analyza("aabc")
    assert ok2 and cfg2[-1][2] == "132"
    assert not analyza("c")[0] and not analyza("ab")[0]
    za = za_vypocet("aabcb")
    assert [n for n, _, _ in za] == [1, 6, 2, 6, 5, 7, 8, 7]
    q, tape, tm = tm_vypocet("cba")
    assert q == "q_f" and tape == "cbcΛ" and [t[0] for t in tm] == [1, 2, 3, 4, 6]

    G = ("Gramatika: Π = {S, A}, Σ = {a, b, c}, pravidla (1) S → aASc, (2) S → b, (3) A → a, (4) A → cSAb.")
    ZG = ("Gramatika: Π = {S, B, C}, Σ = {a, b, c}, pravidla (1) S → aBb, (2) B → aCc, (3) C → bBa, "
          "(4) B → a, (5) C → b.")
    T = ("Turingův stroj nad Σ = {a, b, c, Λ} má přepsat a na c a skočit na poslední znak slova.")
    celek = " ⇒ ".join(map(fmt_cfg, cfg))

    pojmy = [
        ("Co je klíčovým problémem při analýze shora dolů?",
         ["Rozhodnout, které pravidlo použít, když jich má neterminál víc.",
          "Rozhodnout, ve kterém místě slova má analýza začít číst.",
          "Najít počáteční neterminál, ze kterého se slovo dá odvodit.",
          "Zjistit, kolik kroků bude mít výpočet zásobníkového automatu."],
         [0], f"Při více možnostech expanze se musí vybrat správná. {P}"),
        ("Proč mají speciální gramatiky pro analýzu shora dolů omezení na tvar pravidel?",
         ["Aby u jednoho neterminálu nevznikla nejednoznačnost při volbě pravidla.",
          "Aby generovaly víc jazyků než obecné bezkontextové gramatiky.",
          "Aby se daly analyzovat bez použití zásobníku, jen stavy.",
          "Aby každý neterminál měl nejvýše jedno přepisovací pravidlo."],
         [0], f"Pravidel může být víc, jen se musí dát jednoznačně vybrat. {P}"),
        ("Co je v tomto kontextu kolize?",
         ["Dvě pravidla pro stejný neterminál se přepisují na stejný první terminál.",
          "Dva různé neterminály mají pravidla začínající stejným terminálem.",
          "Jedno pravidlo obsahuje na pravé straně dvakrát stejný terminál.",
          "Pravidlo má na pravé straně stejný neterminál jako na levé."],
         [0], f"Pak se podle dalšího znaku slova nedá rozhodnout. U různých neterminálů to nevadí. {P}"),
        ("Čím by situaci zkomplikovala vypouštěcí pravidla X → e?",
         ["Neterminály by mohly mizet a kolize by se hůř odhalovaly.",
          "Gramatika by přestala být bezkontextová a nešla by analyzovat.",
          "Zásobník by nikdy nešlo vyprázdnit a slovo by se nepřijalo.",
          "Každé slovo by pak mělo jen jedinou možnou derivaci."],
         [0], f"Gramatika z příkladu je nemá. {P}"),
    ]
    sll = [
        ("Kterou podmínku musí splnit každé pravidlo jednoduché LL(1) gramatiky?",
         ["Jeho pravá strana začíná terminálem.",
          "Jeho pravá strana začíná neterminálem.",
          "Jeho pravá strana končí terminálem.",
          "Jeho pravá strana má právě dva symboly."],
         [0], f"Tvar X → aα, kde a ∈ Σ a α ∈ (Π ∪ Σ)*. {P}"),
        ("Co musí v jednoduché LL(1) gramatice platit pro pravidla X → aα a X → bβ?",
         ["a ≠ b, začínají různými terminály.",
          "α ≠ β, liší se zbytkem pravé strany.",
          "a = b, začínají stejným terminálem.",
          "α = β, zbytek pravé strany mají stejný."],
         [0], f"Dvě pravidla pro stejný neterminál nesmí začínat stejně. {P}"),
        ("Co udává číslo 1 v názvu SLL(1)?",
         ["Kolik symbolů slova musíme znát dopředu, abychom vybrali pravidlo.",
          "Kolik pravidel smí mít každý neterminál na levé straně.",
          "Kolik stavů má zásobníkový automat, který analýzu provádí.",
          "Kolikrát se při analýze musí přečíst celé vstupní slovo."],
         [0], f"Stačí první nepřečtený znak. {P}"),
        ("Která gramatika není jednoduchá LL(1)?",
         ["S → aSbS | aA, A → bA | a",
          "S → aSbS | bA, A → bA | a",
          "S → aS | b",
          "S → aAb | b, A → a | cS"],
         [0], f"Obě pravidla pro S začínají a, to je kolize. {P}"),
        ("Proč pravidlo S → Ab porušuje definici jednoduché LL(1) gramatiky?",
         ["Pravá strana začíná neterminálem, ne terminálem.",
          "Pravá strana končí terminálem, ne neterminálem.",
          "Na levé straně smí stát jen terminál.",
          "Pravá strana musí mít aspoň tři symboly."],
         [0], f"Podle takového pravidla nejde z prvního znaku poznat, co vybrat. {P}"),
    ]
    tabulka = [
        ("Co určuje rozkladová tabulka?",
         ["Podle kterého pravidla expandovat daný neterminál při daném vstupním symbolu.",
          "Do kterého stavu přejde konečný automat po přečtení daného symbolu.",
          "Které terminály lze z daného neterminálu odvodit v libovolném počtu kroků.",
          "V jakém pořadí se mají symboly slova ukládat na zásobník."],
         [0], f"Řádek = neterminál, sloupec = vstupní symbol. {P}"),
        ("Co znamená prázdné políčko rozkladové tabulky?",
         ["Chybu: slovo do jazyka nepatří.",
          "Přijetí slova prázdným zásobníkem.",
          "Přečtení symbolu bez změny zásobníku.",
          "Vymazání neterminálu ze zásobníku."],
         [0], f"Pro danou dvojici není definovaná akce. {P}"),
    ]
    tab_pr = [
        (f"{G} Které číslo pravidla je v rozkladové tabulce v políčku M(A, c)?", "číslo", "4",
         f"Řádek A, sloupec c: A → cSAb je pravidlo 4. {P}"),
        (f"{G} Které číslo pravidla je v rozkladové tabulce v políčku M(S, b)?", "číslo", "2",
         f"S → b je pravidlo 2. {P}"),
    ]
    tab_rev = [
        (f"{G} Sestav rozkladovou tabulku M a popiš postup.",
         "Řádky = neterminály, sloupce = terminály. Pravidlo X → aα číslo i zapíšu do řádku X, sloupce a.\n"
         "M(S, a) = aASc, 1\nM(S, b) = b, 2\nM(S, c) = prázdné (chyba)\n"
         "M(A, a) = a, 3\nM(A, b) = prázdné (chyba)\nM(A, c) = cSAb, 4\n" + P),
    ]
    algo = [
        ("Které čtyři operace provádí algoritmus analýzy pro LL(1) gramatiky?",
         ["Expanze, porovnání, přijetí, chyba.",
          "Expanze, redukce, přijetí, chyba.",
          "Přesun, redukce, porovnání, přijetí.",
          "Expanze, porovnání, redukce, návrat."],
         [0], f"Redukce patří k analýze zdola nahoru. {P}"),
        ("Co znamenají složky konfigurace (x, α, π)?",
         ["Zbytek slova, obsah zásobníku, použitá pravidla.",
          "Přečtená část slova, obsah zásobníku, aktuální stav.",
          "Zbytek slova, aktuální stav, obsah zásobníku.",
          "Celé slovo, použitá pravidla, počet kroků."],
         [0], f"π je posloupnost čísel pravidel, tedy levý rozklad. {P}"),
        ("Jaká je počáteční konfigurace analýzy slova w?",
         ["(w, S, e)", "(e, S, w)", "(w, e, S)", "(e, e, w)"],
         [0], f"Celé slovo nepřečtené, na zásobníku S, žádné pravidlo. {P}"),
        ("Kdy se provede expanze a kdy porovnání?",
         ["Expanze, když je nahoře neterminál; porovnání, když terminál.",
          "Expanze, když je nahoře terminál; porovnání, když neterminál.",
          "Expanze na začátku slova; porovnání až po jeho přečtení.",
          "Expanze, když je zásobník prázdný; porovnání, když není."],
         [0], f"Rozhoduje vrchol zásobníku. {P}"),
        ("Co se při expanzi stane se vstupem?",
         ["Nic, mění se jen zásobník a posloupnost pravidel.",
          "Přečte se z něj právě jeden terminální symbol.",
          "Přečte se tolik symbolů, jak dlouhá je pravá strana.",
          "Vymaže se z něj symbol shodný s vrcholem zásobníku."],
         [0], f"(ax, Aα, π) ⇒ (ax, βα, πi), pokud M(A, a) = β, i. {P}"),
        ("Co se při porovnání stane s posloupností pravidel π?",
         ["Nemění se.", "Připíše se číslo pravidla.", "Smaže se poslední číslo.", "Vyprázdní se."],
         [0], f"(ax, aα, π) ⇒ (x, α, π). Číslo se připisuje jen při expanzi. {P}"),
        ("Která konfigurace znamená přijetí slova?",
         ["(e, e, π)", "(e, S, π)", "(w, e, π)", "(w, S, e)"],
         [0], f"Slovo přečtené a zásobník prázdný. {P}"),
    ]
    an_pr = [
        (f"{G} Analyzujeme acbabbc a jsme v konfiguraci (cbabbc, ASc, 1). Které číslo pravidla se použije?",
         "číslo", "4", f"Nahoře A, čtu c: M(A, c) = cSAb, 4. {P}"),
        (f"{G} Napiš posloupnost čísel pravidel π pro slovo acbabbc.", "číslice bez čárek", "14232",
         f"{celek}. Ověřeno simulací. {P}"),
        (f"{G} Napiš posloupnost čísel pravidel π pro slovo aabc.", "číslice bez čárek", "132",
         f"{' ⇒ '.join(map(fmt_cfg, cfg2))}. Ověřeno simulací."),
    ]
    an_rev = [
        (f"{G} Proveď celou analýzu slova acbabbc po konfiguracích (x, α, π).",
         "\n".join(f"{i}. {fmt_cfg(c)}" for i, c in enumerate(cfg)) + f"\nPřijato, π = 14232. {P}"),
    ]
    cviko = [
        (f"{ZG} Sestroj zásobníkový automat s jedním stavem, napiš derivaci slova aabcb a výpočet nad ním.",
         "M = ({q}, {a, b, c}, {S, B, C, a, b, c}, δ, q, S, ∅)\n"
         "Expanze: 1) δ(q, e, S) ∋ (q, aBb), 2) δ(q, e, B) ∋ (q, aCc), 3) δ(q, e, C) ∋ (q, bBa), "
         "4) δ(q, e, B) ∋ (q, a), 5) δ(q, e, C) ∋ (q, b)\n"
         "Porovnání: 6) δ(q, a, a) = {(q, e)}, 7) δ(q, b, b) = {(q, e)}, 8) δ(q, c, c) = {(q, e)}\n"
         "Derivace: S ⇒ aBb ⇒ aaCcb ⇒ aabcb\n"
         "Výpočet: (q, aabcb, S) " + " ".join(f"⊢({n}) (q, {w or 'e'}, {s or 'e'})" for n, w, s in za) + f"\n{C}"),
        (f"{T} Napiš instrukce, M = (Q, Σ, δ, q₀, F) a výpočet pro slovo cba.",
         "M = (Q, Σ, δ, q₀, F), Q = {q₀, q₁, q_f}, F = {q_f}\n"
         + "\n".join(f"{n}) δ({q}, {s}) = ({q2}, {s2}, {'+1' if d > 0 else '−1'})"
                     for n, ((q, s), (q2, s2, d)) in enumerate(TM.items(), 1))
         + "\nVýpočet: q₀cba " + " ".join(f"⊢({n}) {u}{q}{v or 'Λ'}" for n, u, q, v in tm) + f"\n{C}"),
    ]
    return [("choice", pojmy), ("choice", sll), ("choice", tabulka), ("input", tab_pr), ("reveal", tab_rev),
            ("choice", algo), ("input", an_pr), ("reveal", an_rev), ("reveal", cviko)]


def main():
    qs, longest = build(bank(), random.Random(1210), "11")
    for i, q in enumerate(qs, 1):
        q["number"], q["id"] = i, f"11-{i}"
    path = HERE / "banky" / "11-2026-12-10.json"
    path.write_text(json.dumps({"title": "Analýza shora dolů a LL(1) gramatiky", "lecture": 11, "date": "2026-12-10",
                                "questions": qs}, ensure_ascii=False, indent=1), encoding="utf-8")
    c = Counter("reveal" if q.get("reveal") else q["type"] for q in qs)
    print(f"{path.name}: {len(qs)} otázek {dict(c)}, správná nejdelší {longest}×")


if __name__ == "__main__":
    main()
