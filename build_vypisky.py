#!/usr/bin/env python3
"""Převede výpisky z přednášky (Obsidian .md) na sekci v vypisky/vypisky.json pro stránku /vypisky.

Spuštění:  python3 build_vypisky.py /cesta/k/2026-11-12-gramatiky.md 07-2026-11-12
           python3 build_vypisky.py --cviceni /cesta/k/cviko-2026-11-19-gramatiky.md 07-2026-11-12   (-> vypisky/cviceni.json)
Výstup: {"banks": {"<stem banky>": {title, date, source, sections: [{level, heading, id, body}]}}}.
Soubor ve vaultu se jen čte. LaTeX se převádí převodníkem z build_glosar.py (režim NOTES), neznámý příkaz nebo
nepodporovaná markdown konstrukce skript zastaví, ať se nic tiše nepokazí.
Formát těla (čte ui/md.js): odstavce, odrážky „- “, číslované „1. “, tabulky, citace a callouty „> [!typ]± název“
(vnořené „> > “), řádky display matematiky „@@ text“ (víc po sobě = jeden blok), blok „{small}“ … „{/small}“,
podtržení mezi znaky U+E000 a U+E001. Z přednášky se vynechá odkaz na plátno a pdf (sekce „Originál“).
"""
import base64
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

import build_glosar as bg

bg.NOTES = True
bg.SYM["qquad"] = "\u2003\u2003"  # obyčejná mezera by dva vzorce na řádku slila do jednoho
OUT = Path(__file__).parent / "vypisky" / "vypisky.json"
CVICENI = Path(__file__).parent / "vypisky" / "cviceni.json"  # {"seminars": {"<jméno souboru>": {bank, title, date, source, sections}}}
PREFIX = re.compile(r"^((?:>\s?)*)(.*)$")
SVG_TAGS = {"svg", "g", "rect", "line", "path", "circle", "ellipse", "polygon", "polyline", "text", "tspan", "title"}


def fail(msg, ln):
    raise SystemExit(f"CHYBA: {msg}\n  v řádku: {ln}")


def display_rows(src):
    """Obsah $$…$$ na řádky „@@ text“; prostředí aligned se rozdělí po \\\\ a & se zahodí (zarovnání se nezachová)."""
    src = re.sub(r"\\(begin|end)\{aligned\}", "", src)
    rows = [re.sub(r"(?<!\\)&", "", r).strip() for r in src.split("\\\\")]
    return ["@@ " + bg.tex(r) for r in rows if r]


def svg_ok(s):
    return not (set(re.findall(r"</?([a-zA-Z]+)", s)) - SVG_TAGS or re.search(r"\son\w+\s*=|href|javascript:|<!", s, re.I))


def lz_decompress(s):
    """LZString.decompressFromBase64: tak Obsidian Excalidraw ukládá kresbu do bloku compressed-json."""
    key = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="
    v = [key.index(ch) for ch in s]
    bitstream = ((x >> k) & 1 for x in v for k in range(5, -1, -1))

    def bits(n):
        return sum(next(bitstream) << k for k in range(n))

    d, enl, size, nb = {}, 4, 4, 3
    w = chr(bits(8 if bits(2) == 0 else 16))
    d[3], res = w, [w]
    while True:
        c = bits(nb)
        if c in (0, 1):
            d[size] = chr(bits(8 if c == 0 else 16))
            c, size, enl = size, size + 1, enl - 1
        elif c == 2:
            return "".join(res).encode("utf-16", "surrogatepass").decode("utf-16")
        if enl == 0:
            enl, nb = 1 << nb, nb + 1
        e = d[c] if c < size else w + w[0]
        res.append(e)
        d[size], size, enl, w = w + e[0], size + 1, enl - 1, e
        if enl == 0:
            enl, nb = 1 << nb, nb + 1


INK = {"#1e1e1e", "#000000", "#555", "#888"}  # černá a šedá kresby = barva textu (tmavý režim)


def excalidraw_svg(name, width=None):
    """Kresba ![[name.excalidraw]] z vaultu jako SVG na jeden řádek; None, když soubor chybí. Čte json i compressed-json.
    Umí obdélníky, elipsy, čáry, šipky a text (bez otočení), jiný prvek převod zastaví."""
    hits = list(ROOT.rglob(name + ".excalidraw.md")) if ROOT else []
    m = re.search(r"```json\n(.*?)\n```", hits[0].read_text(encoding="utf-8"), re.S) if len(hits) == 1 else None
    if m:
        raw = m.group(1)
    else:
        m = len(hits) == 1 and re.search(r"```compressed-json\n(.*?)\n```", hits[0].read_text(encoding="utf-8"), re.S)
        if not m:
            return None
        raw = lz_decompress(re.sub(r"\s", "", m.group(1)))
    esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    els = [e for e in json.loads(raw)["elements"] if not e.get("isDeleted")]
    x0, y0 = min(e["x"] for e in els) - 10, min(e["y"] for e in els) - 10
    W, H = max(e["x"] + e["width"] for e in els) + 10 - x0, max(e["y"] + e["height"] for e in els) + 10 - y0
    o = []
    for e in els:
        x, y = e["x"] - x0, e["y"] - y0
        if e["type"] not in ("rectangle", "ellipse", "line", "arrow", "text") or e.get("angle"):
            raise SystemExit(f"CHYBA: kresba {name}: nepodporovaný prvek {e['type']} nebo otočení")
        sc, bgc = e.get("strokeColor", "#1e1e1e"), e.get("backgroundColor", "transparent")
        col = "currentColor" if sc in INK else sc
        st = "" if col == "currentColor" else f' stroke="{col}"'
        if e.get("strokeStyle") == "dashed":
            st += ' stroke-dasharray="6 5"'
        fill = "" if bgc == "transparent" else f' fill="{"currentColor" if bgc in INK else bgc}"' if bgc in INK or bgc == sc else ' fill="currentColor" fill-opacity="0.12"'
        if e["type"] == "rectangle":
            o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{e["width"]:.0f}" height="{e["height"]:.0f}"{st}{fill}/>')
        elif e["type"] == "ellipse":
            rx, ry = e["width"] / 2, e["height"] / 2
            o.append(f'<ellipse cx="{x + rx:.0f}" cy="{y + ry:.0f}" rx="{rx:.0f}" ry="{ry:.0f}"{st}{fill}/>')
        elif e["type"] in ("line", "arrow"):
            pts = [(x + px, y + py) for px, py in e["points"]]
            o.append('<polyline points="' + " ".join(f"{a:.0f},{b:.0f}" for a, b in pts) + f'"{st}/>')
            if e["type"] == "arrow":  # hrot šipky jako trojúhelník (bez <marker>, ten SVG_TAGS nepouští)
                (ax, ay), (bx, by) = pts[-2], pts[-1]
                d = max(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5, 1)
                ux, uy = (bx - ax) / d, (by - ay) / d
                o.append(f'<polygon fill="{col}"{st} points="{bx:.0f},{by:.0f} {bx - 12 * ux + 6 * uy:.0f},{by - 12 * uy - 6 * ux:.0f} '
                         f'{bx - 12 * ux - 6 * uy:.0f},{by - 12 * uy + 6 * ux:.0f}"/>')
        elif e["type"] == "text":
            fs = e["fontSize"]
            mid = e.get("textAlign") == "center"
            tx = x + e["width"] / 2 if mid else x
            spans = "".join(f'<tspan x="{tx:.0f}" dy="{fs if i == 0 else fs * 1.25:.0f}">{esc(l)}</tspan>'
                            for i, l in enumerate(e["text"].split("\n")))
            anchor = ' text-anchor="middle"' if mid else ""
            o.append(f'<text x="{tx:.0f}" y="{y:.0f}" font-size="{fs}" fill="{col}" stroke="none"{anchor}>{spans}</text>')
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{width or f'{W:.0f}'}" style="max-width:100%" '
         f'fill="none" stroke="currentColor" stroke-width="2" font-family="sans-serif">' + "".join(o) + "</svg>")
    assert svg_ok(s) and "\n" not in s
    return s


def embed(name, width):
    """![[name|width]]: kresba jako SVG, png/svg z vaultu jako <img> s data: URI (svg v <img> nespouští skripty)."""
    if name.endswith(".excalidraw"):
        svg = excalidraw_svg(name.removesuffix(".excalidraw"), width)
        return "{svg}" + svg if svg else f"*Řešení z tabule je kresba v Obsidianu ({name.removesuffix('.excalidraw')}).*"
    mime = {".png": "image/png", ".svg": "image/svg+xml"}.get(Path(name).suffix)
    hits = list(ROOT.rglob(name)) if ROOT and mime else []
    if len(hits) != 1:
        fail("vložený soubor ![[…]] (jen excalidraw, png a svg, které se ve vaultu najdou právě jednou)", name)
    w = f' width="{width}"' if width else ""
    return f'{{img}}<img src="data:{mime};base64,{base64.b64encode(hits[0].read_bytes()).decode()}" alt="{html.escape(Path(name).stem, quote=True)}"{w}>'


ROOT = None  # složka, ve které se hledají kresby (nastaví main: předmět ve vaultu, např. …/TZI1)


def convert(lines):
    out, acc = [], None  # acc = (prefix, [řádky]) uvnitř víceřádkového $$ … $$
    fence = None  # (prefix, jazyk) uvnitř bloku ```: řádky se nepřevádějí
    for raw in lines:
        pre, c = PREFIX.match(raw).groups()
        if fence is not None:
            fp, lang = fence
            txt = raw.removeprefix(fp) if raw.startswith(fp) else raw.removeprefix(fp.rstrip())
            if txt.strip() == "```":
                if lang != "mermaid":
                    out.append(fp + "{/pre}")
                fence = None
            elif lang != "mermaid":
                out.append(fp + txt)
            continue
        if acc is None and c.strip().startswith("```"):
            lang = c.strip()[3:].strip()
            fence = (pre, lang)
            out.append(pre + ("*Diagram v Mermaidu je jen v Obsidianu.*" if lang == "mermaid" else "{pre}"))
            continue
        if acc is not None:
            acc[1].append(c)
            if c.rstrip().endswith("$$"):
                body = "\n".join(acc[1]).strip()[2:-2]
                out += [acc[0] + r for r in display_rows(body)]
                acc = None
            continue
        s = c.strip()
        if s.startswith("$$"):
            if len(s) > 4 and s.endswith("$$") and "$$" not in s[2:-2]:
                out += [pre + r for r in display_rows(s[2:-2])]
            elif "$$" not in s[2:]:
                acc = (pre, [c])
            else:
                fail("nepodporované $$", raw)
            continue
        lab = re.fullmatch(r"([^$]+?)\s*\$\$([^$]+)\$\$", c)
        if lab:  # „**Název:** $$…$$“: text a pod ním display matematika
            out += [pre + bg.clean(lab.group(1))] + [pre + r for r in display_rows(lab.group(2))]
            continue
        if "$$" in c:
            fail("$$ uprostřed řádku", raw)
        if re.fullmatch(r"(!\[\[[^\]|#]+(\|\d+)?\]\]\s*)+", s):
            out += [pre + embed(n, w) for n, w in re.findall(r"!\[\[([^\]|#]+)(?:\|(\d+))?\]\]", s)]
            continue
        if "![[" in c:
            fail("vložený soubor ![[…]]", raw)
        if ".excalidraw]]" in c:  # odkaz na plátno s rukopisem: ve vaultu, ve webu nemá smysl
            continue
        if s.startswith("<svg") and s.endswith("</svg>"):  # vlastní schéma z poznámky: jen tvary a text, žádné skripty/odkazy
            if not svg_ok(s):
                fail("nepovolené SVG", raw)
            out.append(pre + "{svg}" + s); continue
        if s == "<small>":
            out.append("{small}"); continue
        if s == "</small>":
            out.append("{/small}"); continue
        c = re.sub(r"<small>(.+?)</small>", "\ue002\\1\ue003", c)  # drobný text uvnitř řádku
        if re.search(r"<[a-zA-Z/]", c):
            fail("HTML značka", raw)
        if re.match(r"\s+([-*]|\d+\.) ", c) and not re.match(r"  - ", c):  # umí se jen jedna úroveň „  - “
            fail("vnořený seznam není podporovaný", raw)
        if re.search(r"\]\([^)]*\)|^#{5,} ", c):
            fail("odkaz [text](url) nebo nadpis 5. úrovně není podporovaný", raw)
        if s.startswith(("|", "$|", "$\\|")):  # svislítko uvnitř matematiky by md.js bral jako hranici buňky
            c = re.sub(r"\$(.+?)\$", lambda m: m.group(0).replace("\\|", "∣").replace("|", "∣"), c)
        c = re.sub(r"(?<=[A-Z])\\(?=[A-Z](?![A-Za-z]))", "∖", c.replace("{,}", ","))  # „A\N“ v textu není LaTeX
        c = bg.clean(c.replace(" nad ", "\u00a0nad "))  # „(číslo nad šipkou)“ nesmí `fmt` vykreslit jako kombinační číslo
        if "$" in c or "[[" in c or re.search(r"\\[A-Za-z]", c):
            fail("nepřevedený LaTeX nebo odkaz", raw)
        c = re.sub(r"(?<=\d)/(?=\d)", "∕", c)  # „č. 7/2026“ nesmí `fmt` vykreslit jako zlomek
        out.append(pre + c)
    if acc is not None:
        fail("neukončené $$", acc[1][0])
    if fence is not None:
        fail("neukončený blok ```", fence[1])
    return out


def slug(t, used):
    s = unicodedata.normalize("NFD", t.lower())
    s = re.sub(r"[^a-z0-9]+", "-", "".join(ch for ch in s if not unicodedata.combining(ch))).strip("-") or "sekce"
    base, n = s, 2
    while s in used:
        s, n = f"{base}-{n}", n + 1
    used.add(s)
    return s


def footnotes(text):
    """Obsidian poznámky pod čarou: odkaz [^id] → [n], definice „[^id]: …“ → odrážka „- [n] …“ (n podle pořadí definic)."""
    ids = re.findall(r"^\[\^([^\]]+)\]:", text, re.M)
    num = {k: i + 1 for i, k in enumerate(ids)}
    text = re.sub(r"^\[\^([^\]]+)\]:\s*", lambda m: f"- [{num[m.group(1)]}] ", text, flags=re.M)
    def ref(m):
        if m.group(1) not in num:
            raise SystemExit(f"CHYBA: poznámka pod čarou [^{m.group(1)}] nemá definici")
        return f"[{num[m.group(1)]}]"
    return re.sub(r"\[\^([^\]]+)\]", ref, text)


def main(src, stem, cviceni=False):
    text = Path(src).read_text(encoding="utf-8")
    m = re.match(r"\s*---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit("CHYBA: chybí frontmatter")
    meta = dict(l.split(": ", 1) for l in m.group(1).split("\n") if ": " in l)
    text = footnotes(text[m.end():])
    head, orig, tail = (re.split(r"(\n###? Originál\n)", text, maxsplit=1) + ["", ""])[:3]
    if orig and tail.strip() != "![[" + Path(src).stem + ".pdf]]" and not all(re.fullmatch(r"(Plátno: )?!\[\[[^\]]+\]\]|Přepis .*", l) for l in tail.strip().split("\n") if l):  # sešit ze cvika nemusí mít příponu .excalidraw
        raise SystemExit("CHYBA: sekce Originál obsahuje něco jiného než vložené pdf nebo plátno")
    global ROOT
    ROOT = next((p for p in Path(src).resolve().parents if p.parent.name == "Aktualni"), Path(src).resolve().parent)
    lines = convert(head.split("\n"))
    y, mo, d = meta["datum"].split("-")
    title = re.sub(r"^TZI1 — ", "", next(l[2:] for l in lines if l.startswith("# ")))
    secs, used, in_pre = [], set(), False
    for ln in lines:
        if ln == "{pre}" or in_pre:  # „# …“ nebo „---“ v bloku kódu není nadpis ani oddělovač
            in_pre = ln != "{/pre}"
            secs[-1]["body"].append(ln)
            continue
        h = re.match(r"(#{1,3}) (.*)", ln)
        if h and len(h.group(1)) == 1:
            secs.append({"level": 0, "heading": title, "id": "uvod", "body": []}); used.add("uvod")
        elif h:
            secs.append({"level": len(h.group(1)), "heading": h.group(2).strip(), "id": slug(h.group(2), used), "body": []})
        elif secs:
            if ln.startswith("←") or ln.strip() == "---":  # navigace ve vaultu a oddělovač
                continue
            secs[-1]["body"].append(ln)
    for s in secs:
        s["body"] = re.sub(r"\n{3,}", "\n\n", "\n".join(s["body"]).strip())
    # prázdná sekce bez podsekcí (zbyl v ní jen vynechaný odkaz na plátno) se nezobrazí
    secs = [s for s, nx in zip(secs, secs[1:] + [{"level": 0}]) if s["body"] or nx["level"] > s["level"]]
    vault = str(Path(src).resolve()).split("/Vault/", 1)[-1].removeprefix(f"{Path(__file__).resolve().parent}/")  # zdroj v repu: jen relativní cesta
    out, key = (CVICENI, "seminars") if cviceni else (OUT, "banks")
    data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {key: {}}
    rec = {"title": title, "date": f"{int(d)}. {int(mo)}. {y}", "source": vault, "sections": secs}
    if cviceni:  # klíč = jméno souboru, k jedné bance může být víc cvičení
        data[key][Path(src).stem] = {"bank": stem, **rec}
    else:
        data[key][stem] = rec
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{Path(src).stem if cviceni else stem}: {len(secs)} sekcí -> {out}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[1], a[2], True) if a and a[0] == "--cviceni" else main(a[0], a[1])
