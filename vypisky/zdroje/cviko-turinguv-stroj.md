---
title: TZI1 — Cvičení: Turingův stroj
type: cviceni
datum: 2026-12-10
---

# Cvičení: Turingův stroj

Úloha 1 je ze cvičení 10. 12. (zadal ji vyučující i jako domácí úkol), úloha 2 je na procvičení z domácího cvičení 12. Řešení jsou sbalená: nejdřív zkus sám. Řešení sepsal Claude (Doplněno z Claude, Claude Opus 5.5), oba stroje ověřeny simulací.

## Úloha 1: přepiš a na c a skoč na poslední znak

Je dáno $\Sigma = \{a, b, c, \Lambda\}$. Turingův stroj má přepsat $a$ na $c$ a skočit na poslední znak slova. Vstupní slovo: $cba$.

- a) Napište instrukce $\delta$ a $\mathcal{M} = (Q, \Sigma, \delta, q_0, F)$.
- b) Zapište výpočet pro slovo $cba$.
- c) Nakreslete stavový diagram.

> [!success]- Řešení (Doplněno z Claude)
> $\mathcal{M} = (Q, \Sigma, \delta, q_0, F)$, $Q = \{q_0, q_1, q_f\}$, $F = \{q_f\}$
>
> - 1) $\delta(q_0, c) = (q_0, c, +1)$
> - 2) $\delta(q_0, b) = (q_0, b, +1)$
> - 3) $\delta(q_0, a) = (q_0, c, +1)$
> - 4) $\delta(q_0, \Lambda) = (q_1, \Lambda, -1)$
> - 5) $\delta(q_1, b) = (q_f, b, +1)$
> - 6) $\delta(q_1, c) = (q_f, c, +1)$
>
> Stroj pozná poslední znak až ve chvíli, kdy narazí na $\Lambda$ za slovem, a pak se o 1 vrátí (instrukce 4).
>
> Výpočet (stav stojí před písmenem pod hlavou):
>
> - $q_0 cba$
> - ⊢(1) $c q_0 ba$
> - ⊢(2) $cb q_0 a$
> - ⊢(3) $cbc q_0 \Lambda$
> - ⊢(4) $cb q_1 c \Lambda$
> - ⊢(6) $cbc q_f \Lambda$
>
> Stavový diagram: tři kolečka. Do $q_0$ vede vstupní šipka, na $q_0$ smyčky pro instrukce 1–3, z $q_0$ do $q_1$ hrana pro instrukci 4, z $q_1$ do $q_f$ hrana pro instrukce 5 a 6. Z $q_f$ vede výstupní šipka (koncový stav). Posun u instrukce do $q_f$ je libovolný, musí ale být $\pm 1$.

## Úloha 2: přepiš b na a a vrať se na první znak

Na procvičení (domácí cvičení 12, vymyslel Claude, není ze cvika). $\Sigma = \{a, b, \Lambda\}$. Sestrojte Turingův stroj, který přepíše každé $b$ na $a$ a skončí s hlavou na **prvním** znaku slova.

- a) Napište instrukce $\delta$ a $\mathcal{M} = (Q, \Sigma, \delta, q_0, F)$.
- b) Zapište výpočet pro $w = bab$ (konfigurace $u q v$, u ⊢ číslo instrukce).
- c) Co udělá stroj s prázdným slovem?

> [!success]- Řešení (Doplněno z Claude)
> $Q = \{q_0, q_1, q_f\}$, $F = \{q_f\}$
>
> - 1) $\delta(q_0, a) = (q_0, a, +1)$
> - 2) $\delta(q_0, b) = (q_0, a, +1)$
> - 3) $\delta(q_0, \Lambda) = (q_1, \Lambda, -1)$
> - 4) $\delta(q_1, a) = (q_1, a, -1)$
> - 5) $\delta(q_1, \Lambda) = (q_f, \Lambda, +1)$
>
> $q_0$ jede doprava a přepisuje, na $\Lambda$ za slovem se otočí. $q_1$ jede doleva, až narazí na $\Lambda$ **před** slovem, a pak udělá krok $+1$ zpátky na první znak.
>
> - $q_0 bab$
> - ⊢(2) $a q_0 ab$
> - ⊢(1) $aa q_0 b$
> - ⊢(2) $aaa q_0 \Lambda$
> - ⊢(3) $aa q_1 a$
> - ⊢(4) $a q_1 aa$
> - ⊢(4) $q_1 aaa$
> - ⊢(4) $q_1 \Lambda aaa$
> - ⊢(5) $q_f aaa$
>
> Pozor na krok $q_1 aaa$ ⊢ $q_1 \Lambda aaa$: hlava stojí na $\Lambda$ a ta se v zápisu nevynechává.
>
> c) Prázdné slovo: $q_0 \Lambda$ ⊢(3) $q_1 \Lambda$ ⊢(5) $q_f \Lambda$, stroj ho **přijme**.
