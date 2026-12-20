# Logik-Tests 9/9 – pure Helper-Funktionen des App-Moduls werden per Playwright/Chromium
# ausgefuehrt und gegen Sollwerte geprueft (9 Testgruppen, Einzelergebnisse im Log).
# Aufruf: python3 tools/logik_tests.py [app.jsx]
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp7lib

# top-level Deklarationen, die die Tests brauchen (inkl. Abhaengigkeiten)
NEED = ["pick", "ri", "fmtN", "plainRT", "typo", "TEILB", "sup", "supS", "deF",
        "figGgt", "figArc", "numVal", "numEq", "normTxt", "antwortTreffer",
        "checkAntwort", "teileVon", "teilPunkte", "zwSchritte", "stepsFromLösung",
        "resplit", "isoKW", "afbSumOf", "examTotal", "NOTE_TH", "noteZiffer", "noteOfP15",
        "STIFT_BREITEN", "inkPkt", "inkRadier", "inkToSvg",
        "OCR_SYMBOL_ABSTAND", "OCR_LEERZEICHEN", "OCR_MOCK_ZEICHEN",
        "inkSegmentiere", "inkAssemblierText",
        "OCR_WORK", "OCR_SIZE", "OCR_BOX", "OCR_STROKE", "OCR_CONF_SCHWELLE",
        "ocrDilate", "ocrStrokeWidth", "ocrSymbolBild", "ocrTopK",
        "ocrConf", "ocrHeuristik", "ocrOperator", "ocrTextFertig", "ocrKomponenten"]

def extract_decls(src, names):
    lines = src.splitlines()
    starts = {}
    for i, l in enumerate(lines):
        m = re.match(r'^(const|let|function|class)\s+([A-Za-z_$][\w$]*)', l)
        if m and m.group(2) in names and m.group(2) not in starts:
            starts[m.group(2)] = i
    out = []
    for name, start in sorted(starts.items(), key=lambda kv: kv[1]):
        end = len(lines)
        for j in range(start + 1, len(lines)):
            if re.match(r'^(const|let|function|class)\s+[A-Za-z_$]', lines[j]):
                end = j
                break
        out.append("\n".join(lines[start:end]))
    return "\n\n".join(out)

TEST_JS = r"""
const T = [];
const A = (name, cond) => T[T.length-1].ok = T[T.length-1].ok && !!cond;
function t(name) { T.push({ name, ok: true }); }
// 1 ggT / Bruch-Kuerzung
t('1 figGgt (Kuerzung)');
A('figGgt(12,18)=6', figGgt(12,18)===6); A('figGgt(7,5)=1', figGgt(7,5)===1);
A('figGgt(-8,12)=4', figGgt(-8,12)===4); A('figGgt(0,5)=5', figGgt(0,5)===5);
// 2 Hochexponenten inkl. Minus als tiefgestelltes ⁻
t('2 sup/supS (Hochexponenten)');
A('sup(10)=¹⁰', sup(10)==='¹⁰'); A('supS(-3)=⁻³', supS(-3)==='⁻³'); A('supS(25)=²⁵', supS(25)==='²⁵');
// 3 deF de-DE
t('3 deF (deutsche Dezimalzahl)');
A('deF(1234.567)="1.234,57"', deF(1234.567)==='1.234,57'); A('deF(0.5,1)="0,5"', deF(0.5,1)==='0,5');
// 4 numVal/numEq (Antwortlogik: Komma/Punkt egal, Toleranz)
t('4 numVal/numEq (numerischer Vergleich)');
A('numVal("1234,5")=1234.5', numVal('1234,5')===1234.5); A('numVal("3,5")=3.5', numVal('3,5')===3.5);
A('numEq(2,2.0)=true', numEq(2,2.0)===true); A('numEq(1,2)=false', numEq(1,2)===false);
// 5 antwortTreffer/checkAntwort (toleranter Loesungsvergleich)
t('5 antwortTreffer/checkAntwort (Loesungsvergleich)');
A('antwortTreffer(12, "x = 12")', antwortTreffer(normTxt('x = 12'), 'x = 12')===true);
A('checkAntwort("30 Minuten") ok', checkAntwort('30 Minuten', {hilfen:['Rechne.','**30 Minuten**']}).ok===true);
A('checkAntwort falsch', checkAntwort('31 Minuten', {hilfen:['Rechne.','**30 Minuten**']}).ok===false);
A('checkAntwort Segment', checkAntwort('12 und 19', {hilfen:['x','**12 und 19**']}).ok===true);
// 6 teileVon (Teilpunkte)
t('6 teileVon (Teilpunkte)');
const tv = teileVon({teile:[{text:'a'},{text:'b'}]}, 5);
A('teileVon(5P, 2 Teile) = 2.5/2.5', tv && tv[0].p===2.5 && tv[1].p===2.5);
const tv2 = teileVon({teile:[{text:'a'},{text:'b'}], teileP:[3,1]}, 8);
A('teileVon(8P, Gewichte 3:1) = 6/2', tv2 && tv2[0].p===6 && tv2[1].p===2);
// 7 stepsFromLösung/resplit (Zwischenschritte, Punktesumme bleibt erhalten)
t('7 stepsFromLösung/resplit (Zwischenschritte)');
const st = stepsFromLösung({loesung:'a; b; c', punkte:4});
A('3 Schritte', st.length===3); A('Punktesumme = 4', Math.abs(st.reduce((a,s)=>a+s.p,0)-4)<1e-9);
// 8 isoKW (Kalenderwoche)
t('8 isoKW (Kalenderwoche)');
A('isoKW(21.11.2026)=47', isoKW(new Date(2026,10,21))===47);
// 9 Formeltypografie + AFB-Summe + Notenlogik (Ziffernnoten 1-6 / 15-Punkte)
t('9 Formeltypografie (typo/plainRT) + AFB-Summe + Notenlogik');
A('typo("5 - 3") = "5 − 3"', typo('5 - 3')==='5 − 3'); A('typo("3-4") bleibt "3-4"', typo('3-4')==='3-4');
A('plainRT("**fett** «2;3»")', plainRT('**fett** «2;3»')==='fett (2 über 3)');
const s = afbSumOf([{afb:'I',punkte:4},{afb:'II',punkte:6}]);
A('afbSumOf I=4 II=6 III=0', s.I===4 && s.II===6 && s.III===0);
A('examTotal=10', examTotal([{afb:'I',punkte:4},{afb:'II',punkte:6}])===10);
// noteZiffer: Prozent -> Ziffernnote nach NOTE_TH (92/81/67/50/30)
A('noteZiffer(92,100)=1', noteZiffer(92,100)==='1'); A('noteZiffer(81,100)=2', noteZiffer(81,100)==='2');
A('noteZiffer(67,100)=3', noteZiffer(67,100)==='3'); A('noteZiffer(50,100)=4', noteZiffer(50,100)==='4');
A('noteZiffer(30,100)=5', noteZiffer(30,100)==='5'); A('noteZiffer(29.9,100)=6', noteZiffer(29.9,100)==='6');
A('noteZiffer(28,30)=1 (93,3 %)', noteZiffer(28,30)==='1'); A('noteZiffer(24.3,30)=2 (81 %)', noteZiffer(24.3,30)==='2');
A('noteZiffer(0,30)=6', noteZiffer(0,30)==='6'); A('noteZiffer(15,0)=6 (maxP=0)', noteZiffer(15,0)==='6');
// noteOfP15: 15-Punkte -> Ziffernnote (13/10/7/4/1)
A('noteOfP15(13)=1', noteOfP15(13)==='1'); A('noteOfP15(10)=2', noteOfP15(10)==='2'); A('noteOfP15(7)=3', noteOfP15(7)==='3');
A('noteOfP15(4)=4', noteOfP15(4)==='4'); A('noteOfP15(1)=5', noteOfP15(1)==='5'); A('noteOfP15(0)=6', noteOfP15(0)==='6');
// Rechenweg-Ink (Stift-Werkzeug): normalisierte Punkte, Radiergummi, SVG-Export
A('inkPkt(50,25,100,50,0.8,1700)=[0.5,0.5,0.8,1700]', JSON.stringify(inkPkt(50,25,100,50,0.8,1700))===JSON.stringify([0.5,0.5,0.8,1700]));
A('inkPkt ohne Druck/Zeit: pr=0.5, t=0', inkPkt(0,0,10,10,null)[2]===0.5 && inkPkt(0,0,10,10,null)[3]===0);
A('inkRadier entfernt nur getroffene Striche', inkRadier([{p:[[0.5,0.5,0.5]]},{p:[[0.1,0.1,0.5]]}],[0.5,0.5],0.05).length===1);
A('inkToSvg enthaelt polyline mit Punkten', inkToSvg([{c:"#dc2626",w:1,p:[[0,0,0.5],[1,1,0.5]]}],800,600).indexOf('<polyline points="0,0 800,600"')>=0);
A('inkToSvg leer = nur svg-Tags', inkToSvg([],800,600).indexOf('<polyline')===-1);
// 16a Schrifterkennung: Segmentierung + Assemblierung (Mock „□“)
const seg2 = inkSegmentiere([{p:[[0.10,0.40,0.5],[0.12,0.60,0.5]]},{p:[[0.50,0.40,0.5],[0.52,0.60,0.5]]}], 600, 600);
A('inkSegmentiere: 2 entfernte Striche = 2 Symbole', seg2.length===2);
const seg1 = inkSegmentiere([{p:[[0.10,0.40,0.5],[0.12,0.60,0.5]]},{p:[[0.125,0.40,0.5],[0.15,0.60,0.5]]}], 600, 600);
A('inkSegmentiere: 2 nahe Striche = 1 Symbol', seg1.length===1);
A('Assemblier: grosse Luecke -> Leerzeichen', inkAssemblierText(seg2,600,600,()=>'□')==='□ □');
A('Assemblier: kleine Luecke -> kein Leerzeichen', inkAssemblierText(seg1,600,600,()=>'□')==='□');
A('Assemblier: leer = ""', inkAssemblierText([],600,600,()=>'□')==='');
// 16b Modell-Preprocessing/Inferenz (rein): Symbol -> 28x28-Bild, Top-k, Dilation
const bild = ocrSymbolBild({x0:0.1,y0:0.4,x1:0.2,y1:0.6}, [{p:[[0.12,0.42,0.5],[0.14,0.58,0.5]], w:1, c:'#000'}], 600, 600);
A('ocrSymbolBild: 784 Werte, Tinte > 0', bild.length===784 && Array.from(bild).reduce((a,b)=>a+b,0) > 1);
A('ocrSymbolBild: leeres Symbol -> Summe 0', Array.from(ocrSymbolBild({x0:0.1,y0:0.4,x1:0.2,y1:0.6}, [], 600, 600)).reduce((a,b)=>a+b,0)===0);
const top1 = ocrTopK([0.1, 2.5, -1], 1);
A('ocrTopK: groesstes Logit zuerst', top1[0].i===1 && Math.abs(top1[0].v-2.5)<1e-9);
A('ocrDilate: 3x3 hebt Zentrum an', ocrDilate(new Float32Array([0,0,0,0,1,0,0,0,0]),3,3,3)[4]===1);
A('ocrStrokeWidth: Einzellinie ~2', Math.abs(ocrStrokeWidth(new Float32Array([0,1,0,0,1,0,0,1,0]),3,3)-2)<0.01);
// 16c: Heuristik, Konfidenz, Operatoren (synthetische 28x28-Bilder), Layout (Bruch/Hochzahl)
A('ocrHeuristik: L schmal+hoch -> 1', ocrHeuristik('L',{x0:0.1,y0:0.4,x1:0.15,y1:0.8})==='1');
A('ocrHeuristik: L breit -> bleibt L', ocrHeuristik('L',{x0:0.1,y0:0.4,x1:0.3,y1:0.7})==='L');
A('ocrConf: [2,0] ~ 0.88 (Softmax)', Math.abs(ocrConf([2,0]) - 0.8808) < 0.001);
const mk = (fn) => { const b = new Float32Array(784); for (let y=0;y<28;y++) for (let x=0;x<28;x++) if (fn(x,y)) b[y*28+x]=1; return b; };
A('ocrOperator: Minus', ocrOperator(mk((x,y)=> y>=13 && y<=14 && x>=4 && x<=23))==='−');
A('ocrOperator: Gleich', ocrOperator(mk((x,y)=> (y===10||y===16) && x>=4 && x<=23))==='=');
A('ocrOperator: Plus', ocrOperator(mk((x,y)=> (y===14 && x>=6 && x<=21) || (x===14 && y>=6 && y<=21)))==='+');
A('ocrOperator: Schraegstrich', ocrOperator(mk((x,y)=> x===23-y))==='/');
A('ocrOperator: Punkt Mitte -> Malpunkt', ocrOperator(mk((x,y)=> x>=13 && x<=14 && y>=13 && y<=14))==='·');
A('ocrOperator: Punkt tief -> Komma', ocrOperator(mk((x,y)=> x>=13 && x<=14 && y>=23 && y<=24))===',');
A('ocrOperator: Digit-Bild -> null', ocrOperator(mk((x,y)=> x>=10 && x<=17 && y>=6 && y<=21 && (x===10||x===17||y===6||y===21)))===null);
const bar = [{p:[[0.2,0.5,0.5],[0.5,0.5,0.5]]}];
const symF = [{x0:0.28,y0:0.35,x1:0.36,y1:0.45},{x0:0.28,y0:0.55,x1:0.36,y1:0.65}];
A('ocrTextFertig: Bruch', ocrTextFertig(symF, ['2','3'], bar, 600, 600)==='(2)/(3)');
const symE = [{x0:0.1,y0:0.5,x1:0.2,y1:0.7},{x0:0.22,y0:0.35,x1:0.28,y1:0.45}];
A('ocrTextFertig: Hochzahl', ocrTextFertig(symE, ['2','3'], [], 600, 600)==='2^3');
const symS = [{x0:0.1,y0:0.5,x1:0.2,y1:0.7},{x0:0.7,y0:0.5,x1:0.8,y1:0.7}];
A('ocrTextFertig: grosse Luecke -> Leerzeichen', ocrTextFertig(symS, ['7','1'], [], 600, 600)==='7 1');
// 16d: Klammern, %, × (synthetische 28x28-Bilder)
const arcL = mk((x,y)=> y>=4 && y<=23 && Math.abs(x - (14 - 8*Math.sqrt(Math.max(0,1-((y-14)/10)**2)))) < 1.2);
const arcR = mk((x,y)=> y>=4 && y<=23 && Math.abs(x - (14 + 8*Math.sqrt(Math.max(0,1-((y-14)/10)**2)))) < 1.2);
A('ocrOperator: ( und )', ocrOperator(arcL)==='(' && ocrOperator(arcR)===')');
A('ocrOperator: senkrechter Strich ist KEINE Klammer', ocrOperator(mk((x,y)=> x===14 && y>=4 && y<=23))===null);
const prozent = mk((x,y)=> x===23-y || (x>=5&&x<=6&&y>=5&&y<=6) || (x>=21&&x<=22&&y>=21&&y<=22));
A('ocrOperator: %', ocrOperator(prozent)==='%');
const kreuz = mk((x,y)=> Math.abs(x-y)<1.2 || Math.abs(x-(27-y))<1.2);
A('ocrOperator: × (beide Diagonalen)', ocrOperator(kreuz)==='×');
A('ocrOperator: / bleibt /', ocrOperator(mk((x,y)=> x===23-y))==='/');
A('ocrKomponenten: % hat 3 Komponenten', ocrKomponenten(prozent,28).length===3);
// 16d Bugfix: Nullhoehen (waagerechte Striche) duerfen den Median nicht auf 0 ziehen
const segM = inkSegmentiere([{p:[[0.45,0.56,0.5],[0.58,0.56,0.5]]},{p:[[0.45,0.61,0.5],[0.58,0.61,0.5]]},{p:[[0.14,0.45,0.5],[0.28,0.45,0.5]]},{p:[[0.16,0.45,0.5],[0.28,0.8,0.5]]},{p:[[0.8,0.42,0.5],[0.8,0.82,0.5]]}], 736, 195);
A('inkSegmentiere: "="-Balken verschmelzen trotz Nullhoehen-Median', segM.length===3);
return T;
"""

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(mp7lib.WORK, "app.jsx")
    src = open(path, encoding="utf-8").read()
    missing = [n for n in NEED if not re.search(r'^(const|let|function|class)\s+' + n + r'\b', src, re.M)]
    if missing:
        print("FAIL logik: Deklarationen fehlen:", missing); sys.exit(1)
    decls = extract_decls(src, NEED)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.set_content("<html><body></body></html>")
        results = pg.evaluate("(code) => { " + decls + "\n" + TEST_JS + " }", "")
        b.close()
    n_ok = sum(1 for r in results if r["ok"])
    for r in results:
        print(("PASS" if r["ok"] else "FAIL"), "logik:", r["name"])
    print(f"logik-tests: {n_ok}/{len(results)} Testgruppen bestanden")
    sys.exit(0 if n_ok == len(results) and len(results) == 9 else 1)

if __name__ == "__main__":
    main()
