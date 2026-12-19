# fig-audit – prueft die Heft-Abbildungen (FIG_META/FIG_WIDGETS/HEFT_FIGS) und die
# Halo-Technik (paint-order: stroke) fuer Labels ueber 3D-/SVG-Flaechen.
# Aufruf: python3 tools/fig_audit.py [app.jsx]
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    ok = True
    def check(label, cond, detail=""):
        nonlocal ok
        print(("PASS" if cond else "FAIL"), "fig-audit:", label, detail)
        ok = ok and cond

    def block(name):
        m = re.search(r'const ' + name + r' = \{(.*?)\n\};', src, re.S)
        return m.group(1) if m else ""
    meta_keys = re.findall(r'^\s*"?(\w+)"?:\s*\{', block("FIG_META"), re.M)
    widget_keys = re.findall(r'(\w+):\s*[A-Za-z_$][\w$]*\s*,', block("FIG_WIDGETS"))
    heft = re.search(r'const HEFT_FIGS = \{(.*?)\n\};', src, re.S)
    heft_refs = re.findall(r'"(\w+)"', heft.group(1)) if heft else []
    check("FIG_META gefuellt", len(meta_keys) > 0, f"({len(meta_keys)} Typen)")
    check("FIG_WIDGETS gefuellt", len(widget_keys) > 0, f"({len(widget_keys)} Widgets)")
    check("jeder FIG_WIDGET-Eintrag hat ein FIG_META", all(w in meta_keys for w in widget_keys),
          f"({len(widget_keys)} Widgets)")
    check("HEFT_FIGS verweist nur auf bekannte FIG_META-Typen",
          all(k in meta_keys for k in heft_refs),
          f"({len(heft_refs)} Referenzen)")
    # Halo-Technik: Labels ueber Flaechen mit paint-order:stroke
    check("Halo-Technik (paintOrder stroke) fuer SVG-Labels", 'paintOrder: "stroke"' in src)
    # 3D-Labels: drei/drei Html oder Text mit outline – hier: pruefen, dass Griff-Labels Halo nutzen
    check("Griff-Label mit Halo (stroke = --mp-surface)", re.search(r'paintOrder:\s*"stroke",\s*stroke:\s*"var\(--mp-surface\)"', src) is not None)
    print(f"fig-audit: {len(heft_refs)} Heft-Abbildungs-Referenzen, {len(meta_keys)} FIG_META-Typen")
    print("fig-audit:", "OK" if ok else "FEHLGESCHLAGEN")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
