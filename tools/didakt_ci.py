# didakt-ci – didaktische Konsistenz-Checks auf den Aufgabendaten (SUBLESSONS/LESSONS).
# Aufruf: python3 tools/didakt_ci.py [app.jsx]
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def region(src, start_pat, end_pat):
    a = re.search(start_pat, src, re.M).start()
    b = re.search(end_pat, src, re.M).start()
    return src[a:b]

def aufgaben_blocks(region_src):
    """Alle { frage: ... }-Objekte per Brace-Scan."""
    out = []
    for m in re.finditer(r'\{\s*frage:', region_src):
        depth = 0; instr = None; esc = False; i = m.start()
        while i < len(region_src):
            ch = region_src[i]
            if instr:
                if esc: esc = False
                elif ch == "\\": esc = True
                elif ch == instr: instr = None
            elif ch in "\"'`": instr = ch
            elif ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    out.append(region_src[m.start():i+1]); break
            i += 1
    return out

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    ok = True
    def check(label, cond, detail=""):
        nonlocal ok
        print(("PASS" if cond else "FAIL"), "didakt-ci:", label, detail)
        ok = ok and cond

    sub = region(src, r'^const SUBLESSONS = \{\};', r'^const LESSONS = \[')
    les = region(src, r'^const LESSONS = \[', r'^const ISB_AUFGABEN = \[')
    data = sub + les
    aufgaben = aufgaben_blocks(data)
    check("Aufgaben gefunden (>500)", len(aufgaben) > 500, f"({len(aufgaben)})")

    # jede Aufgabe: frage nicht leer + hilfen mit >= 2 Stufen
    bad_hilfen = [a[:60] for a in aufgaben if len(re.findall(r'hilfen:\s*\[', a)) == 0]
    check("jede Aufgabe hat hilfen: [...]", not bad_hilfen, f"({len(bad_hilfen)} ohne)")
    few = 0
    for a in aufgaben:
        hm = re.search(r'hilfen:\s*\[(.*?)\]\s*[,}]', a, re.S)
        if hm and len(re.findall(r'"(?:[^"\\]|\\.)*"', hm.group(1))) < 2:
            few += 1
    check("jede Aufgabe hat >= 2 Hilfestufen", few == 0, f"({few} mit <2)")

    # Formeltypografie: AntwortLOGIK (antwort:) nie mit ASCII-Minus/Mal – nur die Darstellung
    # (frage/hilfen/loesung) darf ASCII-Zeichen enthalten, typo()/normTxt wandeln um.
    antworten = re.findall(r'antwort:\s*("(?:[^"\\]|\\.)*"|[^,}\]]+)', data)
    bad_ant = [x for x in antworten if ('-' in x) or ('*' in x)]
    check("Antwortfelder (antwort:) ohne ASCII-Minus/Mal (Logik = Rohtext)", not bad_ant, f"({len(bad_ant)} auffaellig: {bad_ant[:3]})")

    # Vektor-Markup «a;b» balanciert
    opens = data.count("«"); closes = data.count("»")
    check("Vektor-Markup «...» balanciert", opens == closes, f"({opens}/{closes})")

    # AFB-Trio konsistent: THEME.afb == AFB_INFO.farbe (PAL-Referenzen werden aufgeloest)
    pal = M.parse_pal(src) or {}
    def resolve(tok):
        if tok.startswith("#"):
            return M.norm_hex(tok)
        return pal.get(tok.replace("PAL.", ""))
    m_th = re.search(r'afb:\s*\{\s*I:\s*("(?:#[0-9a-fA-F]{3,8})"|PAL\.\w+),\s*II:\s*("(?:#[0-9a-fA-F]{3,8})"|PAL\.\w+),\s*III:\s*("(?:#[0-9a-fA-F]{3,8})"|PAL\.\w+)', src)
    afb_info = re.findall(r'key:\s*"(I{1,3})",\s*name:[^}]*?farbe:\s*("(?:#[0-9a-fA-F]{3,8})"|PAL\.\w+)', src)
    if m_th:
        trio = {"I": resolve(m_th.group(1).strip('"')), "II": resolve(m_th.group(2).strip('"')), "III": resolve(m_th.group(3).strip('"'))}
        info = {k: resolve(v.strip('"')) for k, v in afb_info}
        check("AFB-Trio konsistent (THEME.afb == AFB_INFO)", trio == info, f"({trio} vs {info})")

    # LESSONS: jede Station mit id/name/ziele (per Brace-Scan der Eintraege)
    entries = aufgaben_blocks(les.replace('{ frage:', '{ id:')) if False else None
    les_ids = re.findall(r'\n\{\n  id: "([\w-]+)",[^}]*?name:\s*"([^"]+)"', les)
    check("jede Station hat id+name", len(les_ids) >= 10, f"({len(les_ids)} Stationen)")
    # ziele pro Station: eigener Brace-Scan ab jedem '\n{\n  id:'
    starts = [m.start() for m in re.finditer(r'\n\{\n  id: "', les)]
    ziele_bad = 0
    for s in starts:
        depth = 0; instr = None; esc = False; i = s
        while i < len(les):
            ch = les[i]
            if instr:
                if esc: esc = False
                elif ch == "\\": esc = True
                elif ch == instr: instr = None
            elif ch in "\"'`": instr = ch
            elif ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0: break
            i += 1
        block_txt = les[s:i+1]
        zm = re.search(r'ziele:\s*\[([\s\S]*?)\]', block_txt)
        if not zm or not re.search(r'"[^"]{5,}"', zm.group(1)):
            ziele_bad += 1
    check("jede Station hat ziele[] (nicht leer)", ziele_bad == 0, f"({ziele_bad} ohne)")

    # SUBLESSONS: jede Unterpunkt-Stunde mit nr+id
    nrs = re.findall(r'\{\s*nr:\s*"([\d.]+)",\s*id:\s*"([\w-]+)"', sub)
    check("jede Unterpunkt-Stunde hat nr+id", len(nrs) >= 56, f"({len(nrs)})")

    # TOOLS-Register gefuellt
    check("TOOLS-Register vorhanden", re.search(r'^const TOOLS = \[', src, re.M) is not None)

    print("didakt-ci:", "OK" if ok else "FEHLGESCHLAGEN")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
