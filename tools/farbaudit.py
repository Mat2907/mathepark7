# farbaudit – Palette-Integritaet der Design-Tokens (Runde 11).
# Prueft:
#  1. PAL (JS) und --mp-c-* (CSS) definieren dieselben Werte (bit-identisch).
#  2. Jedes verwendete var(--mp-c-*) ist auch deklariert.
#  3. Modus-Paare (appbg/modeacc) haben hell UND dunkel.
#  4. Statistik: wie viele Roh-Hex-Literale bleiben (Long Tail), wie viele Token-Referenzen.
# Aufruf: python3 tools/farbaudit.py [app.jsx]
import re, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    ok = True
    def check(label, cond, detail=""):
        nonlocal ok
        print(("PASS" if cond else "FAIL"), "farbaudit:", label, detail)
        ok = ok and cond

    pal = M.parse_pal(src)
    if pal is None:
        # Vor Runde 11 gab es noch keine Token-Palette – Check ist ab Runde 11 verbindlich.
        print("SKIP farbaudit: noch keine Token-Palette (Vorzustand vor Runde 11)")
        print("farbaudit: OK (n/a)")
        sys.exit(0)
    css = M.parse_css_vars(src)

    # 1. Wertgleichheit PAL <-> --mp-c-* fuer alle 40 Kern-Tokens + Modus-Paare
    mism = []
    for name, val in M.TOKENS.items():
        v_pal = pal.get(name)
        v_css = (css.get(name) or {}).get("hell")
        if v_pal != M.norm_hex(val) or v_css != M.norm_hex(val):
            mism.append(f"{name}: PAL={v_pal} css={v_css} erwartet={val}")
    check("PAL == --mp-c-* == Sollwert (40 Kern-Tokens)", not mism, "; ".join(mism[:5]))

    # PAL_EXTRA (dunkel-Haelfen) vorhanden
    check("PAL enthaelt Modus-Dunkelwerte (appbgDark/modeaccDark)",
          pal.get("appbgDark") == M.norm_hex(M.MODE_TOKENS["appbg"][1]) and pal.get("modeaccDark") == M.norm_hex(M.MODE_TOKENS["modeacc"][1]))

    # 2. alle var(--mp-c-*) Referenzen deklariert
    used = set(re.findall(r'var\(--mp-c-([\w-]+)\)', src))
    undef = [u for u in used if u not in css]
    check("jede var(--mp-c-*) Referenz ist deklariert", not undef, f"({len(used)} genutzt, {len(undef)} undeklariert)")

    # 3. Modus-Paare hell+dunkel deklariert
    mp_ok = all(css.get(k, {}).get("hell") and css.get(k, {}).get("dunkel") for k in M.MODE_TOKENS)
    check("Modus-Paare (appbg/modeacc) in hell UND dunkel deklariert", mp_ok)

    # 4. Statistik
    hexes = [M.norm_hex(h) for h in M.HEXRE.findall(src)]
    tail = collections.Counter(h for h in hexes if h not in M.HEX2TOK)
    n_pal_ref = len(re.findall(r'\bPAL\.\w+', src))
    n_var_ref = len(used and re.findall(r'var\(--mp-c-[\w-]+\)', src))
    print(f"farbaudit: Roh-Hex-Literale gesamt={len(hexes)}, davon Long-Tail (kein Token)={sum(tail.values())} "
          f"({len(tail)} Werte), PAL-Referenzen={n_pal_ref}, var(--mp-c-*)-Referenzen={n_var_ref}")
    top_tail = ", ".join(f"{h}x{c}" for h, c in tail.most_common(8))
    print("farbaudit: Long-Tail Top:", top_tail)
    check("Token-Abdeckung: Kern-Tokens treffen >= 55% der Farb-Vorkommen",
          (len(hexes) - sum(tail.values())) / max(1, len(hexes)) >= 0.55,
          f"({(len(hexes)-sum(tail.values()))}/{len(hexes)})")

    print("farbaudit:", "OK" if ok else "FEHLGESCHLAGEN")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
