# MathePark7-Pruef-Suite – kompletter Lauf nach JEDEM Edit (siehe mathepark7-validierung.md).
#
#   python3 tools/pruefsuite.py            # kompletter Lauf gegen die Master-Datei im Repo
#
# Ablauf: Extraktion (HTML -> tools/.work/app.jsx) -> Round-Trip-Check (byte-identisch)
#   -> check2 -> farbaudit -> didakt-ci -> fig-audit -> logik-tests (9/9)
#   -> kontrast-audit (hell+dunkel) -> babel-validierung (createElement-Zahl)
# Exit-Code 0 = alle Checks gruen.
import subprocess, sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

TOOLS = os.path.dirname(os.path.abspath(__file__))

def run(name, script, extra=None):
    cmd = [sys.executable, os.path.join(TOOLS, script)] + (extra or [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    print(f"\n===== {name} =====")
    print(out)
    return r.returncode == 0

def main():
    html = M.read_html()
    md5, nbytes = M.md5_bytes(html)
    print(f"Master-Datei: {os.path.basename(M.HTML)}  {nbytes} Bytes  md5 {md5}")
    b, i, a, app_path = M.extract_to_file(html)
    print(f"Extraktion: app.jsx ({len(i.encode('utf-8'))} Bytes) -> {app_path}")
    rt = M.roundtrip_ok(html)
    print(("PASS" if rt else "FAIL"), "round-trip: rebuild(extract(html)) == html (byte-identisch)")
    results = [("round-trip", rt)]
    for name, script in [
        ("check2 (Struktur+Zaehler 67/596, Modul-Guard, TDZ)", "check2.py"),
        ("farbaudit (Design-Tokens)", "farbaudit.py"),
        ("didakt-ci", "didakt_ci.py"),
        ("fig-audit", "fig_audit.py"),
        ("logik-tests 9/9", "logik_tests.py"),
        ("kontrast-audit (WCAG AA hell+dunkel)", "kontrast_audit.py"),
        ("babel-validierung", "babel_check.py"),
    ]:
        results.append((name, run(name, script, [app_path])))
    print("\n===== Ergebnis =====")
    allok = True
    for name, ok in results:
        print(("PASS" if ok else "FAIL"), "-", name)
        allok = allok and ok
    print(f"\npruefsuite: {'ALLE CHECKS GRUEN' if allok else 'FEHLGESCHLAGEN'}  ({datetime.datetime.now().isoformat(timespec='seconds')})")
    print(f"Stand: {nbytes} Bytes, md5 {md5}")
    sys.exit(0 if allok else 1)

if __name__ == "__main__":
    main()
