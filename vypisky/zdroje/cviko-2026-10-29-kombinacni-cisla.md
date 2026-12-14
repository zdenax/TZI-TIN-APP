---
title: TZI1 — Cvičení 22. a 29. 10.: kombinační čísla
type: cviceni
datum: 2026-10-29
---

# Cvičení 22. a 29. 10.: kombinační čísla

Zadání ze cvičení 22. a 29. 10. Vzorečky, pojmy i řešení jsou sbalené: nejdřív zkus sám. Sepsal Claude (Doplněno z Claude, Claude Opus 5.5), výsledky ověřeny výpočtem. Stejné úlohy jsou i v Přípravě na zápočet.

> [!info]- Vzorečky
> - $\binom{n}{k} = \frac{n!}{k! \cdot (n-k)!}$, $0 \le k \le n$
> - $0! = 1$, $\binom{n}{0} = \binom{n}{n} = 1$, $\binom{n}{1} = n$
> - Symetrie: $\binom{n}{k} = \binom{n}{n-k}$
> - Pomůcka: $\binom{m}{2} = \frac{m \cdot (m-1)}{2}$

> [!note]- Pojmy
> - **Kombinace** $k$-té třídy z $n$ prvků: výběr $k$ prvků, **nezáleží na pořadí**, prvky se neopakují. Počet $C_k(n) = \binom{n}{k}$.
> - **Faktoriál** $n! = n \cdot (n-1) \cdots 2 \cdot 1$.

## Úloha 1: kombinační číslo (cviko 22. 10.)

Spočítejte $\binom{19}{16}$.

> [!success]- Řešení
> Symetrie: $\binom{19}{16} = \binom{19}{3} = \frac{19 \cdot 18 \cdot 17}{3 \cdot 2 \cdot 1} = \frac{5814}{6} = 969$

## Úloha 2: rovnice s kombinačními čísly (cviko 29. 10.)

Které přirozené číslo $x$ vyhovuje rovnici $\binom{x+1}{2} + \binom{x}{2} = 4 \cdot \binom{5}{5}$?

> [!success]- Řešení
> 1. Pravá strana: $\binom{5}{5} = 1$, tedy $4$.
> 2. Pomůcka: $\binom{x+1}{2} = \frac{(x+1) \cdot x}{2}$, $\binom{x}{2} = \frac{x \cdot (x-1)}{2}$
> 3. Součet: $\frac{x^2 + x + x^2 - x}{2} = \frac{2x^2}{2} = x^2$
> 4. $x^2 = 4$, tedy $x = 2$ nebo $x = -2$.
> 5. $x$ je přirozené a $\binom{x}{2}$ potřebuje $x \ge 2$, zbývá $x = 2$.
> 6. Zkouška: $\binom{3}{2} + \binom{2}{2} = 3 + 1 = 4$ ✓
