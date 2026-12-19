# Runde 13 – kompletter Rest-Long-Tail als Tier-3-Tokens (t<hex>) in PAL/--mp-c-*.
# Bit-identisch. Export-Templates (document.write/.doc/.docx) bleiben roh.
#
#   python3 tools/refactor_tokens3.py   # editiert tools/.work/app.jsx
#   python3 tools/rebuild.py              # zurueck in die HTML
#   python3 tools/pruefsuite.py          # komplette Pruef-Suite
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M
import refactor_tokens as RT

def main():
    path = os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    n3 = M.build_tokens3(src)
    print(f"refactor3: Tier-3-Tokens: {n3}")
    # 1. Ersetzungen (HEX2TOK enthaelt jetzt auch Tier-3; PAL-Block wird ausgespart)
    src = RT.transform(src)
    # 2. Tier-3-Eintraege in den PAL-Block einhaengen (eigene Zeile pro Eintrag, vor dem };)
    m = re.search(r'const PAL = \{(.*?)\n\};', src, re.S)
    assert m, "PAL-Block nicht gefunden"
    entries = "".join(f'  {k}: "{v}",\n' for k, v in M.TOKENS3.items())
    src = src[:m.end(1)] + "\n" + entries + src[m.end(1):]
    # 3. Tier-3-CSS-Variablen als eigene Regel vor dem Modus-Paare-Kommentar
    m2 = re.search(r'^( *\/\* Modus-Paare:)', src, re.M)
    assert m2, "Modus-Paare-Kommentar nicht gefunden"
    vars3 = [f"--mp-c-{k}: {v};" for k, v in M.TOKENS3.items()]
    lines = ["        /* Tier-3 (Runde 13): kompletter Rest-Long-Tail, bit-identisch, auto-benannt */",
             "        [data-mpdark] {"]
    for i in range(0, len(vars3), 8):
        lines.append("          " + " ".join(vars3[i:i+8]))
    lines.append("        }")
    css_block = "\n".join(lines) + "\n"
    src = src[:m2.start(1)] + css_block + src[m2.start(1):]
    # 4. Statistik
    stat = re.sub(r'const PAL = \{[\s\S]*?\n\};', '', src)
    stat = re.sub(r'/\* (Design-Tokens|Tier-2|Tier-3)[\s\S]*?\n *\}', '', stat)
    hexes = [M.norm_hex(h) for h in M.HEXRE.findall(stat)]
    tail = sum(1 for h in hexes if h not in M.HEX2TOK)
    print("refactor3: Farb-Vorkommen gesamt=%d, Rest-Roh-Hex=%d, PAL-Referenzen=%d, var-Referenzen=%d" % (
        len(hexes), tail,
        len(re.findall(r"PAL\.[A-Za-z_]\w*", src)),
        len(re.findall(r"var\(--mp-c-[A-Za-z0-9_-]+\)", src))))
    open(path, "w", encoding="utf-8", newline="").write(src)
    print("refactor3: app.jsx geschrieben ->", path)

if __name__ == "__main__":
    main()
