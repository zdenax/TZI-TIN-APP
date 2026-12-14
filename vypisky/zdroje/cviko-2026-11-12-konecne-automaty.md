---
title: TZI1 — Cvičení 12. 11.: konečné automaty
type: cviceni
datum: 2026-11-12
---

# Cvičení 12. 11.: konečné automaty

Zadání ze cvičení 12. 11. Vzorečky, pojmy i řešení jsou sbalené: nejdřív zkus sám. Sepsal Claude (Doplněno z Claude, Claude Opus 5.5), výsledky ověřeny výpočtem. Stejné úlohy jsou i v Přípravě na zápočet.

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

## Úloha 1: lichý počet b (cviko 12. 11.)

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

## Úloha 2: začíná a končí stejným symbolem (cviko 12. 11.)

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
