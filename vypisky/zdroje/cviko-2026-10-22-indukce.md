---
title: TZI1 — Cvičení 22. 10.: matematická indukce
type: cviceni
datum: 2026-10-22
---

# Cvičení 22. 10.: matematická indukce

Zadání ze cvičení 22. 10. Vzorečky, pojmy i řešení jsou sbalené: nejdřív zkus sám. Sepsal Claude (Doplněno z Claude, Claude Opus 5.5), výsledky ověřeny výpočtem. Stejné úlohy jsou i v Přípravě na zápočet.

> [!info]- Vzorečky
> - Kostra: 1) **základ** (nejmenší $n$, levou a pravou stranu spočítat zvlášť), 2) **indukční předpoklad** pro $k$, 3) **indukční krok** pro $k + 1$, 4) **závěr**.
> - V kroku: $L(k+1) = L(k) + \text{poslední člen}$, za $L(k)$ dosadím předpoklad a upravím na $P(k+1)$.

> [!note]- Pojmy
> - **Indukční předpoklad**: tvrzení platí pro nějaké $k \ge 1$ (to předpokládám, nedokazuji).
> - **Indukční krok**: z platnosti pro $k$ dokážu platnost pro $k + 1$.
> - **Princip domina**: padne první (základ) a každé shodí další (krok) ⇒ padnou všechny.

## Úloha 1: součet 1 + 2 + … + n (cviko 22. 10.)

Dokažte matematickou indukcí, že pro všechna $n \ge 1$ platí $1 + 2 + \dots + n = \frac{n(n+1)}{2}$.

> [!success]- Řešení
> 1. **Základ** $n = 1$: $L = 1$, $P = \frac{1 \cdot 2}{2} = 1$, platí.
> 2. **Předpoklad**: pro nějaké $k \ge 1$ platí $1 + 2 + \dots + k = \frac{k(k+1)}{2}$.
> 3. **Krok** (dokazuji pro $k + 1$, chci dostat $\frac{(k+1)(k+2)}{2}$):
>
> $1 + \dots + k + (k+1) = \frac{k(k+1)}{2} + (k+1) = \frac{k(k+1) + 2(k+1)}{2} = \frac{(k+1)(k+2)}{2}$
>
> 4. **Závěr**: tvrzení platí pro $n = 1$ a z platnosti pro $k$ plyne platnost pro $k + 1$, tedy platí pro všechna $n \ge 1$. ∎
