#!/usr/bin/env python3
"""Převede glosář z Obsidianu (Glosar.md) na glosar/glosar.json pro tlačítko „Glosář“ v aplikaci.

Spuštění:  python3 build_glosar.py /cesta/k/Glosar.md
Výstup: {"banks": {"<stem banky>": [{"term": ..., "body": ...}, ...], ...}}, pojmy podle balíčku otázek.
LaTeX se převádí na text, který umí `fmt` v ui/novy.html (zlomky „a / b“, „(n nad k)“, indexy _x, mocniny ^x).
Neznámý LaTeX příkaz skript zastaví, ať nic nezůstane nepřeloženo.
Na konec balíčků se připojí hesla z glosar/doplnky.json (stejný tvar jako výstup); duplicitní název hesla se vypíše a přeskočí.
Záznam doplňku s "pripoj_k" místo "term" připojí svůj text na konec existujícího hesla (příloha, např. příklad a omyly).
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).parent / "glosar" / "glosar.json"
# hesla, která v Glosar.md nejsou a ptají se na ně otázky; píšou se rovnou v textu pro `fmt` (žádný LaTeX)
DOPLNKY = Path(__file__).parent / "glosar" / "doplnky.json"

SYM = {
    "Rightarrow": "⇒", "Leftrightarrow": "⇔", "neg": "¬", "in": "∈", "wedge": "∧", "vee": "∨", "cdot": "·",
    "dots": "…", "cdots": "…", "ldots": "…", "to": "→", "forall": "∀", "exists": "∃", "times": "×",
    "subseteq": "⊆", "subset": "⊂", "equiv": "≡", "varphi": "φ", "neq": "≠", "le": "≤", "ge": "≥",
    "geq": "≥", "leq": "≤", "Sigma": "Σ", "delta": "δ", "notin": "∉", "cup": "∪", "cap": "∩",
    "emptyset": "∅", "sim": "∼", "setminus": "∖", "circ": "∘", "sum": "∑", "prod": "∏", "sin": "sin",
    "lambda": "λ", "pi": "π", "mapsto": "↦", "leftarrow": "←", "xrightarrow": "→",
    "qquad": " ", "quad": " ", ";": " ", ",": " ", " ": " ", "{": "{", "}": "}", "displaystyle": "",
    "left": "", "right": "",
    # příkazy z výpisků (build_vypisky.py); v glosáři se nevyskytly, jeho výstup nemění
    "iff": "⇔", "implies": "⇒", "leftrightarrow": "↔", "mid": "∣", "varepsilon": "ε", "epsilon": "ε",
    "Pi": "Π", "square": "□", "!": "", "supseteq": "⊇", "alpha": "α", "beta": "β", "gamma": "γ", "ne": "≠",
    "Gamma": "Γ", "eta": "η", "nu": "ν", "sigma": "σ", "vartheta": "ϑ", "vdash": "⊢", "exists": "∃", "forall": "∀", "Lambda": "Λ", "pm": "±",
    "langle": "⟨", "rangle": "⟩",
    "big": "", "&": "&", "bigl": "", "bigr": "", "Leftarrow": "⇐", "Longleftrightarrow": "⇔", "Longrightarrow": "⇒", "div": "÷",
    "blacksquare": "■", "bigcup": "⋃", "subsetneq": "⊊", "approx": "≈", "lvert": "∣", "rvert": "∣",
}
# jen pro výpisky (nastaví build_vypisky.py): ^x a _x bez závorek obalit do (x), ^* na horní index, \mathcal na psací písmena
NOTES = False
CAL = {"R": "ℛ", "L": "ℒ", "G": "𝒢", "A": "𝒜", "M": "ℳ", "P": "𝒫"}
U1, U2 = "", ""  # začátek a konec podtržení (UI z nich udělá <u>)
BB = {"N": "ℕ", "Z": "ℤ", "Q": "ℚ", "R": "ℝ", "C": "ℂ"}


def group(s, i):
    """Obsah závorky { } začínající na s[i] == '{'; vrátí (obsah, index za závorkou)."""
    if s[i] != "{":  # \sqrt2: argument bez závorek je jeden znak
        return s[i], i + 1
    d = 0
    for j in range(i, len(s)):
        d += s[j] == "{"
        d -= s[j] == "}"
        if d == 0:
            return s[i + 1:j], j + 1
    raise ValueError("nespárovaná závorka: " + s)


def tex(s):
    out, i = "", 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            name = m.group(1)
            i += m.end()
            if name in ("frac", "dfrac", "tfrac", "binom", "dbinom"):
                while s[i] == " ":
                    i += 1
                a, i = group(s, i)
                b, i = group(s, i)
                a, b = tex(a), tex(b)
                out += f"({a} nad {b})" if "binom" in name else f"({a}) / ({b})"
            elif name == "sqrt":
                a, i = group(s, i)
                out += f"√({tex(a)})"
            elif name == "mathbb":
                a, i = group(s, i)
                out += BB[a]
            elif name == "mathcal" and NOTES:
                a, i = group(s, i)
                out += "".join(CAL.get(ch, ch) for ch in a)
            elif name in ("mathrm", "mathcal", "text") or (name == "boxed" and NOTES):  # rámeček se nevykresluje
                a, i = group(s, i)
                out += tex(a)
            elif name == "overline" and NOTES:
                a, i = group(s, i)
                out += "".join(ch + "\u0305" for ch in tex(a))
            elif name == "underbrace" and NOTES:  # svorka se nekreslí: (výraz)_(popisek)
                a, i = group(s, i)
                out += f"({tex(a)})"
            elif name == "underline" and NOTES:
                a, i = group(s, i)
                out += U1 + tex(a) + U2
            elif name == "overset" and NOTES:  # \overset{*}{\Rightarrow} -> ⇒ s horním indexem
                a, i = group(s, i)
                b, i = group(s, i)
                out += f"{tex(b).strip()}^({tex(a).strip().replace('*', '∗')})"
            elif name == "xrightarrow" and NOTES and i < len(s) and s[i] == "{":
                a, i = group(s, i)
                out += f"→^({tex(a).strip()})"
            elif name in SYM:
                out += SYM[name]
                if not NOTES and name.isalpha() and name not in ("left", "right", "displaystyle"):
                    out += " " if name in ("to", "in", "sin") or SYM[name] in "⇒⇔" else ""
            else:
                raise ValueError(f"neznámý příkaz \\{name} v: {s}")
        elif c in "_^" and i + 1 < len(s) and s[i + 1] == "{":
            a, i2 = group(s, i + 1)
            a = tex(a)
            if NOTES:  # fmt neumí index v indexu: P'_(k_(1), …, k_(n)) -> P'_(k₁, …, kₙ)
                a = re.sub(r"_\(([0-9ikn])\)", lambda m: "₀₁₂₃₄₅₆₇₈₉ᵢₖₙ"["0123456789ikn".index(m.group(1))], a)
            if a.startswith("(") and a.endswith(")") and "(" not in a[1:-1]:
                a = a[1:-1]  # fmt neumí vnořené závorky v indexu: P'_(k_1,…,k_n)
            out += f"{c}({a})"
            i = i2
        elif NOTES and c in "_^" and i + 1 < len(s) and s[i + 1] not in "{\\ ":
            out += f"{c}({'∗' if s[i + 1] == '*' else s[i + 1]})"
            i += 2
        else:
            out += c
            i += 1
    return re.sub(r" {2,}", " ", out)


def inline_math(line):
    line = re.sub(r"\$\$(.+?)\$\$", lambda m: tex(m.group(1)), line)
    return re.sub(r"\$(.+?)\$", lambda m: tex(m.group(1)), line)


def clean(text):
    """Odkazy [[a|b]] / [[a#b]] na prostý text, matematika na text."""
    text = re.sub(r"\[\[([^\]|#]*)(?:#([^\]|]*))?(?:\|([^\]]*))?\]\]", lambda m: m.group(3) or m.group(1) or m.group(2), text)
    out, display = [], False
    for ln in text.split("\n"):
        if ln.strip() == "$$":  # víceřádková display matematika
            display = not display
            continue
        out.append(inline_math(ln))
    return "\n".join(out)


# Sekce glosáře -> balíčky otázek (stem souboru v banky/). Kombinatorika se dělí po heslech, viz niže.
SECTION_BANKS = [
    ("Matematický zápis", ["01-2026-10-01"]),
    ("Výroky", ["02-2026-10-08"]), ("Implikace", ["02-2026-10-08"]), ("Formule", ["02-2026-10-08"]),
    ("Výrokové formy", ["02-2026-10-08"]), ("Kvantifikátory", ["02-2026-10-08"]),
    ("Logická výstavba", ["02-2026-10-08"]),
    ("Důkazy", ["02d-dukazy"]),
    ("Množiny", ["03-2026-10-15"]),
    ("Rozklad", ["04-2026-10-22"]),
    ("Konečné automaty", ["05a-konecne-automaty"]),
    ("Jazyky rozpoznatelné", ["06-2026-11-05"]),
]
KOMB, KOMB22, KOMB29 = "04k-kombinatorika", "04k-kombinatorika", "05-2026-10-29"
# do 04k (22. 10.: základy, kombinace, kombinační číslo, Pascal) patří jen tahle hesla; 05 (29. 10.) dostane všechna
KOMB_JEN_22 = ("Základní množina", "Bez opakování", "Faktoriál", "Kombinace (nezáleží", "Kombinační číslo", "Vlastnosti kombinačního")


# pojmy z Glosar.md, které se do aplikace nedávají (na přednášce nebyly důležité)
VYNECHAT = {"Binomická věta"}


def banks_of(title, term):
    if title.startswith("Kombinatorika"):
        return [KOMB22, KOMB29] if term.startswith(KOMB_JEN_22) or term.startswith("Kombinatorika") else [KOMB29]
    return next(b for k, b in SECTION_BANKS if title.startswith(k))


def pridej_doplnky(out):
    """Připojí hesla z glosar/doplnky.json (doplněná z Claude, ne z Glosar.md) na konec balíčků.
    Heslo se stejným názvem, jaké už balíček má, se nepřidá a skript to vypíše.
    Záznam s polem "pripoj_k" (místo "term") nové heslo nevytváří: jeho body se připojí jako další
    odstavec na konec existujícího hesla s tímto názvem (tak se doplní heslo z Glosar.md, který se v repu nemění)."""
    if not DOPLNKY.exists():
        return
    for b, entries in json.loads(DOPLNKY.read_text(encoding="utf-8"))["banks"].items():
        mam = {e["term"] for e in out.get(b, [])}
        for e in entries:
            if "pripoj_k" in e:
                cil = [h for h in out.get(b, []) if h["term"] == e["pripoj_k"]]
                if len(cil) != 1:  # překlep v názvu nebo heslo zmizelo z Glosar.md: nic tiše nezahodit
                    raise SystemExit(f"pripoj_k: heslo „{e['pripoj_k']}“ v balíčku {b} není (nalezeno {len(cil)}×)")
                cil[0]["body"] += "\n" + e["body"]
                print(f"PŘIPOJENO k heslu „{e['pripoj_k']}“ v balíčku {b}")
                continue
            if e["term"] in mam:
                print(f"DUPLICITA: heslo „{e['term']}“ už v balíčku {b} je, z doplnky.json se nepřidává")
                continue
            mam.add(e["term"])
            out.setdefault(b, []).append({"term": e["term"], "body": e["body"]})


def main(src):
    md = Path(src).read_text(encoding="utf-8")
    md = md.split("\n## Použité zdroje")[0]
    out = {}
    for sec in re.split(r"\n(?=## )", md)[1:]:
        title, _, rest = sec.partition("\n")
        title = title[3:].strip()
        rest = re.sub(r"\n---\s*$", "", rest.strip())
        parts = re.split(r"(?:^|\n)(?=### )", rest)  # sekce může začínat rovnou heslem, pak je intro prázdné
        intro, entries = parts[0], parts[1:]
        intro = "\n".join(l for l in intro.split("\n") if not l.startswith("Podrobně:")).strip()
        if len(intro) > 80:
            entries.insert(0, f"### {re.sub(r' \(.*\)$', '', title)}: přehled\n{intro}")
        for e in entries:
            head, _, body = e.partition("\n")
            term = clean(head[4:].strip())
            if term in VYNECHAT:
                continue
            for b in banks_of(title, term):
                out.setdefault(b, []).append({"term": term, "body": clean(body.strip())})
    pridej_doplnky(out)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"banks": out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in sorted(out.items())}, "->", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
