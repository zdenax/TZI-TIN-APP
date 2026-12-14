---
title: TZI1 — Cvičení 5. 11.: variace a permutace
type: cviceni
datum: 2026-11-05
---

# Cvičení 5. 11.: variace a permutace

Zadání ze cvičení 5. 11. Vzorečky, pojmy i řešení jsou sbalené: nejdřív zkus sám. Sepsal Claude (Doplněno z Claude, Claude Opus 5.5), výsledky ověřeny výpočtem. Stejné úlohy jsou i v Přípravě na zápočet.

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

## Úloha 1: trojciferná čísla (cviko 5. 11.)

$M = \{1, 2, 3, 4, 5\}$. Kolik trojciferných čísel lze z nich sestavit, jestliže se cifry neopakují? Nejdřív urči, o jaký typ výběru jde.

> [!success]- Řešení
> **Typ: variace bez opakování.** Záleží na pořadí (123 ≠ 321), cifra se neopakuje, nebereme všech 5.
>
> $n = 5$, $k = 3$: $V_3(5) = \frac{5!}{2!} = 5 \cdot 4 \cdot 3 = 60$

## Úloha 2: trojciferná čísla, cifry se smí opakovat (cviko 5. 11.)

$M = \{1, 2, 3, 4, 5\}$. Kolik trojciferných čísel lze sestavit, když se cifry opakovat smějí?

> [!success]- Řešení
> **Typ: variace s opakováním.** Záleží na pořadí a cifra se smí opakovat (113, 555).
>
> $n = 5$, $k = 3$: $V'_3(5) = 5^3 = 125$

## Úloha 3: přesmyčky FYZIKA (cviko 5. 11.)

Kolik přesmyček lze vytvořit použitím všech písmen slova FYZIKA?

> [!success]- Řešení
> **Typ: permutace.** Seřazujeme všechna písmena a jsou všechna různá (F, Y, Z, I, K, A), $n = 6$: $P(6) = 6! = 720$

## Úloha 4: přesmyčky MATEMATIKA (cviko 5. 11.)

Kolik přesmyček lze vytvořit použitím všech písmen slova MATEMATIKA?

> [!success]- Řešení
> **Typ: permutace s opakováním.** Seřazujeme všechna písmena, ale některá jsou stejná. 10 písmen: M 2×, A 3×, T 2×, E, I, K po 1×.
>
> $P'(2, 3, 2, 1, 1, 1) = \frac{10!}{2! \cdot 3! \cdot 2!} = \frac{3628800}{24} = 151200$
