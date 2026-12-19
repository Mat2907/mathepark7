# Kontrast-Audit (WCAG 2.1 AA) fuer Hell- UND Dunkelmodus.
# Prueft die Design-Token-Paare (Text/Flaeche bzw. Weiss/Akzent) beider Modi.
# Schwellen: normaler Text >= 4.5:1, grosser Text/UI-Komponenten >= 3:1.
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def parse_mp_vars(src):
    """--mp-* Werte beider Modi: {name: {hell, dunkel}} (Farben als hex; rgba wird belassen)."""
    out = {}
    for sel, mode in ((r'\[data-mpdark\]\s*\{', "hell"), (r'\[data-mpdark="1"\]\s*\{', "dunkel")):
        for m in re.finditer(sel + r'([^}]*)\}', src):
            for mm in re.finditer(r'(--mp-[\w-]+):\s*([^;]+);', m.group(1)):
                out.setdefault(mm.group(1)[5:], {"hell": None, "dunkel": None})
                out[mm.group(1)[5:]][mode] = mm.group(2).strip()
    return out

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    pal = M.parse_pal(src) or {}
    css = M.parse_css_vars(src) or {}
    mp = parse_mp_vars(src)
    ok = True
    rows = []

    def hexof(v):
        m = re.match(r'#([0-9a-fA-F]{3,8})', v or "")
        return M.norm_hex(m.group(0)) if m else None

    def pair(label, fg, bg, mode, min_ratio=4.5):
        nonlocal ok
        r = M.contrast_ratio(fg, bg)
        good = r >= min_ratio
        ok = ok and good
        rows.append((mode, label, fg, bg, round(r, 2), min_ratio, "PASS" if good else "FAIL"))

    # mp-surface/ink-Paare in beiden Modi (panel als rgba -> ueber surface komponieren)
    for mode in ("hell", "dunkel"):
        surf = hexof(mp.get("surface", {}).get(mode))
        surf2 = hexof(mp.get("surface-2", {}).get(mode))
        ink = hexof(mp.get("ink", {}).get(mode))
        ink2 = hexof(mp.get("ink2", {}).get(mode))
        muted = hexof(mp.get("muted", {}).get(mode))
        panel = mp.get("panel", {}).get(mode, "")
        pm = re.match(r'rgba\((\d+),(\d+),(\d+),([\d.]+)\)', panel)
        panel_hex = M.composite_over("#%02x%02x%02x" % (int(pm.group(1)), int(pm.group(2)), int(pm.group(3))), float(pm.group(4)), surf) if pm else surf
        if surf and ink:
            pair("ink/surface", ink, surf, mode)
            pair("ink/panel", ink, panel_hex, mode)
        if surf2 and ink2:
            pair("ink2/surface-2", ink2, surf2, mode)
        if surf and muted:
            pair("muted/surface", muted, surf, mode)
        # Weiss auf Akzent-Buttons (ab 14px bold = grosser Text -> 3:1; wir fordern AA-normal 4.5 wo als Fliesstext genutzt)
        for tok in ("blue700", "red600", "green700", "amber600", "teal700", "violet700", "slate700", "slate900"):
            v = pal.get(tok)
            if v:
                pair(f"white/{tok}", M.TOKENS["white"], v, mode, 4.5 if tok in ("blue700","red600","green700","teal700","violet700","slate700","slate900") else 3.0)
        # Akzent als Text auf heller Tintflaeche (z. B. Badge-Text)
        for fg_tok, bg_tok in (("green700", "green100"), ("amber800", "amber100"), ("blue800", "blue100"), ("blue800", "blue50"), ("red700", "green100")):
            f, b = pal.get(fg_tok), pal.get(bg_tok)
            if f and b:
                pair(f"{fg_tok}/{bg_tok}", f, b, mode, 4.5)
        # Gold-Taler auf Holz-HUD (weiss/gold auf slate900-Abdunklung approximiert)
        if mode == "hell":
            pair("gold/slate900 (Taler-Chip)", pal.get("gold", "#ffd43b"), pal.get("slate900", "#0f172a"), mode, 3.0)

    for r in rows:
        print(f"  {r[6]}  [{r[0]:5s}] {r[1]:28s} {r[2]} auf {r[3]}  Kontrast {r[4]}:1 (min {r[5]}:1)")
    print("kontrast-audit:", "OK (WCAG AA hell+dunkel)" if ok else "FEHLGESCHLAGEN")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
