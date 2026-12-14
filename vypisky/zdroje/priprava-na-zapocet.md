---
title: TZI1 — Příprava na zápočet
type: cviceni
datum: 2026-12-14
---

# Příprava na zápočet

Všechny typy příkladů, které byly na cvičení, každý právě jednou. U každého tématu jsou zvlášť sbalené vzorečky a nejdůležitější pojmy, u každé úlohy sbalené řešení: nejdřív zkus sám. Sestavil Claude (Doplněno z Claude, Claude Opus 5.5, 14. 12. 2026), číselné výsledky a automaty ověřeny výpočtem.

## 1. Číselné soustavy

> [!info]- Vzorečky
> - Obecný zápis čísla v soustavě o základu $Z$: $a = a_n \cdot Z^n + a_{n-1} \cdot Z^{n-1} + \dots + a_1 \cdot Z^1 + a_0 \cdot Z^0$
> - Do desítkové: každou číslici vynásobím mocninou základu podle pozice (zprava od $Z^0$) a sečtu.
> - Z desítkové: dělím základem, zapisuji zbytky, výsledek čtu **zdola nahoru**.
> - Mocniny dvojky: 1, 2, 4, 8, 16, 32, 64, 128, 256

> [!note]- Pojmy
> - **Základ soustavy** $Z$: kolik různých číslic soustava má (2, 8, 10, 16).
> - **Číslice** $a_i$: $0 \le a_i < Z$; v šestnáctkové A–F = 10–15.
> - **Zkouška**: výsledek převedu zpět a musí vyjít původní číslo.

### Úloha 1: rozvoj čísla (cviko 8. 10.)

Rozviňte číslo $(63025)_{10}$ podle obecného zápisu.

> [!success]- Řešení
> $(63025)_{10} = 6 \cdot 10^4 + 3 \cdot 10^3 + 0 \cdot 10^2 + 2 \cdot 10^1 + 5 \cdot 10^0 = 60000 + 3000 + 0 + 20 + 5 = 63025$

### Úloha 2: dvojková → desítková (cviko 8. 10.)

Převeďte $(1001101)_2$ do desítkové soustavy.

> [!success]- Řešení
> $1 \cdot 2^6 + 0 \cdot 2^5 + 0 \cdot 2^4 + 1 \cdot 2^3 + 1 \cdot 2^2 + 0 \cdot 2^1 + 1 \cdot 2^0 = 64 + 8 + 4 + 1 = 77$
>
> $(1001101)_2 = (77)_{10}$

### Úloha 3: desítková → dvojková (cviko 8. 10.)

Převeďte $(132)_{10}$ do dvojkové soustavy a proveďte zkoušku.

> [!success]- Řešení
> | dělení | zbytek |
> |---|---|
> | 132 : 2 = 66 | 0 |
> | 66 : 2 = 33 | 0 |
> | 33 : 2 = 16 | 1 |
> | 16 : 2 = 8 | 0 |
> | 8 : 2 = 4 | 0 |
> | 4 : 2 = 2 | 0 |
> | 2 : 2 = 1 | 0 |
> | 1 : 2 = 0 | 1 |
>
> Zbytky zdola nahoru: $(132)_{10} = (10000100)_2$. Zkouška: $128 + 4 = 132$ ✓

### Úloha 4: osmičková a šestnáctková → desítková (cviko 8. 10., na tabuli)

Převeďte do desítkové soustavy $(111)_8$ a $(111)_{16}$.

> [!success]- Řešení
> - $(111)_8 = 1 \cdot 8^2 + 1 \cdot 8^1 + 1 \cdot 8^0 = 64 + 8 + 1 = 73$
> - $(111)_{16} = 1 \cdot 16^2 + 1 \cdot 16^1 + 1 \cdot 16^0 = 256 + 16 + 1 = 273$

## 2. Matematická indukce

> [!info]- Vzorečky
> - Kostra: 1) **základ** (nejmenší $n$, levou a pravou stranu spočítat zvlášť), 2) **indukční předpoklad** pro $k$, 3) **indukční krok** pro $k + 1$, 4) **závěr**.
> - V kroku: $L(k+1) = L(k) + \text{poslední člen}$, za $L(k)$ dosadím předpoklad a upravím na $P(k+1)$.

> [!note]- Pojmy
> - **Indukční předpoklad**: tvrzení platí pro nějaké $k \ge 1$ (to předpokládám, nedokazuji).
> - **Indukční krok**: z platnosti pro $k$ dokážu platnost pro $k + 1$.
> - **Princip domina**: padne první (základ) a každé shodí další (krok) ⇒ padnou všechny.

### Úloha 1: součet 1 + 2 + … + n (cviko 22. 10.)

Dokažte matematickou indukcí, že pro všechna $n \ge 1$ platí $1 + 2 + \dots + n = \frac{n(n+1)}{2}$.

> [!success]- Řešení
> 1. **Základ** $n = 1$: $L = 1$, $P = \frac{1 \cdot 2}{2} = 1$, platí.
> 2. **Předpoklad**: pro nějaké $k \ge 1$ platí $1 + 2 + \dots + k = \frac{k(k+1)}{2}$.
> 3. **Krok** (dokazuji pro $k + 1$, chci dostat $\frac{(k+1)(k+2)}{2}$):
>
> $1 + \dots + k + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{k(k+1) + 2(k+1)}{2} = \frac{(k+1)(k+2)}{2}$
>
> 4. **Závěr**: tvrzení platí pro $n = 1$ a z platnosti pro $k$ plyne platnost pro $k + 1$, tedy platí pro všechna $n \ge 1$. ∎

## 3. Kombinační čísla

> [!info]- Vzorečky
> - $\binom{n}{k} = \frac{n!}{k! \cdot (n-k)!}$, $0 \le k \le n$
> - $0! = 1$, $\binom{n}{0} = \binom{n}{n} = 1$, $\binom{n}{1} = n$
> - Symetrie: $\binom{n}{k} = \binom{n}{n-k}$
> - Pomůcka: $\binom{m}{2} = \frac{m \cdot (m-1)}{2}$

> [!note]- Pojmy
> - **Kombinace** $k$-té třídy z $n$ prvků: výběr $k$ prvků, **nezáleží na pořadí**, prvky se neopakují. Počet $C_k(n) = \binom{n}{k}$.
> - **Faktoriál** $n! = n \cdot (n-1) \cdots 2 \cdot 1$.

### Úloha 1: kombinační číslo (cviko 22. 10.)

Spočítejte $\binom{19}{16}$.

> [!success]- Řešení
> Symetrie: $\binom{19}{16} = \binom{19}{3} = \frac{19 \cdot 18 \cdot 17}{3 \cdot 2 \cdot 1} = \frac{5814}{6} = 969$

### Úloha 2: rovnice s kombinačními čísly (cviko 29. 10.)

Které přirozené číslo $x$ vyhovuje rovnici $\binom{x+1}{2} + \binom{x}{2} = 4 \cdot \binom{5}{5}$?

> [!success]- Řešení
> 1. Pravá strana: $\binom{5}{5} = 1$, tedy $4$.
> 2. Pomůcka: $\binom{x+1}{2} = \frac{(x+1) \cdot x}{2}$, $\binom{x}{2} = \frac{x \cdot (x-1)}{2}$
> 3. Součet: $\frac{x^2 + x + x^2 - x}{2} = \frac{2x^2}{2} = x^2$
> 4. $x^2 = 4$, tedy $x = 2$ nebo $x = -2$.
> 5. $x$ je přirozené a $\binom{x}{2}$ potřebuje $x \ge 2$, zbývá $x = 2$.
> 6. Zkouška: $\binom{3}{2} + \binom{2}{2} = 3 + 1 = 4$ ✓

## 4. Variace a permutace

> [!info]- Vzorečky
> - Variace bez opakování: $V_k(n) = \frac{n!}{(n-k)!}$
> - Variace s opakováním: $V'_k(n) = n^k$
> - Permutace: $P(n) = n!$
> - Permutace s opakováním: $P'(k_1, \dots, k_m) = \frac{n!}{k_1! \cdot k_2! \cdots k_m!}$, kde $n = k_1 + \dots + k_m$

> [!note]- Pojmy
> - **Variace**: výběr $k$ prvků z $n$, **záleží na pořadí**.
> - **Permutace**: seřazení **všech** $n$ prvků (variace $n$-té třídy z $n$ prvků).
> - **S opakováním**: prvek se smí použít víckrát (u permutací: některé prvky jsou stejné).
> - Jak poznat: záleží na pořadí? → variace / permutace. Beru všechny? → permutace. Smí se opakovat? → s opakováním.

### Úloha 1: trojciferná čísla (cviko 5. 11.)

$M = \{1, 2, 3, 4, 5\}$. Kolik trojciferných čísel lze z nich sestavit, jestliže se cifry neopakují? Nejdřív urči, o jaký typ výběru jde.

> [!success]- Řešení
> **Typ: variace bez opakování.** Záleží na pořadí (123 ≠ 321), cifra se neopakuje, nebereme všech 5.
>
> $n = 5$, $k = 3$: $V_3(5) = \frac{5!}{2!} = 5 \cdot 4 \cdot 3 = 60$

### Úloha 2: trojciferná čísla, cifry se smí opakovat (cviko 5. 11.)

$M = \{1, 2, 3, 4, 5\}$. Kolik trojciferných čísel lze sestavit, když se cifry opakovat smějí?

> [!success]- Řešení
> **Typ: variace s opakováním.** Záleží na pořadí a cifra se smí opakovat (113, 555).
>
> $n = 5$, $k = 3$: $V'_3(5) = 5^3 = 125$

### Úloha 3: přesmyčky FYZIKA (cviko 5. 11.)

Kolik přesmyček lze vytvořit použitím všech písmen slova FYZIKA?

> [!success]- Řešení
> **Typ: permutace.** Seřazujeme všechna písmena a jsou všechna různá (F, Y, Z, I, K, A), $n = 6$: $P(6) = 6! = 720$

### Úloha 4: přesmyčky MATEMATIKA (cviko 5. 11.)

Kolik přesmyček lze vytvořit použitím všech písmen slova MATEMATIKA?

> [!success]- Řešení
> **Typ: permutace s opakováním.** Seřazujeme všechna písmena, ale některá jsou stejná. 10 písmen: M 2×, A 3×, T 2×, E, I, K po 1×.
>
> $P'(2, 3, 2, 1, 1, 1) = \frac{10!}{2! \cdot 3! \cdot 2!} = \frac{3628800}{24} = 151200$

## 5. Konečné automaty

> [!info]- Vzorečky
> - $\mathcal{A} = (Q, \Sigma, \delta, q_0, F)$, $\delta: Q \times \Sigma \to Q$
> - Úplný automat má $|Q| \cdot |\Sigma|$ přechodů.
> - Slovo je rozpoznáno ⇔ čtení skončí ve stavu z $F$. Prázdné slovo $e$ je rozpoznáno ⇔ $q_0 \in F$.

> [!note]- Pojmy
> - $Q$ stavy, $\Sigma$ vstupní abeceda, $\delta$ přechodová funkce, $q_0$ počáteční stav, $F \subseteq Q$ koncové stavy.
> - **Tabulka**: řádky stavy (→ počáteční, ← koncový), sloupce symboly.
> - **Stavový diagram**: kolečka a šipky s popisky; koncový stav má výstupní šipku (Chytil).
> - **Stavový strom**: kořen $q_0$, stav, který se ve stromu objeví znovu, se dál nerozvíjí.
> - **Návrh = co si musí automat pamatovat**: každá informace o přečteném slově, která ovlivní přijetí, je jeden stav.

### Úloha 1: lichý počet b (cviko 12. 11.)

Sestrojte konečný automat nad $\Sigma = \{a, b\}$, který rozpoznává slova s lichým počtem symbolů $b$. Napište přechodovou funkci, tabulku, stavový diagram a stavový strom.

> [!success]- Řešení
> Pamatuji si jen, jestli jsem zatím viděl sudý ($q_0$), nebo lichý ($q_1$) počet $b$. Symbol $a$ stav nemění (smyčky).
>
> $\mathcal{A} = (\{q_0, q_1\}, \{a, b\}, \delta, q_0, \{q_1\})$
>
> | δ | a | b |
> |---|---|---|
> | → q₀ | q₀ | q₁ |
> | q₁ ← | q₁ | q₀ |
>
> Diagram: $q_0$ a $q_1$ se smyčkou $a$, mezi nimi šipky $b$ oběma směry, z $q_1$ výstupní šipka.
>
> Strom: $q_0$ → ($a$) $q_0$ list, ($b$) $q_1$ → ($a$) $q_1$ list, ($b$) $q_0$ list.

### Úloha 2: začíná a končí stejným symbolem (cviko 12. 11.)

Sestrojte konečný automat, který rozpoznává jazyk $L = \{w \in \{0, 1\}^*;\ w \text{ začíná a končí stejným symbolem},\ |w| \ge 2\}$. Napište přechodovou funkci, tabulku, stavový diagram, stavový strom a přečtěte slovo $010010$.

> [!success]- Řešení
> Pamatuji si první symbol a jestli je poslední přečtený stejný. $q_1$ = začalo 0, poslední není 0 (nebo jen první 0), $q_2$ = začalo i skončilo 0, $q_3$, $q_4$ totéž pro 1.
>
> $\mathcal{A} = (\{q_0, \dots, q_4\}, \{0, 1\}, \delta, q_0, \{q_2, q_4\})$, $5 \cdot 2 = 10$ přechodů
>
> | δ | 0 | 1 |
> |---|---|---|
> | → q₀ | q₁ | q₃ |
> | q₁ | q₂ | q₁ |
> | q₂ ← | q₂ | q₁ |
> | q₃ | q₃ | q₄ |
> | q₄ ← | q₃ | q₄ |
>
> Strom: $q_0$ → (0) $q_1$ → (0) $q_2$ → (0) $q_2$ list, (1) $q_1$ list; $q_1$ → (1) $q_1$ list; $q_0$ → (1) $q_3$ → (0) $q_3$ list, (1) $q_4$ → (0) $q_3$ list, (1) $q_4$ list.
>
> Čtení $010010$: $q_0 \xrightarrow{0} q_1 \xrightarrow{1} q_1 \xrightarrow{0} q_2 \xrightarrow{0} q_2 \xrightarrow{1} q_1 \xrightarrow{0} q_2 \in F$, slovo je **rozpoznáno**.

## 6. Gramatiky

> [!info]- Vzorečky
> - $\mathcal{G} = (\Pi, \Sigma, S, P)$, $V = \Pi \cup \Sigma$
> - Přímý přepis: $u \Rightarrow z \iff u = v x w,\ z = v y w,\ x \to y \in P$
> - Jazyk gramatiky: $L(\mathcal{G}) = \{w \in \Sigma^*;\ S \Rightarrow^* w\}$

> [!note]- Pojmy
> - $\Pi$ neterminály (velká písmena), $\Sigma$ terminály, $S$ počáteční neterminál, $P$ pravidla.
> - **Odvození** $S \Rightarrow^* w$: řetěz přímých přepisů, nad šipkou číslo pravidla.
> - **Bezkontextová gramatika (typ 2)**: vlevo v každém pravidle jediný neterminál.
> - V $L(\mathcal{G})$ jsou jen slova z terminálů.

### Úloha 1: gramatika pro 0ⁿ1ⁿ (cviko 19. 11.)

Sestrojte gramatiku, která generuje jazyk $L(\mathcal{G}) = \{0^n 1^n;\ n \ge 1\}$, a slovo $000111$ odvoďte pomocí přímých přepisů.

> [!success]- Řešení
> $\Pi = \{S\}$, $\Sigma = \{0, 1\}$, pravidla (1) $S \to 0S1$, (2) $S \to 01$
>
> | krok | u | pravidlo | v | x | w | y | z |
> |---|---|---|---|---|---|---|---|
> | 1 | S | 1 | e | S | e | 0S1 | 0S1 |
> | 2 | 0S1 | 1 | 0 | S | 1 | 0S1 | 00S11 |
> | 3 | 00S11 | 2 | 00 | S | 11 | 01 | 000111 |
>
> $S \overset{1}{\Rightarrow} 0S1 \overset{1}{\Rightarrow} 00S11 \overset{2}{\Rightarrow} 000111$

### Úloha 2: stejný počet a, b, c (cviko 19. a 26. 11.)

Sestrojte gramatiku, která generuje slova se stejným počtem $a$, $b$, $c$ ($\Sigma = \{a, b, c\}$), a odvoďte $S \Rightarrow^* caabbcbac$.

> [!success]- Řešení
> $\Pi = \{S, B, C\}$, pravidla: (1) $S \to SaBC$, (2) $S \to aBC$, (3) $aB \to Ba$, (4) $Ba \to aB$, (5) $aC \to Ca$, (6) $Ca \to aC$, (7) $BC \to CB$, (8) $CB \to BC$, (9) $B \to b$, (10) $C \to c$
>
> Nápad: 1 a 2 přidají vždy trojici $aBC$ (počty sedí), 3–8 mění pořadí, 9 a 10 převedou na terminály.
>
> $S \overset{1}{\Rightarrow} SaBC \overset{1}{\Rightarrow} SaBCaBC \overset{2}{\Rightarrow} aBCaBCaBC \overset{7}{\Rightarrow} aCBaBCaBC \overset{5}{\Rightarrow} CaBaBCaBC \overset{10}{\Rightarrow} caBaBCaBC \overset{4}{\Rightarrow} caaBBCaBC$
>
> $\overset{9}{\Rightarrow} caabBCaBC \overset{9}{\Rightarrow} caabbCaBC \overset{10}{\Rightarrow} caabbcaBC \overset{3}{\Rightarrow} caabbcBaC \overset{10}{\Rightarrow} caabbcBac \overset{9}{\Rightarrow} caabbcbac$
>
> Gramatika není bezkontextová (vlevo dva symboly), je typu 0.

## 7. Zásobníkové automaty

> [!info]- Vzorečky
> - $\mathcal{M} = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$
> - Situace $(q, w, \eta)$: stav, zbytek pásky, zásobník (vrchol vlevo).
> - ZA z gramatiky: $\mathcal{M} = (\{q\}, \Sigma, \Pi \cup \Sigma, \delta, q, S, \emptyset)$
> - Expanze: $\delta(q, e, X) = \{(q, \alpha);\ X \to \alpha \in P\}$, krácení: $\delta(q, a, a) = \{(q, e)\}$ pro každý terminál.
> - Počet instrukcí = počet pravidel + počet terminálů.

> [!note]- Pojmy
> - $\Gamma$ zásobníková abeceda, $Z_0$ počáteční symbol zásobníku.
> - **e-krok**: nic nečtu, mění se jen zásobník.
> - **Přijetí prázdným zásobníkem**: páska přečtená a zásobník prázdný, $(q, e, e)$.
> - **Nedeterministický**: v jedné situaci víc možností; slovo se přijme, když aspoň jedna cesta skončí přijetím.
> - Zásobník = seznam toho, co ještě musím na pásce uvidět.

### Úloha 1: nedeterministický ZA pro 0ⁿ1ⁿ (cviko 26. 11.)

Sestrojte nedeterministický zásobníkový automat, který rozpoznává jazyk $L = \{0^n 1^n;\ n \ge 1\}$, a napište výpočet pro slovo $0011$.

> [!success]- Řešení
> Přes gramatiku $S \to 0S1 \mid 01$:
>
> $\mathcal{M} = (\{q\}, \{0, 1\}, \{S, 0, 1\}, \delta, q, S, \emptyset)$
>
> - 1, 2) $\delta(q, e, S) = \{(q, 0S1), (q, 01)\}$
> - 3) $\delta(q, 0, 0) = \{(q, e)\}$
> - 4) $\delta(q, 1, 1) = \{(q, e)\}$
>
> $(q, 0011, S) \vdash (q, 0011, 0S1) \vdash (q, 011, S1) \vdash (q, 011, 011) \vdash (q, 11, 11) \vdash (q, 1, 1) \vdash (q, e, e)$
>
> Použité instrukce: 1, 3, 2, 3, 4, 4. Páska přečtená a zásobník prázdný, slovo je přijato.

### Úloha 2: zásobníkový automat z gramatiky (cviko 3. 12. a 10. 12.)

Je dána bezkontextová gramatika $\mathcal{G} = (\Pi, \Sigma, S, P)$, $\Pi = \{S, B, C\}$, $\Sigma = \{a, b, c\}$, pravidla (1) $S \to aBb$, (2) $B \to aCc$, (3) $C \to bBa$, (4) $B \to a$, (5) $C \to b$. Sestrojte zásobníkový automat s jediným stavem, který rozpoznává každé slovo vygenerované touto gramatikou prázdným zásobníkem. Napište sedmici a $\delta$ (instrukce očíslujte), derivaci $S \Rightarrow^* aabcb$ a výpočet $(q, aabcb, S) \vdash^* (q, e, e)$.

> [!success]- Řešení
> $\mathcal{M} = (\{q\}, \{a, b, c\}, \{S, B, C, a, b, c\}, \delta, q, S, \emptyset)$
>
> - 1) $(q, aBb) \in \delta(q, e, S)$
> - 2) $(q, aCc) \in \delta(q, e, B)$
> - 3) $(q, bBa) \in \delta(q, e, C)$
> - 4) $(q, a) \in \delta(q, e, B)$
> - 5) $(q, b) \in \delta(q, e, C)$
> - 6) $\delta(q, a, a) = \{(q, e)\}$
> - 7) $\delta(q, b, b) = \{(q, e)\}$
> - 8) $\delta(q, c, c) = \{(q, e)\}$
>
> Derivace: $S \overset{1}{\Rightarrow} aBb \overset{2}{\Rightarrow} aaCcb \overset{5}{\Rightarrow} aabcb$
>
> - $(q, aabcb, S)$
> - ⊢(1) $(q, aabcb, aBb)$
> - ⊢(6) $(q, abcb, Bb)$
> - ⊢(2) $(q, abcb, aCcb)$
> - ⊢(6) $(q, bcb, Ccb)$
> - ⊢(5) $(q, bcb, bcb)$
> - ⊢(7) $(q, cb, cb)$
> - ⊢(8) $(q, b, b)$
> - ⊢(7) $(q, e, e)$

## 8. Turingův stroj

> [!info]- Vzorečky
> - $\mathcal{M} = (Q, \Sigma, \delta, q_0, F)$, $\delta: (Q - F) \times \Sigma \to Q \times \Sigma \times \{-1, +1\}$
> - Instrukce $\delta(q, x) = (p, y, \pm 1)$: ve stavu $q$ čtu $x$, přejdu do $p$, zapíšu $y$, hlava o 1 doleva ($-1$) / doprava ($+1$).
> - Konfigurace $u\,q\,v$: stav stojí před písmenem pod hlavou.

> [!note]- Pojmy
> - $\Lambda$ prázdné políčko (konec slova). Stroj pozná poslední znak, až když narazí na $\Lambda$ a vrátí se.
> - **Zaseknutí**: pro dvojici (stav, symbol) není instrukce ⇒ slovo není přijato.
> - Přijetí: stroj se dostane do koncového stavu z $F$.
> - Posun je vždy $\pm 1$, i u poslední instrukce do $q_f$.

### Úloha 1: a → c a skok na poslední znak (cviko 10. 12.)

Je dáno $\Sigma = \{a, b, c, \Lambda\}$. Turingův stroj má přepsat $a$ na $c$ a skočit na poslední znak slova. Napište instrukce a $\mathcal{M}$, výpočet pro slovo $cba$ a stavový diagram.

> [!success]- Řešení
> $Q = \{q_0, q_1, q_f\}$, $F = \{q_f\}$
>
> - 1) $\delta(q_0, c) = (q_0, c, +1)$
> - 2) $\delta(q_0, b) = (q_0, b, +1)$
> - 3) $\delta(q_0, a) = (q_0, c, +1)$
> - 4) $\delta(q_0, \Lambda) = (q_1, \Lambda, -1)$
> - 5) $\delta(q_1, b) = (q_f, b, +1)$
> - 6) $\delta(q_1, c) = (q_f, c, +1)$
>
> - $q_0 cba$
> - ⊢(1) $c q_0 ba$
> - ⊢(2) $cb q_0 a$
> - ⊢(3) $cbc q_0 \Lambda$
> - ⊢(4) $cb q_1 c \Lambda$
> - ⊢(6) $cbc q_f \Lambda$
>
> Diagram: $q_0$ se smyčkami 1–3, šipka 4 do $q_1$, šipky 5 a 6 do $q_f$, z $q_f$ výstupní šipka.
