#!/usr/bin/env python3
"""Vygeneruje banku režimu „Řekni větu“ do banky/vety/vety.json.

Deklarace využití AI: vytvořeno s pomocí nástroje Claude Opus 5.5 (Anthropic, 2026),
uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (dobrovolně).
Otázky formuloval Claude, odpovědi jsou doslovné úryvky z mých výpisků z přednášek (vault TZI1,
Prednasky/*.md), jen LaTeX se převede na text pro `fmt` a zmizí markdown (** a ==).

Zkoušení: otázka → student řekne větu nahlas vlastními slovy (psaní je volitelné) → „Zobrazit větu“
→ přesná věta z výpisků → Věděl jsem / Nevěděl jsem.
Dvě fáze: nejdřív Učit se (věta celá → skrytá klíčová slova → jen začátek, k tomu „lidsky“),
až pak Zkoušet. Nevěděná věta se vrací do učení. Typ otázky je `input` s `reveal: true` (jako
zadání na rozbor), navíc `veta: true`, `category` (přednáška, podle banky v banky/), `lecture`,
`learn` (věta s klíčovými slovy ⟦…⟧ = tučná slova z výpisků) a volitelně `why` (WHY níže). Id `v<stem>-N`, číslování po přednáškách,
pořadí = pořadí ve výpiscích. Nová věta k přednášce se přidá na konec její skupiny, ať id
(klíče uloženého postupu) zůstanou.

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
bg.SYM.update({"Longleftrightarrow": "⇔", "Longrightarrow": "⇒", "big": "", "Big": ""})
BASE = Path(__file__).parent
OUT = BASE / "banky" / "vety" / "vety.json"
AI = re.compile(r"🤖|[Dd]oplněno z Claude")


def Q(text, *parts):
    return (text, parts)


# stem banky → (poznámka ve vaultu, [(otázka, úryvky)])
VETY = {
    "01-2026-10-01": ("2026-10-01.md", [
        Q("K čemu slouží matematický zápis?",
          r"Matematický zápis umožňuje pojmy formulovat **stručně a jednoznačně**."),
        Q("Co je číselná soustava?",
          r"**Číselná soustava** je způsob reprezentace čísel. Čísla dané soustavy se tvoří z uspořádaných souborů znaků, které se nazývají **číslice**."),
        Q("Čím je charakterizovaná poziční soustava a co udává její základ?",
          r"Je charakterizovaná číslem $Z$ (**základ** soustavy), $Z > 1$.",
          r"Základ udává **max. počet číslic**, které jsou v soustavě k dispozici."),
        Q("Jak obecně zapíšeš číslo a v poziční soustavě o základu Z?",
          r"$$a = a_n \cdot Z^n + a_{n-1} \cdot Z^{n-1} + \dots + a_1 \cdot Z^1 + a_0 \cdot Z^0$$",
          r"**Slovně:** každá číslice se vynásobí základem umocněným na pořadí své pozice (zprava od nuly) a vše se sečte."),
        Q("Jaká je mocnina základu u prvního (nejvyššího) řádu?",
          r"Mocnina základu u prvního (nejvyššího) řádu je rovna **počtu číslic minus 1**."),
        Q("Co je nepoziční soustava? Uveď příklad.",
          r"Není charakterizovaná kladným číslem (základem). Příklad: **římská soustava** — I, II, III, IV, V, VI, …"),
        Q("Jak převedeš číslo z desítkové do dvojkové soustavy opakovaným dělením?",
          r"Dělím celočíselně 2, zapisuji zbytky, čtu je **zdola nahoru**"),
        Q("Jak převedeš dvojkové číslo do šestnáctkové soustavy?",
          r"Dvojkové číslo rozdělím **zprava po čtveřicích** bitů (váhy $8\ 4\ 2\ 1$), každou čtveřici převedu na jednu hex číslici"),
    ]),
    "02-2026-10-08": ("2026-10-08.md", [
        Q("Co je výrok?",
          r"**Výrokem** nazýváme větu určitého jazyka, které je možno přiřadit **právě jednu** z pravdivostních hodnot:",
          r"**pravdivá** (platná) $= 1$",
          r"**nepravdivá** (neplatná) $= 0$"),
        Q("Co je obměna a co obrácení implikace x ⇒ y?",
          r"Výrok $\neg y \Rightarrow \neg x$ se nazývá **obměna** implikace $x \Rightarrow y$.",
          r"Implikace $y \Rightarrow x$ se nazývá **obrácení** implikace $x \Rightarrow y$. Obě implikace **nemusí mít stejnou pravdivostní hodnotu** (pozor, na rozdíl od obměny)."),
        Q("Co platí o pravdivostní hodnotě implikace a její obměny?",
          r"**Implikace a její obměna mají stejnou pravdivostní hodnotu:**",
          r"$$x \Rightarrow y \;\equiv\; \neg y \Rightarrow \neg x$$",
          r"Obrácená implikace ne."),
        Q("Na čem stojí přímý důkaz implikace x ⇒ y?",
          r"Přímý důkaz: řetěz implikací",
          r"$$x \Rightarrow y_1,\quad y_1 \Rightarrow y_2,\quad \dots,\quad y_n \Rightarrow y$$"),
        Q("V čem spočívá nepřímý důkaz?",
          r"Místo $x \Rightarrow y$ dokážeme **obměnu** $\neg y \Rightarrow \neg x$. Stejnou pravdivostní hodnotu mají (viz výše), takže stačí dokázat jednu z nich."),
        Q("Jak se zapisuje důkaz sporem?",
          r"$$(x \wedge \neg y) \Rightarrow Z,\quad Z \text{ je nepravda}$$"),
        Q("Co musíš dokázat, když dokazuješ ekvivalenci x ⇔ y?",
          r"Pokud dokazujeme $x \Leftrightarrow y$, musíme dokázat **obě implikace**:",
          r"$$(x \Leftrightarrow y) \;\Leftrightarrow\; (x \Rightarrow y) \wedge (y \Rightarrow x)$$"),
        Q("Co je výroková formule?",
          r"**Výroková formule** je zápis sestavený z **písmen, logických spojek a závorek**, takový, že když za písmena dosadíme výroky, stane se z něj **výrok**."),
        Q("Co je tautologie?",
          r"**Tautologie** je výroková formule, která má tu vlastnost, že když za písmena dosadíme výroky **jakýchkoliv pravdivostních hodnot**, dostaneme **vždy pravdivý** výrok."),
        Q("Kdy jsou dvě výrokové formule ekvivalentní?",
          r"**Dvě výrokové formule** se nazývají **ekvivalentní**, jestliže obsahují **stejná písmena** a jestliže po dosazení výroků jakýchkoliv pravdivostních hodnot za tato písmena jsou z obou formulí **vždy výroky stejných pravdivostních hodnot**."),
        Q("Co je výroková forma?",
          r"**Výroková forma** je věta určitého jazyka, která obsahuje **proměnnou** (nebo několik proměnných). Značíme $V(x)$, $V(x, y)$. Výroková forma musí obsahovat proměnnou."),
        Q("Co je definiční obor výrokové formy?",
          r"**definiční obor** výrokové formy $V$ je množina $D$ taková, že pro každé $c \in D$ je $V(c)$ **výrok**."),
        Q("Co se stane s kvantifikátorem při negaci?",
          r"Při negaci se kvantifikátor **mění**: $\forall \to \exists$ a $\exists \to \forall$, a **negace se přesune dovnitř** k formě $V(x)$."),
        Q("Co jsou axiomy a primitivní pojmy?",
          r"**Axiomy:** na začátku máme axiomy. Předpokládáme, že platí (nedokazují se).",
          r"**Primitivní pojmy:** v axiomech se vyskytují primitivní pojmy (např. bod, přímka, čas, hmotnost). Ty **nedefinujeme**, protože jsou výchozí; proto jsou v axiomech."),
        Q("Co je věta a co lemma?",
          r"**Věta** je pravdivý výrok, který lze odvodit pomocí pravidel logiky z axiomů nebo z vět již dokázaných (předcházejících).",
          r"**Lemma:** věta, která se dokazuje, ale slouží spíš jako pomocná věta pro důkaz dalších vět."),
    ]),
    "03-2026-10-15": ("2026-10-15.md", [
        Q("Co je množina?",
          r"souhrn objektů (prvků množiny) chápeme jako **samostatný objekt**, celek. Množiny zadáváme **velkými písmeny**, jejich prvky **malými písmeny**."),
        Q("Jakými dvěma způsoby lze zadat množinu?",
          r"**Výčtem prvků:** $X = \{a_1, a_2, \dots, a_n\}$. Hodí se pro konečné množiny, jejichž prvky nemají žádnou společnou vlastnost.",
          r"**Vlastností:** $\{x \;;\; P(x)\}$. Patří tam všechna $x$, která mají vlastnost $P(x)$."),
        Q("Jak je definovaná inkluze X ⊆ Y?",
          r"$$X \subseteq Y \;\Longleftrightarrow\; (a \in X \Rightarrow a \in Y)$$"),
        Q("Co bude vyučující u inkluze chtít zdůvodnit?",
          r"U inkluze množin bude vyučující chtít **zdůvodnit, proč je tam implikace** a ne konjunkce nebo disjunkce. Když sestavím pravdivostní tabulku, uvidím, že výsledná pravdivostní hodnota je jiná"),
        Q("Jak se liší podmnožina a vlastní podmnožina?",
          r"$$X \subset Y \;\Longleftrightarrow\; X \subseteq Y \wedge X \neq Y$$",
          r"**Podmnožina připouští rovnost, vlastní podmnožina rovnost nepřipouští.**"),
        Q("Která množina je spočetná?",
          r"**Spočetná:** taková, kde existuje vzájemné jednoznačné zobrazení mezi touto množinou a množinou přirozených čísel."),
        Q("Kdy se dvě množiny rovnají?",
          r"$$A = B \;\text{ pokud platí }\; A \subseteq B \wedge B \subseteq A$$"),
        Q("Co je univerzum?",
          r"univerzum $U$; každá množina, se kterou pracujeme, je jeho podmnožinou"),
        Q("Kdy jsou dvě množiny disjunktní?",
          r"$$A, B \text{ disjunktní} \;\Longleftrightarrow\; A \cap B = \emptyset$$",
          r"Množiny nemají žádný společný prvek."),
        Q("Co je potenční množina a kolik má prvků?",
          r"množina všech podmnožin množiny $A$",
          r"Počet prvků: je-li $|A| = n$, pak",
          r"$$|\mathrm{Pot}(A)| = 2^n$$"),
        Q("Co je kartézský součin A × B?",
          r"nechť $A$ a $B$ jsou dvě množiny. Množinu všech **uspořádaných dvojic**, ve kterých $x$ je prvkem $A$ a $y$ je prvkem $B$, nazýváme **kartézským součinem** množin $A$ a $B$ a označujeme $A \times B$.",
          r"**Uspořádaná dvojice:** taková dvojice, u které záleží na pořadí; zapisuje se $(x, y)$."),
        Q("Co je relace mezi prvky A a prvky B? Uveď oba pohledy.",
          r"relací mezi prvky $A$ a prvky $B$ ($A, B$ = množiny) budeme nazývat každou množinu … Dva pohledy:",
          r"**podmnožinu kartézského součinu**,",
          r"**pravidlo**, které u každé uspořádané dvojice $(x, y)$ určí, zda **je či není** v relaci."),
        Q("Kdy je relace R na množině A reflexivní, symetrická, tranzitivní a antisymetrická?",
          r"**a) Reflexivní:** $\forall x \in A;\ x R x$",
          r"**b) Symetrická:** $\forall x, y \in A;\ x R y \Rightarrow y R x$",
          r"**c) Tranzitivní:** $\forall x, y, z \in A;\ x R y \wedge y R z \Rightarrow x R z$",
          r"**d) Antisymetrická:** $x R y \wedge y R x \Rightarrow x = y$"),
        Q("Co je relace ekvivalence a co relace uspořádání?",
          r"**Relace ekvivalence:** platí, jestliže je relace zároveň symetrická, reflexivní a tranzitivní. Na stejné množině.",
          r"**Relace uspořádání:** tranzitivní a antisymetrická."),
    ]),
    "04-2026-10-22": ("2026-10-22.md", [
        Q("Co je disjunktní rozklad množiny A?",
          r"**disjunktní rozklad** množiny $A$ je **systém neprázdných podmnožin** množiny $A$",
          r"**a)** sjednocením systému je celá množina $A$:",
          r"**b)** libovolné dvě různé skupiny ze systému jsou **disjunktní**:"),
        Q("Co tvoří třídu ekvivalence a jak se značí ekvivalence?",
          r"třídu ekvivalence tvoří spolu vždy ekvivalentní prvky",
          r"**Ekvivalence se značí obecně $\sim$.**"),
        Q("Kdy je A′ třída ekvivalence na množině A?",
          r"$A'$ je **třída ekvivalence** na množině $A$ (a $A'$ je podmnožina $A$), jestliže platí:",
          r"$A' \subseteq A$",
          r"$\forall x, y \in A';\ x \sim y$ (každé dva prvky třídy jsou spolu ekvivalentní)",
          r"$x \in A' \wedge x \sim y \Rightarrow y \in A'$ (co je ekvivalentní s prvkem třídy, patří do třídy)"),
        Q("Co nám říká ekvivalence o prvku?",
          r"Ta ekvivalence nám říká, **jestli daný prvek patří, nebo nepatří do určité skupiny**."),
        Q("Co je podílová množina?",
          r"množina všech tříd rozkladu se nazývá **podílová množina** množiny $A$ a značí se $A/\sim$."),
        Q("Co je zobrazení množiny M do množiny P?",
          r"**předpis** $f$, který přiřazuje každému prvku $x$ z neprázdné množiny $M$ **právě jeden** prvek $y$ z množiny $P$, se nazývá **zobrazení množiny $M$ do množiny $P$**."),
        Q("Co je vzor a co obraz?",
          r"$x$ se nazývá **vzor** prvku $y$, $y$ se nazývá **obraz** prvku $x$"),
        Q("Jak uděláš zkoušku, jestli je relace zobrazením?",
          r"$$(\forall x)(\forall y_1)(\forall y_2)\ (x A y_1 \wedge x A y_2) \Rightarrow y_1 = y_2$$",
          r"má-li $x$ dva obrazy $y_1$ a $y_2$, **musí být stejné**, jinak to zobrazení není."),
        Q("Co je zobrazení na množinu P (surjektivní)?",
          r"$$D_f = M, \qquad H_f = P$$",
          r"Každé $y \in P$ je obrazem aspoň jednoho $x \in M$ (v $P$ nezbyde prvek bez šipky). Dvě $x$ mohou mít stejný obraz."),
        Q("Co je prosté zobrazení?",
          r"$$D_f = M, \quad H_f \subset P, \quad x_1 \neq x_2 \Rightarrow f(x_1) \neq f(x_2)$$",
          r"Různé prvky $M$ mají **různé** obrazy (žádné dvě šipky nekončí ve stejném bodě), ale $P$ se nepokryje celé."),
        Q("Co je vzájemně jednoznačné (bijektivní) zobrazení?",
          r"Prosté **a zároveň** na: každému $x$ právě jedno $y$ a každé $y$ má právě jeden vzor."),
        Q("Kdy existuje inverzní zobrazení a co pro něj platí?",
          r'jestliže $f$ je **vzájemně jednoznačné zobrazení** („myslím, že bijekce se to jmenuje") z $K$ **na** $L$, pak k němu existuje **právě jedno inverzní zobrazení**, které označíme $f^{-1}$ („$f$ na mínus prvou"). Je to zobrazení z $L$ (na) $K$, pro které platí:',
          r"$$f^{-1}(y) = x \;\Longleftrightarrow\; f(x) = y$$"),
        Q("Co je složené zobrazení f ∘ g?",
          r'zobrazení $g: K \to L$ a $f: L \to Q$. Značka $\circ$ se čte **„kolečko"**. Složené zobrazení:',
          r"$$f \circ g: K \to Q$$",
          r"$$y = g(x) \qquad z = f(y) \qquad\Longrightarrow\qquad z = f(g(x))$$"),
    ]),
    "04k-kombinatorika": ("2026-10-22-kombinatorika.md", [
        Q("Co je základní množina a co skupina?",
          r"**Základní množina $M$:** každá množina o $n$ prvcích, z níž budeme vybírat prvky do skupin (značeno též $M_n$).",
          r"**Skupina:** skupina tvořená prvky vybranými ze základní množiny $M$, u nichž **nezáleží na pořadí** prvků."),
        Q("Co je uspořádaná skupina?",
          r"**Uspořádaná skupina:** skupina, ve které **záleží na pořadí** prvků."),
        Q("Co znamená výběr bez opakování a s opakováním?",
          r"**Bez opakování:** každý prvek z dané základní množiny je vybrán **pouze jednou**.",
          r"**S opakováním:** skupiny, v nichž je možno **každý prvek z množiny $M$ vybrat vícekrát**."),
        Q("Co bude v písemce z kombinatoriky hlavní?",
          r"v písemce bude hlavní **poznat, který typ použít** (kombinace/variace, s opakováním/bez)."),
        Q("Jaký vzorec pro faktoriál budeme později velice potřebovat?",
          r"$$n! = n \cdot (n-1) \cdot (n-2) \cdots (n-k+1) \cdot (n-k)! \,, \qquad k \le n$$"),
        Q("Jak je definované kombinační číslo?",
          r"$$\binom{n}{k} = \frac{n!}{(n-k)!\,k!} \,, \qquad n, k \in \mathbb{N},\quad 0 \le k \le n$$"),
        Q("Jakou symetrii mají kombinační čísla?",
          r"$$\binom{n}{k} = \binom{n}{n-k}$$"),
        Q("Které tři vlastnosti kombinačních čísel máš umět dokázat?",
          r"$\dbinom{n}{0} = \dbinom{n}{n} = 1$",
          r"$\dbinom{n}{1} = n$",
          r"Symetrie $\dbinom{n}{k} = \dbinom{n}{n-k}$"),
        Q("Co se mělo dokázat v pravém domácím úkolu (Pascalovo pravidlo)?",
          r"$$\binom{n}{k} + \binom{n}{k+1} = \binom{n+1}{k+1}\,, \qquad k < n$$"),
    ]),
    "05-2026-10-29": ("2026-10-29.md", [
        Q("Co je variace bez opakování a kolik jich je?",
          r"variace bez opakování $k$-té třídy z $n$ prvků nazýváme každou $k$-tou uspořádanou $n$-prvkovou množinu. $M$ je základní množina s $n$ prvky.",
          r"$$V_k(n) = \frac{n!}{(n-k)!}, \qquad 0 \le k \le n;\ n, k \in \mathbb{N}$$"),
        Q("Kolik je variací s opakováním?",
          r"$$V'_k(n) = n^k; \qquad k, n \in \mathbb{N}$$"),
        Q("Co je permutace bez opakování a jak souvisí s variací?",
          r"permutací bez opakování z $n$ prvků nazýváme každé uspořádané $n$-prvkové množiny $M$ …",
          r"$$P(n) = n! \qquad\qquad \boxed{0! = 1}$$",
          r"Permutace je variace, ve které $k = n$, tedy $V_n(n) = P(n)$"),
        Q("Kolik je permutací s opakováním?",
          r"$$P'_{k_1, k_2, \dots, k_n}(k) = \frac{k!}{k_1! \cdot k_2! \cdots k_n!}$$"),
        Q("Proč se u permutací s opakováním dělí faktoriály opakování?",
          r"používá se tady klasická permutace, kde máme skupinky stejných prvků. Když se stejné prvky permutují, nic to nedá; permutace stejných prvků nemá smysl, tak o to musíme výsledek zmenšit."),
        Q("Co je kombinace bez opakování?",
          r"kombinace bez opakování $k$-té třídy z $n$ prvků nazýváme každou $k$-prvkovou podmnožinu základní množiny $M$, v níž **nezáleží na pořadí** prvků.",
          r"$$C_k(n) = \binom{n}{k} = \frac{n!}{(n-k)!\,k!} \qquad\qquad C_2(3) = \binom{3}{2} = 3$$"),
        Q("Na co si dát pozor, až dostaneš příklad na kombinace?",
          r"abychom správně rozhodli, co použijeme, a omylem nepoužili variace místo kombinací."),
        Q("Co je kombinace s opakováním a kolik jich je?",
          r"kombinace s opakováním $k$-té třídy z $n$ prvků nazýváme **každou** $k$-prvkovou skupinu prvků vybraných z $n$-prvkové základní množiny $M$, v níž se **každý prvek může opakovat až $k$-krát**. **Nezáleží na pořadí prvků.**",
          r"$$C'_k(n) = \binom{n+k-1}{k} \qquad\qquad C'_2(3) = \binom{3+2-1}{2} = \binom{4}{2} = 6$$"),
    ]),
    "05a-konecne-automaty": ("2026-10-29-konečné automaty.md", [
        Q("Co je konečný automat?",
          r"Konečným automatem nazýváme každou uspořádanou pětici",
          r"$$A = (Q,\ \Sigma,\ \delta,\ q_0,\ F)$$",
          r"$\delta : Q \times \Sigma \to Q$, $\delta(q, a) = q'$ pro $q, q' \in Q$, $a \in \Sigma$; dále $q_0 \in Q$ a $F \subseteq Q$."),
        Q("Co je přechodová funkce konečného automatu a jak se čte?",
          r"$\delta : Q \times \Sigma \to Q$, čte se „delta je zobrazení z $Q$ krát sigma do $Q$“."),
        Q("Co platí u deterministického konečného automatu?",
          r"u deterministického automatu musíme u každého stavu reagovat na všechny vstupní symboly.",
          r"u deterministického konečného automatu má **každý stav pro každý vstupní symbol právě jeden přechod**: žádný nechybí a žádný není dvakrát."),
        Q("Jakými čtyřmi způsoby se zapisuje konečný automat?",
          r"1) přechodová funkce, 2) tabulka, 3) stavový diagram, 4) stavový strom. Tyhle věci **nebude odpouštět, musíme je umět!!**"),
        Q("Čím začít při návrhu konečného automatu?",
          r"při návrhu konečného automatu začít **stavovým diagramem**, až pak doplnit přechodové funkce, tabulku a stavový strom."),
        Q("Jak se značí počáteční a koncové stavy?",
          r"Počáteční stav je označený šipkou $\to$, koncové stavy šipkou $\leftarrow$",
          r"Počáteční stav má **vstupní šipku** (zvenku), koncové stavy mají **výstupní šipku**",
          r"Dvojitý kroužek je značení z jiných textů, v tomto předmětu se nepoužívá."),
        Q("Co je hlavním posláním konečného automatu?",
          r"hlavní posláním je rozpoznat libovolnou kombinaci z těch jedniček a nul a rozhodnout, zda je, nebo není rozpoznatelná."),
    ]),
    "06-2026-11-05": ("2026-11-05.md", [
        Q("Kdy je slovo rozpoznáno konečným automatem?",
          r"Slovo je rozpoznáno konečným automatem, když je celé přečteno a automat je v koncovém stavu."),
        Q("Co je abeceda Σ?",
          r"$\Sigma$ je libovolná konečná abeceda."),
        Q("Co je Σ⁺ a co Σ*?",
          r"$\Sigma^+$ = množina všech konečných **neprázdných** slov nad abecedou $\Sigma$",
          r"$\Sigma^* = \Sigma^+ \cup \{e\}$== (včetně prázdného slova)"),
        Q("Jak je definovaná mocnina (n-násobné zřetězení) slova?",
          r"$$u^1 = u,\quad u^2 = uu \qquad u^{i+1} = u^i u \qquad u^0 = e \qquad |u_1 \dots u_n| = n$$"),
        Q("Co je jazyk nad abecedou Σ?",
          r"Jazyk $L$ nad abecedou $\Sigma$ = libovolná **podmnožina** $\Sigma^*$."),
        Q("Co je zobecněná přechodová funkce δ* a jak je definovaná?",
          r"**Zobecněná:** $\delta^* : Q \times \Sigma^* \to Q$, $\delta^*(q, w) = q'$, $w \in \Sigma^*$",
          r"$\delta^*(q, e) = q$ (přečteme prázdné slovo → stejný stav)",
          r"$\delta^*(q, wa) = \delta(\delta^*(q, w), a)$, $q \in Q$, $w \in \Sigma^*$, $a \in \Sigma$"),
        Q("Jak zapíšeš jazyk L(A) rozpoznávaný konečným automatem?",
          r"$$L(A) = \{\, w \in \Sigma^* \mid \delta^*(q_0, w) \in F \,\}$$"),
        Q("Kdy je rozpoznáno prázdné slovo?",
          r"Prázdné slovo je rozpoznáno, právě když je počáteční stav koncový ($q_0 \in F$)"),
    ]),
    "07-2026-11-12": ("2026-11-12-gramatiky.md", [
        Q("Co je přepisovací systém?",
          r"$$R = (V, P)$$",
          r"Každé přepisovací pravidlo je uspořádaná dvojice $(u, v)$, kde $u, v \in V^*$."),
        Q("Co je přímý přepis?",
          r"slovo $u$ se **přímo přepíše** na slovo $z$, právě když existují slova $v, w, x, y \in V^*$ taková, že:",
          r"$$u \Rightarrow z \iff \exists\, v, w, x, y \in V^*:\quad u = v\,x\,w,\quad z = v\,y\,w,\quad x \to y \in P$$",
          r"přímé přepsání znamená, že použijeme **jedno** přepisovací pravidlo **jedenkrát**."),
        Q("Co je přepis (odvození)?",
          r"chceme odvozovat nějaké slovo z nějakého slova tím, že použijeme přepisovací pravidlo několikrát. Tomu říkáme **přepis** (čili přepsání):",
          r"$$u \overset{*}{\Rightarrow} z \iff \exists\, u_1, u_2, \dots, u_n,\ u_i \in V^*:\quad u \Rightarrow u_1 \Rightarrow u_2 \Rightarrow \dots \Rightarrow u_n = z$$"),
        Q("Kdy je odvození minimální?",
          r"odvození se nazývá **minimální**, jestliže platí:",
          r"$$u_i \neq u_j \quad \forall\, i \neq j$$",
          r"minimální laicky znamená, že se tam dvě slova nebudou opakovat"),
        Q("Co říká lemma o minimálním odvození?",
          r"Jestliže $\mathcal{R}$ je přepisovací systém a $u \overset{*}{\Rightarrow} z$ pro $u, z \in V^*$, potom existuje **minimální odvození** slova $z$ ze slova $u$."),
        Q("Jak se odvození zapisuje?",
          r"Musíme si podtrhávat a zapisovat, jaké pravidlo a skupiny používáme: podtrhnout část slova, na kterou se pravidlo použilo, a nad $\Rightarrow$ napsat číslo pravidla."),
        Q("Co je generativní gramatika?",
          r"$$G = (\Pi, \Sigma, S, P)$$",
          r"$\Pi$ je **množina neterminálů** (proměnných), $\Sigma$ je **množina terminálů**. Jsou to dvě **disjunktní konečné abecedy**: $\Pi \cap \Sigma = \emptyset$.",
          r"$S \in \Pi$ je **počáteční symbol**.",
          r"$P$ je konečná množina pravidel $\alpha \to \beta$, kde $\alpha, \beta$ jsou slova z $\Pi \cup \Sigma$ a $\alpha$ obsahuje **aspoň jeden neterminál**."),
        Q("Co je jazyk generovaný gramatikou?",
          r"**Jazyk generovaný gramatikou** jsou všechna slova v terminální abecedě, která lze odvodit z počátečního symbolu",
          r"$$L(G) = \{ w \in \Sigma^*;\ S \overset{*}{\Rightarrow} w \}$$"),
        Q("Čím se analytická gramatika liší od generativní?",
          r"$P$ je konečná množina pravidel $\alpha \to \beta$, kde $\alpha, \beta \in (\Pi \cup \Sigma)^*$ a **$\beta$ obsahuje aspoň jeden neterminál**",
          r"Rozdíl oproti generativní gramatice: tam musí neterminál obsahovat **levá** strana $\alpha$, tady **pravá** strana $\beta$."),
        Q("Jaký jazyk rozpoznává analytická gramatika a jak ji dostaneš z generativní?",
          r"$$L(G) = \{ w \in \Sigma^*;\ w \overset{*}{\Rightarrow} S \}$$",
          r"když v libovolné generativní gramatice $G$ **obrátíme šipky** ve všech pravidlech, dostaneme analytickou gramatiku $G'$ s $L(G) = L(G')$, a stejně tak obráceně."),
        Q("Proč má smysl třídit gramatiky (Chomského rozdělení)?",
          r"Některé jazyky lze generovat gramatikami, které mají speciální tvar pravidel a nevyužívají všech možností obecné definice gramatiky. Má proto smysl třídit gramatiky podle tvaru pravidel."),
        Q("Jaký tvar pravidel má gramatika typu 0 (obecná)?",
          r"$$\alpha \to \beta,\qquad \alpha = uXv,\quad X \in \Pi,\quad u, v, \beta \in (\Pi \cup \Sigma)^*$$",
          r"Jediná podmínka: levá strana obsahuje aspoň jeden neterminál."),
        Q("Jaký tvar pravidel má gramatika typu 1 (kontextová) a jakou má výjimku?",
          r"$$\alpha X \beta \to \alpha \gamma \beta,\qquad X \in \Pi,\quad \alpha, \beta \in (\Pi \cup \Sigma)^*,\quad \gamma \in (\Pi \cup \Sigma)^+$$",
          r"neterminál se **nesmí přepsat na prázdné slovo**",
          r"Jediná výjimka je pravidlo $S \to e$. Má-li ho gramatika, pak se **$S$ nesmí vyskytovat na pravé straně žádného z pravidel**."),
        Q("Proč se gramatice typu 1 říká kontextová?",
          r"$X$ se přepíše na $\gamma$ jen tehdy, když je obklopeno řetězy $\alpha$ a $\beta$, tedy podle kontextu"),
        Q("Jaký tvar pravidel má gramatika typu 2 (bezkontextová)?",
          r"$$X \to \gamma,\qquad X \in \Pi,\quad \gamma \in (\Pi \cup \Sigma)^*$$",
          r"Vlevo je jediný neterminál a přepíše se bez ohledu na okolí"),
        Q("Jaký tvar pravidel má gramatika typu 3 (regulární)?",
          r"$$X \to wY \quad \text{nebo} \quad X \to w,\qquad X, Y \in \Pi,\quad w \in \Sigma^*$$",
          r"Na pravé straně je nejvýš jeden neterminál, a to úplně vpravo."),
        Q("Jak vypadá hierarchie tříd jazyků podle Chomského?",
          r"$$\mathcal{L}_3 \subseteq \mathcal{L}_2 \subseteq \mathcal{L}_1 \subseteq \mathcal{L}_0$$"),
        Q("Jaký automat rozpoznává jazyky typu 0, 1, 2 a 3?",
          r"typu 0 (rekurzivně spočetné) | Turingův stroj",
          r"kontextové | lineárně omezený Turingův stroj",
          r"bezkontextové | nedeterministický zásobníkový automat",
          r"regulární | konečný automat"),
        Q("Co říká Kleeneova věta a které dvě věty spojuje?",
          r"věta: každý regulární jazyk je rozpoznatelný konečným automatem; druhá věta: každý jazyk rozpoznatelný konečným automatem je regulární; věta Kleene (spojuje tamty 2 jakoby).",
          r"Libovolný jazyk je **regulární, právě když je rozpoznatelný konečným automatem.**"),
        Q("Jak ke konečnému automatu sestrojíš regulární gramatiku (důkaz Věty 3.3.1)?",
          r"$\Pi = Q$: **stavy automatu jsou neterminály**",
          r"$S = q_0$: **počáteční stav je počáteční symbol**",
          r"$$P = \{ q \to a q';\ \delta(q, a) = q',\ q, q' \in Q,\ a \in \Sigma \} \cup \{ q \to e;\ q \in F \}$$",
          r"každému přechodu $\delta(q, a) = q'$ odpovídá pravidlo $q \to aq'$ a každý **koncový stav** se smí přepsat na prázdné slovo."),
    ]),
    "08-2026-11-19": ("2026-11-19-zasobnikove-automaty.md", [
        Q("Co je zásobníkový automat (z čeho se skládá a jak vypadá δ)?",
          r"$$\mathcal{M} = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$$",
          r"$Q$ jsou **stavy**,",
          r"$\Sigma$ jsou **vstupy** (vstupní abeceda),",
          r"$\Gamma$ je **zásobníková abeceda**,",
          r"$\delta$ je **přechodová funkce**:",
          r"$$\delta : Q \times (\Sigma \cup \{e\}) \times \Gamma \to \mathcal{P}(Q \times \Gamma^*)$$"),
        Q("Co je hodnotou přechodové funkce zásobníkového automatu?",
          r"$\mathcal{P}$ je potenční množina, tedy hodnota $\delta$ je **množina** dvojic (stav, slovo nad $\Gamma$)."),
        Q("Jak se čte δ(q, a, X) = {(q₁, η₁), …, (qₘ, ηₘ)}?",
          r"je-li automat ve stavu $q$, čte vstupní symbol $a$ a na vrcholu zásobníku je $X \in \Gamma$, pak **může** přejít do stavu $q_i$ a symbol $X$ nahradit slovem $\eta_i \in \Gamma^*$ (pro nějaké $i$, $1 \leq i \leq m$)."),
        Q("Proč je zásobníkový automat obecně nedeterministický?",
          r"Protože možností může být víc (nebo žádná), je zásobníkový automat **obecně nedeterministický**"),
        Q("Co je e-krok?",
          r"je-li automat ve stavu $q$ a nahoře v zásobníku je $X$, přejde do stavu $q_i$ a $X$ nahradí slovem $\eta_i$, **aniž čte vstupní symbol** a posouvá hlavu na vstupní pásce. Vstup zůstává stejný, změní se jen stav a zásobník"),
        Q("Co znamená, když δ nabývá hodnoty ∅?",
          r"$\delta$ může nabývat hodnoty $\emptyset$. Takové hodnoty se v zadání $\delta$ vynechávají a říká se, že pro dané argumenty **$\delta$ není definováno**. **V jistých situacích tedy nemůže automat pokračovat ve výpočtu**"),
        Q("Co je situace zásobníkového automatu?",
          r"**situace** zásobníkového automatu je trojice",
          r"$$(q, w, \eta), \qquad q \in Q,\quad w \in \Sigma^*,\quad \eta \in \Gamma^*$$",
          r"**stav**, ve kterém se automat nachází,",
          r"**úsek vstupního slova**, který má automat ještě projít,",
          r"**obsah zásobníku**."),
        Q("Jak vypadá počáteční situace?",
          r"automat je ve stavu $q_0$, na pásce je celé slovo $w$, které máme zpracovat, a v zásobníku je jen $Z_0$:",
          r"$$(q_0, w, Z_0)$$"),
        Q("Jak se přejde z jedné situace do druhé (bezprostřední přechod)?",
          r"z jedné situace přejdeme do druhé tím, že **jednou použijeme jedno pravidlo** přechodové funkce."),
        Q("Co platí o situaci s prázdným zásobníkem?",
          r"Situace, ve které je **zásobník prázdný**, už k žádné další situaci nevede."),
        Q("Jakými dvěma způsoby může zásobníkový automat přijmout slovo?",
          r"**Přijímání koncovým stavem:** analogicky jako u konečných automatů je slovo přijato zásobníkovým automatem tehdy, jestliže se po zpracování posledního symbolu vstupního slova automat ocitne v některém **koncovém stavu**.",
          r"**Přijímání prázdným zásobníkem:** podobně jako u metody analýzy je slovo přijato zásobníkovým automatem právě tehdy, když v okamžiku, kdy je celé zpracováno, má automat **prázdný zásobník**."),
        Q("Jaká je množina F u automatu, který rozpoznává prázdným zásobníkem, a proč?",
          r"Navrhujeme-li zásobníkový automat pro rozpoznávání prázdným zásobníkem, je množina $F$ koncových stavů **nepodstatná**, a proto se obvykle klade",
          r"$$F = \emptyset$$"),
        Q("Kdy je zásobníkový automat deterministický?",
          r"Jestliže $\delta(q, e, Z) \neq \emptyset$, potom $\delta(q, a, Z) = \emptyset$ pro libovolné $a \in \Sigma$ ($q \in Q$, $Z \in \Gamma$).",
          r"Pro libovolné $q \in Q$, $Z \in \Gamma$ a $a \in \Sigma \cup \{e\}$ obsahuje $\delta(q, a, Z)$ **nejvýše jeden prvek** (na pravé straně jen jedna dvojice $(q', \eta)$)."),
        Q("Jaký nedeterminismus vylučuje první podmínka deterministického zásobníkového automatu?",
          r"Podmínka 1 **vylučuje nedeterminismus**, který by se projevil tak, že v určité situaci by bylo možné pokračovat buď $e$-krokem, nebo krokem spojeným se čtením následujícího vstupního symbolu."),
        Q("Jaká dvě tvrzení o prázdném zásobníku a koncovém stavu zazněla na konci přednášky?",
          r"Ke každému **deterministickému** zásobníkovému automatu $\mathcal{M}_1$ lze sestrojit zásobníkový automat $\mathcal{M}_2$ takový, že",
          r"$$N(\mathcal{M}_1) = L(\mathcal{M}_2)$$",
          r"Existuje **regulární jazyk** (tedy jazyk rozpoznatelný konečným automatem), který **není rozpoznatelný žádným deterministickým zásobníkovým automatem pomocí prázdného zásobníku**."),
    ]),
    "09-2026-11-26": ("2026-11-26-za-a-bezkontextove-jazyky.md", [
        Q("Co říká věta o zásobníkovém automatu k bezkontextovému jazyku?",
          r"Ke každému bezkontextovému jazyku $L$ existuje nedeterministický zásobníkový automat $\mathcal{M}$ (s jediným stavem) takový, že $L = N(\mathcal{M})$."),
        Q("Jak vypadá zásobníkový automat sestrojený z bezkontextové gramatiky?",
          r"$$\boxed{\mathcal{M} = (\{q\},\ \Sigma,\ \Pi \cup \Sigma,\ \delta,\ q,\ S,\ \emptyset)}$$",
          r"stačí jediný stav",
          r"do zásobníku se píšou neterminály i terminály",
          r"na začátku je v zásobníku počáteční symbol gramatiky",
          r"rozpoznává se prázdným zásobníkem, $F$ je nepodstatná"),
        Q("Jak vypadá instrukce typu 1 (přepsání neterminálu)?",
          r"$$\delta(q, e, D) = \{(q, \eta);\ D \to \eta \in P\}\quad \text{pro všechna } D \in \Pi$$",
          r"Je-li na vrcholu zásobníku neterminál $D$, automat ho nahradí pravou stranou **některého** pravidla pro $D$. Pravidel může být víc, proto je automat nedeterministický."),
        Q("Jak vypadá instrukce typu 2 (odebrání terminálu)?",
          r"$$\delta(q, a, a) = \{(q, e)\}\quad \text{pro každé } a \in \Sigma$$",
          r"Je-li na vrcholu zásobníku terminál $a$ a na vstupu je také $a$, automat ho přečte a ze zásobníku ho odebere."),
        Q("Jakou derivaci sleduje výpočet takového automatu?",
          r"Výpočet automatu tak sleduje **levou derivaci** podle gramatiky: typ 1 = jeden krok derivace (přepsání nejlevějšího neterminálu), typ 2 = „odškrtnutí“ už vygenerovaného terminálu proti vstupu."),
    ]),
    "09t-turinguv-stroj": ("2026-11-26-turinguv-stroj.md", [
        Q("Co je Turingův stroj a jak vypadá jeho přechodová funkce?",
          r"$$\mathcal{M} = (Q, \Sigma, \delta, q_0, F)$$",
          r"$$\delta: (Q - F) \times \Sigma \to Q \times \Sigma \times \{-1, +1\}$$"),
        Q("Co udělá Turingův stroj, když δ(q, x) = (q′, x′, d)?",
          r"stroj ve stavu $q$ čte políčko se symbolem $x$; **přepíše** ho na $x'$, přejde do stavu $q'$ a posune se o $d$ políček: $+1$ = **doprava**, $-1$ = **doleva**."),
        Q("Musí Turingův stroj přepsat políčko, na kterém stojí?",
          r"Turingův stroj čte **a přepisuje**. Políčko, na kterém stojí, **musí vždy přepsat**; když ho chce nechat stejné, přepíše ho **stejným symbolem** ($x' = x$)."),
        Q("Proč je v definici přechodové funkce Turingova stroje Q − F?",
          r"„V definici 6.1.4 jsme požadovali, aby se při přijetí slova Turingův stroj dostal do koncového stavu. Podle definice 6.1.1 **není z takového stavu další přechod definován**, a výpočet proto **v okamžiku přijetí končí**.“"),
        Q("Co je konfigurace Turingova stroje a jakou situaci popisuje?",
          r"$$uqv,\quad u, v \in \Sigma^*,\ q \in Q$$",
          r"na pásce je napsáno slovo $uv$, **ostatní políčka jsou prázdná**,",
          r"stroj je ve vnitřním stavu $q$,",
          r"čtecí hlava je na **prvním (zleva) symbolu slova $v$**."),
        Q("Jak vypadá počáteční a koncová konfigurace?",
          r"**počáteční** konfigurace | $q_0 w$ | $w \in (\Sigma - \{\Lambda\})^*$",
          r"**koncová** konfigurace | $uqv$ | $u, v \in \Sigma^*$, $q \in F$"),
        Q("Kdy je slovo přijato Turingovým strojem?",
          r"Slovo je přijato Turingovým strojem, jestliže se z **počáteční** konfigurace dostaneme do nějaké **koncové**:",
          r"$$q_0 w \vdash^*_{\mathcal{M}} uqv,\quad q \in F$$"),
    ]),
    "10-2026-12-03": ("2026-12-03-syntakticka-analyza.md", [
        Q("Co je Backusova–Naurova forma (BNF)?",
          r"Zápis podobný bezkontextové gramatice, blíží se ale spíš zápisu programu.",
          r"$X \to \alpha_1 \mid \alpha_2 \mid \dots \mid \alpha_n$ | $\langle X \rangle := \alpha_1 \mid \alpha_2 \mid \dots \mid \alpha_n$"),
        Q("Co znamenají v EBNF zápisy {α}, {α} od n do m a [α]?",
          r"$\{\alpha\}$ | výraz se vyskytuje v **libovolném počtu**",
          r"$\{\alpha\}_n^m$ | výraz se vyskytuje **nejméně $n$×, nejvýše $m$×**",
          r"$[\alpha]$ | výraz se na daném místě **může, ale nemusí** vyskytnout"),
        Q("Z jaké myšlenky vychází analýza shora dolů?",
          r"Analýza vychází z myšlenky **postupného dopředného odvozování na zásobníku** od počátečního neterminálu $S$. Analyzované slovo se srovnává po terminálních symbolech, které se objeví na zásobníku. Končí se, když už **nezbude nic ke srovnání**, a to ani ve vstupním slově, ani 🤖 v přepisovaných řetězcích na zásobníku."),
        Q("Jak se nazývají kroky, kdy přepisujeme neterminály od S?",
          r"Kroky, kdy přepisujeme od $S$, tj. přepisujeme **neterminály**, se nazývají **EXPANZE**."),
        Q("V čem spočívá syntaktická analýza shora? (vyučující to chce slyšet)",
          r"Syntaktická analýza shora spočívá v tom, že **k dané gramatice sestrojíme zásobníkový automat**, který dokáže analyzovat **každé** slovo, které napíšeme, a rozhodnout, jestli ho **rozpozná, nebo nerozpozná**. Když ho rozpozná, je slovo **generovatelné tou gramatikou**."),
        Q("Z jaké myšlenky vychází analýza zdola nahoru a co se v ní používá místo expanze?",
          r"Vychází z myšlenky **postupného zpětného odvozování**: postupně vkládáme symboly do zásobníku, a když se v zásobníku objeví řetězec, který je **pravou stranou** některého pravidla, provedeme 🤖 zpětné odvození[^graja-zdola] na daný neterminál.",
          r"**Místo expanze se tu používá REDUKCE.**"),
        Q("Kdy je slovo přijato při analýze zdola nahoru?",
          r"**Slovo je přijato**, pokud dojdeme k situaci, že je slovo **celé přečtené** a na zásobníku zbyl **pouze neterminál $S$**."),
        Q("Jakou gramatiku bychom využívali při analýze zdola nahoru?",
          r"Při analýze zdola nahoru bychom využívali **analytickou gramatiku**."),
        Q("Který přístup je efektivnější: shora dolů, nebo zdola nahoru?",
          r"**Nejefektivnější je shora dolů.**",
          r"**Zdola nahoru je méně přehledná a pracnější.**"),
        Q("Co vyjadřují písmena ve zkratkách LL a LR?",
          r"**první** | způsob **čtení** analyzovaného slova | **L** = zleva doprava (left-to-right), **R** = zprava doleva",
          r"**druhé** | typ **derivace**, kterou dostaneme analýzou takových gramatik | **L** = levá derivace, **R** = pravá derivace"),
        Q("Kdy použijeme LL a kdy LR gramatiky?",
          r"Když budeme chtít konstruovat analyzátory (překladače) **ručně**, použijeme přehlednější **LL** gramatiky. Jsou ovšem **slabší**, pokud jde o vyjadřovací schopnosti: **neumí vyjádřit některé jazyky, které LR gramatiky umí**.",
          r"Když budeme chtít použít **hotové automatizované nástroje** (existuje jich mnoho), použijeme spíš **LR** gramatiky. Tyto nástroje umožňují vygenerovat **zcela automaticky analyzátor** pro gramatiku."),
        Q("V čem je problém modelu analýzy shora dolů?",
          r"Problém je v tom, že **můžeme volit** (u jednoho neterminálu je víc pravidel), a cest výpočtu je tedy víc. Budeme se snažit se toho nějakým způsobem zbavit a zjednodušit to tak, abychom **přesně a jednoznačně věděli, jaké pravidlo máme použít**."),
        Q("Co je klíčovým problémem při studiu modelu analýzy shora dolů?",
          r"Při studiu modelu analýzy shora dolů je **klíčovým problémem rozhodnutí, jaké pravidlo použít**, pokud máme u jednoho neterminálu **více možností, na co jej expandovat**."),
        Q("Co mají speciální typy gramatik pro analýzu shora dolů a proč?",
          r"**Speciální typy gramatik** pro tento typ analýzy proto mají **omezení**, které má především **zabránit vzniku nejednoznačnosti** při použití přepisovacího pravidla u stejného neterminálu."),
    ]),
    "11-2026-12-10": ("2026-12-10-analyza-shora-dolu-a-jednoznacnost.md", [
        Q("Co umožňuje rozhodnout o pravidle, i když má každý neterminál dvě pravidla?",
          r"**každé z pravidel pro určitý neterminál začíná různým symbolem**. Nabízí se tedy možnost **rozhodnout se podle toho, jaký symbol v analyzovaném slově následuje**."),
        Q("Co je kolize?",
          r"A také vidíme, zda nedochází k přepisu na stejný terminál u dvou různých pravidel, která mají na levé straně stejný neterminál. To je takzvaná **KOLIZE**."),
        Q("Jaké dvě podmínky splňuje jednoduchá LL(1) gramatika? (definice)",
          r"Každé pravidlo je ve tvaru $X \to a\alpha \in P$, kde $a \in \Sigma$, $X \in \Pi$, $\alpha \in (\Pi \cup \Sigma)^*$,",
          r"$X \to a\alpha \in P \ \wedge\ X \to b\beta \in P \implies a \neq b$."),
        Q("Co určuje číslo 1 v názvu LL(1)?",
          r"**Číslo 1** (v názvu LL(1) / SLL(1)) určuje **počet symbolů, které musíme dopředu znát v analyzovaném slově**, abychom byli schopni určit, jaké pravidlo použít."),
        Q("K čemu slouží sestavená rozkladová tabulka?",
          r"Máme-li sestavenou tabulku, můžeme pomocí **algoritmu pro syntaktickou analýzu** provést **rozpoznání daného slova**."),
        Q("Co dělá algoritmus syntaktické analýzy pro LL(1) gramatiky a jakou má paměť?",
          r"Tento algoritmus postupně **čte slovo**, používá paměť typu **zásobník** a provádí **4 možné operace**:"),
        Q("Kdy algoritmus slovo přijme?",
          r"Přečetli jsme celé slovo a zásobník je prázdný, takže **přijímáme prázdným zásobníkem**."),
    ]),
}


# „Lidsky“ pro fázi Učit se: řádky „Slovně:“ z výpisků (jen ty bez značky AI), klíč = (předpona id, číslo)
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
    s = bg.inline_math(s).strip()
    s = re.sub(r"\s*\|\s*", " · ", s).strip(" ·")  # řádek tabulky
    return re.sub(r":(⟧?)$", r"\1", re.sub(r" {2,}", " ", s))


def self_check(qs):
    assert len({q["id"] for q in qs}) == len(qs)
    for q in qs:
        assert q["text"].endswith("?") or q["text"].endswith(")") or q["text"].endswith("."), q["id"]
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
        for n, (text, parts) in enumerate(items, 1):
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
    out = {"title": "Řekni větu: teorie z přednášek vlastními slovy", "questions": qs}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{OUT.name}: {len(qs)} vět, " + ", ".join(f"{s.split('-')[0]} {len(v[1])}" for s, v in VETY.items()))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
