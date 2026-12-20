# inject_ocr_model.py – bettet das OCR-Modell (CharNet, EMNIST balanced, MIT) als eigenen
# <script data-mp7-ocr>-Block VOR den Babel-Block in die Master-HTML ein (idempotent).
# Die Extraktions-/Rebuild-Pipeline (mp7lib) zerlegt nur den Babel-Block – der Modell-Block
# liegt im "before"-Teil und bleibt bei rebuild(extract(html)) byte-identisch erhalten.
#
#   python3 tools/inject_ocr_model.py [pfad-zur-model-js]   (Default: tools/.work/ocr-model.js)
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

MARKER_OPEN = '<script data-mp7-ocr>'
RE_BLOCK = re.compile(r'<script data-mp7-ocr>.*?</script>', re.S)

def main():
    model_js = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "ocr-model.js")
    with open(model_js, encoding="utf-8") as f:
        js = f.read().strip()
    assert "</script" not in js, "Modell-JS darf kein </script> enthalten (base64 ist sicher)"
    html = M.read_html()
    block = MARKER_OPEN + "\n" + js + "\n</script>"
    if RE_BLOCK.search(html):
        html2 = RE_BLOCK.sub(lambda _: block, html, count=1)
        print("bestehender Modell-Block ersetzt")
    else:
        m = M.BABEL_OPEN.search(html)
        assert m, "Babel-Block nicht gefunden"
        html2 = html[:m.start()] + block + "\n" + html[m.start():]
        print("Modell-Block vor Babel-Block eingefuegt")
    assert M.roundtrip_ok(html2), "Round-Trip nach Injektion nicht byte-identisch!"
    with open(M.HTML, "w", encoding="utf-8", newline="") as f:
        f.write(html2)
    md5, n = M.md5_bytes(html2)
    print(f"OK: {n} Bytes, md5 {md5}")

if __name__ == "__main__":
    main()
