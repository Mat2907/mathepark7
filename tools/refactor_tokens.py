# Runde 11 – Farbpalette auf Design-Tokens konsolidieren (bit-identisch, keine sichtbare Aenderung).
#
#   python3 tools/refactor_tokens.py        # editiert tools/.work/app.jsx
#   python3 tools/rebuild.py                 # spitzt zurueck in die HTML (round-trip byte-identisch)
#   python3 tools/pruefsuite.py             # komplette Pruef-Suite
#
# Was passiert:
#  1. Modul-Guard + zentrale Palette `PAL` (JS) direkt nach den Imports eingefuegt.
#  2. CSS-Tokens `--mp-c-*` (hell; appbg/modeacc zusaetzlich dunkel) im bestehenden
#     [data-mpdark]-Styleblock ergaenzt.
#  3. Alle Vorkommen der 40 Kern-Tokens + Modus-Paare ersetzt:
#       - kompletter String "#hex" in JS/JSX -> PAL.<name>  (JSX-Attribut -> {PAL.<name>})
#       - #hex innerhalb von CSS-Text (style={{...}}, style="...", <style>-Block) -> var(--mp-c-<name>)
#       - Export-HTML (document.write/Fremdfenster/.doc-Export) bleibt bewusst roh.
#     Werte bleiben bit-identisch; farbaudit.py prueft PAL == --mp-c-*.
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def pal_block():
    lines = ["", "// Modul-Guard: App-Block nur einmal ausfuehren (Schutz gegen doppeltes Einbinden)",
             "if (window.__MP7_BOOT__) throw new Error(\"MathePark 7: App-Block doppelt geladen\");",
             "window.__MP7_BOOT__ = true;", "",
             "// Design-Tokens (Palette, Runde 11): zentrale Farb-Tokens – bit-identisch zur Vorversion.",
             "//   JS-Seite: PAL.<name>   |   CSS-Seite: var(--mp-c-<name>)",
             "//   Wertgleichheit PAL <-> --mp-c-* prueft tools/farbaudit.py.",
             "const PAL = {"]
    for k, v in M.TOKENS.items():
        lines.append(f'  {k}: "{v}",')
    lines.append(f'  appbg: "{M.MODE_TOKENS["appbg"][0]}", appbgDark: "{M.MODE_TOKENS["appbg"][1]}",')
    lines.append(f'  modeaccDark: "{M.MODE_TOKENS["modeacc"][1]}",  // hell = blue700')
    lines.append("};")
    return "\n".join(lines) + "\n"

def css_block():
    l = ["        /* Design-Tokens (Palette, Runde 11): --mp-c-* Kern-Palette, modusunabhaengig, bit-identisch */",
         "        [data-mpdark] { "]
    l.append(" ".join(f"--mp-c-{k}: {v};" for k, v in M.TOKENS.items()))
    l.append(" }")
    l.append("        /* Modus-Paare: nur wo die App eh umschaltet (App-Hintergrund, Dunkelmodus-Button) */")
    l.append(f'        [data-mpdark] {{ --mp-c-appbg: {M.MODE_TOKENS["appbg"][0]}; --mp-c-modeacc: {M.MODE_TOKENS["modeacc"][0]}; }}')
    l.append(f'        [data-mpdark="1"] {{ --mp-c-appbg: {M.MODE_TOKENS["appbg"][1]}; --mp-c-modeacc: {M.MODE_TOKENS["modeacc"][1]}; }}')
    return "\n".join(l) + "\n"

HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b')

def transform(src):
    out = []
    i, n = 0, len(src)
    state = "code"          # code | sq | dq | tpl | lcom | bcom | cssattr | cssblock
    css_depth = 0           # Brace-Tiefe innerhalb style={{ ... }} / cssblock
    style_stack = []        # Merker: style={{ geoeffnet
    tpl_css = []            # ob aktuelles Template CSS ist (style={`...`} oder <style>)
    def emit(s): out.append(s)
    while i < n:
        ch = src[i]
        nxt = src[i+1] if i+1 < n else ""
        if state == "lcom":
            emit(ch)
            if ch == "\n": state = "code"
            i += 1; continue
        if state == "bcom":
            emit(ch)
            if ch == "*" and nxt == "/": emit("/"); i += 2; state = "code"; continue
            i += 1; continue
        if state in ("sq", "dq", "tpl"):
            q = {"sq": "'", "dq": '"', "tpl": "`"}[state]
            if ch == "\\":
                emit(src[i:i+2]); i += 2; continue
            if ch == q:
                emit(ch); i += 1
                if state == "tpl" and tpl_css and tpl_css[-1] == "tpl":
                    tpl_css.pop()
                state = "code" if state != "tpl" or True else state
                # nach einem normalen String sind wir zurueck im code; bei tpl auch
                state = "code"
                continue
            if state == "tpl" and ch == "$" and nxt == "{":
                emit("${"); i += 2
                # geschweifte Klammer in Template: als code behandeln (Rekursion light: depth zaehlen)
                depth = 1
                while i < n and depth:
                    c2 = src[i]
                    if c2 == "{": depth += 1
                    elif c2 == "}": depth -= 1
                    if depth == 0: break
                    emit(c2); i += 1
                emit("}"); i += 1
                continue
            if state == "tpl" and HEX.match(src, i) and tpl_css and tpl_css[-1] == "css":
                m = HEX.match(src, i)
                tok = M.HEX2TOK.get(M.norm_hex(m.group(0)))
                if tok and not re.search(r'--mp-[a-zA-Z0-9-]+:\s*$', src[max(0,i-30):i]):
                    emit(f"var(--mp-c-{tok})"); i = m.end(); continue
            if state in ("sq", "dq") and HEX.match(src, i):
                # Hex innerhalb eines normalen Strings im code-Kontext
                m = HEX.match(src, i)
                tok = M.HEX2TOK.get(M.norm_hex(m.group(0)))
                in_style = bool(style_stack)
                if tok and in_style:
                    emit(f"var(--mp-c-{tok})"); i = m.end(); continue
                emit(ch); i += 1; continue
            emit(ch); i += 1; continue
        # state == code
        if src.startswith("const PAL = {", i):
            # PAL-Definitionsblock nicht anfassen (Self-Replacement vermeiden)
            j = src.index("{", i)
            depth = 0; k = j
            while k < n:
                c = src[k]
                if c == "{": depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0: break
                k += 1
            emit(src[i:k+1]); i = k + 1
            continue
        if ch == "/" and nxt == "/": state = "lcom"; emit(ch); i += 1; continue
        if ch == "/" and nxt == "*": state = "bcom"; emit("/*"); i += 2; continue
        if ch == "'": state = "sq"; emit(ch); i += 1; continue
        if ch == '"':
            # String im Code: pruefen, ob der GESAMTE String nur ein Hex ist
            m = re.match(r'"(#[0-9a-fA-F]{3,8})"', src[i:])
            if m:
                tok = M.HEX2TOK.get(M.norm_hex(m.group(1)))
                if tok:
                    # JSX-Attribut?  name="..."  (kein Leerzeichen vor =)
                    pre = "".join(out[-12:])
                    mm = re.search(r'([A-Za-z_$][\w$-]*)=$', pre)
                    if mm:
                        # ersetze das letzte =" durch ={PAL.x}
                        out[-1] = out[-1][:-1]  # das = abschneiden
                        emit(f'={{PAL.{tok}}}')
                    else:
                        emit(f"PAL.{tok}")
                    i += m.end(); continue
            state = "dq"; emit(ch); i += 1; continue
        if ch == "`":
            state = "tpl"
            tpl_css.append("css" if style_stack or (out and "".join(out[-8:]).endswith("<style>{`")) else "raw")
            emit(ch); i += 1; continue
        if re.match(r'style\s*=\s*\{', src[i:]):
            m = re.match(r'style\s*=\s*\{', src[i:])
            emit(m.group(0)); i += m.end()
            style_stack.append("attr"); css_depth = 1
            continue
        if re.match(r'style\s*=\s*"', src[i:]):
            m = re.match(r'style\s*=\s*"', src[i:])
            emit(m.group(0)); i += m.end()
            # statisches style-Attribut: bis zur schliessenden " als CSS behandeln
            j = i
            while j < n and src[j] != '"':
                mm = HEX.match(src, j)
                if mm:
                    tok = M.HEX2TOK.get(M.norm_hex(mm.group(0)))
                    if tok and not re.search(r'--mp-[a-zA-Z0-9-]+:\s*$', src[max(0,j-30):j]):
                        emit(f"var(--mp-c-{tok})"); j = mm.end(); continue
                emit(src[j]); j += 1
            emit('"'); i = j + 1
            continue
        if src.startswith("<style>", i):
            emit("<style>"); i += 7
            # bis </style>: alles CSS (inkl. Template)
            while i < n and not src.startswith("</style>", i):
                if src[i] == "`":
                    emit("`"); i += 1
                    while i < n and src[i] != "`":
                        if src[i] == "\\": emit(src[i:i+2]); i += 2; continue
                        mm = HEX.match(src, i)
                        if mm:
                            tok = M.HEX2TOK.get(M.norm_hex(mm.group(0)))
                            if tok and not re.search(r'--mp-[a-zA-Z0-9-]+:\s*$', src[max(0,i-30):i]):
                                emit(f"var(--mp-c-{tok})"); i = mm.end(); continue
                        emit(src[i]); i += 1
                    emit("`"); i += 1; continue
                emit(src[i]); i += 1
            emit("</style>"); i += 8
            continue
        if ch == "{":
            if style_stack: css_depth += 1
            emit(ch); i += 1; continue
        if ch == "}":
            if style_stack:
                css_depth -= 1
                if css_depth == 0:
                    style_stack.pop()
            emit(ch); i += 1; continue
        emit(ch); i += 1
    return "".join(out)

def main():
    path = os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    # 1. Ersetzungen zuerst (PAL/CSS-Bloecke duerfen selbst nicht ersetzt werden)
    src = transform(src)
    # 2. Header-Doku ergaenzen
    src = src.replace("//   1. LehrplanPLUS & Methoden (LEITIDEEN, KOMPETENZEN, METHODEN \u2026)",
                      "//   0. Modul-Guard + Design-Tokens (PAL + --mp-c-*, hell/dunkel)\n//   1. LehrplanPLUS & Methoden (LEITIDEEN, KOMPETENZEN, METHODEN \u2026)", 1)
    # 3. Guard + PAL nach den Imports
    lines = src.split("\n")
    last_import = max(i for i, l in enumerate(lines) if l.startswith("import "))
    lines.insert(last_import + 1, pal_block())
    src = "\n".join(lines)
    # 4. CSS-Tokens nach der [data-mpdark="1"]-Regel
    m = re.search(r'^(\s*\[data-mpdark="1"\] \{[^}]*\}\n)', src, re.M)
    assert m, "data-mpdark=1 Regel nicht gefunden"
    src = src[:m.end(1)] + css_block() + src[m.end(1):]
    # 5. Statistik (Definitionen ausklammern)
    stat = re.sub(r'const PAL = \{[\s\S]*?\n\};', '', src)
    stat = re.sub(r'/\* Design-Tokens \(Palette[\s\S]*?--mp-c-modeacc[^}]*\}', '', stat)
    hexes = [M.norm_hex(h) for h in M.HEXRE.findall(stat)]
    tail = sum(1 for h in hexes if h not in M.HEX2TOK)
    print("refactor: Farb-Vorkommen gesamt=%d, Long-Tail=%d, PAL-Referenzen=%d, var-Referenzen=%d" % (len(hexes), tail, len(re.findall(r"PAL\.[A-Za-z_]\w*", src)), len(re.findall(r"var\(--mp-c-[A-Za-z0-9_-]+\)", src))))
    open(path, "w", encoding="utf-8", newline="").write(src)
    print("refactor: app.jsx geschrieben ->", path)

if __name__ == "__main__":
    main()
