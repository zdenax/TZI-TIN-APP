---
title: TZI1 — Cvičení 8. 10.: číselné soustavy
type: cviceni
datum: 2026-10-08
---

# Cvičení 8. 10.: číselné soustavy

Zadání ze cvičení 8. 10. Vzorečky, pojmy i řešení jsou sbalené: nejdřív zkus sám. Sepsal Claude (Doplněno z Claude, Claude Opus 5.5), výsledky ověřeny výpočtem. Stejné úlohy jsou i v Přípravě na zápočet.

> [!info]- Vzorečky
> - Obecný zápis čísla v soustavě o základu $Z$: $a = a_n \cdot Z^n + a_{n-1} \cdot Z^{n-1} + \dots + a_1 \cdot Z^1 + a_0 \cdot Z^0$
> - Do desítkové: každou číslici vynásobím mocninou základu podle pozice (zprava od $Z^0$) a sečtu.
> - Z desítkové: dělím základem, zapisuji zbytky, výsledek čtu **zdola nahoru**.
> - Mocniny dvojky: 1, 2, 4, 8, 16, 32, 64, 128, 256

> [!note]- Pojmy
> - **Základ soustavy** $Z$: kolik různých číslic soustava má (2, 8, 10, 16).
> - **Číslice** $a_i$: $0 \le a_i < Z$; v šestnáctkové A–F = 10–15.
> - **Zkouška**: výsledek převedu zpět a musí vyjít původní číslo.

## Úloha 1: rozvoj čísla (cviko 8. 10.)

Rozviňte číslo $(63025)_{10}$ podle obecného zápisu.

> [!success]- Řešení
> $(63025)_{10} = 6 \cdot 10^4 + 3 \cdot 10^3 + 0 \cdot 10^2 + 2 \cdot 10^1 + 5 \cdot 10^0 = 60000 + 3000 + 0 + 20 + 5 = 63025$

## Úloha 2: dvojková → desítková (cviko 8. 10.)

Převeďte $(1001101)_2$ do desítkové soustavy.

> [!success]- Řešení
> $1 \cdot 2^6 + 0 \cdot 2^5 + 0 \cdot 2^4 + 1 \cdot 2^3 + 1 \cdot 2^2 + 0 \cdot 2^1 + 1 \cdot 2^0 = 64 + 8 + 4 + 1 = 77$
>
> $(1001101)_2 = (77)_{10}$

## Úloha 3: desítková → dvojková (cviko 8. 10.)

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

## Úloha 4: osmičková a šestnáctková → desítková (cviko 8. 10., na tabuli)

Převeďte do desítkové soustavy $(111)_8$ a $(111)_{16}$.

> [!success]- Řešení
> - $(111)_8 = 1 \cdot 8^2 + 1 \cdot 8^1 + 1 \cdot 8^0 = 64 + 8 + 1 = 73$
> - $(111)_{16} = 1 \cdot 16^2 + 1 \cdot 16^1 + 1 \cdot 16^0 = 256 + 16 + 1 = 273$
