# MathePark 7 – Konzept: Handschrifterkennung („Show your work" → auswertbar)

Branch `vibe/konzept-schrifterkennung` (aufgebaut auf `feature/ink-show-your-work`, PR #7).
Dieses Dokument ist ein **Vorschlag/Konzept**, noch keine Implementierung. Es respektiert den
Arbeitsmodus (`mathepark7-validierung.md`): Standalone-HTML, kein npm/Bundling, offline-first,
DSGVO, Prüf-Suite nach jedem Edit.

## 1. Ziel und Nicht-Ziel

**Ziel:** Die per Stift (Runde 15, `RechenwegOverlay`, Ink in `mp7_ink_v1`) geschriebene **Antwort**
soll erkannt und in das bestehende Antwortfeld übernommen werden, damit der **bestehende**
Prüfpfad `checkAntwort(check[k], a)` (`app.jsx:9198`) unverändert weiterlaufen kann.

**Nicht-Ziel (bewusst):** Der freie Rechenweg-Text wird **nicht** erkannt/ausgewertet – zu aufwendig,
DSGVO-heikel (freie Texte von Minderjährigen) und didaktisch nicht nötig. Der Rechenweg bleibt
„show your work" (visuell, lokal, nie übertragen). Kein volles HMER (handwritten mathematical
expression recognition → LaTeX) – siehe §4.

## 2. Randbedingungen

- Eine Datei `MathePark7_Lehrer-Edition-4.html` (aktuell 19.625.244 B). Modellgewichte müssen
  **eingebettet** werden (base64 in einem eigenen `<script>`-Block oder JSON-Feld), weil `file://`
  kein XHR/Fetch auf Sidecar-Dateien erlaubt. Budget-Vorschlag: HTML bleibt **< 25 MB**.
- **Offline-first, kein Server:** alle Inferenz lokal im Browser. Server-APIs (Mathpix,
  Microsoft Math Solver, MyScript Cloud) sind ausgeschlossen (DSGVO, Offline-Pflicht).
- Apple: Es gibt **keine** öffentliche Web-API für Apples native Handschrifterkennung (Scribble) –
  das scheidet als „gratis"-Option aus.
- didakt-ci: Erkennung ist **Eingabe**, keine Hilfe. Die 3 gestuften Hilfen je Aufgabe bleiben exakt;
  der „Erkennen"-Button darf nicht als Hilfe gelabelt sein.
- Pipeline: Extraktion → Edit → Prüf-Suite → Babel → Rebuild → Round-Trip byte-identisch.

## 3. Ist-Zustand (Runde 15)

- Ink-Modell: `mp7_ink_v1 = { v:1, aufgaben: { "<stunde>-<si>-<ai>": [ { c, w, p: [[nx,ny,pr]…] } ] } }`.
  Punkte sind **normalisiert (0–1) + Druck**, aber **ohne Zeitstempel** und ohne Strich-IDs.
- Für Segmentierung (Striche → Symbole gruppieren) brauchen wir **zeitliche Ordnung und Strich-Gruppierung**:
  Erweiterung auf `p: [[nx,ny,pr,t]…]` (t = `e.timeStamp`), abwärtskompatibel (alte Daten ohne t
  werden als ein Symbol behandelt bzw. per Geometrie segmentiert). Key bleibt `mp7_ink_v1` mit
  optionalem 4. Punkt – oder sauber: `mp7_ink_v2`, Migration liest v1.

## 4. Architektur-Vorschlag (4 Stufen, alles lokal)

```
Striche (mp7_ink_v1/v2)
  → 1. Segmentierung: Striche nach zeitlicher Lücke + räumlicher Nähe zu Symbol-Boxen gruppieren
       (reine Geometrie, testbar in logik-tests)
  → 2. Symbolklassifikation: jede Box wird auf 28×28 gerendert (DPR-unabhängig) → CNN → Klasse + Konfidenz
  → 3. Layout/Struktur (light): Grundlinie, Ober-/Unterlängen → Hochzahl/Tiefzahl, Bruchstrich-Position
       (einfache Regeln, kein großes Modell)
  → 4. Assemblierung: Symbolstrom + Leerzeichen (große Lücken) → Text (z. B. „2·x = 5" oder „62 %")
  → Übergabe an bestehendes Antwortfeld check[k] (editierbar!) → „✅ Prüfen" wie gehabt
```

**Warum kein komplettes HMER (WAP/CoMER/LaTeX-OCR)?** Stand 2026: SOTA-HMER-Modelle sind
server-/desktop-tauglich, nicht quantisiert für Mobile-Web verfügbar; ein mobiler Offline-PWA-Ansatz
erreicht damit nur ~12 % exakte Treffer. **Symbol-CNN + geometrisches Layout** ist der realistische Sweet
Spot für kurze Antworten (Zahl, Term, „62 %“, „x = 3").

## 5. Modell-Optionen (Tabelle)

| Option | Offline | Größe (int8/quantisiert, base64) | Erwartete Genauigkeit | Bewertung |
|---|---|---|---|---|
| **A. TFJS + EMNIST-CNN (digits+letters+Operator-Klassen), via esm.sh-Importmap** | ja | ~0,5–2 MB (+~33 % base64) | Ziffern > 98 %, Buchstaben ~90 % (EMNIST balanced ~90 %), eigene Klassen für `− · = + × % ( ) / , .` | **empfohlen** – tfjs passt zur bestehenden Importmap-Architektur |
| B. ONNX Runtime Web (WASM) | ja | ähnlich, plus WASM-Binär (~1 MB) | gleich | machbar, zusätzliches Dependency + WASM-Embedding |
| C. Reine Vanilla-JS-CNN-Inferenz (quantisierte Gewichte als number-Arrays) | ja | ~0,3–1 MB | gleich | kein neues Dependency, volle Kontrolle, aber eigener Inferenz-Code |
| D. Server-APIs (Mathpix, MS Math, MyScript Cloud) | nein | – | hoch | **ausgeschlossen** (DSGVO/Offline) |
| E. Apple Scribble/native | – | – | hoch | **nicht verfügbar** für Web/Safari |
| F. LaTeX-OCR / WAP / CoMER | lokal nein | 50–500 MB | hoch | **zu groß** für Standalone-Mobile-Web |

Empfehlung: **A** (tfjs per bestehender esm.sh-Importmap, CPU-Backend reicht für 28×28-CNN; WASM optional
später), Gewichte int8-quantisiert + base64 in eigenem Script-Block, **Lazy load** erst beim ersten
Klick auf „🔍 Erkennen" (kein Boot-Cost).

## 6. Erwartete Qualität (ehrlich)

- Isolierte Ziffern/Operatoren: > 95–98 %.
- Buchstaben (EMNIST balanced): ~90 %; typische Verwechslungen `l/1`, `O/0`, `S/5` →
  Nachbearbeitung über die **bestehenden** Normalisierungen (`normTxt`, `numVal`/`numEq`) und
  Editierbarkeit des Ergebnisses im Antwortfeld.
- Ganze Ausdrücke: Zeichenfehlerrate (CER) realistisch 5–15 % ohne Strukturstufe, mit Layout-Stufe
  für Brüche/Hochzahlen besser. Ship-Gate: CER < 5 % auf Ziffern-Testset aus den `antwort:`-Feldern
  der 596 Aufgaben (synthetisch gerendert + reale Stichprobe).
- Performance iPad/Safari: CPU-Inferenz pro Symbol < 50 ms → ganze Karte < 1 s. Ziel: < 300 ms
  für typische Antworten.

## 7. UX-Vorschlag

- Neuer Button **„🔍 Erkennen"** in der Overlay-Werkzeugleiste (neben 🧽/↩️/🗑️), Touch ≥ 40 px,
  aria-label, PAL-Tokens (farbaudit/kontrast grün).
- Ablauf: Klick → Segmentierung+Modell lokal → erkannter Text landet **editierbar** im Antwortfeld
  (`check[k]`) → Schüler/Lehrer korrigiert ggf. → „✅ Prüfen" wie gehabt. **Nie Auto-Submit.**
- Niedrige Konfidenz (< Schwelle, z. B. 0,7) → Symbol wird im Feld markiert + Hinweis „bitte
  prüfen/tippen"; Ink bleibt gespeichert.
- Dark Mode: Ergebnis im Antwortfeld, keine neuen Farben nötig.

## 8. Daten, Training, DSGVO

- Basis: EMNIST (balanced) + eigene Klassen für Mathezeichen (kleiner, selbst gelabelter Satz
  aus öffentlich verfügbaren Handschrift-Samples, z. B. MathWriting-Auszug für Symbole).
- Optional: Opt-in-Datenspende **pseudonymisiert, lokal auf dem Gerät**, nie automatisch – nur mit
  Einwilligung (Eltern/SuS), zur Feinabstimmung. Ohne Einwilligung: nur vortrainiertes Modell.
- Keine Handschrift verlässt das Gerät; keine Telemetrie. Ink bleibt in `localStorage`.

## 9. Code-Integration (konkrete Stellen)

- `inkPkt` um `t` (timeStamp) erweitern; `RechenwegOverlay` speichert optional 4. Wert.
- Neues Modul `// <Schrifterkennung>`: reine Funktionen `inkSegmentiere(strokes)` → Symbol-Boxen,
  `inkTextAssemblieren(symbole)` → String (beide in `logik_tests.py` Gruppe 9 testen, weiterhin 9/9 Gruppen).
- `RechenwegOverlay` bekommt Prop `onRecognized(text)`; LessonPanel setzt `setCheck(c => ({...c, [k]: text}))`.
- `pruef()`/`checkAntwort` bleiben unverändert – Erkennung ist nur eine Eingabequelle.
- Prüf-Suite: zusätzlich Modell-Hash gepinnt (Check gegen Checksumme im Script-Block), Größen-Budget
  (< 25 MB), round-trip byte-identisch wie gehabt; babel createElement-Zahl notieren.

## 10. Risiken & Trade-offs

- ~90 % Buchstaben-Genauigkeit heißt: Ergebnis immer editierbar anzeigen, nie blind übernehmen.
- Dateigröße wächst um ~1–3 MB (Gewichte) – gegen 19,6 MB bestand ok, aber im Changelog dokumentieren.
- tfjs-CPU auf alten Geräten langsam → Lazy load + „Erkennen" erst on demand; Fallback: tippen.
- Kein echtes HMER: komplexe Terme (verschachtelte Brüche) bleiben unerkannt → bewusst nur
  „Antwort-Ebene" (Zahl/Term/%/Gleichung), Rechenweg bleibt visuell.

## 11. Umsetzungsreihenfolge (Vorschlag)

1. **Runde 16a:** Segmentierung + Assembler + „🔍 Erkennen"-Button mit **Mock** (gibt Symbol-Boxen als Text-Platzhalter zurück) + UI + Tests; noch kein Modell. → reviewbar, klein.
2. **Runde 16b:** tfjs + int8-EMNIST-CNN + Operator-Klassen, Gewichte base64 eingebettet, Lazy load.
3. **Runde 16c:** Layout-Stufe (Bruchstrich, Hochzahl) per Geometrie.
4. **Runde 16d:** Evaluierung (CER auf antwort-Set), Ship-Gate, optional Opt-in-Datenspende.
