#!/usr/bin/env python3
"""Vygeneruje banku režimu „Věty a tvrzení“ do banky/vety/vety.json.

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).
Líce kartiček formuloval Claude, odpovědi jsou doslovné úryvky z mých výpisků z přednášek (vault TZI1,
Prednasky/*.md), jen LaTeX se převede na text pro `fmt` a zmizí markdown (** a ==).

V UI: „Učit se“ = seznam všech vět přednášky (líc + celé znění), „Kartičky“ = líc → otočit →
Věděl jsem / Nevěděl jsem. Líc (`text`) musí jednoznačně určit jednu větu a neprozradit odpověď.
Typ otázky je `input` s `reveal: true`, navíc `veta: true`, `category` (přednáška, podle banky
v banky/), `lecture`, `learn` (věta s klíčovými slovy ⟦…⟧ = tučná slova z výpisků) a volitelně
`why` („Slovně“ z výpisků, WHY níže). Id `v<stem>-N`, číslování po přednáškách, pořadí = pořadí
ve výpiscích. Id = klíč uloženého postupu: nová věta jde na konec své skupiny, vyřazená zůstane
v seznamu jako DROP(…) (číslo se nepřidělí znovu).

Kontrola proti vaultu (proto je cesta povinná): každý úryvek musí být doslova v poznámce dané
přednášky, a to v textu z přednášky. Nesmí ležet v calloutu označeném 🤖 / „Doplněno z Claude“,
v sekci, kterou AI celou dopsala („není z přednášky“), ani na řádku za značkou 🤖. Úryvek, který
značku 🤖 přímo obsahuje, projde: značka zůstane v textu odpovědi viditelná.
Ruční výjimka: v Gramatikách jsou body „Lidsky“, příklady u typů 0–3 a postup určení typu od AI
(poznámka pod nimi), z nich se nic nebere.
Spuštění:  python3 build_bank_vety.py /cesta/k/Vault/Skola/Aktualni/TZI1/Prednasky
"""
import json
import re
import sys
from pathlib import Path

import build_glosar as bg

bg.NOTES = True
bg.SYM.update({"Longleftrightarrow": "⇔", "Longrightarrow": "⇒", "big": "", "Big": "", "qquad": "\u2003\u2003"})
BASE = Path(__file__).parent
OUT = BASE / "banky" / "vety" / "vety.json"
AI = re.compile(r"🤖|[Dd]oplněno z Claude")


def Q(text, *parts):
    return (text, parts)


def DROP(*_):
    """Vyřazená věta (není to věta k zapamatování nebo je nejednoznačná); drží číslo, ať id ostatních zůstanou."""
    return None


# stem banky → (poznámka ve vaultu, [(otázka, úryvky)])
VETY = {
    "01-2026-10-01": ("2026-10-01.md", [
        Q("Co umožňuje matematický zápis při formulaci pojmů?",
          r"Matematický zápis umožňuje pojmy formulovat **stručně a jednoznačně**."),
        Q("Definice: číselná soustava (a co jsou číslice)",
          r"**Číselná soustava** je způsob reprezentace čísel. Čísla dané soustavy se tvoří z uspořádaných souborů znaků, které se nazývají **číslice**."),
        Q("Poziční soustava: čím je charakterizovaná a co udává její základ?",
          r"Je charakterizovaná číslem $Z$ (**základ** soustavy), $Z > 1$.",
          r"Základ udává **max. počet číslic**, které jsou v soustavě k dispozici."),
        Q("Obecný zápis čísla a v poziční soustavě o základu Z (vzorec a slovně)",
          r"$$a = a_n \cdot Z^n + a_{n-1} \cdot Z^{n-1} + \dots + a_1 \cdot Z^1 + a_0 \cdot Z^0$$",
          r"**Slovně:** každá číslice se vynásobí základem umocněným na pořadí své pozice (zprava od nuly) a vše se sečte."),
        Q("Poziční soustava: jaká je mocnina základu u prvního (nejvyššího) řádu čísla?",
          r"Mocnina základu u prvního (nejvyššího) řádu je rovna **počtu číslic minus 1**."),
        Q("Definice: nepoziční soustava (a příklad)",
          r"Není charakterizovaná kladným číslem (základem). Příklad: **římská soustava** — I, II, III, IV, V, VI, …"),
        Q("Postup: převod čísla z desítkové do dvojkové soustavy opakovaným dělením",
          r"Dělím celočíselně 2, zapisuji zbytky, čtu je **zdola nahoru**"),
        Q("Postup: převod dvojkového čísla do šestnáctkové soustavy",
          r"Dvojkové číslo rozdělím **zprava po čtveřicích** bitů (váhy $8\ 4\ 2\ 1$), každou čtveřici převedu na jednu hex číslici"),
    ]),
    "02-2026-10-08": ("2026-10-08.md", [
        Q("Definice: výrok",
          r"**Výrokem** nazýváme větu určitého jazyka, které je možno přiřadit **právě jednu** z pravdivostních hodnot:",
          r"**pravdivá** (platná) $= 1$",
          r"**nepravdivá** (neplatná) $= 0$"),
        Q("Definice: obměna a obrácení implikace x ⇒ y",
          r"Výrok $\neg y \Rightarrow \neg x$ se nazývá **obměna** implikace $x \Rightarrow y$.",
          r"Implikace $y \Rightarrow x$ se nazývá **obrácení** implikace $x \Rightarrow y$. Obě implikace **nemusí mít stejnou pravdivostní hodnotu** (pozor, na rozdíl od obměny)."),
        Q("Mají implikace x ⇒ y, její obměna a její obrácení stejnou pravdivostní hodnotu? (vztah zapiš)",
          r"**Implikace a její obměna mají stejnou pravdivostní hodnotu:**",
          r"$$x \Rightarrow y \;\equiv\; \neg y \Rightarrow \neg x$$",
          r"Obrácená implikace ne."),
        Q("Přímý důkaz implikace x ⇒ y: jak vypadá (zápis)?",
          r"Přímý důkaz: řetěz implikací",
          r"$$x \Rightarrow y_1,\quad y_1 \Rightarrow y_2,\quad \dots,\quad y_n \Rightarrow y$$"),
        Q("Nepřímý důkaz implikace x ⇒ y: co se dokazuje místo ní a proč to stačí?",
          r"Místo $x \Rightarrow y$ dokážeme **obměnu** $\neg y \Rightarrow \neg x$. Stejnou pravdivostní hodnotu mají (viz výše), takže stačí dokázat jednu z nich."),
        Q("Důkaz implikace x ⇒ y sporem: zápis",
          r"$$(x \wedge \neg y) \Rightarrow Z,\quad Z \text{ je nepravda}$$"),
        Q("Důkaz ekvivalence x ⇔ y: co je potřeba dokázat (i zápisem)?",
          r"Pokud dokazujeme $x \Leftrightarrow y$, musíme dokázat **obě implikace**:",
          r"$$(x \Leftrightarrow y) \;\Leftrightarrow\; (x \Rightarrow y) \wedge (y \Rightarrow x)$$"),
        Q("Definice: výroková formule",
          r"**Výroková formule** je zápis sestavený z **písmen, logických spojek a závorek**, takový, že když za písmena dosadíme výroky, stane se z něj **výrok**."),
        Q("Definice: tautologie",
          r"**Tautologie** je výroková formule, která má tu vlastnost, že když za písmena dosadíme výroky **jakýchkoliv pravdivostních hodnot**, dostaneme **vždy pravdivý** výrok."),
        Q("Definice: ekvivalentní výrokové formule",
          r"**Dvě výrokové formule** se nazývají **ekvivalentní**, jestliže obsahují **stejná písmena** a jestliže po dosazení výroků jakýchkoliv pravdivostních hodnot za tato písmena jsou z obou formulí **vždy výroky stejných pravdivostních hodnot**."),
        Q("Definice: výroková forma",
          r"**Výroková forma** je věta určitého jazyka, která obsahuje **proměnnou** (nebo několik proměnných). Značíme $V(x)$, $V(x, y)$. Výroková forma musí obsahovat proměnnou."),
        Q("Definice: definiční obor výrokové formy",
          r"**definiční obor** výrokové formy $V$ je množina $D$ taková, že pro každé $c \in D$ je $V(c)$ **výrok**."),
        Q("Negace výroku s kvantifikátorem (∀ nebo ∃): jak se provede?",
          r"Při negaci se kvantifikátor **mění**: $\forall \to \exists$ a $\exists \to \forall$, a **negace se přesune dovnitř** k formě $V(x)$."),
        Q("Stavba matematické teorie: co jsou axiomy a co primitivní pojmy?",
          r"**Axiomy:** na začátku máme axiomy. Předpokládáme, že platí (nedokazují se).",
          r"**Primitivní pojmy:** v axiomech se vyskytují primitivní pojmy (např. bod, přímka, čas, hmotnost). Ty **nedefinujeme**, protože jsou výchozí; proto jsou v axiomech."),
        Q("Stavba matematické teorie: co je věta a co lemma?",
          r"**Věta** je pravdivý výrok, který lze odvodit pomocí pravidel logiky z axiomů nebo z vět již dokázaných (předcházejících).",
          r"**Lemma:** věta, která se dokazuje, ale slouží spíš jako pomocná věta pro důkaz dalších vět."),
        Q("Definice: logické spojky (všech pět i se značkami)",
          r"logické spojky jsou negace $\neg$, konjunkce $\wedge$, disjunkce $\vee$, implikace $\Rightarrow$ a ekvivalence $\Leftrightarrow$."),
    ]),
    "03-2026-10-15": ("2026-10-15.md", [
        Q("Definice: množina (a jak se značí množiny a jejich prvky)",
          r"souhrn objektů (prvků množiny) chápeme jako **samostatný objekt**, celek. Množiny zadáváme **velkými písmeny**, jejich prvky **malými písmeny**."),
        Q("Jakými dvěma způsoby lze zadat množinu a kdy se hodí který?",
          r"**Výčtem prvků:** $X = \{a_1, a_2, \dots, a_n\}$. Hodí se pro konečné množiny, jejichž prvky nemají žádnou společnou vlastnost.",
          r"**Vlastností:** $\{x \;;\; P(x)\}$. Patří tam všechna $x$, která mají vlastnost $P(x)$."),
        Q("Definice: inkluze X ⊆ Y (zápis pomocí prvků)",
          r"$$X \subseteq Y \;\Longleftrightarrow\; (a \in X \Rightarrow a \in Y)$$"),
        DROP("Co bude vyučující u inkluze chtít zdůvodnit?",
          r"U inkluze množin bude vyučující chtít **zdůvodnit, proč je tam implikace** a ne konjunkce nebo disjunkce. Když sestavím pravdivostní tabulku, uvidím, že výsledná pravdivostní hodnota je jiná"),
        Q("Definice: vlastní podmnožina X ⊂ Y a rozdíl oproti podmnožině X ⊆ Y",
          r"$$X \subset Y \;\Longleftrightarrow\; X \subseteq Y \wedge X \neq Y$$",
          r"**Podmnožina připouští rovnost, vlastní podmnožina rovnost nepřipouští.**"),
        Q("Definice: spočetná množina",
          r"**Spočetná:** taková, kde existuje vzájemné jednoznačné zobrazení mezi touto množinou a množinou přirozených čísel."),
        Q("Definice: rovnost dvou množin A = B",
          r"$$A = B \;\text{ pokud platí }\; A \subseteq B \wedge B \subseteq A$$"),
        Q("Definice: univerzum",
          r"univerzum $U$; každá množina, se kterou pracujeme, je jeho podmnožinou"),
        Q("Definice: disjunktní množiny A, B",
          r"$$A, B \text{ disjunktní} \;\Longleftrightarrow\; A \cap B = \emptyset$$",
          r"Množiny nemají žádný společný prvek."),
        Q("Potenční množina množiny A: co to je a kolik má prvků, když |A| = n?",
          r"množina všech podmnožin množiny $A$",
          r"Počet prvků: je-li $|A| = n$, pak",
          r"$$|\mathrm{Pot}(A)| = 2^n$$"),
        Q("Definice: kartézský součin množin A a B (i co je uspořádaná dvojice)",
          r"nechť $A$ a $B$ jsou dvě množiny. Množinu všech **uspořádaných dvojic**, ve kterých $x$ je prvkem $A$ a $y$ je prvkem $B$, nazýváme **kartézským součinem** množin $A$ a $B$ a označujeme $A \times B$.",
          r"**Uspořádaná dvojice:** taková dvojice, u které záleží na pořadí; zapisuje se $(x, y)$."),
        Q("Definice: relace mezi prvky množin A a B (oba pohledy)",
          r"relací mezi prvky $A$ a prvky $B$ ($A, B$ = množiny) budeme nazývat každou množinu … Dva pohledy:",
          r"**podmnožinu kartézského součinu**,",
          r"**pravidlo**, které u každé uspořádané dvojice $(x, y)$ určí, zda **je či není** v relaci."),
        Q("Relace R na množině A: kdy je reflexivní, symetrická, tranzitivní a antisymetrická? (zápisy)",
          r"**a) Reflexivní:** $\forall x \in A;\ x R x$",
          r"**b) Symetrická:** $\forall x, y \in A;\ x R y \Rightarrow y R x$",
          r"**c) Tranzitivní:** $\forall x, y, z \in A;\ x R y \wedge y R z \Rightarrow x R z$",
          r"**d) Antisymetrická:** $x R y \wedge y R x \Rightarrow x = y$"),
        Q("Definice: relace ekvivalence a relace uspořádání (které vlastnosti mají)",
          r"**Relace ekvivalence:** platí, jestliže je relace zároveň symetrická, reflexivní a tranzitivní. Na stejné množině.",
          r"**Relace uspořádání:** tranzitivní a antisymetrická."),
    ]),
    "04-2026-10-22": ("2026-10-22.md", [
        Q("Definice: disjunktní rozklad množiny A (dvě podmínky)",
          r"**disjunktní rozklad** množiny $A$ je **systém neprázdných podmnožin** množiny $A$",
          r"**a)** sjednocením systému je celá množina $A$:",
          r"**b)** libovolné dvě různé skupiny ze systému jsou **disjunktní**:"),
        Q("Třída ekvivalence jednou větou: co ji tvoří? A jak se obecně značí ekvivalence?",
          r"třídu ekvivalence tvoří spolu vždy ekvivalentní prvky",
          r"**Ekvivalence se značí obecně $\sim$.**"),
        Q("Definice: třída ekvivalence A′ na množině A (tři podmínky)",
          r"$A'$ je **třída ekvivalence** na množině $A$ (a $A'$ je podmnožina $A$), jestliže platí:",
          r"$A' \subseteq A$",
          r"$\forall x, y \in A';\ x \sim y$ (každé dva prvky třídy jsou spolu ekvivalentní)",
          r"$x \in A' \wedge x \sim y \Rightarrow y \in A'$ (co je ekvivalentní s prvkem třídy, patří do třídy)"),
        DROP("Co nám říká ekvivalence o prvku?",
          r"Ta ekvivalence nám říká, **jestli daný prvek patří, nebo nepatří do určité skupiny**."),
        Q("Definice: podílová množina (a její značení)",
          r"množina všech tříd rozkladu se nazývá **podílová množina** množiny $A$ a značí se $A/\sim$."),
        Q("Definice: zobrazení množiny M do množiny P",
          r"**předpis** $f$, který přiřazuje každému prvku $x$ z neprázdné množiny $M$ **právě jeden** prvek $y$ z množiny $P$, se nazývá **zobrazení množiny $M$ do množiny $P$**."),
        Q("Definice: vzor a obraz prvku u zobrazení",
          r"$x$ se nazývá **vzor** prvku $y$, $y$ se nazývá **obraz** prvku $x$"),
        Q("Zkouška, zda je relace zobrazením: podmínka zápisem a slovně",
          r"$$(\forall x)(\forall y_1)(\forall y_2)\ (x A y_1 \wedge x A y_2) \Rightarrow y_1 = y_2$$",
          r"má-li $x$ dva obrazy $y_1$ a $y_2$, **musí být stejné**, jinak to zobrazení není."),
        Q("Definice: zobrazení množiny M na množinu P (surjektivní)",
          r"$$D_f = M, \qquad H_f = P$$",
          r"Každé $y \in P$ je obrazem aspoň jednoho $x \in M$ (v $P$ nezbyde prvek bez šipky). Dvě $x$ mohou mít stejný obraz."),
        Q("Definice: prosté zobrazení (injektivní)",
          r"$$D_f = M, \quad H_f \subset P, \quad x_1 \neq x_2 \Rightarrow f(x_1) \neq f(x_2)$$",
          r"Různé prvky $M$ mají **různé** obrazy (žádné dvě šipky nekončí ve stejném bodě), ale $P$ se nepokryje celé."),
        Q("Definice: vzájemně jednoznačné (bijektivní) zobrazení",
          r"Prosté **a zároveň** na: každému $x$ právě jedno $y$ a každé $y$ má právě jeden vzor."),
        Q("Věta: kdy existuje inverzní zobrazení f⁻¹ a co pro něj platí?",
          r'jestliže $f$ je **vzájemně jednoznačné zobrazení** („myslím, že bijekce se to jmenuje") z $K$ **na** $L$, pak k němu existuje **právě jedno inverzní zobrazení**, které označíme $f^{-1}$ („$f$ na mínus prvou"). Je to zobrazení z $L$ (na) $K$, pro které platí:',
          r"$$f^{-1}(y) = x \;\Longleftrightarrow\; f(x) = y$$"),
        Q("Definice: složené zobrazení f ∘ g (i jak se čte ∘)",
          r'zobrazení $g: K \to L$ a $f: L \to Q$. Značka $\circ$ se čte **„kolečko"**. Složené zobrazení:',
          r"$$f \circ g: K \to Q$$",
          r"$$y = g(x) \qquad z = f(y) \qquad\Longrightarrow\qquad z = f(g(x))$$"),
    ]),
    "04k-kombinatorika": ("2026-10-22-kombinatorika.md", [
        Q("Kombinatorika, definice: základní množina a skupina",
          r"**Základní množina $M$:** každá množina o $n$ prvcích, z níž budeme vybírat prvky do skupin (značeno též $M_n$).",
          r"**Skupina:** skupina tvořená prvky vybranými ze základní množiny $M$, u nichž **nezáleží na pořadí** prvků."),
        Q("Kombinatorika, definice: uspořádaná skupina",
          r"**Uspořádaná skupina:** skupina, ve které **záleží na pořadí** prvků."),
        Q("Kombinatorika, definice: výběr bez opakování a s opakováním",
          r"**Bez opakování:** každý prvek z dané základní množiny je vybrán **pouze jednou**.",
          r"**S opakováním:** skupiny, v nichž je možno **každý prvek z množiny $M$ vybrat vícekrát**."),
        DROP("Co bude v písemce z kombinatoriky hlavní?",
          r"v písemce bude hlavní **poznat, který typ použít** (kombinace/variace, s opakováním/bez)."),
        Q("Faktoriál: rozpis n! přes (n − k)!, který budeme později velice potřebovat (k ≤ n)",
          r"$$n! = n \cdot (n-1) \cdot (n-2) \cdots (n-k+1) \cdot (n-k)! \,, \qquad k \le n$$"),
        Q("Definice: kombinační číslo (n nad k)",
          r"$$\binom{n}{k} = \frac{n!}{(n-k)!\,k!} \,, \qquad n, k \in \mathbb{N},\quad 0 \le k \le n$$"),
        Q("Symetrie kombinačních čísel: vzorec",
          r"$$\binom{n}{k} = \binom{n}{n-k}$$"),
        Q("Které tři vlastnosti kombinačních čísel máš umět dokázat?",
          r"$\dbinom{n}{0} = \dbinom{n}{n} = 1$",
          r"$\dbinom{n}{1} = n$",
          r"Symetrie $\dbinom{n}{k} = \dbinom{n}{n-k}$"),
        Q("Pascalovo pravidlo pro kombinační čísla (domácí úkol): vzorec",
          r"$$\binom{n}{k} + \binom{n}{k+1} = \binom{n+1}{k+1}\,, \qquad k < n$$"),
    ]),
    "05-2026-10-29": ("2026-10-29.md", [
        Q("Definice a vzorec: variace bez opakování k-té třídy z n prvků",
          r"variace bez opakování $k$-té třídy z $n$ prvků nazýváme každou $k$-tou uspořádanou $n$-prvkovou množinu. $M$ je základní množina s $n$ prvky.",
          r"$$V_k(n) = \frac{n!}{(n-k)!}, \qquad 0 \le k \le n;\ n, k \in \mathbb{N}$$"),
        Q("Vzorec: počet variací s opakováním k-té třídy z n prvků",
          r"$$V'_k(n) = n^k; \qquad k, n \in \mathbb{N}$$"),
        Q("Definice a vzorec: permutace bez opakování z n prvků (a vztah k variaci)",
          r"permutací bez opakování z $n$ prvků nazýváme každé uspořádané $n$-prvkové množiny $M$ …",
          r"$$P(n) = n! \qquad\qquad \boxed{0! = 1}$$",
          r"Permutace je variace, ve které $k = n$, tedy $V_n(n) = P(n)$"),
        Q("Vzorec: počet permutací s opakováním",
          r"$$P'_{k_1, k_2, \dots, k_n}(k) = \frac{k!}{k_1! \cdot k_2! \cdots k_n!}$$"),
        Q("Permutace s opakováním: proč se ve vzorci dělí faktoriály počtů opakování?",
          r"používá se tady klasická permutace, kde máme skupinky stejných prvků. Když se stejné prvky permutují, nic to nedá; permutace stejných prvků nemá smysl, tak o to musíme výsledek zmenšit."),
        Q("Definice a vzorec: kombinace bez opakování k-té třídy z n prvků",
          r"kombinace bez opakování $k$-té třídy z $n$ prvků nazýváme každou $k$-prvkovou podmnožinu základní množiny $M$, v níž **nezáleží na pořadí** prvků.",
          r"$$C_k(n) = \binom{n}{k} = \frac{n!}{(n-k)!\,k!} \qquad\qquad C_2(3) = \binom{3}{2} = 3$$"),
        DROP("Na co si dát pozor, až dostaneš příklad na kombinace?",
          r"abychom správně rozhodli, co použijeme, a omylem nepoužili variace místo kombinací."),
        Q("Definice a vzorec: kombinace s opakováním k-té třídy z n prvků",
          r"kombinace s opakováním $k$-té třídy z $n$ prvků nazýváme **každou** $k$-prvkovou skupinu prvků vybraných z $n$-prvkové základní množiny $M$, v níž se **každý prvek může opakovat až $k$-krát**. **Nezáleží na pořadí prvků.**",
          r"$$C'_k(n) = \binom{n+k-1}{k} \qquad\qquad C'_2(3) = \binom{3+2-1}{2} = \binom{4}{2} = 6$$"),
    ]),
    "05a-konecne-automaty": ("2026-10-29-konečné automaty.md", [
        Q("Definice: konečný automat",
          r"Konečným automatem nazýváme každou uspořádanou pětici",
          r"$$A = (Q,\ \Sigma,\ \delta,\ q_0,\ F)$$",
          r"$\delta : Q \times \Sigma \to Q$, $\delta(q, a) = q'$ pro $q, q' \in Q$, $a \in \Sigma$; dále $q_0 \in Q$ a $F \subseteq Q$."),
        Q("Definice: přechodová funkce konečného automatu (zápis a jak se čte)",
          r"$\delta : Q \times \Sigma \to Q$, čte se „delta je zobrazení z $Q$ krát sigma do $Q$“."),
        Q("Deterministický konečný automat: co musí platit pro přechody?",
          r"u deterministického automatu musíme u každého stavu reagovat na všechny vstupní symboly.",
          r"u deterministického konečného automatu má **každý stav pro každý vstupní symbol právě jeden přechod**: žádný nechybí a žádný není dvakrát."),
        Q("Jakými způsoby se zapisuje konečný automat? (všechny, které vyučující nebude odpouštět)",
          r"1) přechodová funkce, 2) tabulka, 3) stavový diagram, 4) stavový strom. Tyhle věci **nebude odpouštět, musíme je umět!!**"),
        Q("Návrh konečného automatu: čím začít a co doplnit potom?",
          r"při návrhu konečného automatu začít **stavovým diagramem**, až pak doplnit přechodové funkce, tabulku a stavový strom."),
        Q("Konečný automat: jak se v tomto předmětu značí počáteční a koncové stavy?",
          r"Počáteční stav je označený šipkou $\to$, koncové stavy šipkou $\leftarrow$",
          r"Počáteční stav má **vstupní šipku** (zvenku), koncové stavy mají **výstupní šipku**",
          r"Dvojitý kroužek je značení z jiných textů, v tomto předmětu se nepoužívá."),
        Q("Co je hlavním posláním konečného automatu?",
          r"hlavní posláním je rozpoznat libovolnou kombinaci z těch jedniček a nul a rozhodnout, zda je, nebo není rozpoznatelná."),
    ]),
    "06-2026-11-05": ("2026-11-05.md", [
        Q("Kdy je slovo rozpoznáno konečným automatem? (definice, kterou vyučující označil za důležitou)",
          r"Slovo je rozpoznáno konečným automatem, když je celé přečteno a automat je v koncovém stavu."),
        DROP("Co je abeceda Σ?",
          r"$\Sigma$ je libovolná konečná abeceda."),
        Q("Definice: Σ⁺ a Σ* nad abecedou Σ",
          r"$\Sigma^+$ = množina všech konečných **neprázdných** slov nad abecedou $\Sigma$",
          r"$\Sigma^* = \Sigma^+ \cup \{e\}$== (včetně prázdného slova)"),
        Q("Definice: mocnina slova uⁱ (n-násobné zřetězení) a délka slova",
          r"$$u^1 = u,\quad u^2 = uu \qquad u^{i+1} = u^i u \qquad u^0 = e \qquad |u_1 \dots u_n| = n$$"),
        Q("Definice: jazyk nad abecedou Σ",
          r"Jazyk $L$ nad abecedou $\Sigma$ = libovolná **podmnožina** $\Sigma^*$."),
        Q("Definice: zobecněná přechodová funkce δ* (typ a obě pravidla)",
          r"**Zobecněná:** $\delta^* : Q \times \Sigma^* \to Q$, $\delta^*(q, w) = q'$, $w \in \Sigma^*$",
          r"$\delta^*(q, e) = q$ (přečteme prázdné slovo → stejný stav)",
          r"$\delta^*(q, wa) = \delta(\delta^*(q, w), a)$, $q \in Q$, $w \in \Sigma^*$, $a \in \Sigma$"),
        Q("Jazyk L(A) rozpoznávaný konečným automatem A: zápis množinou",
          r"$$L(A) = \{\, w \in \Sigma^* \mid \delta^*(q_0, w) \in F \,\}$$"),
        Q("Kdy konečný automat rozpozná prázdné slovo e?",
          r"Prázdné slovo je rozpoznáno, právě když je počáteční stav koncový ($q_0 \in F$)"),
        Q("Neprázdné slovo w = x₁x₂…xₙ: kdy patří do L(A)? (zápis s existencí stavů)",
          r"$$w = x_1 x_2 \dots x_n \in \Sigma^+, \qquad w \in L(A) \iff \exists\, q_1, \dots, q_{n+1}:\ q_{n+1} \in F,\ q_1 = q_0,\ q_{i+1} = \delta(q_i, x_i)$$"),
    ]),
    "07-2026-11-12": ("2026-11-12-gramatiky.md", [
        Q("Definice: přepisovací systém (a přepisovací pravidlo)",
          r"$$R = (V, P)$$",
          r"Každé přepisovací pravidlo je uspořádaná dvojice $(u, v)$, kde $u, v \in V^*$."),
        Q("Definice: přímý přepis u ⇒ z",
          r"slovo $u$ se **přímo přepíše** na slovo $z$, právě když existují slova $v, w, x, y \in V^*$ taková, že:",
          r"$$u \Rightarrow z \iff \exists\, v, w, x, y \in V^*:\quad u = v\,x\,w,\quad z = v\,y\,w,\quad x \to y \in P$$",
          r"přímé přepsání znamená, že použijeme **jedno** přepisovací pravidlo **jedenkrát**."),
        Q("Definice: přepis (odvození) u ⇒* z",
          r"chceme odvozovat nějaké slovo z nějakého slova tím, že použijeme přepisovací pravidlo několikrát. Tomu říkáme **přepis** (čili přepsání):",
          r"$$u \overset{*}{\Rightarrow} z \iff \exists\, u_1, u_2, \dots, u_n,\ u_i \in V^*:\quad u \Rightarrow u_1 \Rightarrow u_2 \Rightarrow \dots \Rightarrow u_n = z$$"),
        Q("Definice: minimální odvození",
          r"odvození se nazývá **minimální**, jestliže platí:",
          r"$$u_i \neq u_j \quad \forall\, i \neq j$$",
          r"minimální laicky znamená, že se tam dvě slova nebudou opakovat"),
        Q("Lemma o minimálním odvození: znění",
          r"Jestliže $\mathcal{R}$ je přepisovací systém a $u \overset{*}{\Rightarrow} z$ pro $u, z \in V^*$, potom existuje **minimální odvození** slova $z$ ze slova $u$."),
        Q("Jak se při odvozování zapisuje každý krok (co se značí)?",
          r"Musíme si podtrhávat a zapisovat, jaké pravidlo a skupiny používáme: podtrhnout část slova, na kterou se pravidlo použilo, a nad $\Rightarrow$ napsat číslo pravidla."),
        Q("Definice: generativní gramatika",
          r"$$G = (\Pi, \Sigma, S, P)$$",
          r"$\Pi$ je **množina neterminálů** (proměnných), $\Sigma$ je **množina terminálů**. Jsou to dvě **disjunktní konečné abecedy**: $\Pi \cap \Sigma = \emptyset$.",
          r"$S \in \Pi$ je **počáteční symbol**.",
          r"$P$ je konečná množina pravidel $\alpha \to \beta$, kde $\alpha, \beta$ jsou slova z $\Pi \cup \Sigma$ a $\alpha$ obsahuje **aspoň jeden neterminál**."),
        Q("Definice: jazyk generovaný gramatikou L(G)",
          r"**Jazyk generovaný gramatikou** jsou všechna slova v terminální abecedě, která lze odvodit z počátečního symbolu",
          r"$$L(G) = \{ w \in \Sigma^*;\ S \overset{*}{\Rightarrow} w \}$$"),
        Q("Definice: analytická gramatika (čím se liší od generativní)",
          r"$P$ je konečná množina pravidel $\alpha \to \beta$, kde $\alpha, \beta \in (\Pi \cup \Sigma)^*$ a **$\beta$ obsahuje aspoň jeden neterminál**",
          r"Rozdíl oproti generativní gramatice: tam musí neterminál obsahovat **levá** strana $\alpha$, tady **pravá** strana $\beta$."),
        Q("Analytická gramatika: jaký jazyk rozpoznává a jak ji dostaneš z generativní?",
          r"$$L(G) = \{ w \in \Sigma^*;\ w \overset{*}{\Rightarrow} S \}$$",
          r"když v libovolné generativní gramatice $G$ **obrátíme šipky** ve všech pravidlech, dostaneme analytickou gramatiku $G'$ s $L(G) = L(G')$, a stejně tak obráceně."),
        Q("Proč má smysl třídit gramatiky (Chomského rozdělení)?",
          r"Některé jazyky lze generovat gramatikami, které mají speciální tvar pravidel a nevyužívají všech možností obecné definice gramatiky. Má proto smysl třídit gramatiky podle tvaru pravidel."),
        Q("Chomského hierarchie: tvar pravidel gramatiky typu 0 (obecné)",
          r"$$\alpha \to \beta,\qquad \alpha = uXv,\quad X \in \Pi,\quad u, v, \beta \in (\Pi \cup \Sigma)^*$$",
          r"Jediná podmínka: levá strana obsahuje aspoň jeden neterminál."),
        Q("Chomského hierarchie: tvar pravidel gramatiky typu 1 (kontextové) a její výjimka",
          r"$$\alpha X \beta \to \alpha \gamma \beta,\qquad X \in \Pi,\quad \alpha, \beta \in (\Pi \cup \Sigma)^*,\quad \gamma \in (\Pi \cup \Sigma)^+$$",
          r"neterminál se **nesmí přepsat na prázdné slovo**",
          r"Jediná výjimka je pravidlo $S \to e$. Má-li ho gramatika, pak se **$S$ nesmí vyskytovat na pravé straně žádného z pravidel**."),
        Q("Proč se gramatice typu 1 říká kontextová?",
          r"$X$ se přepíše na $\gamma$ jen tehdy, když je obklopeno řetězy $\alpha$ a $\beta$, tedy podle kontextu"),
        Q("Chomského hierarchie: tvar pravidel gramatiky typu 2 (bezkontextové)",
          r"$$X \to \gamma,\qquad X \in \Pi,\quad \gamma \in (\Pi \cup \Sigma)^*$$",
          r"Vlevo je jediný neterminál a přepíše se bez ohledu na okolí"),
        Q("Chomského hierarchie: tvar pravidel gramatiky typu 3 (regulární)",
          r"$$X \to wY \quad \text{nebo} \quad X \to w,\qquad X, Y \in \Pi,\quad w \in \Sigma^*$$",
          r"Na pravé straně je nejvýš jeden neterminál, a to úplně vpravo."),
        Q("Chomského hierarchie tříd jazyků L₀ až L₃: zápis inkluzemi",
          r"$$\mathcal{L}_3 \subseteq \mathcal{L}_2 \subseteq \mathcal{L}_1 \subseteq \mathcal{L}_0$$"),
        Q("Jaký automat rozpoznává jazyky typu 0, 1, 2 a 3?",
          r"typu 0 (rekurzivně spočetné) | Turingův stroj",
          r"kontextové | lineárně omezený Turingův stroj",
          r"bezkontextové | nedeterministický zásobníkový automat",
          r"regulární | konečný automat"),
        Q("Kleeneova věta: znění a které dvě věty spojuje",
          r"věta: každý regulární jazyk je rozpoznatelný konečným automatem; druhá věta: každý jazyk rozpoznatelný konečným automatem je regulární; věta Kleene (spojuje tamty 2 jakoby).",
          r"Libovolný jazyk je **regulární, právě když je rozpoznatelný konečným automatem.**"),
        Q("Důkaz Věty 3.3.1: jak ke konečnému automatu sestrojíš regulární gramatiku?",
          r"$\Pi = Q$: **stavy automatu jsou neterminály**",
          r"$S = q_0$: **počáteční stav je počáteční symbol**",
          r"$$P = \{ q \to a q';\ \delta(q, a) = q',\ q, q' \in Q,\ a \in \Sigma \} \cup \{ q \to e;\ q \in F \}$$",
          r"každému přechodu $\delta(q, a) = q'$ odpovídá pravidlo $q \to aq'$ a každý **koncový stav** se smí přepsat na prázdné slovo."),
    ]),
    "08-2026-11-19": ("2026-11-19-zasobnikove-automaty.md", [
        Q("Definice: zásobníkový automat (složky a typ přechodové funkce δ)",
          r"$$\mathcal{M} = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$$",
          r"$Q$ jsou **stavy**,",
          r"$\Sigma$ jsou **vstupy** (vstupní abeceda),",
          r"$\Gamma$ je **zásobníková abeceda**,",
          r"$\delta$ je **přechodová funkce**:",
          r"$$\delta : Q \times (\Sigma \cup \{e\}) \times \Gamma \to \mathcal{P}(Q \times \Gamma^*)$$"),
        Q("Zásobníkový automat: co je hodnotou přechodové funkce δ?",
          r"$\mathcal{P}$ je potenční množina, tedy hodnota $\delta$ je **množina** dvojic (stav, slovo nad $\Gamma$)."),
        Q("Zásobníkový automat: jak se čte δ(q, a, X) = {(q₁, η₁), …, (qₘ, ηₘ)}?",
          r"je-li automat ve stavu $q$, čte vstupní symbol $a$ a na vrcholu zásobníku je $X \in \Gamma$, pak **může** přejít do stavu $q_i$ a symbol $X$ nahradit slovem $\eta_i \in \Gamma^*$ (pro nějaké $i$, $1 \leq i \leq m$)."),
        Q("Proč je zásobníkový automat obecně nedeterministický?",
          r"Protože možností může být víc (nebo žádná), je zásobníkový automat **obecně nedeterministický**"),
        Q("Definice: e-krok zásobníkového automatu",
          r"je-li automat ve stavu $q$ a nahoře v zásobníku je $X$, přejde do stavu $q_i$ a $X$ nahradí slovem $\eta_i$, **aniž čte vstupní symbol** a posouvá hlavu na vstupní pásce. Vstup zůstává stejný, změní se jen stav a zásobník"),
        Q("Zásobníkový automat: co znamená, když δ nabývá hodnoty ∅?",
          r"$\delta$ může nabývat hodnoty $\emptyset$. Takové hodnoty se v zadání $\delta$ vynechávají a říká se, že pro dané argumenty **$\delta$ není definováno**. **V jistých situacích tedy nemůže automat pokračovat ve výpočtu**"),
        Q("Definice: situace zásobníkového automatu",
          r"**situace** zásobníkového automatu je trojice",
          r"$$(q, w, \eta), \qquad q \in Q,\quad w \in \Sigma^*,\quad \eta \in \Gamma^*$$",
          r"**stav**, ve kterém se automat nachází,",
          r"**úsek vstupního slova**, který má automat ještě projít,",
          r"**obsah zásobníku**."),
        Q("Zásobníkový automat: jak vypadá počáteční situace?",
          r"automat je ve stavu $q_0$, na pásce je celé slovo $w$, které máme zpracovat, a v zásobníku je jen $Z_0$:",
          r"$$(q_0, w, Z_0)$$"),
        Q("Zásobníkový automat: jak se přejde z jedné situace do druhé (bezprostřední přechod)?",
          r"z jedné situace přejdeme do druhé tím, že **jednou použijeme jedno pravidlo** přechodové funkce."),
        Q("Zásobníkový automat: co platí o situaci s prázdným zásobníkem?",
          r"Situace, ve které je **zásobník prázdný**, už k žádné další situaci nevede."),
        Q("Jakými dvěma způsoby může zásobníkový automat přijmout slovo?",
          r"**Přijímání koncovým stavem:** analogicky jako u konečných automatů je slovo přijato zásobníkovým automatem tehdy, jestliže se po zpracování posledního symbolu vstupního slova automat ocitne v některém **koncovém stavu**.",
          r"**Přijímání prázdným zásobníkem:** podobně jako u metody analýzy je slovo přijato zásobníkovým automatem právě tehdy, když v okamžiku, kdy je celé zpracováno, má automat **prázdný zásobník**."),
        Q("Rozpoznávání prázdným zásobníkem: jaká je množina koncových stavů F a proč?",
          r"Navrhujeme-li zásobníkový automat pro rozpoznávání prázdným zásobníkem, je množina $F$ koncových stavů **nepodstatná**, a proto se obvykle klade",
          r"$$F = \emptyset$$"),
        Q("Definice: deterministický zásobníkový automat (dvě podmínky)",
          r"Jestliže $\delta(q, e, Z) \neq \emptyset$, potom $\delta(q, a, Z) = \emptyset$ pro libovolné $a \in \Sigma$ ($q \in Q$, $Z \in \Gamma$).",
          r"Pro libovolné $q \in Q$, $Z \in \Gamma$ a $a \in \Sigma \cup \{e\}$ obsahuje $\delta(q, a, Z)$ **nejvýše jeden prvek** (na pravé straně jen jedna dvojice $(q', \eta)$)."),
        Q("Deterministický zásobníkový automat: jaký nedeterminismus vylučuje jeho první podmínka?",
          r"Podmínka 1 **vylučuje nedeterminismus**, který by se projevil tak, že v určité situaci by bylo možné pokračovat buď $e$-krokem, nebo krokem spojeným se čtením následujícího vstupního symbolu."),
        Q("Deterministický zásobníkový automat a prázdný zásobník: obě tvrzení z konce přednášky (N(M₁) vs. L(M₂) a regulární jazyk)",
          r"Ke každému **deterministickému** zásobníkovému automatu $\mathcal{M}_1$ lze sestrojit zásobníkový automat $\mathcal{M}_2$ takový, že",
          r"$$N(\mathcal{M}_1) = L(\mathcal{M}_2)$$",
          r"Existuje **regulární jazyk** (tedy jazyk rozpoznatelný konečným automatem), který **není rozpoznatelný žádným deterministickým zásobníkovým automatem pomocí prázdného zásobníku**."),
    ]),
    "09-2026-11-26": ("2026-11-26-za-a-bezkontextove-jazyky.md", [
        Q("Věta: zásobníkový automat ke každému bezkontextovému jazyku (znění)",
          r"Ke každému bezkontextovému jazyku $L$ existuje nedeterministický zásobníkový automat $\mathcal{M}$ (s jediným stavem) takový, že $L = N(\mathcal{M})$."),
        Q("Zásobníkový automat sestrojený z bezkontextové gramatiky: zápis M a jeho vlastnosti",
          r"$$\boxed{\mathcal{M} = (\{q\},\ \Sigma,\ \Pi \cup \Sigma,\ \delta,\ q,\ S,\ \emptyset)}$$",
          r"stačí jediný stav",
          r"do zásobníku se píšou neterminály i terminály",
          r"na začátku je v zásobníku počáteční symbol gramatiky",
          r"rozpoznává se prázdným zásobníkem, $F$ je nepodstatná"),
        Q("Zásobníkový automat z bezkontextové gramatiky: instrukce typu 1 (přepsání neterminálu)",
          r"$$\delta(q, e, D) = \{(q, \eta);\ D \to \eta \in P\}\quad \text{pro všechna } D \in \Pi$$",
          r"Je-li na vrcholu zásobníku neterminál $D$, automat ho nahradí pravou stranou **některého** pravidla pro $D$. Pravidel může být víc, proto je automat nedeterministický."),
        Q("Zásobníkový automat z bezkontextové gramatiky: instrukce typu 2 (odebrání terminálu)",
          r"$$\delta(q, a, a) = \{(q, e)\}\quad \text{pro každé } a \in \Sigma$$",
          r"Je-li na vrcholu zásobníku terminál $a$ a na vstupu je také $a$, automat ho přečte a ze zásobníku ho odebere."),
        Q("Zásobníkový automat z bezkontextové gramatiky: jakou derivaci sleduje jeho výpočet?",
          r"Výpočet automatu tak sleduje **levou derivaci** podle gramatiky: typ 1 = jeden krok derivace (přepsání nejlevějšího neterminálu), typ 2 = „odškrtnutí“ už vygenerovaného terminálu proti vstupu."),
    ]),
    "09t-turinguv-stroj": ("2026-11-26-turinguv-stroj.md", [
        Q("Definice: Turingův stroj (a typ jeho přechodové funkce δ)",
          r"$$\mathcal{M} = (Q, \Sigma, \delta, q_0, F)$$",
          r"$$\delta: (Q - F) \times \Sigma \to Q \times \Sigma \times \{-1, +1\}$$"),
        Q("Turingův stroj: co udělá v kroku δ(q, x) = (q′, x′, d)?",
          r"stroj ve stavu $q$ čte políčko se symbolem $x$; **přepíše** ho na $x'$, přejde do stavu $q'$ a posune se o $d$ políček: $+1$ = **doprava**, $-1$ = **doleva**."),
        Q("Musí Turingův stroj přepsat políčko, na kterém stojí?",
          r"Turingův stroj čte **a přepisuje**. Políčko, na kterém stojí, **musí vždy přepsat**; když ho chce nechat stejné, přepíše ho **stejným symbolem** ($x' = x$)."),
        Q("Proč je v definici přechodové funkce Turingova stroje Q − F?",
          r"„V definici 6.1.4 jsme požadovali, aby se při přijetí slova Turingův stroj dostal do koncového stavu. Podle definice 6.1.1 **není z takového stavu další přechod definován**, a výpočet proto **v okamžiku přijetí končí**.“"),
        Q("Definice: konfigurace Turingova stroje (zápis a jakou situaci popisuje)",
          r"$$uqv,\quad u, v \in \Sigma^*,\ q \in Q$$",
          r"na pásce je napsáno slovo $uv$, **ostatní políčka jsou prázdná**,",
          r"stroj je ve vnitřním stavu $q$,",
          r"čtecí hlava je na **prvním (zleva) symbolu slova $v$**."),
        Q("Turingův stroj: jak vypadá počáteční a koncová konfigurace?",
          r"**počáteční** konfigurace | $q_0 w$ | $w \in (\Sigma - \{\Lambda\})^*$",
          r"**koncová** konfigurace | $uqv$ | $u, v \in \Sigma^*$, $q \in F$"),
        Q("Kdy je slovo přijato Turingovým strojem?",
          r"Slovo je přijato Turingovým strojem, jestliže se z **počáteční** konfigurace dostaneme do nějaké **koncové**:",
          r"$$q_0 w \vdash^*_{\mathcal{M}} uqv,\quad q \in F$$"),
        Q("Turingův stroj: konfigurace bezprostředně následující po K = uyqxv (při posunu +1 i −1)",
          r"$$uyqxv \vdash_{\mathcal{M}} uyx'q'v,\quad \text{jestliže } \delta(q, x) = (q', x', +1)$$",
          r"$$uyqxv \vdash_{\mathcal{M}} uq'yx'v,\quad \text{jestliže } \delta(q, x) = (q', x', -1)$$"),
    ]),
    "10-2026-12-03": ("2026-12-03-syntakticka-analyza.md", [
        Q("Definice: Backusova–Naurova forma (BNF)",
          r"Zápis podobný bezkontextové gramatice, blíží se ale spíš zápisu programu.",
          r"$X \to \alpha_1 \mid \alpha_2 \mid \dots \mid \alpha_n$ | $\langle X \rangle := \alpha_1 \mid \alpha_2 \mid \dots \mid \alpha_n$"),
        Q("EBNF: co znamenají zápisy {α}, {α} od n do m a [α]?",
          r"$\{\alpha\}$ | výraz se vyskytuje v **libovolném počtu**",
          r"$\{\alpha\}_n^m$ | výraz se vyskytuje **nejméně $n$×, nejvýše $m$×**",
          r"$[\alpha]$ | výraz se na daném místě **může, ale nemusí** vyskytnout"),
        Q("Analýza shora dolů: z jaké myšlenky vychází a kdy končí?",
          r"Analýza vychází z myšlenky **postupného dopředného odvozování na zásobníku** od počátečního neterminálu $S$. Analyzované slovo se srovnává po terminálních symbolech, které se objeví na zásobníku. Končí se, když už **nezbude nic ke srovnání**, a to ani ve vstupním slově, ani 🤖 v přepisovaných řetězcích na zásobníku."),
        Q("Analýza shora dolů: jak se nazývají kroky, kdy přepisujeme neterminály od S?",
          r"Kroky, kdy přepisujeme od $S$, tj. přepisujeme **neterminály**, se nazývají **EXPANZE**."),
        Q("Syntaktická analýza shora: v čem spočívá? (formulace, kterou chce vyučující slyšet)",
          r"Syntaktická analýza shora spočívá v tom, že **k dané gramatice sestrojíme zásobníkový automat**, který dokáže analyzovat **každé** slovo, které napíšeme, a rozhodnout, jestli ho **rozpozná, nebo nerozpozná**. Když ho rozpozná, je slovo **generovatelné tou gramatikou**."),
        Q("Analýza zdola nahoru: z jaké myšlenky vychází a co se v ní používá místo expanze?",
          r"Vychází z myšlenky **postupného zpětného odvozování**: postupně vkládáme symboly do zásobníku, a když se v zásobníku objeví řetězec, který je **pravou stranou** některého pravidla, provedeme 🤖 zpětné odvození[^graja-zdola] na daný neterminál.",
          r"**Místo expanze se tu používá REDUKCE.**"),
        Q("Analýza zdola nahoru: kdy je slovo přijato?",
          r"**Slovo je přijato**, pokud dojdeme k situaci, že je slovo **celé přečtené** a na zásobníku zbyl **pouze neterminál $S$**."),
        Q("Analýza zdola nahoru: jakou gramatiku bychom využívali?",
          r"Při analýze zdola nahoru bychom využívali **analytickou gramatiku**."),
        Q("Který přístup syntaktické analýzy je efektivnější: shora dolů, nebo zdola nahoru?",
          r"**Nejefektivnější je shora dolů.**",
          r"**Zdola nahoru je méně přehledná a pracnější.**"),
        Q("Co vyjadřují písmena ve zkratkách LL a LR?",
          r"**první** | způsob **čtení** analyzovaného slova | **L** = zleva doprava (left-to-right), **R** = zprava doleva",
          r"**druhé** | typ **derivace**, kterou dostaneme analýzou takových gramatik | **L** = levá derivace, **R** = pravá derivace"),
        Q("Kdy použijeme LL a kdy LR gramatiky?",
          r"Když budeme chtít konstruovat analyzátory (překladače) **ručně**, použijeme přehlednější **LL** gramatiky. Jsou ovšem **slabší**, pokud jde o vyjadřovací schopnosti: **neumí vyjádřit některé jazyky, které LR gramatiky umí**.",
          r"Když budeme chtít použít **hotové automatizované nástroje** (existuje jich mnoho), použijeme spíš **LR** gramatiky. Tyto nástroje umožňují vygenerovat **zcela automaticky analyzátor** pro gramatiku."),
        DROP("V čem je problém modelu analýzy shora dolů?",
          r"Problém je v tom, že **můžeme volit** (u jednoho neterminálu je víc pravidel), a cest výpočtu je tedy víc. Budeme se snažit se toho nějakým způsobem zbavit a zjednodušit to tak, abychom **přesně a jednoznačně věděli, jaké pravidlo máme použít**."),
        Q("Analýza shora dolů: co je klíčovým problémem při studiu jejího modelu?",
          r"Při studiu modelu analýzy shora dolů je **klíčovým problémem rozhodnutí, jaké pravidlo použít**, pokud máme u jednoho neterminálu **více možností, na co jej expandovat**."),
        Q("Speciální typy gramatik pro analýzu shora dolů: jaké mají omezení a proč?",
          r"**Speciální typy gramatik** pro tento typ analýzy proto mají **omezení**, které má především **zabránit vzniku nejednoznačnosti** při použití přepisovacího pravidla u stejného neterminálu."),
    ]),
    "11-2026-12-10": ("2026-12-10-analyza-shora-dolu-a-jednoznacnost.md", [
        Q("Analýza shora dolů: jaká vlastnost pravidel umožní rozhodnout, které pravidlo použít?",
          r"**každé z pravidel pro určitý neterminál začíná různým symbolem**. Nabízí se tedy možnost **rozhodnout se podle toho, jaký symbol v analyzovaném slově následuje**."),
        Q("Definice: kolize (při analýze shora dolů)",
          r"A také vidíme, zda nedochází k přepisu na stejný terminál u dvou různých pravidel, která mají na levé straně stejný neterminál. To je takzvaná **KOLIZE**."),
        Q("Definice: jednoduchá LL(1) gramatika (dvě podmínky)",
          r"Každé pravidlo je ve tvaru $X \to a\alpha \in P$, kde $a \in \Sigma$, $X \in \Pi$, $\alpha \in (\Pi \cup \Sigma)^*$,",
          r"$X \to a\alpha \in P \ \wedge\ X \to b\beta \in P \implies a \neq b$."),
        Q("Co určuje číslo 1 v názvu LL(1)?",
          r"**Číslo 1** (v názvu LL(1) / SLL(1)) určuje **počet symbolů, které musíme dopředu znát v analyzovaném slově**, abychom byli schopni určit, jaké pravidlo použít."),
        Q("K čemu slouží sestavená rozkladová tabulka?",
          r"Máme-li sestavenou tabulku, můžeme pomocí **algoritmu pro syntaktickou analýzu** provést **rozpoznání daného slova**."),
        Q("Algoritmus syntaktické analýzy pro LL(1) gramatiky: co dělá, jakou paměť používá a kolik má operací?",
          r"Tento algoritmus postupně **čte slovo**, používá paměť typu **zásobník** a provádí **4 možné operace**:"),
        Q("Algoritmus syntaktické analýzy pro LL(1) gramatiky: kdy slovo přijme?",
          r"Přečetli jsme celé slovo a zásobník je prázdný, takže **přijímáme prázdným zásobníkem**."),
    ]),
    "12-2026-12-17": ("2026-12-17-syntakticka-analyza-zdola-nahoru.md", [
        Q("Silná LL(k) gramatika: co musí splňovat?",
          r"**Silná LL(k) gramatika** musí splňovat podobná kritéria jako LL(1), ale **pro $k$ symbolů**."),
        Q("Slabá LL(k) gramatika: co potřebuje k analýze navíc?",
          r"**Slabá LL(k) gramatika** potřebuje k analýze víc informací: 🤖 následujících $k$ symbolů samo nestačí, je potřeba znát i **dosavadní průběh analýzy** (co už je na zásobníku)."),
        Q("Na čem je založený model analýzy zdola nahoru?",
          r"Model analýzy je založen na **postupných redukcích řetězců** zpětně podle pravidel gramatiky a na **přesunech symbolů do zásobníku**."),
        Q("Analýza zdola nahoru: jaké má tři typy kroků?",
          r"**Přesun** symbolu vstupního slova na zásobník.",
          r"**Redukce** řetězce na vrcholu zásobníku zpětně podle některého pravidla.",
          r"**Přijetí**, když je přečtené celé slovo a na zásobníku je zpátky jen $S$."),
        Q("Jak se musí kvůli analýze zdola nahoru rozšířit definice zásobníkového automatu?",
          r"v jednom kroku smí přepsat celý řetězec na zásobníku na **jeden** symbol. Proto se tomu říká redukce."),
    ]),
    "12t-teorie-vycislitelnosti": ("2026-12-17-teorie-vycislitelnosti.md", [
        Q("Co zkoumá teorie vyčíslitelnosti?",
          r"Nejde o rychlost výpočtu, ale o to, 🤖 **jestli se problém dá algoritmem vůbec vyřešit** (algoritmická řešitelnost problémů)."),
        Q("Vyčíslitelnost a složitost: na co se která ptá?",
          r"**Vyčíslitelnost:** existuje algoritmus, bez ohledu na to, kolik času nebo paměti potřebujeme.",
          r"**Složitost:** kolik času nebo paměti potřebujeme."),
        Q("Definice: algoritmus",
          r"**Algoritmus** je konečně popsaný, jednoznačný a efektivně proveditelný postup."),
        Q("Definice: rozhodovací problém",
          r"**Rozhodovací problém** má pro každý přípustný vstup správnou odpověď **ano / ne**."),
        Q("Definice: instance problému",
          r"**Instance** je jedno konkrétní zadání problému."),
        Q("Churchova–Turingova teze (zjednodušeně i přesněji)",
          r"každý algoritmus lze realizovat pomocí Turingova stroje.",
          r"**Každou efektivně vyčíslitelnou funkci lze vypočítat Turingovým strojem.**"),
        Q("Definice: rozhodnutelný problém",
          r"**Rozhodnutelný problém:** existuje algoritmus, který pro **každý** přípustný vstup skončí a vrátí správnou odpověď ano / ne."),
        Q("Definice: částečně rozhodnutelný problém",
          r"**Částečně rozhodnutelný problém:** 🤖 **existuje**[^zti-castecne] algoritmus, který skončí s odpovědí ano právě pro kladné instance. Pro záporné instance běží nekonečně."),
        Q("Definice: nerozhodnutelný problém",
          r"**Nerozhodnutelný problém:** neexistuje algoritmus, který by pro 🤖 všechny přípustné vstupy skončil se správnou odpovědí ano / ne."),
        Q("Rekurzivní jazyk: co udělá Turingův stroj se slovem z jazyka a co se slovem mimo něj?",
          r"**rekurzivní** | přijme a skončí | zamítne a skončí"),
        Q("Rekurzivně spočetný jazyk: co udělá Turingův stroj se slovem z jazyka a co se slovem mimo něj?",
          r"**rekurzivně spočetný** | přijme a skončí | nepřijme a 🤖 nemusí skončit"),
        Q("Postova věta",
          r"**Jazyk $L$ je rekurzivní právě tehdy, když $L$ i jeho doplněk $\Sigma^* - L$ jsou rekurzivně spočetné.**"),
        Q("Problém zastavení Turingova stroje: otázka a odpověď",
          r"zastaví se daný Turingův stroj při výpočtu nad daným vstupním slovem $w$?",
          r"neexistuje algoritmus, který by pro **libovolný** Turingův stroj a **libovolné** vstupní slovo $w$ rozhodl, zda se stroj zastaví."),
        Q("Definice: redukce problému",
          r"**Redukce** je algoritmický převod jednoho problému na jiný tak, aby se **nezměnila odpověď** ano / ne."),
        Q("Co říká zápis P ≤ Q a co z něj plyne pro rozhodnutelnost P a Q?",
          r"Z hlediska vyčíslitelnosti **není problém $P$ těžší než problém $Q$**.",
          r"$Q$ je rozhodnutelný $\Rightarrow$ $P$ je rozhodnutelný.",
          r"$P$ je nerozhodnutelný $\Rightarrow$ $Q$ je nerozhodnutelný."),
        Q("Postův korespondenční problém (PKP): co je zadané a co se hledá?",
          r"Máme dvě **stejně dlouhé posloupnosti** 🤖 neprázdných slov nad abecedou $\Sigma$:",
          r"$$U = (u_1, \dots, u_n) \qquad V = (v_1, \dots, v_n)$$",
          r"Hledáme **neprázdnou posloupnost indexů** $i_1, \dots, i_k \in \{1, \dots, n\}$ takovou, že zřetězená slova jsou stejná, tedy že platí:",
          r"$$u_{i_1} u_{i_2} \dots u_{i_k} = v_{i_1} v_{i_2} \dots v_{i_k}$$"),
        Q("Co nelze rozhodnout o jazycích dvou libovolných bezkontextových gramatik?",
          r"**nelze rozhodnout, zda mají jejich jazyky neprázdný průnik**"),
        Q("Totální a parciální funkce: jaký je mezi nimi rozdíl?",
          r"**totální** | je definovaná pro **každý** vstup ze zadané vstupní množiny",
          r"**parciální** | pro některé vstupy může být **nedefinovaná**"),
        Q("Definice: rekurzivní funkce",
          r"**Rekurzivní funkce** je funkce na přirozených číslech, jejíž správnou hodnotu lze pro **každý vstup** vypočítat algoritmem v **konečném počtu kroků**. Je to totální vyčíslitelná funkce."),
        Q("Definice: parciálně rekurzivní funkce",
          r"**Parciálně rekurzivní funkce** je funkce, pro kterou existuje algoritmus, který vrací správnou hodnotu pro každý vstup z jejího **definičního oboru** a pro ostatní vstupy **běží nekonečně**."),
        Q("Kompozice (skládání) funkcí: v čem spočívá?",
          r"**Výsledek jedné funkce použijeme jako vstup druhé.**"),
    ]),
}


# „Slovně“ k větě (Učit se i rub kartičky): řádky „Slovně:“ z výpisků (jen ty bez značky AI), klíč = (předpona id, číslo)
WHY = {
    ("02", 1): r"výrok je tvrzení, o kterém lze říct „platí“ nebo „neplatí“, a to jednoznačně.",
    ("02", 2): r"obměna prohodí strany a obě zneguje, obrácení jen prohodí strany. Obměna říká totéž co původní implikace, obrácení ne.",
    ("02", 9): r"formule, která vyjde 1 v každém řádku pravdivostní tabulky.",
    ("02", 10): r"dvě formule se stejnými písmeny mají stejný výsledný sloupec v tabulce.",
    ("04", 2): r'ekvivalence je „být stejného druhu". Třída ekvivalence je skupina **všech** prvků jednoho druhu.',
    ("04", 5): r'$A/{\sim}$ je „seznam skupin", ne seznam prvků. Její prvky jsou samy množiny (třídy).',
    ("04", 6): r"zobrazení je pravidlo, které z každého prvku $M$ pošle **přesně jednu** šipku do $P$. Ne nula, ne dvě.",
    ("04", 12): r'inverzní zobrazení „jde po šipkách zpátky": co $f$ pošle z $x$ do $y$, to $f^{-1}$ pošle z $y$ do $x$. Obor, odkud šipky vycházejí, a obor, kam míří, se prohodí.',
    ("04", 13): r"nejdřív jedno zobrazení, na jeho výsledek druhé.",
    ("04k", 5): r"prvních $k$ činitelů faktoriálu nechám rozepsaných, zbytek zabalím do $(n-k)!$.",
    ("04k", 6): r'$\binom{n}{k}$ (čti „$n$ nad $k$") je počet kombinací $k$-té třídy z $n$ prvků.',
    ("04k", 9): r"součet dvou sousedních kombinačních čísel.",
    ("05a", 1): r"automat má konečně mnoho stavů. Čte vstup znak po znaku a podle aktuálního stavu a přečteného znaku přejde do dalšího stavu.",
    ("06", 1): r"automat čte slovo znak po znaku. Až ho dočte, podívá se, v jakém stavu stojí. Je-li ve $F$, slovo je rozpoznáno (patří do jazyka), jinak ne. Počítá se jen stav po **posledním** znaku.",
    ("06", 4): r"$u^i$ je slovo $u$ napsané $i$-krát za sebou; $u^0$ je prázdné slovo.",
    ("06", 5): r"jazyk je výběr slov z $\Sigma^*$, jakákoli množina. Automat jazyk **rozpoznává**, když přijímá přesně slova z něj, ani víc, ani míň.",
    ("06", 6): r"$\delta$ je **jeden krok** (jeden znak). $\delta^*$ je **celé čtení**: začni ve stavu $q$, přečti všechny znaky slova $w$, výsledek je stav, kde skončíš.",
    ("06", 7): r"$L(A)$ = **všechna slova, která automat $A$ přijme**. U jednoho slova $w$: pusť automat z $q_0$, přečti $w$ a koukni, jestli skončil ve $F$.",
    ("07", 1): r"máme abecedu a seznam pravidel „tohle slovo smíš nahradit tímhle“.",
    ("07", 3): r"řetěz přímých přepisů za sebou.",
    ("07", 8): r"začneme slovem $S$ a přepisujeme, dokud nezůstanou jen terminály. Slovo, ve kterém ještě zbývá neterminál (např. $aBb$), do $L(G)$ nepatří.",
    ("07", 10): r"všechna slova z terminálů, která lze **přepsat na počáteční symbol** $S$",
}


def lecture_text(path):
    """Řádky poznámky a ke každému index, odkud začíná doplněk AI (len = celý řádek je z přednášky, 0 = nic).
    Řádky hned pod řádkem se značkou AI (seznam, tabulka) jsou AI až do prázdného řádku."""
    lines = path.read_text(encoding="utf-8").split("\n")
    cut, skip, block, col, i = [], None, False, None, 0
    while i < len(lines):
        ln = lines[i]
        h = re.match(r"^(#+) ", ln)
        if h and skip is not None and len(h.group(1)) <= skip:
            skip = None
        if ln.startswith(">") and AI.search(ln) and (i == 0 or not lines[i - 1].startswith(">")):
            j = i  # callout od AI: celý blok
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            if re.search(r"(není|nejsou) z přednášky|Sekce není", " ".join(lines[i:j])):
                k = i - 1  # AI dopsala celou sekci: až po další nadpis stejné nebo vyšší úrovně
                while k >= 0 and not re.match(r"^#+ ", lines[k]):
                    k -= 1
                skip = len(re.match(r"^(#+)", lines[k]).group(1)) if k >= 0 else 0
            cut += [0] * (j - i)
            i = j
            continue
        m = AI.search(ln)
        if ln.startswith("|") and m and not block:  # značka v záhlaví tabulky: AI je ten sloupec a další
            col = ln[:m.start()].count("|")
        c = 0 if skip is not None or (block and col is None) else (m.start() if m else len(ln))
        if block and col is not None and ln.startswith("|"):
            c = min(c, sum(len(x) + 1 for x in ln.split("|")[:col]) - 1)
        cut.append(c)
        block = (block or bool(m)) and ln.strip() != ""  # „Příklad (🤖 …): …“ a hned pod tím seznam nebo tabulka
        col = col if block else None
        i += 1
    return lines, cut


def check(part, lines, cut):
    """Úryvek musí začínat v textu z přednášky (před značkou AI na řádku)."""
    for ln, c in zip(lines, cut):
        p = ln.find(part)
        if p >= 0 and p < c:
            return True
    return False


def show(part, keys=False):
    """Úryvek jako text pro `fmt`; keys=True označí tučná (klíčová) slova ⟦…⟧ pro skrývání při učení."""
    s = re.sub(r"\[\^[^\]]+\]", "", part)  # poznámky pod čarou
    s = re.sub(r"\*\*(.+?)\*\*", r"⟦\1⟧" if keys else r"\1", s).replace("**", "").replace("==", "")
    s = re.sub(r"\s\|\s", " · ", s)  # řádek tabulky; |A| v matice (bez mezer z obou stran) zůstane
    s = bg.inline_math(s).strip().strip(" ·")
    return re.sub(r":(⟧?)$", r"\1", re.sub(r" {2,}", " ", s))


def self_check(qs):
    assert len({q["id"] for q in qs}) == len(qs)
    assert len({q["text"].lower() for q in qs}) == len(qs), "dva stejné líce kartiček"
    for q in qs:
        assert q["solution"] and "$" not in q["solution"] and "\\" not in q["solution"], q["id"]
        assert q["learn"].replace("⟦", "").replace("⟧", "") in q["solution"], q["id"]


def main(vault):
    vault = Path(vault)
    qs, errors = [], []
    for stem, (note, items) in VETY.items():
        bank = json.loads((BASE / "banky" / f"{stem}.json").read_text(encoding="utf-8"))
        lines, cut = lecture_text(vault / note)
        date = "{2}. {1}. {0}".format(*[int(x) for x in bank["date"].split("-")])
        prefix = stem.split("-")[0]
        for n, item in enumerate(items, 1):
            if item is None:
                continue
            text, parts = item
            for p in parts:
                if not check(p, lines, cut):
                    errors.append(f"{stem} #{n}: úryvek není v textu z přednášky ({note}): {p[:90]}")
            sol = "\n".join(show(p) for p in parts)
            why = WHY.get((prefix, n))
            if why and not check(why, lines, cut):
                errors.append(f"{stem} #{n}: „lidsky“ není v textu z přednášky ({note}): {why[:90]}")
            sol += f"\n\nZdroj: výpisky z přednášky {date}" + (" (🤖 = doplněno z AI, ne z přednášky)" if "🤖" in sol else "") + "."
            qs.append({"type": "input", "reveal": True, "veta": True, "category": bank["title"],
                       "lecture": bank["lecture"], "text": text, "solution": sol, "learn": "\n".join(show(p, True) for p in parts),
                       **({"why": show(why)} if why else {}), "number": n, "id": f"v{prefix}-{n}"})
    if errors:
        sys.exit("\n".join(errors))
    self_check(qs)
    out = {"title": "Věty a tvrzení: definice a věty z přednášek", "questions": qs}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{OUT.name}: {len(qs)} vět, " + ", ".join(f"{s.split('-')[0]} {sum(map(bool, v[1]))}" for s, v in VETY.items()))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
