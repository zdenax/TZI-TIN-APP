# TZI Trenér

> **Deklarace využití AI**
> Tento projekt (aplikaci, banky otázek a dokumentaci) vytvořil autor s pomocí nástroje **Claude Sonnet 5.5** (Anthropic, https://claude.ai, 2026). Obsah otázek vychází z autorových poznámek z přednášek KI/TIN. Správnost výpočetních příkladů je ověřena výpočtem, teoretické části doplněné AI je třeba kontrolovat proti sylabu předmětu.
> Uvedeno v souladu se Směrnicí rektora UJEP č. 7/2026 (pro studijní pomůcky povinné není, autor ji uvádí dobrovolně).

Kvíz na opakování přednášek z Teoretické informatiky (KI/TIN), stylem podobný [MTCNA-app](https://github.com/zdenax/MTCNA-app). Běží v prohlížeči, spouští se jedním `.py` souborem bez závislostí.

## Náhledy

<img src="docs/screenshots/2026-12/menu.png" width="860" alt="Hlavní menu">

### Kvíz

<table>
<tr>
<td align="center" valign="top"><b>Teoretická otázka</b><br><img src="docs/screenshots/2026-12/otazka-teorie.png" width="420" alt="Teoretická otázka"></td>
<td align="center" valign="top"><b>Příklad s postupem</b><br><img src="docs/screenshots/2026-12/otazka-priklad.png" width="420" alt="Příklad s postupem"></td>
</tr>
<tr>
<td align="center" valign="top"><b>Řekni větu</b><br><img src="docs/screenshots/2026-12/vety.png" width="420" alt="Řekni větu"></td>
<td align="center" valign="top"><b>Doplňovačka</b><br><img src="docs/screenshots/2026-12/doplnovacka.png" width="420" alt="Doplňovačka"></td>
</tr>
<tr>
<td align="center" valign="top"><b>Bloky po 10</b><br><img src="docs/screenshots/2026-12/bloky.png" width="420" alt="Bloky po 10"></td>
<td align="center" valign="top"><b>Tmavý režim</b><br><img src="docs/screenshots/2026-12/menu-dark.png" width="420" alt="Tmavý režim"></td>
</tr>
</table>

### Studium

<table>
<tr>
<td align="center" valign="top"><b>Výpisky z přednášek</b><br><img src="docs/screenshots/2026-12/vypisky.png" width="420" alt="Výpisky z přednášek"></td>
<td align="center" valign="top"><b>Příklady ze cvičení</b><br><img src="docs/screenshots/2026-12/cviceni.png" width="420" alt="Příklady ze cvičení"></td>
</tr>
<tr>
<td align="center" valign="top"><b>Glosář</b><br><img src="docs/screenshots/2026-12/glosar.png" width="420" alt="Glosář"></td>
<td align="center" valign="top"><b>Krokovač zásobníkového automatu</b><br><img src="docs/screenshots/2026-12/krokovac.png" width="420" alt="Krokovač zásobníkového automatu"></td>
</tr>
<tr>
<td align="center" valign="top"><b>Návrhář automatů</b><br><img src="docs/screenshots/2026-12/automat.png" width="420" alt="Návrhář automatů"></td>
</tr>
</table>

### Mobil

<table>
<tr>
<td align="center" valign="top"><b>Menu</b><br><img src="docs/screenshots/2026-12/mobil-menu.png" width="200" alt="Menu"></td>
<td align="center" valign="top"><b>Otázka</b><br><img src="docs/screenshots/2026-12/mobil-otazka.png" width="200" alt="Otázka"></td>
<td align="center" valign="top"><b>Výpisky</b><br><img src="docs/screenshots/2026-12/mobil-vypisky.png" width="200" alt="Výpisky"></td>
<td align="center" valign="top"><b>Krokovač</b><br><img src="docs/screenshots/2026-12/mobil-krokovac.png" width="200" alt="Krokovač"></td>
</tr>
</table>

## Spuštění

```
python3 tzi_trener.py          # http://127.0.0.1:5051, otevře se prohlížeč
python3 tzi_trener.py --lan    # navíc dostupné v místní síti (telefon)
```

Stačí Python 3, nic se neinstaluje. Aplikace čte `ui/*.html` a `banky/*.json`, spouštěj ji z celé složky repa.

## Výběr přednášky

Nahoře v menu je rozbalovací seznam **Přednáška**. Každá přednáška má vlastní banku otázek (`banky/*.json`), v seznamu je její číslo, datum a téma. Je tam i volba **Všechny přednášky dohromady**. Dále se dá přepnout typ otázek: vše, teorie (výběr A/B/C/D) nebo příklady (zadáš výsledek).

U každé přednášky (i u „Všechny přednášky dohromady“) je odkaz **Glosář**: otevře se samostatná stránka (odkaz „← TZI Trenér“ vrací do menu) s pojmy, definicemi a příklady z toho balíčku otázek. U každého pojmu je vidět zdroj a případné doplnění z AI.

## Režimy

| Režim | Co dělá |
|---|---|
| 📦 Po X (postupně) | Bloky po X otázkách, v bloku rozpad na správné/chybné/neznámé a výběr podmnožiny |
| 🚀 Vše popořadě | Celá banka od začátku |
| 🆕 Jen neprozkoumané | Otázky, na které jsi ještě neodpovídal |
| ⚠️ Jen chybné | Otázky, které jsi zodpověděl špatně |
| ✅ Zopakovat správné | Otázky, které máš správně |
| 🎲 Náhodný výběr | Zadáš počet |
| 📖 Studuj pak testuj | Nejdřív otázky s odpovědí a postupem, pak test |
| 🎯 Ostrý test | 15 otázek, 30 minut, orientačně 60 % na úspěch |
| 💀 Sudden Death | První chyba = konec |

**Řekni větu** (pátý filtr typu otázek): teoretické věty z přednášek, které má student umět říct vlastními slovy. Nejdřív **Učit se**: věta z výpisků celá (u některých i „lidsky“), pak se skryjí klíčová slova, pak zůstane jen začátek; „Umím“ ji pošle do zkoušení. Pak **Zkoušet**: otázka, odpověď nahlas (napsat ji jde, nemusí se), „Zobrazit větu“, Věděl / Nevěděl jsem. Nevěděná věta se vrátí do učení. Věty jsou doslovné úryvky z výpisků, generuje je `build_bank_vety.py`.

Postup (správně/chybně) se ukládá do `progress.json`, nabídne se **Pokračovat od poslední otázky**. U příkladů se po odpovědi ukáže celý postup (tabulka dělení, rozvoj, skupiny bitů).

## Vzhled

Aplikace má dva vzhledy. Výchozí je **nový** (postup je zobrazený jako binární řetězec: `1` správně, `0` chybně, `·` nová otázka; jeden řádek je jeden blok z režimu Po X). Starý vzhled zůstal zachovaný:

- odkaz **Starý vzhled** dole v menu (a **Nový vzhled** vpravo nahoře ve starém) přepíná mezi nimi, volba se pamatuje v cookie,
- `?ui=klasicky` nebo `?ui=novy` v adrese přepne přímo,
- `python3 tzi_trener.py --klasicky` spustí se starým vzhledem jako výchozím.

Soubory: `ui/novy.html`, `ui/klasicky.html`. Záloha celého původního skriptu je v `zaloha/tzi_trener_v1.py` (`python3 zaloha/tzi_trener_v1.py`) a v git tagu `ui-v1-klasicky` (`git checkout ui-v1-klasicky`).

## Výpisky, cvičení a krokovač

- **Výpisky** (`/vypisky`): přepsané poznámky z přednášek s obsahem, schématy a hledáním (Ctrl+F). Otevírají se z menu nebo odkazem u přednášky.
- **Cvičení** (`/cviceni`): zadání ze cvičení, řešení jsou sbalená, ať si je nejdřív zkusíš sám.
- **Krokovač** (`/krokovac`): zásobníkový automat krok za krokem (najdi pravidlo, proveď ho), se stavovým diagramem, páskou a zásobníkem. Odkaz je u 8. přednášky.

## Návrhář automatů

Na adrese **`/automat`** (odkaz je v úvodu kvízu) se konečný automat nakreslí a hned zkontroluje:

- stavy a přechody se kreslí myší, dotykem i perem (přidání stavu dvojklikem, přechod tažením od stavu ke stavu, smyčky, přejmenování), počáteční stav je šipka zvenku a přijímací šipka ven jako na přednášce,
- vedle se sama přepisuje **tabulka přechodů** a hláška, jestli je automat deterministický a úplný,
- **čtení slova** po znacích se zvýrazněním aktuálního stavu a **stavový strom** podle Vaise,
- **7 úloh s přesnou kontrolou** (např. končí nulou, sudý počet jedniček, bez 11, automat z přednášky): návrh se porovná s referenčním automatem na všech možných slovech a ukáže se nejkratší slovo, na kterém se liší,
- **hotové příklady** (řešení úloh) se dají načíst do volného návrhu.

Čistý JavaScript bez knihoven, logika je v `ui/automat-core.js` a testuje se `node test_automat.js`. Rozpracovaný návrh se ukládá v prohlížeči po úlohách.

## Doplňovačka (na paměť)

Čtvrtý filtr vedle Vše / Teorie / Příklady. Po jeho zapnutí pracují všechny režimy (Po 10, Vše popořadě, Náhodný výběr, Jen chybné, Ostrý test, Sudden Death) s doplňovacími otázkami napříč přednáškami; místo přednášek se vlevo vybírá kategorie (matematický zápis, soustavy, logika, důkazy, množiny, relace, zobrazení, kombinatorika, nebo všechny). Odpověď píšeš z hlavy, u otázky je napsáno, kolik slov se čeká, a uznává se víc variant (synonyma, bez diakritiky, jeden překlep). Špatně vyhodnocenou odpověď si můžeš ručně opravit.

## Starý vzhled: screenshoty


<details>
<summary>Původní screenshoty</summary>

<table>
<tr>
<td align="center"><b>Hlavní menu</b><br><img src="docs/screenshots/legacy/desktop-menu.png" width="320"></td>
<td align="center"><b>Bloky</b><br><img src="docs/screenshots/legacy/desktop-chunks.png" width="320"></td>
<td align="center"><b>Detail bloku</b><br><img src="docs/screenshots/legacy/desktop-chunk-detail.png" width="320"></td>
</tr>
<tr>
<td align="center"><b>Teoretická otázka</b><br><img src="docs/screenshots/legacy/desktop-question-choice.png" width="320"></td>
<td align="center"><b>Příklad</b><br><img src="docs/screenshots/legacy/desktop-question-input.png" width="320"></td>
<td align="center"><b>Studijní režim</b><br><img src="docs/screenshots/legacy/desktop-study.png" width="320"></td>
</tr>
<tr>
<td align="center"><b>Mobil: menu</b><br><img src="docs/screenshots/legacy/mobile-menu.png" width="200"></td>
<td align="center"><b>Mobil: příklad</b><br><img src="docs/screenshots/legacy/mobile-question.png" width="200"></td>
<td></td>
</tr>
</table>

</details>

## Banky otázek

Jedna přednáška = jeden soubor `banky/NN-RRRR-MM-DD.json`. Formát:

```json
{"title": "Téma", "lecture": 1, "date": "2026-10-01", "questions": [
  {"id": "1-1", "number": 1, "type": "choice", "text": "...",
   "options": {"A": "...", "B": "..."}, "correct": ["B"], "explanation": "..."},
  {"id": "1-30", "number": 30, "type": "input", "text": "(37)₁₀ → (?)₂",
   "hint": "...", "answer": "100101", "solution": "postup"}
]}
```

Banky se generují skripty `build_bank*.py`; odpovědi výpočetních příkladů se v nich počítají nebo ověřují simulací, proto je neupravuj ručně v JSON. Nová přednáška = nový soubor v `banky/`, aplikace ho najde sama.

## Licence

MIT, viz [LICENSE](LICENSE). Obsah vznikl s pomocí AI (Claude Sonnet 5.5, Anthropic) z mých poznámek z přednášek.
