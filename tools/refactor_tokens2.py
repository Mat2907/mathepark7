# Runde 12 – Long-Tail Tier-2 (Vorkommen >= 6) in benannte Tokens heben.
# Bit-identisch: PAL/--mp-c-* werden um TOKENS2 (41 Werte) erweitert, Vorkommen ersetzt.
#
#   python3 tools/refactor_tokens2.py   # editiert tools/.work/app.jsx
#   python3 tools/rebuild.py             # zurueck in die HTML
#   python3 tools/pruefsuite.py         # komplette Pruef-Suite
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M
import refactor_tokens as RT

def main():
    path = os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    # 1. Ersetzungen (transform kennt HEX2TOK inkl. Tier-2 und spart den PAL-Block aus)
    src = RT.transform(src)
    # 2. Tier-2-Eintraege in den bestehenden PAL-Block einhaengen (vor dem schliessenden };)
    m = re.search(r'const PAL = \{(.*?)\n\};', src, re.S)
    assert m, "PAL-Block nicht gefunden"
    entries = "".join(f'  {k}: "{v}",\n' for k, v in M.TOKENS2.items())
    src = src[:m.end(1)] + "\n" + entries + src[m.end(1):]
    # 3. Tier-2-CSS-Variablen als eigene Regel vor dem Modus-Paare-Kommentar einhaengen
    m2 = re.search(r'^( *\/\* Modus-Paare:)', src, re.M)
    assert m2, "Modus-Paare-Kommentar nicht gefunden"
    css_line = ("        /* Tier-2 (Runde 12): Long-Tail >= 6 Vorkommen, bit-identisch */\n"
                "        [data-mpdark] { " + " ".join(f"--mp-c-{k}: {v};" for k, v in M.TOKENS2.items()) + " }\n")
    src = src[:m2.start(1)] + css_line + src[m2.start(1):]
    # 4. Statistik (Definitionen ausklammern)
    stat = re.sub(r'const PAL = \{[\s\S]*?\n\};', '', src)
    stat = re.sub(r'/\* Design-Tokens \(Palette[^\n]*\n(?:[^\n]*\n)*?[^\n]*--mp-c-rose600[^}]*\}', '', stat)
    hexes = [M.norm_hex(h) for h in M.HEXRE.findall(stat)]
    tail = sum(1 for h in hexes if h not in M.HEX2TOK)
    print("refactor2: Farb-Vorkommen gesamt=%d, Long-Tail=%d, PAL-Referenzen=%d, var-Referenzen=%d" % (
        len(hexes), tail,
        len(re.findall(r"PAL\.[A-Za-z_]\w*", src)),
        len(re.findall(r"var\(--mp-c-[A-Za-z0-9_-]+\)", src))))
    open(path, "w", encoding="utf-8", newline="").write(src)
    print("refactor2: app.jsx geschrieben ->", path)

if __name__ == "__main__":
    main()
