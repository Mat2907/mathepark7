# Gemeinsame Bibliothek der MathePark7-Pruef-Suite.
# Pipeline (siehe mathepark7-validierung.md):
#   Extraktion (HTML -> app.jsx) -> Edit -> pruefsuite.py -> Rebuild -> Round-Trip byte-identisch.
import re, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "MathePark7_Lehrer-Edition-4.html")
WORK = os.path.join(ROOT, "tools", ".work")
os.makedirs(WORK, exist_ok=True)

BABEL_OPEN = re.compile(r'<script type="text/babel"[^>]*>')

def read_html(path=HTML):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def extract_app(html):
    """Zerlegt die Standalone-HTML in (before, inner, after); inner ist der JSX-Quelltext
    des Babel-Moduls (ohne <script>-Tags). rebuild(extract(h)) == h (byte-identisch)."""
    m = BABEL_OPEN.search(html)
    if not m:
        raise SystemExit("FAIL: Babel-Block (<script type=\"text/babel\">) nicht gefunden")
    close = html.index("</script>", m.end())
    return html[:m.end()], html[m.end():close], html[close:]

def rebuild_app(before, inner, after):
    return before + inner + after

def extract_to_file(html, path=None):
    path = path or os.path.join(WORK, "app.jsx")
    before, inner, after = extract_app(html)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(inner)
    return before, inner, after, path

def roundtrip_ok(html):
    b, i, a = extract_app(html)
    return rebuild_app(b, i, a) == html

def md5_bytes(html):
    return hashlib.md5(html.encode("utf-8")).hexdigest(), len(html.encode("utf-8"))

# ---- Design-Token-Tabelle (Runde 11) -------------------------------------
# 40 Palette-Tokens (bit-identische Werte zur Vorversion) + 2 modusabhaengige Paare.
# PAL ist die JS-Seite, --mp-c-* die CSS-Seite; farbaudit.py prueft Wertgleichheit.
TOKENS = {
    # neutrale Flaechen/Tinten
    "white": "#ffffff",
    "slate200": "#e2e8f0", "slate300": "#cbd5e1", "slate500": "#64748b",
    "slate600": "#475569", "slate700": "#334155", "slate800": "#1e293b", "slate900": "#0f172a",
    "gray100": "#f1f3f5", "gray600": "#495057", "gray700": "#343a40", "gray900": "#212529",
    "stone300": "#d6d3d1", "stone500": "#78716c",
    # Akzentfamilien
    "red600": "#dc2626", "red700": "#c92a2a",
    "green100": "#f0fdf4", "green500": "#22c55e", "green600": "#2f9e44",
    "green700": "#15803d", "green800": "#166534", "green900": "#14532d",
    "teal700": "#0f766e",
    "amber100": "#fef3c7", "amber500": "#f59e0b", "amber600": "#d97706",
    "amber700": "#b45309", "amber800": "#92400e",
    "yellow100": "#fff3bf",
    "blue50": "#eff6ff", "blue100": "#dbeafe", "blue300": "#93c5fd",
    "blue500": "#3b82f6", "blue700": "#0369a1", "blue800": "#1d4ed8",
    "violet500": "#8b5cf6", "violet700": "#7c3aed",
    "sky300": "#74c0fc",
    "emerald500": "#10b981",
    "gold": "#ffd43b",
}
# Tier-2 (Runde 12): naechste Haeufigkeitsstufe des Long-Tails (Vorkommen >= 6),
# bit-identische Werte. Wird von farbaudit genauso geprueft wie TOKENS.
TOKENS2 = {
    "orange900": "#7c2d12", "goldDark": "#c9a227", "red900": "#7f1d1d",
    "orange600": "#e8590c", "steel400": "#8d99ae", "gray400": "#adb5bd",
    "yellow300": "#ffe066", "stone900": "#1c1917", "red400": "#fa5252",
    "amber50": "#fffbeb", "yellow400": "#facc15", "yellow500": "#eab308",
    "lake600": "#1971c2", "violet50": "#f5f3ff", "red50": "#fef2f2",
    "stone600": "#57534e", "cyan600": "#0891b2", "wood": "#c9a86a",
    "red500b": "#e03131", "red300": "#ff8787", "green200": "#b2f2bb",
    "amber400": "#fab005", "honey400": "#fbbf24", "orange950": "#78350f",
    "yellow50": "#fefce8", "mint100": "#dcfce7", "navy800": "#1e40af",
    "orange600b": "#ea580c", "orange50": "#fff4e6", "bark700": "#845c3f",
    "amber200": "#fde68a", "violet900": "#4c1d95", "red500": "#ef4444",
    "sand": "#d9c7a7", "goldLight": "#f5b942", "gray50": "#f8f9fa",
    "orange500": "#f59f00", "paper": "#fffdf9", "navy900": "#1e3a8a",
    "slate50": "#f8fafc", "rose600": "#e11d48",
}
# Tier-3 (Runde 13): kompletter Rest-Long-Tail (alle uebrigen Werte ausser Export-Templates),
# automatisch benannt t<hex> – bit-identisch. Export-Templates (document.write/.doc/.docx)
# bleiben bewusst roh, weil dort keine JS/CSS-Referenzen aufgeloest werden.
TOKENS3 = {}

# modusabhaengige Paare (hell/dunkel) - nur wo die App eh umschaltet
MODE_TOKENS = {"appbg": ("#87ceeb", "#0b1220"), "modeacc": ("#0369a1", "#38bdf8")}
# zusaetzliche JS-only Namen fuer die dunkel-Haelfte der Paare
PAL_EXTRA = {"appbgDark": MODE_TOKENS["appbg"][1], "modeaccDark": MODE_TOKENS["modeacc"][1]}

HEXRE = re.compile(r'#[0-9a-fA-F]{3,8}\b')

def norm_hex(h):
    h = h.lower()
    if len(h) == 4:
        h = '#' + h[1]*2 + h[2]*2 + h[3]*2
    if len(h) == 5:
        h = '#' + h[1]*2 + h[2]*2 + h[3]*2 + h[4]*2
    return h

# normierter Hex -> Token-Name (Palette + Tier-2 + Modus-Paare)
HEX2TOK = {norm_hex(v): k for k, v in TOKENS.items()}
HEX2TOK.update({norm_hex(v): k for k, v in TOKENS2.items()})
HEX2TOK.update({norm_hex(v): k for k, v in TOKENS3.items()})
HEX2TOK.update({norm_hex(v[0]): k for k, v in MODE_TOKENS.items()})
HEX2TOK.update({norm_hex(v[1]): k + "Dark" for k, v in MODE_TOKENS.items()})

def build_tokens3(src):
    """Sammelt den Rest-Long-Tail (nicht in HEX2TOK, nicht in Export-Zeilen) als TOKENS3."""
    import collections
    cnt = collections.Counter()
    for line in src.split("\n"):
        if re.search(r'd\.write|document\.write|innerHTML', line):
            continue
        for m in HEXRE.finditer(line):
            h = norm_hex(m.group(0))
            if h not in HEX2TOK:
                cnt[h] += 1
    TOKENS3.clear()
    for h in sorted(cnt):
        TOKENS3["t" + h[1:]] = h
        HEX2TOK[h] = "t" + h[1:]
    return len(TOKENS3)

def parse_pal(src):
    """Liest const PAL = {...} aus dem app.jsx und gibt name->hex zurueck.
    Zeilenkommentare werden vorher entfernt (sonst wuerden auskommentierte
    Eintraege faelschlich als definiert gelten)."""
    m = re.search(r'const PAL = \{(.*?)\n\};', src, re.S)
    if not m:
        return None
    body = re.sub(r'//[^\n]*', '', m.group(1))
    out = {}
    for mm in re.finditer(r'(\w+):\s*"(#[0-9a-fA-F]{3,8})"', body):
        out[mm.group(1)] = norm_hex(mm.group(2))
    return out

def parse_css_vars(src):
    """Liest die --mp-c-* Deklarationen aus den [data-mpdark]-Regeln.
    Rueckgabe: {name: {"hell": hex, "dunkel": hex-or-None}}"""
    out = {}
    for sel, mode in ((r'\[data-mpdark\]\s*\{', "hell"), (r'\[data-mpdark="1"\]\s*\{', "dunkel")):
        for m in re.finditer(sel + r'([^}]*)\}', src):
            for mm in re.finditer(r'(--mp-c-[\w-]+):\s*(#[0-9a-fA-F]{3,8})', m.group(1)):
                out.setdefault(mm.group(1)[7:], {"hell": None, "dunkel": None})
                out[mm.group(1)[7:]][mode] = norm_hex(mm.group(2))
    return out

def wcag_lum(hexstr):
    h = norm_hex(hexstr).lstrip('#')
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)

def contrast_ratio(h1, h2):
    l1, l2 = wcag_lum(h1), wcag_lum(h2)
    if l1 < l2: l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)

def composite_over(fg_hex, alpha, bg_hex):
    """fg mit Alpha ueber bg legen (deckend) -> hex"""
    f = norm_hex(fg_hex).lstrip('#'); b = norm_hex(bg_hex).lstrip('#')
    out = []
    for i in (0, 2, 4):
        fc = int(f[i:i+2], 16); bc = int(b[i:i+2], 16)
        out.append(round(fc * alpha + bc * (1 - alpha)))
    return '#%02x%02x%02x' % tuple(out)
