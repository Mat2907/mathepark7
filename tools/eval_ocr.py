# eval_ocr.py – Evaluierung des eingebetteten OCR-Modells (CharNet) auf echten EMNIST-Testdaten.
#   python3 tools/eval_ocr.py [eval-data.json]
# Daten: Sample aus emnist-balanced TEST (IDX, transponiert wie im Training), 10/Klasse.
# Misst: Top-1-Accuracy gesamt + pro Klasse, Top-3, haeufigste Verwechslungen.
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib as M

URL = "file://" + M.HTML
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(M.WORK, "eval-data.json")

with open(DATA, encoding="utf-8") as f:
    data = json.load(f)
CLASSES = data["classes"]
samples = data["samples"]

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto(URL)
    pg.wait_for_function("window.__MP7_BOOT__ === true && !!window.__MP7_OCR_DEBUG__", timeout=90000)
    res = pg.evaluate("""(data) => {
      const D = window.__MP7_OCR_DEBUG__;
      const m = D.laden();
      const perClass = {}; let ok = 0, ok3 = 0; const conf = [];
      data.samples.forEach((s) => {
        const bild = Float32Array.from(s.img);
        const lg = D.logits(bild);
        const top = D.ocrTopK(lg, 3);
        const pred = top[0].i;
        const hit = pred === s.label;
        const hit3 = top.some((t) => t.i === s.label);
        if (hit) ok++;
        if (hit3) ok3++;
        let mx = -Infinity; for (const v of lg) if (v > mx) mx = v;
        let sum = 0; for (const v of lg) sum += Math.exp(v - mx);
        conf.push(1 / sum);
        const c = data.classes[s.label];
        perClass[c] = perClass[c] || { n: 0, ok: 0, wrong: {} };
        perClass[c].n++;
        if (hit) perClass[c].ok++;
        else perClass[c].wrong[data.classes[pred]] = (perClass[c].wrong[data.classes[pred]] || 0) + 1;
      });
      return { n: data.samples.length, top1: ok / data.samples.length, top3: ok3 / data.samples.length,
               confMittittel: conf.reduce((a, v) => a + v, 0) / conf.length, perClass };
    }""", {"classes": CLASSES, "samples": samples})
    b.close()

print(f"EMNIST balanced TEST-Sample: n={res['n']}")
print(f"Top-1-Accuracy: {res['top1']*100:.1f} %   Top-3: {res['top3']*100:.1f} %   mittlere Konfidenz: {res['confMittittel']:.3f}")
rows = []
for c, v in sorted(res["perClass"].items(), key=lambda kv: kv[1]["ok"] / kv[1]["n"]):
    wrong = ", ".join(f"{k}x{n}" for k, n in sorted(v["wrong"].items(), key=lambda kv: -kv[1])[:3])
    rows.append(f"  {c!r}: {v['ok']}/{v['n']} ({v['ok']/v['n']*100:.0f} %)" + (f"  falsch-> {wrong}" if wrong else ""))
print("Pro Klasse (aufsteigend):")
print("\n".join(rows))
print("GATE:", "PASS (>= 85 % Top-1)" if res["top1"] >= 0.85 else "FAIL (< 85 % Top-1)")
