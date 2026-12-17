#!/usr/bin/env python3
"""Vygeneruje dvě banky přednášky 17. 12. 2026:
banky/12-2026-12-17.json (id 12-N): silné a slabé LL(k) gramatiky, analýza zdola nahoru, cvičení na rozkladovou tabulku,
banky/12t-teorie-vycislitelnosti.json (id 12t-N): vyčíslitelnost, rozhodnutelnost, redukce, PKP, rekurzivní funkce.

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).

Zdroj: vault TZI1 Prednasky/2026-12-17-syntakticka-analyza-zdola-nahoru.md a 2026-12-17-teorie-vycislitelnosti.md.
„Doplněno“ ve vysvětlení = není z přednášky, zdroj je uvedený. Analýza podle tabulky, redukce, PKP, výpočty funkcí
a jazyk společný dvěma gramatikám se počítají ve skriptu.
Spuštění:  python3 build_bank_12.py
"""
import json
import random
from collections import Counter
from itertools import product
from pathlib import Path

from build_bank_6 import build

HERE = Path(__file__).parent
P = "Přednáška 17. 12."

# cvičení: S → aSBb | bS | c, A → aCb | bA | cAB, B → a | bAa, C → aCb | b
RULES = {1: ("S", "aSBb"), 2: ("S", "bS"), 3: ("S", "c"), 4: ("A", "aCb"), 5: ("A", "bA"), 6: ("A", "cAB"),
         7: ("B", "a"), 8: ("B", "bAa"), 9: ("C", "aCb"), 10: ("C", "b")}
TABLE = {(l, r[0]): (r, n) for n, (l, r) in RULES.items()}
assert len(TABLE) == len(RULES)  # žádná kolize: gramatika je SLL(1)


def analyza(w):
    """Analýza podle rozkladové tabulky: (přijato, konfigurace (x, α, [čísla pravidel]))."""
    x, st, pi = w, "S", []
    cfg = [(x, st, pi)]
    while x or st:
        if st and x and (st[0], x[0]) in TABLE:
            r, n = TABLE[st[0], x[0]]
            st, pi = r + st[1:], pi + [n]
        elif st and x and st[0] == x[0]:
            x, st = x[1:], st[1:]
        else:
            return False, cfg
        cfg.append((x, st, pi))
    return True, cfg


def derivace(pi):
    """Levá derivace podle čísel pravidel: seznam větných forem."""
    out = ["S"]
    for n in pi:
        i = next(i for i, c in enumerate(out[-1]) if c.isupper())
        l, r = RULES[n]
        assert out[-1][i] == l
        out.append(out[-1][:i] + r + out[-1][i + 1:])
    return out


def zdola(w, kroky):
    """Přesun („p“) a redukce (číslo pravidla) pro S → aBb, B → aCc, C → b; vrátí [(zásobník, zbytek vstupu)]."""
    g = {1: ("S", "aBb"), 2: ("B", "aCc"), 3: ("C", "b")}
    st, out = "", [("", w)]
    for k in kroky:
        if k == "p":
            st, w = st + w[0], w[1:]
        else:
            l, r = g[k]
            assert st.endswith(r)
            st = st[:-len(r)] + l
        out.append((st, w))
    return out


def pkp(u, v, idx):
    """Zřetězená slova u a v podle posloupnosti indexů (od 1)."""
    return "".join(u[i - 1] for i in idx), "".join(v[i - 1] for i in idx)


def pkp_reseni(u, v, n):
    """Všechna řešení PKP do délky n."""
    return [i for k in range(1, n + 1) for i in product(range(1, len(u) + 1), repeat=k) if len(set(pkp(u, v, i))) == 1]


def za(*items):
    return ", ".join(map(str, items))


def bank_ll():
    ok, cfg = analyza("abcbabbab")
    assert ok and len(cfg) == 16 and cfg[-1][2] == [1, 2, 3, 8, 4, 10]
    der = derivace(cfg[-1][2])
    assert der[-1] == "abcbabbab"
    ok2, cfg2 = analyza("bacab")
    assert ok2 and cfg2[-1][2] == [2, 1, 3, 7] and derivace([2, 1, 3, 7])[-1] == "bacab"
    assert not analyza("abcb")[0]
    red = zdola("aabcb", ["p", "p", "p", 3, "p", 2, "p", 1])
    assert red[-1] == ("S", "")

    G = "Gramatika: Π = {S, A, B, C}, Σ = {a, b, c}, pravidla " + ", ".join(f"({n}) {l} → {r}" for n, (l, r) in RULES.items()) + "."
    Z = "Gramatika: Π = {S, B, C}, Σ = {a, b, c}, pravidla (1) S → aBb, (2) B → aCc, (3) C → b."

    llk = [
        ("Co udává číslo k v názvu LL(k) gramatiky?",
         ["Kolik dalších symbolů slova se při analýze bere v úvahu.",
          "Kolik pravidel smí mít každý neterminál na levé straně.",
          "Kolik symbolů smí mít nejdelší pravá strana pravidla.",
          "Kolik neterminálů smí být najednou na zásobníku."],
         [0], f"Zobecnění LL(1), kde stačil jeden symbol. {P}"),
        ("Co musí splňovat silná LL(k) gramatika?",
         ["Podobná kritéria jako LL(1), ale pro k symbolů.",
          "Stejná kritéria jako LL(1), ale jen pro k pravidel.",
          "Každé pravidlo musí začínat právě k terminály.",
          "Každý neterminál musí mít nejvýše k pravidel."],
         [0], f"Místo jednoho dalšího symbolu se rozhoduje podle k symbolů. {P}"),
        ("Podle čeho se u silné LL(k) gramatiky vybírá pravidlo?",
         ["Jen podle neterminálu a dalších k symbolů slova.",
          "Podle neterminálu a celé už přečtené části slova.",
          "Jen podle počtu symbolů, které zbývají přečíst.",
          "Podle neterminálu a celého obsahu zásobníku."],
         [0], f"{P} Doplněno: GRAJA (Habiballa), čl. 9.4, s. 139."),
        ("Čím se slabá LL(k) gramatika liší od silné?",
         ["K analýze potřebuje víc informací než jen dalších k symbolů.",
          "K analýze jí stačí méně informací než silné gramatice.",
          "Analyzuje se vždycky zdola nahoru, silná shora dolů.",
          "Slovo se v ní čte zprava doleva, v silné zleva doprava."],
         [0], f"{P} Proto „slabá“: samotný pohled o k symbolů dopředu nestačí."),
        ("Kterou informaci navíc potřebuje analýza slabé LL(k) gramatiky?",
         ["Dosavadní průběh analýzy, tedy co je na zásobníku.",
          "Celkovou délku slova a počet jeho terminálů.",
          "Počet pravidel, která se při analýze ještě použijí.",
          "Symboly slova, které leží až za dalšími k symboly."],
         [0], f"Přednáška 17. 12. říká „víc informací“. Doplněno: GRAJA (Habiballa), čl. 9.6, s. 143."),
        ("Jaký je vztah silných LL(k) a LL(k) gramatik pro k ≥ 2?",
         ["Každá silná je i LL(k), obráceně to platit nemusí.",
          "Každá LL(k) je i silná, obráceně to platit nemusí.",
          "Jsou to dvě jména pro tutéž třídu gramatik.",
          "Žádná gramatika nemůže být obojí zároveň."],
         [0], "Doplněno (není z přednášky): Chytil, Poznámka 5.6.3, s. 253. Pro k = 1 oba pojmy splývají (Věta 5.6.6, s. 254)."),
    ]
    zn = [
        ("Jaká je analýza zdola nahoru ve srovnání s analýzou shora dolů?",
         ["Složitější.", "Jednodušší.", "Stejná, jen čte slovo pozpátku.", "Nepoužívá zásobník."],
         [0], f"{P} Používá se ve větší míře hlavně pro automatické generování analyzátorů (doplněno: GRAJA, s. 148)."),
        ("Na čem je založený model analýzy zdola nahoru?",
         ["Na postupných redukcích řetězců a přesunech symbolů do zásobníku.",
          "Na postupných expanzích neterminálů a porovnávání se vstupem.",
          "Na hledání větné formy, která má nejméně neterminálů.",
          "Na rozkladové tabulce a výběru pravidla podle prvního symbolu."],
         [0], f"Expanze a porovnání patří k analýze shora dolů. {P}"),
        ("Co je redukce?",
         ["Řetězec na zásobníku se nahradí neterminálem z levé strany pravidla.",
          "Neterminál na zásobníku se nahradí řetězcem z pravé strany pravidla.",
          "Symbol na vrcholu zásobníku se smaže, když se shoduje se vstupem.",
          "Pravidla gramatiky, která se nepoužijí, se z ní odstraní."],
         [0], f"Je to opak expanze: B → aCc použité pozpátku udělá z aCc neterminál B. {P}"),
        ("Které tři typy kroků má analýza zdola nahoru?",
         ["Přesun, redukce, přijetí.", "Expanze, redukce, přijetí.", "Přesun, expanze, porovnání.", "Porovnání, redukce, návrat."],
         [0], f"Expanze a porovnání jsou kroky analýzy shora dolů. {P}"),
        ("Co se stane při přesunu?",
         ["Symbol vstupního slova se uloží na zásobník.",
          "Symbol z vrcholu zásobníku se vrátí na vstup.",
          "Neterminál se na zásobníku posune o místo níž.",
          "Pravá strana pravidla se zapíše na vstup."],
         [0], f"{P}"),
        ("Kdy analýza zdola nahoru slovo přijme?",
         ["Je přečtené celé slovo a na zásobníku je jen S.",
          "Je přečtené celé slovo a zásobník je prázdný.",
          "Na zásobníku je jen S, i když část slova zbývá.",
          "Na zásobníku je celé vstupní slovo bez změny."],
         [0], f"Prázdným zásobníkem se přijímá při analýze shora dolů. {P}"),
        ("Proč se pro analýzu zdola nahoru musí rozšířit definice zásobníkového automatu?",
         ["V jednom kroku musí přepsat celý řetězec na zásobníku na jeden symbol.",
          "V jednom kroku musí přečíst celé vstupní slovo a uložit si ho.",
          "Musí mít dva zásobníky, jeden na terminály a druhý na neterminály.",
          "Musí mít nekonečně mnoho stavů, pro každé slovo jiný."],
         [0], f"{P} Běžný zásobníkový automat nahrazuje jen jeden symbol na vrcholu (doplněno: GRAJA, s. 149)."),
    ]
    zn_pr = [
        (f"{Z} Na zásobníku (vrchol vpravo) je aaCc. Jak bude vypadat po redukci podle pravidla (2)?", "zásobník zleva doprava",
         "aB", "Na vrcholu je pravá strana aCc, nahradí se neterminálem B. Spodní a zůstane. Doplněný příklad, ověřeno skriptem."),
    ]
    zn_rev = [
        (f"{Z} Analyzuj slovo aabcb zdola nahoru: piš zásobník, zbytek vstupu a krok (přesun nebo redukce).",
         "Vrchol zásobníku je vpravo.\n"
         + "\n".join(f"{i}. zásobník {s or 'prázdný'}, zbývá {w or 'e'}" + (f": {k}" if k else "")
                     for i, ((s, w), k) in enumerate(zip(red, ["", "přesun a", "přesun a", "přesun b", "redukce (3) C → b",
                                                               "přesun c", "redukce (2) B → aCc", "přesun b", "redukce (1) S → aBb"])))
         + "\nSlovo je přečtené a na zásobníku je jen S, takže přijetí. Doplněný příklad, ověřeno skriptem."),
    ]
    cv_pr = [
        (f"{G} Které číslo pravidla je v rozkladové tabulce v políčku M(B, b)?", "číslo", str(TABLE["B", "b"][1]),
         f"B → bAa začíná symbolem b. {P}"),
        (f"{G} Kolik políček rozkladové tabulky (řádky S, A, B, C, sloupce a, b, c) zůstane prázdných?", "číslo",
         str(4 * 3 - len(TABLE)), "Prázdná jsou M(B, c) a M(C, c): žádné pravidlo pro B ani C nezačíná symbolem c. Ověřeno skriptem."),
        (f"{G} Která pravidla se postupně použijí při analýze slova abcbabbab?", "čísla oddělená čárkou",
         za(*cfg[-1][2]), f"{' ⇒ '.join(der)}. Ověřeno simulací. {P}"),
        (f"{G} Která pravidla se postupně použijí při analýze slova bacab?", "čísla oddělená čárkou",
         za(*cfg2[-1][2]), f"{' ⇒ '.join(derivace(cfg2[-1][2]))}. Doplněný příklad, ověřeno simulací."),
    ]
    cv_rev = [
        (f"{G} Sestroj rozkladovou tabulku, vygeneruj slovo abcbabbab a proveď podle tabulky jeho analýzu.",
         "Tabulka (řádek = levá strana, sloupec = první symbol pravé strany):\n"
         + "\n".join(f"M({l}, {a}) = " + ("{}, {}".format(*TABLE[l, a]) if (l, a) in TABLE else "prázdné (chyba)")
                     for l in "SABC" for a in "abc")
         + "\nV žádném políčku nejsou dvě pravidla, gramatika je SLL(1).\n"
         + f"Vygenerování: {' ⇒ '.join(der)}\nAnalýza (zbytek slova; zásobník; pravidla):\n"
         + "\n".join(f"{i}. ({x or 'e'}; {a or 'e'}; {za(*pi) or 'e'})" for i, (x, a, pi) in enumerate(cfg))
         + f"\nPřijato. Zadání: {P} Řešení doplněno (Claude) a ověřeno simulací."),
    ]
    return [("choice", llk), ("choice", zn), ("input", zn_pr), ("reveal", zn_rev), ("input", cv_pr), ("reveal", cv_rev)]


def bank_vyc():
    u1, v1 = ["ab", "b"], ["a", "bb"]
    u2, v2 = ["a", "bc", "ab", "c"], ["ab", "c", "a", "bc"]
    u3, v3 = ["a", "baa"], ["aab", "a"]
    assert pkp_reseni(u1, v1, 2) == [(1, 2)] and pkp(u1, v1, (1, 2)) == ("abb", "abb")
    assert pkp(u2, v2, (1, 2, 3, 4)) == ("abcabc",) * 2 and pkp(u2, v2, (3, 4, 1, 2, 3, 4)) == ("abcabcabc",) * 2
    assert pkp_reseni(u3, v3, 4) == [(1, 1, 2, 2)]  # jediné řešení délky nejvýš 4
    assert not pkp_reseni(["ab", "ba"], ["b", "a"], 8)
    assert all((n % 2 == 0) == (n - 2 * (n // 2) == 0) for n in range(100))
    f = {0: 0}
    for n in range(4):
        f[n + 1] = f[n] + 1  # f(n + 1) = σ(f(n))
    g = {0: 3}
    for n in range(4):
        g[n + 1] = g[n] + 2  # g(n + 1) = σ(σ(g(n)))

    def pk(u, v):
        return "PKP: " + ", ".join(f"({i}) u = {a}, v = {b}" for i, (a, b) in enumerate(zip(u, v), 1)) + "."

    def zk(u, v, idx):
        a, b = pkp(u, v, idx)
        assert a == b
        return f"Samá u: {' · '.join(u[i - 1] for i in idx)} = {a}. Samá v: {' · '.join(v[i - 1] for i in idx)} = {b}."

    uvod = [
        ("Co zkoumá teorie vyčíslitelnosti?",
         ["Zda se dá problém vůbec vyřešit algoritmem.",
          "Jak rychle algoritmus daný problém vyřeší.",
          "Kolik paměti algoritmus při výpočtu spotřebuje.",
          "V jakém programovacím jazyce jde problém zapsat."],
         [0], f"Nejde o rychlost výpočtu. {P} Doplněno: Habiballa, Základy teoretické informatiky, čl. 1.2, s. 12."),
        ("Čím se liší vyčíslitelnost a složitost?",
         ["Vyčíslitelnost: zda algoritmus existuje. Složitost: kolik času nebo paměti potřebuje.",
          "Vyčíslitelnost: kolik času algoritmus potřebuje. Složitost: zda vůbec existuje.",
          "Vyčíslitelnost: kolik paměti algoritmus potřebuje. Složitost: kolik času potřebuje.",
          "Vyčíslitelnost se týká jen čísel a funkcí. Složitost se týká jen jazyků a slov."],
         [0], f"{P}"),
        ("Co je algoritmus?",
         ["Konečně popsaný, jednoznačný a efektivně proveditelný postup.",
          "Nekonečně dlouhý, ale jednoznačný a opakovatelný postup.",
          "Konečně popsaný postup, jehož kroky si může volit vykonavatel.",
          "Program, který každou úlohu vyřeší v nejkratším možném čase."],
         [0], f"Znění z přednášky, vyučující ho bude chtít. {P}"),
    ]
    problem = [
        ("Co je rozhodovací problém?",
         ["Problém, který má pro každý přípustný vstup odpověď ano, nebo ne.",
          "Problém, ve kterém se vybírá nejlepší z několika správných řešení.",
          "Problém, u kterého se nedá rozhodnout, jestli má řešení.",
          "Problém, jehož odpovědí je pro každý vstup přirozené číslo."],
         [0], f"{P}"),
        ("Co je instance problému?",
         ["Jedno konkrétní zadání problému.", "Správná odpověď na daný problém.",
          "Algoritmus, který problém řeší.", "Množina všech možných vstupů."],
         [0], f"Problém: je dané číslo sudé? Instance: je 17 sudé? {P}"),
        ("Která otázka je rozhodovací problém?",
         ["Je číslo 12 sudé?", "Kolik je 7 + 5?", "Jaké kořeny má daná rovnice?", "Které číslo je nejmenší?"],
         [0], "Jen na ni se odpovídá ano, nebo ne. Doplněno: stejné rozlišení má Habiballa, Základy teoretické informatiky, s. 121."),
    ]
    teze = [
        ("Co říká Churchova–Turingova teze?",
         ["Každý algoritmus lze realizovat pomocí Turingova stroje.",
          "Každý Turingův stroj se pro každý vstup zastaví.",
          "Každý problém lze vyřešit nějakým Turingovým strojem.",
          "Každý algoritmus lze realizovat konečným automatem."],
         [0], f"Přesněji: každou efektivně vyčíslitelnou funkci lze vypočítat Turingovým strojem. {P}"),
        ("Proč je to teze a ne matematická věta?",
         ["Pojem algoritmus není přesně matematicky definovaný, proto ji nejde dokázat.",
          "Její důkaz je tak dlouhý, že ho zatím nikdo celý nezapsal.",
          "Platí jen pro některé Turingovy stroje, pro ostatní ji vyvrátil protipříklad.",
          "Byl nalezen algoritmus, který Turingův stroj provést neumí."],
         [0], "Teze = hypotéza (přednáška 17. 12.). Doplněno: Chytil, čl. 7.2, s. 299."),
        ("Která část Turingova stroje slouží jako neomezená paměť?",
         ["Páska.", "Hlava.", "Řídicí jednotka.", "Zásobník."],
         [0], f"Turingův stroj má pásku, hlavu a řídicí jednotku, zásobník nemá. {P}"),
    ]
    rozh = [
        ("Kdy je problém rozhodnutelný?",
         ["Existuje algoritmus, který pro každý přípustný vstup skončí se správnou odpovědí.",
          "Existuje algoritmus, který skončí se správnou odpovědí aspoň pro jeden vstup.",
          "Existuje algoritmus, který pro každý vstup skončí do předem daného času.",
          "Existuje algoritmus, který pro každý přípustný vstup odpoví ano."],
         [0], f"Vždycky se dozvíme, jestli ano, nebo ne. {P}"),
        ("Co dělá algoritmus částečně rozhodnutelného problému u záporné instance?",
         ["Běží nekonečně.", "Skončí s odpovědí ne.", "Skončí s odpovědí ano.", "Vrátí náhodnou odpověď."],
         [0], f"S odpovědí ano skončí právě pro kladné instance. {P}"),
        ("Kdy je problém nerozhodnutelný?",
         ["Neexistuje algoritmus, který by na všechny vstupy správně odpověděl ano, nebo ne.",
          "Algoritmus existuje, ale na velkých vstupech běží příliš dlouho.",
          "Neexistuje ani jeden vstup, pro který by se dala zjistit správná odpověď ano, nebo ne.",
          "Nikdo zatím nenašel algoritmus, ale jednou se najít může."],
         [0], f"Nejde o to, že algoritmus neznáme, ale že existovat nemůže. {P}"),
        ("Může být nerozhodnutelný problém zároveň částečně rozhodnutelný?",
         ["Ano, když algoritmus spolehlivě najde jen kladné odpovědi.",
          "Ne, oba pojmy se navzájem vylučují.",
          "Ano, ale jen když má konečně mnoho instancí.",
          "Ne, částečně rozhodnutelný je vždycky rozhodnutelný."],
         [0], "Doplněno: Habiballa, Základy teoretické informatiky, čl. 9.1, s. 121–122. Příkladem je problém zastavení."),
    ]
    jazyky = [
        ("Co je doplněk jazyka L nad abecedou Σ?",
         ["Σ* − L, všechna slova nad Σ, která v L nejsou.",
          "L − Σ*, slova z L, která nejsou nad Σ.",
          "Σ − L, symboly abecedy, které se v L nevyskytují.",
          "L ∪ Σ*, všechna slova z L a k nim všechna ostatní."],
         [0], f"{P}"),
        ("Jak se Turingův stroj chová u rekurzivního jazyka?",
         ["Slova z jazyka přijme, ostatní zamítne a vždycky skončí.",
          "Slova z jazyka přijme, u ostatních vždycky běží nekonečně.",
          "Každé slovo přijme, jen u některých to trvá déle.",
          "Slova z jazyka zamítne a ostatní slova přijme."],
         [0], f"Rekurzivní jazyk = rozhodnutelný Turingovým strojem. {P}"),
        ("Co je jisté u rekurzivně spočetného jazyka?",
         ["Na slovech z jazyka stroj skončí a přijme je.",
          "Na slovech mimo jazyk stroj skončí a zamítne je.",
          "Na všech slovech stroj skončí, ať do jazyka patří, nebo ne.",
          "Na žádném slově stroj neskončí v konečném čase."],
         [0], f"Slovo mimo jazyk nepřijme a nemusí na něm skončit. {P} Doplněno: Chytil, s. 268."),
        ("Co říká Postova věta?",
         ["L je rekurzivní právě tehdy, když L i jeho doplněk jsou rekurzivně spočetné.",
          "L je rekurzivní právě tehdy, když L i jeho doplněk jsou bezkontextové jazyky.",
          "L je rekurzivně spočetný právě tehdy, když jeho doplněk je rekurzivní.",
          "L je rekurzivní právě tehdy, když L ani jeho doplněk nejsou spočetné."],
         [0], f"{P} Chytil, Věta 6.2.2, s. 268."),
        ("L je rekurzivně spočetný, ale není rekurzivní. Co víme o jeho doplňku?",
         ["Není rekurzivně spočetný.", "Je rekurzivně spočetný.", "Je rekurzivní.", "Je prázdný."],
         [0], f"Kdyby byl, byl by L podle Postovy věty rekurzivní. Důsledek věty z přednášky 17. 12."),
    ]
    halt = [
        ("Na co se ptá problém zastavení?",
         ["Zda se daný Turingův stroj nad daným slovem zastaví.",
          "Zda daný Turingův stroj přijímá aspoň jedno neprázdné slovo.",
          "Za kolik kroků se daný Turingův stroj zastaví.",
          "Zda se dá daný Turingův stroj zjednodušit."],
         [0], f"{P}"),
        ("Co o problému zastavení víme?",
         ["Je nerozhodnutelný: obecný algoritmus pro každý stroj a slovo neexistuje.",
          "Je rozhodnutelný: stačí stroj spustit a počkat, až skončí.",
          "Je nerozhodnutelný jen proto, že současné počítače jsou na něj příliš pomalé.",
          "Je rozhodnutelný: stroj s konečně mnoha stavy se vždy zastaví."],
         [0], f"Když stroj pořád běží, nevíme, jestli se ještě zastaví. {P} Chytil, Fakt 6.2.7, s. 272."),
    ]
    redukce = [
        ("Co je redukce problému?",
         ["Algoritmický převod na jiný problém, při kterém se nezmění odpověď ano, nebo ne.",
          "Algoritmické zjednodušení vstupu tak, aby výpočet odpovědi trval co nejkratší dobu.",
          "Rozdělení problému na několik menších, které se řeší každý zvlášť.",
          "Převod na jiný problém, při kterém se odpověď vždycky obrátí."],
         [0], f"{P}"),
        ("Co znamená zápis P ≤ Q mezi problémy?",
         ["P není z hlediska vyčíslitelnosti těžší než Q.",
          "Q není z hlediska vyčíslitelnosti těžší než P.",
          "P má méně instancí než problém Q.",
          "Algoritmus pro P je rychlejší než pro Q."],
         [0], f"P se dá převést na Q. Kdo umí Q, umí i P. {P}"),
        ("Platí P ≤ Q a problém Q je rozhodnutelný. Co z toho plyne?",
         ["P je rozhodnutelný.", "P je nerozhodnutelný.", "O P se nedá nic říct.", "P a Q jsou totožné."],
         [0], f"Instanci P převedu na Q a odpověď opíšu. {P}"),
        ("Platí P ≤ Q a problém P je nerozhodnutelný. Co z toho plyne?",
         ["Q je nerozhodnutelný.", "Q je rozhodnutelný.", "O Q se nedá nic říct.", "Q je částečně rozhodnutelný."],
         [0], f"Kdyby šel rozhodnout Q, šel by přes něj i P. {P}"),
        ("Platí P ≤ Q a problém P je rozhodnutelný. Co z toho plyne pro Q?",
         ["Nic, Q může i nemusí být rozhodnutelný.",
          "Q je určitě také rozhodnutelný.",
          "Q je určitě částečně rozhodnutelný.",
          "Q má určitě stejné instance jako P."],
         [0], "Lehčí problém jde převést i na těžký. Doplněno: důsledek definice redukce z přednášky."),
        ("Jak se redukcí dokáže, že je nový problém nerozhodnutelný?",
         ["Převedu na něj problém, o kterém už vím, že je nerozhodnutelný.",
          "Převedu ho na problém, o kterém už vím, že je nerozhodnutelný.",
          "Převedu ho na problém, o kterém už vím, že je rozhodnutelný.",
          "Převedu na něj problém, o kterém už vím, že je rozhodnutelný."],
         [0], f"Známý P je nerozhodnutelný a P ≤ Q, takže je nerozhodnutelný i nový Q. {P}"),
    ]
    red_rev = [
        ("Problém P: je n sudé? Problém Q: je n dělitelné dvěma beze zbytku? Ukaž redukci P ≤ Q na číslech 8 a 7.",
         "Instanci P nechám stejnou, jen se zeptám na Q.\n"
         + "\n".join(f"n = {n}: {n} : 2 = {n // 2}, zbytek {n % 2}. Q: {'ano' if n % 2 == 0 else 'ne'}, tedy P: {'ano' if n % 2 == 0 else 'ne'}."
                     for n in (8, 7))
         + f"\nOdpovědi na P a Q jsou vždycky stejné, proto místo P můžu řešit Q. {P}"),
    ]
    post = [
        ("Co je zadáním Postova korespondenčního problému (PKP)?",
         ["Dvě stejně dlouhé posloupnosti slov.", "Dvě stejně dlouhá slova.",
          "Dvě bezkontextové gramatiky.", "Turingův stroj a jedno slovo."],
         [0], f"U = (u₁, …, uₙ) a V = (v₁, …, vₙ). {P}"),
        ("Co je řešením PKP?",
         ["Neprázdná posloupnost indexů, pro kterou jsou zřetězená slova u a v stejná.",
          "Dvě různé posloupnosti indexů, jedna vybírá jen slova u a druhá jen slova v.",
          "Jediný index i, pro který je slovo u stejně dlouhé jako slovo v.",
          "Nejdelší slovo, které se vyskytuje v obou zadaných posloupnostech."],
         [0], f"Na obou stranách jsou stejné indexy ve stejném pořadí. {P}"),
        ("Jak se při hledání řešení PKP pracuje s řádkem tabulky?",
         ["Použijí se vždy obě slova: u do horního, v do dolního slova.",
          "Vybere se jen jedno slovo, buď u, nebo v, podle délky.",
          "Každý řádek se smí v jednom řešení použít nejvýše jednou.",
          "Řádky se musí používat popořadě a žádný se přitom nesmí vynechat."],
         [0], "Řádky jde opakovat i vynechat, pořadí je libovolné. Doplněný návod z výpisků (Claude)."),
        ("Je PKP rozhodnutelný?",
         ["Ne, neexistuje algoritmus, který by to rozhodl pro každé zadání.",
          "Ano, stačí vyzkoušet všechny posloupnosti indexů až do délky n.",
          "Ne, žádné konkrétní zadání PKP se nedá vyřešit.",
          "Ano, po konečně mnoha pokusech se řešení vždycky najde."],
         [0], "Konkrétní zadání vyřešit jde, obecný algoritmus není. Doplněno: Chytil, Věta 6.2.11, s. 274."),
    ]
    pkp_pr = [
        (f"{pk(u1, v1)} Napiš nejkratší řešení.", "indexy oddělené čárkou", "1, 2", f"{zk(u1, v1, (1, 2))} {P}"),
        (f"{pk(u2, v2)} Které slovo vyjde pro posloupnost indexů 1, 2, 3, 4?", "slovo", pkp(u2, v2, (1, 2, 3, 4))[0],
         f"{zk(u2, v2, (1, 2, 3, 4))} {P}"),
        (f"{pk(u2, v2)} Které slovo vyjde pro posloupnost indexů 3, 4, 1, 2, 3, 4?", "slovo", pkp(u2, v2, (3, 4, 1, 2, 3, 4))[0],
         f"{zk(u2, v2, (3, 4, 1, 2, 3, 4))} {P}"),
        (f"{pk(u3, v3)} Napiš nejkratší řešení.", "indexy oddělené čárkou", "1, 1, 2, 2",
         f"{zk(u3, v3, (1, 1, 2, 2))} Začít jde jen řádkem 1, pak doplňuju podle přesahu. Doplněný příklad (Claude), ověřeno skriptem."),
    ]
    pkp_rev = [
        ("PKP: (1) u = ab, v = b, (2) u = ba, v = a. Má řešení? Zdůvodni.",
         "Nemá. V obou řádcích je u delší než v, takže zřetězení slov u je vždycky delší než zřetězení slov v "
         "a nikdy se nemůžou rovnat. (Navíc nejde ani začít: první symboly se v obou řádcích liší.)\nDoplněný příklad (Claude)."),
    ]
    prunik = [
        ("Co nelze rozhodnout pro libovolné dvě bezkontextové gramatiky?",
         ["Zda mají jejich jazyky neprázdný průnik.",
          "Zda mají stejný počet přepisovacích pravidel.",
          "Zda mají stejnou množinu terminálů.",
          "Zda je první z nich v základním tvaru."],
         [0], f"L(𝒢₁) ∩ L(𝒢₂) ≠ ∅, tedy zda existuje slovo, které vygenerují obě. {P} Chytil, Věta 6.2.12, s. 275."),
        ("Převedením kterého problému se dokazuje, že neprázdný průnik dvou bezkontextových jazyků nelze rozhodnout?",
         ["Postova korespondenčního problému.", "Problému sudosti čísla.", "Problému příslušnosti slova.", "Problému nejkratší cesty."],
         [0], "Jedna gramatika skládá slova u, druhá slova v; společné slovo = řešení PKP. Doplněno: Chytil, s. 275."),
    ]
    fce = [
        ("S jakými čísly se pracuje v teorii vyčíslitelnosti?",
         ["S přirozenými čísly včetně nuly.", "S přirozenými čísly bez nuly.", "Se všemi celými čísly.", "Se všemi reálnými čísly."],
         [0], f"Značí se ℕ₀. {P}"),
        ("Jaký je rozdíl mezi totální a parciální funkcí?",
         ["Totální je definovaná pro každý vstup, parciální pro některé být nemusí.",
          "Totální je definovaná jen pro nulu, parciální pro všechna ostatní čísla.",
          "Totální má pro každý vstup jinou hodnotu, parciální může hodnoty opakovat.",
          "Totální se počítá najednou, parciální se počítá po jednotlivých krocích."],
         [0], f"{P}"),
        ("Co je rekurzivní funkce?",
         ["Funkce, jejíž hodnotu algoritmus spočítá pro každý vstup v konečně mnoha krocích.",
          "Funkce, jejíž hodnotu algoritmus spočítá jen pro vstupy z části definičního oboru.",
          "Funkce, která je pro některé vstupy nedefinovaná a algoritmus na nich nekončí.",
          "Funkce, která při výpočtu volá sama sebe a nikdy se přitom nezastaví."],
         [0], f"Je to totální vyčíslitelná funkce. {P}"),
        ("Co dělá algoritmus parciálně rekurzivní funkce mimo její definiční obor?",
         ["Běží nekonečně.", "Vrátí nulu.", "Vrátí nejbližší hodnotu.", "Skončí s odpovědí ne."],
         [0], f"Na definičním oboru vrátí správnou hodnotu. {P}"),
        ("Proč je funkce f(n) = n − 1 na přirozených číslech s nulou parciální?",
         ["Pro n = 0 není definovaná, −1 není přirozené číslo.",
          "Pro n = 1 není definovaná, nula není přirozené číslo.",
          "Pro velká n ji algoritmus nestihne spočítat.",
          "Pro dvě různá n může dát stejnou hodnotu."],
         [0], f"{P}"),
        ("Co je kompozice (skládání) funkcí?",
         ["Výsledek jedné funkce se použije jako vstup druhé.",
          "Výsledky dvou funkcí se sečtou do jednoho čísla.",
          "Dvě funkce se spočítají zvlášť a vezme se větší výsledek.",
          "Definiční obory dvou funkcí se spojí do jednoho."],
         [0], f"{P}"),
        ("Co dělá funkce σ (sigma)?",
         ["Přičte jedničku: σ(x) = x + 1.", "Odečte jedničku: σ(x) = x − 1.",
          "Vynásobí dvěma: σ(x) = 2x.", "Vrátí vždycky nulu: σ(x) = 0."],
         [0], f"Říká se jí následník. {P} Název doplněn: Habiballa, Základy teoretické informatiky, s. 127."),
    ]
    fce_pr = [
        ("f(0) = 0, f(n + 1) = σ(f(n)), kde σ(x) = x + 1. Kolik je f(3)?", "číslo", str(f[3]),
         f"f(1) = σ(0) = {f[1]}, f(2) = σ({f[1]}) = {f[2]}, f(3) = σ({f[2]}) = {f[3]}. {P}"),
        ("g(0) = 3, g(n + 1) = σ(σ(g(n))), kde σ(x) = x + 1. Kolik je g(2)?", "číslo", str(g[2]),
         f"Každý krok přičte dvě jedničky: g(1) = σ(σ(3)) = {g[1]}, g(2) = σ(σ({g[1]})) = {g[2]}. Doplněný příklad, spočítáno skriptem."),
    ]
    return [("choice", uvod), ("choice", problem), ("choice", teze), ("choice", rozh), ("choice", jazyky), ("choice", halt),
            ("choice", redukce), ("reveal", red_rev), ("choice", post), ("input", pkp_pr), ("reveal", pkp_rev), ("choice", prunik),
            ("choice", fce), ("input", fce_pr)]


def main():
    for stem, title, groups in (("12-2026-12-17", "LL(k) gramatiky a analýza zdola nahoru", bank_ll()),
                                ("12t-teorie-vycislitelnosti", "Teorie vyčíslitelnosti", bank_vyc())):
        qs, longest = build(groups, random.Random(1217), stem.split("-")[0])
        path = HERE / "banky" / f"{stem}.json"
        path.write_text(json.dumps({"title": title, "lecture": 12, "date": "2026-12-17", "questions": qs},
                                   ensure_ascii=False, indent=1), encoding="utf-8")
        c = Counter("reveal" if q.get("reveal") else q["type"] for q in qs)
        print(f"{path.name}: {len(qs)} otázek {dict(c)}, správná nejdelší {longest}×")


if __name__ == "__main__":
    main()
