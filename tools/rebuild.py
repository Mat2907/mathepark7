# Rebuild: spitzt tools/.work/app.jsx byte-exakt in die Master-HTML zurueck.
#   python3 tools/rebuild.py           # rebuild + round-trip-check, schreibt die HTML neu
#   python3 tools/rebuild.py --check   # nur pruefen: rebuild(extract(html)) == html (byte-identisch)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

def main():
    check_only = "--check" in sys.argv
    html = M.read_html()
    before, inner, after = M.extract_app(html)
    work = os.path.join(M.WORK, "app.jsx")
    with open(work, encoding="utf-8") as f:
        new_inner = f.read()
    rebuilt = M.rebuild_app(before, new_inner, after)
    # Round-Trip: extract(rebuilt) muss == new_inner liefern, und rebuild(extract(html)) == html
    rt1 = M.rebuild_app(*M.extract_app(html)) == html
    b2, i2, a2 = M.extract_app(rebuilt)
    rt2 = i2 == new_inner
    md5, n = M.md5_bytes(rebuilt)
    print(f"round-trip: extract/rebuild stabil = {rt1 and rt2}  ({n} Bytes, md5 {md5})")
    if check_only:
        sys.exit(0 if (rt1 and rt2) else 1)
    if not (rt1 and rt2):
        print("FAIL: Round-Trip nicht byte-identisch – HTML wird NICHT geschrieben")
        sys.exit(1)
    with open(M.HTML, "w", encoding="utf-8", newline="") as f:
        f.write(rebuilt)
    print(f"OK: {os.path.basename(M.HTML)} neu geschrieben ({n} Bytes, md5 {md5})")

if __name__ == "__main__":
    main()
