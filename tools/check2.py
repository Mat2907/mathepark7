# check2 – Struktur-Check + Zaehler (67 Stunden / 596 Aufgaben) + Modul-Guard + TDZ-Scan.
# Aufruf: python3 tools/check2.py [app.jsx]   (Default: tools/.work/app.jsx)
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib

def top_level_decls(src):
    """Top-Level-Deklarationen des Babel-Moduls: [(line, kind, name)]."""
    out = []
    for i, line in enumerate(src.splitlines(), 1):
        m = re.match(r'^(const|let|var|function|class)\s+([A-Za-z_$][\w$]*)', line)
        if m:
            out.append((i, m.group(1), m.group(2)))
    return out

def capture_init(src, start_line):
    """Initialisierer ab start_line (1-basiert) bis zur schliessenden ; auf Tiefe 0 einlesen."""
    lines = src.splitlines()
    text = "\n".join(lines[start_line-1:])
    depth = 0; instr = None; esc = False
    for idx, ch in enumerate(text):
        if instr:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == instr: instr = None
            continue
        if ch in "\"'`": instr = ch; continue
        if ch in "([{": depth += 1
        elif ch in ")]}": depth -= 1
        elif ch == ";" and depth <= 0:
            return text[:idx]
    return text

def tdz_scan(src):
    """Feste Pruefregel: kein top-level const/let initialisiert sich mit einem Namen,
    der erst SPAETER als const/let deklariert wird (TDZ-Verstoss)."""
    decls = top_level_decls(src)
    problems = []
    by_line = {}
    for line, kind, name in decls:
        by_line.setdefault(name, []).append((line, kind))
    for line, kind, name in decls:
        if kind not in ("const", "let"):
            continue
        init = capture_init(src, line)
        # Kommentare entfernen, sonst false positives (z. B. Verweise in /* ... */)
        init = re.sub(r'/\*.*?\*/', ' ', init, flags=re.S)
        init = re.sub(r'//[^\n]*', ' ', init)
        idents = set(re.findall(r'\b[A-Za-z_$][\w$]*\b', init)) - {name}
        for ident in idents:
            for dl, dk in by_line.get(ident, []):
                if dk in ("const", "let") and dl > line:
                    problems.append(f"Zeile {line}: const {name} nutzt {ident}, deklariert erst Zeile {dl}")
    return problems

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(mp7lib.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    html = mp7lib.read_html()
    ok = True
    def check(label, cond, detail=""):
        nonlocal ok
        print(("PASS" if cond else "FAIL"), "check2:", label, detail)
        ok = ok and cond

    # Struktur
    check("genau ein Babel-Modul", len(mp7lib.BABEL_OPEN.findall(html)) == 1)
    check("Import-Map vorhanden", '<script type="importmap">' in html)
    check("es-module-shims geladen", "es-module-shims" in html)
    check("Babel standalone geladen", "@babel/standalone" in html)
    check("React/three/drei/framer-motion per esm.sh",
          all(s in html for s in ("esm.sh/react@", "esm.sh/three@", "@react-three/fiber", "@react-three/drei", "framer-motion@")))

    # Modul-Guard oben im Script-Block (Code-Regel)
    check("Modul-Guard oben im Babel-Block", "// Modul-Guard" in src and "window.__MP7_BOOT__" in src)

    # Zaehler: 67 Stunden / 596 Aufgaben
    m_sub = re.search(r'^const SUBLESSONS = \{\};', src, re.M)
    m_les = re.search(r'^const LESSONS = \[', src, re.M)
    m_isb = re.search(r'^const ISB_AUFGABEN = \[', src, re.M)
    sub_region = src[m_sub.start():m_les.start()]
    les_region = src[m_les.start():m_isb.start()]
    keys = re.findall(r'SUBLESSONS\.(\w+)\s*=\s*\[', sub_region)
    n_sub = 0
    for k in keys:
        mm = re.search(r'SUBLESSONS\.' + k + r'\s*=\s*\[(.*?)\n\];', sub_region, re.S)
        n_sub += len(re.findall(r'\{\s*nr:\s*"', mm.group(1))) if mm else 0
    n_les = len(re.findall(r'\n\{\n  id: "', les_region))
    n_aufg = len(re.findall(r'\{\s*frage:', sub_region)) + len(re.findall(r'\{\s*frage:', les_region))
    check("Zaehler Stunden == 67", n_les + n_sub == 67, f"(LESSONS={n_les} + SUBLESSONS={n_sub} = {n_les+n_sub})")
    check("Zaehler Aufgaben == 596", n_aufg == 596, f"(={n_aufg})")

    # TDZ-Scan (Deklarationsreihenfolge)
    probs = tdz_scan(src)
    check("TDZ-Scan ohne Befund", not probs, "; ".join(probs[:5]))

    print("check2:", "OK" if ok else "FEHLGESCHLAGEN")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
