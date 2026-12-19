# Babel-Validierung: transformiert das extrahierte JSX-Modul mit @babel/standalone
# (preset react, classic runtime) im echten Chromium und notiert die
# createElement-Zahl des transformierten Codes.
# Aufruf: python3 tools/babel_check.py [app.jsx]   (Netzwerk noetig: unpkg.com)
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.set_content('<html><head><script src="https://unpkg.com/@babel/standalone@7.24.7/babel.min.js"></script></head><body></body></html>')
        pg.wait_for_function("window.Babel !== undefined", timeout=60000)
        res = pg.evaluate("""(src) => {
            try {
                const out = Babel.transform(src, { presets: ['react'], filename: 'app.jsx' });
                const n = (out.code.match(/createElement/g) || []).length;
                return { ok: true, createElement: n, bytes: out.code.length };
            } catch (e) {
                return { ok: false, err: String(e && e.message || e) };
            }
        }""", src)
        b.close()
    if not res.get("ok"):
        print("FAIL babel:", res.get("err", "unbekannter Fehler")[:2000])
        sys.exit(1)
    print(f"PASS babel: JSX transformiert OK; createElement-Zahl = {res['createElement']}; Output {res['bytes']} Bytes")
    print("babel-check: OK")
    sys.exit(0)

if __name__ == "__main__":
    main()
