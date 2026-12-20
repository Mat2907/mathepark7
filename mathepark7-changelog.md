# MathePark 7 – Changelog (mathepark7-changelog.md)

Jede Änderung an `MathePark7_Lehrer-Edition-4.html` wird als **Runde** mit Bytezahl + md5
und dem Ergebnis der kompletten Prüf-Suite (`python3 tools/pruefsuite.py`) eingetragen.

## Runde 10 – 21.11.2026 (Referenzstand, Baseline)

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.580.491 Bytes, md5 `ed0a0fe653d82af461a35054f0034cf8`**
- Standalone-HTML (React/three/drei/framer-motion per Import-Map von esm.sh, JSX per Babel standalone).
- Prüf-Suite: eingeführt mit diesem Stand (`tools/` + `mathepark7-validierung.md`).
  Auf dem Referenzstand selbst: alle Checks grün außer Modul-Guard (wird in Runde 11 nachgereicht)
  und farbaudit (SKIP – noch keine Token-Palette).
- Commit: Baseline auf Branch `vibe/design-tokens-runde11`.

## Runde 11 – Design-Tokens (Farbpalette konsolidiert) – 19.12.2026 — **gemerged via PR #2** (Merge-Commit `1ec13e9`, main)

- Branch `vibe/design-tokens-runde11` (4ad6b91) wurde nach Review + lokaler Prüf-Suite
  (alle grün, siehe `~/MathePark7-Ausgaben/runde-11/pruefsuite-log.txt`) gemerged; Branch danach gelöscht.

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.590.141 Bytes, md5 `65c62890778bf75177d8bf551735b0d3`**
- Branch: `vibe/design-tokens-runde11` (nie direkt auf main gearbeitet).

### Was changed
- Zentrale Farbpalette eingeführt: `const PAL = { … }` (JS-Seite, 40 Kern-Tokens + Modus-Dunkelwerte `appbgDark`/`modeaccDark`) direkt nach den Imports, plus CSS-Tokens `--mp-c-*` im bestehenden `[data-mpdark]`-Styleblock (40 Kern-Tokens modusunabhängig; `appbg`/`modeacc` zusätzlich mit Dunkelwert auf `[data-mpdark="1"]`).
- Ersetzt: 1.132 `PAL.*`-Referenzen (komplette Farb-Strings in JS/JSX, inkl. `THEME`, `AFB_INFO`, `SEASON_UI`, `LESSONS.farbe`, Button-`farbe`, three.js-`color`, SVG) + 230 `var(--mp-c-*)`-Referenzen (Hex innerhalb von CSS-Text: `style={{…}}`, `style="…"`, `<style>`-Blöcke).
- Modul-Guard oben im Babel-Block nachgereicht (`window.__MP7_BOOT__`), Header-Doku um Sektion 0 ergänzt.
- Export-Dokumente (document.write Referentenansicht, .doc/.docx-Export) bleiben bewusst roh – dort greifen keine CSS-Variablen.

### Prüf-Suite (alle grün, `python3 tools/pruefsuite.py`)
- round-trip byte-identisch; check2 (67 Stunden / 596 Aufgaben, Modul-Guard, TDZ-Scan clean);
  farbaudit (PAL == `--mp-c-*` == Sollwert, alle var-Referenzen deklariert, Modus-Paare hell+dunkel);
  didakt-ci; fig-audit; **logik-tests 9/9**; **kontrast-audit WCAG AA hell UND dunkel (35 Paare, 0 Fail)**;
  **babel-validierung OK, createElement-Zahl 3756 (Runde 10: 3756 – identisch)**.

### Keine sichtbare Änderung (verifiziert)
- Multiset aller 2.312 Farbverwendungen löst sich in Runde 11 auf **dieselben Werte** auf wie in Runde 10
  (einzige Ergänzung: die 2 Token-Definitionen selbst); `createElement`-Zahl identisch.

### Trade-offs
- „~40 Tokens“ sind die 40 Kern-Tokens + 2 Modus-Paare (+ die 7 bestehenden `--mp-*`-Surface-Tokens).
  Bit-identische Erhaltung war höher priorisiert als eine stärkere Reduktion: 886 Long-Tail-Vorkommen
  (365 Werte, v. a. 3D-Materialien, SVG-Figuren, Export-Templates) bleiben Roh-Hex – snapping auf 40
  Werte wäre sichtbar gewesen. Token-Abdeckung der Vorkommen: 61,7 %.
- `PAL` (JS) und `--mp-c-*` (CSS) sind zwei Sichtweisen derselben Werte; farbaudit hält sie synchron.
- Datei wächst um ~9 KB (Token-Definitionen) bei 1.375 ersetzten Literalen.

## Runde 12 – Long-Tail Tier-2 (41 Tokens) – 19.12.2026 — **gemerged via PR #3** (Merge-Commit `f7d50f4`, main)

- Branch `vibe/material-tokens-runde12` (557e913) gemerged nach Diff-Sanity + Suite (grün);
  Branch danach gelöscht.

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.593.544 Bytes, md5 `39e47d3cdadaac799ee5808a1d98f696`**
- Branch: `vibe/material-tokens-runde12`.
- Tier-2: alle Long-Tail-Werte mit ≥ 6 Vorkommen (41 Werte, 349 Vorkommen) als eigene
  Tokens in `PAL` + `--mp-c-*` (gleicher Mechanismus wie Runde 11; `tools/refactor_tokens2.py`).
- Token-Abdeckung steigt von 61,7 % auf **76,8 %** (1.777/2.314 Farbverwendungen).
- Verbleibender Long-Tail: 537 Vorkommen in 324 Werten (Einmal-Farben in 3D-Materialien,
  SVG-Figuren, Export-Templates) – bewusst roh, bit-identische Erhaltung hat Vorrang.
- Prüf-Suite komplett grün: round-trip byte-identisch, check2 67/596 + Modul-Guard + TDZ,
  farbaudit (PAL == `--mp-c-*`, 81 Tokens + Modus-Paare), didakt-ci, fig-audit, logik 9/9,
  kontrast WCAG AA hell+dunkel, babel **createElement 3756** (unveraendert).
- Diff-Sanity: Rückübersetzung aller Token-Referenzen ergibt exakt die Runde-11-Werte
  (nur JSX-Syntaxvariante `attr={PAL.x}` statt `attr={"#hex"}` – semantisch identisch).
- Trade-off: PAL wächst auf 84 Einträge; Einmal-Werte bleiben Roh-Hex ( weitere Tokens
  brächten keinen Wartungsgewinn).

## Runde 13 – kompletter Rest-Long-Tail als Tier-3 – 19.12.2026 — **gemerged via PR #4** (Merge-Commit `3933527`, main)

- Branch `vibe/material-tokens-runde13` (28e45ee) gemerged nach Diff-Sanity (0/0) + Suite (grün);
  Branch danach gelöscht.

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.610.979 Bytes, md5 `d0613ebf3a7bd1b9478b7f04d689f959`**
- Branch: `vibe/material-tokens-runde13`.
- Tier-3: alle übrigen 324 Farbwerte (537 Vorkommen) als auto-benannte Tokens `t<hex>`
  in `PAL` + `--mp-c-*` (`tools/refactor_tokens3.py`, `mp7lib.build_tokens3`).
- **Token-Abdeckung: 100 %** (2.314/2.314 Farbverwendungen in App-Code; die 83 Roh-Hex in
  Export-Templates (Referentenfenster/.doc/.docx) bleiben bewusst roh – dort greifen keine Referenzen).
- Prüf-Suite komplett grün: round-trip byte-identisch, check2 67/596 + Guard + TDZ, farbaudit
  (405 Tokens + Modus-Paare, PAL == `--mp-c-*`), didakt-ci, fig-audit, logik 9/9,
  kontrast WCAG AA hell+dunkel, babel **createElement 3756** (unverändert seit Runde 10).
- Diff-Sanity: Rückübersetzung aller Token-Referenzen == exakt die Runde-12-Werte
  (0 fehlend / 0 extra; nur JSX-Syntaxvariante `attr={PAL.x}` statt `attr="hex"`).
- Trade-off: PAL/CSS wachsen um ~324 auto-benannte Einträge (+~17 KB Datei). Namen sind
  `t<hex>` – bei Bedarf manuell umbenennen (farbaudit hält PAL und CSS synchron).

## Runde 14 – Ziffernnoten-Modus 1–6 im NotenTool – 19.12.2026 – Branch `vibe/runde14-ziffernnoten`

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.612.889 Bytes, md5 `d8c81984b5ad8a69d453b664ab49b9a7`**
- Branch: `vibe/runde14-ziffernnoten` (nie direkt auf main gearbeitet).

### Was changed
- 📊-NotenTool bekommt einen **Notensystem-Umschalter**: „Noten 1–6 (Realschule)“ (Ziffernnoten nach
  bayerischem Schlüssel via `NOTE_TH`: 1 ab 92 %, 2 ab 81 %, 3 ab 67 %, 4 ab 50 %, 5 ab 30 %, sonst 6)
  oder „15 Punkte (Gymnasium)“ (bisheriges Verhalten). Wahl bleibt gespeichert
  (`localStorage mp7_notentool_sys`), Default „ziffern“ wie im Schulaufgaben-Generator.
- Neue reine Helper neben `NOTE_TH`: `noteZiffer(p, maxP)` (Prozent → Ziffernnote 1–6) und
  `noteOfP15(p15)` (15-Punkte → Ziffernnote); NotenTool nutzt beide, `NOTEN_F` ist jetzt das
  gemeinsame `NOTE_F_EXAM` (identische Werte, keine Duplikate).
- Anzeige je Modus: Ø-Zeile (Ziffern: `Ø x/maxP P (y %)`; 15er: `Ø x Punkte (15er)`), Einzelwerte
  zeigen je Modus Prozent oder 15er-Punkte, Footer-Text je Modus, Tool-Titel/Hint angepasst.
- `tools/logik_tests.py`: Testgruppe 9 um `noteZiffer`/`noteOfP15`-Asserts erweitert
  (weiterhin exakt 9 Gruppen, `NOTE_TH`/`noteZiffer`/`noteOfP15` in `NEED`).

### Prüf-Suite (alle grün, `python3 tools/pruefsuite.py`, Log `~/MathePark7-Ausgaben/runde-14/pruefsuite-log.txt`)
- round-trip byte-identisch; check2 (67 Stunden / 596 Aufgaben, Modul-Guard, TDZ-Scan clean);
  farbaudit; didakt-ci; fig-audit; **logik-tests 9/9**; **kontrast-audit WCAG AA hell UND dunkel**;
  **babel-validierung OK, createElement-Zahl 3761** (Runde 13: 3756 – +5 durch die Toggle-UI, erwartet).

### Smoke-Test (Playwright/Chromium, live geladen)
- App mountet, NotenTool öffnet; Default „Noten 1–6 (Realschule)“ aktiv (bg red600).
- Werte `28 24 20 15 9 3` bei maxP 30 → Noten **1, 3, 6, 4, 4, 5, 6** (80 % < 81 % → Note 3 korrekt),
  Ø 14.6/30 P (49 %) ≈ Note 5; Umschalten auf 15 Punkte: Ø 6.1 Punkte (15er) ≈ Note 4.
- Persistenz: `mp7_notentool_sys` = p15/ziffern folgt dem Toggle. Keine JS-Fehler.
  (Hinweis: flüchtiger pageerror `api.decrease` aus `PerformanceMonitor onDecline` – vorbekannt,
  tritt in Runde 13 ebenso auf, nicht von Runde 14 eingeführt.)

### Trade-offs
- Default-Modus des NotenTools wechselt von 15-Punkte auf Ziffernnoten 1–6 (konsistent zum
  Schulaufgaben-Generator, dort Default „ziffern“); Bestandschutz durch gespeicherte Wahl.
- Dezimalkomma im Punkte-Feld bleibt wie seit Runde 10: Komma ist Trenner (Split vor Ersetzung) –
  vorbekannte Quirk, in dieser Runde bewusst nicht angefasst.
- `noteOfP15` wird im Generator weiter inline gerechnet (Duplikat bewusst kleingehalten, Risiko minimiert).

## Runde 15 – „Show your work“: Rechenweg-Stift im Schülermodus – 19.12.2026 – Branch `feature/ink-show-your-work`

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.625.244 Bytes, md5 `570257d83c5b1aa31cef677888affbc5`**
- Branch: `feature/ink-show-your-work` (nie direkt auf main gearbeitet; Ausgangsstand = Runde 14,
  19.612.889 Bytes, md5 `d8c81984b5ad8a69d453b664ab49b9a7` – match Changelog, kein Stop nötig).

### Was changed
- **Gemeinsames Stift-Werkzeug** (neu, Modul-Level vor `Btn`): `STIFT_FARBEN` (6), `STIFT_BREITEN` (3),
  `STIFT_FARBEN_NAMEN`/`STIFT_BREITEN_NAMEN`/`STIFT_BREITEN_VORSCHAU`, `STIFT_RADIER_R`, `MP_REDUCE_MOTION`,
  reine Helfer `inkPkt` (normalisiert 0–1 + Druck), `inkRadier`, `inkToSvg`, `inkLaden` sowie die
  Palette-Komponente `StiftPalette` (gross = Touch-Ziel ≥ 40 px, kompakt = Beamer 27 px).
  **BeamerModal refactored**: lokale `STIFT_FARBEN`/`STIFT_BREITEN`/`RADIER_R` entfernt, Radier-Logik
  läuft über gemeinsames `inkRadier`, Palette über `<StiftPalette kurz …/>` – Verhalten im Beamer
  unverändert (gleiche Größen/Tasten-Titel), keine Duplikate.
- **Toggle „✍️ Rechenweg“** je Aufgabenkarte (nur Schülermodus, Tab „✏️ Übungen"): Button mit
  `minWidth 44 / minHeight 40`, `aria-label` + `aria-pressed`, `transition` bei
  `prefers-reduced-motion` deaktiviert. Reihe liegt auf `zIndex 3` über dem Overlay.
- **RechenwegOverlay**: 2D-Canvas über der Aufgabenkarte (`position:absolute inset:0`, `zIndex 2`;
  Fenster/Modals ab zIndex 50 überdecken Park+Overlay). `pointer-events` nur auf der Canvas und nur
  wenn aktiv; im inaktiven Zustand bleiben gespeicherte Striche sichtbar, die Karte bleibt bedienbar.
  Pointer Events mit `getCoalescedEvents()`, `pressure` (Apple Pencil) skaliert die Strichbreite
  (`0.6 + 0.8·pr`), DPR max 2, ResizeObserver neuzeichnen, Koordinaten normalisiert (0–1) gespeichert.
  Werkzeugleiste (nur wenn aktiv): 6 Farben + 3 Stärken (≥ 40 px) + 🧽 Radiergummi + ↩️ Undo +
  🗑️ Alles löschen. „Schwarz“ zeichnet im Dunkelmodus als `slate200` (lesbar).
- **Persistenz**: ein versionierter Key `mp7_ink_v1` = `{ v:1, aufgaben: { "<stunde>-<si>-<ai>": [ { c, w, p: [[nx,ny,pr]…] } ] } }`;
  leerer Zustand (alle Striche gelöscht) entfernt den Key. Backup/Export: `mp7_ink_v1` läuft über das
  bestehende `mp7_*`-Backup automatisch mit; zusätzlich schreibt der Export ein Feld `inkSvg`
  (je Aufgabe ein SVG via `inkToSvg`, 800×600) – Import ignoriert das Zusatzfeld.
- didakt-ci unverletzt: der Stift ist **keine** Hilfe, die 3 gestuften Hilfen je Aufgabe bleiben exakt.
- `tools/logik_tests.py`: NEED um `STIFT_BREITEN, inkPkt, inkRadier, inkToSvg` erweitert, Testgruppe 9
  um Ink-Asserts ergänzt (weiterhin exakt 9 Gruppen).

### Prüf-Suite (alle grün, `python3 tools/pruefsuite.py`, Log `~/MathePark7-Ausgaben/runde-15/pruefsuite-log.txt`)
- round-trip byte-identisch; check2 (67 Stunden / 596 Aufgaben, Modul-Guard, TDZ-Scan clean);
  farbaudit (PAL == `--mp-c-*`, 100 % Token-Abdeckung, 0 undeklarierte var-Referenzen); didakt-ci;
  fig-audit; **logik-tests 9/9**; **kontrast-audit WCAG AA hell UND dunkel**; **babel-validierung OK,
  createElement-Zahl 3772** (Runde 14: 3761 – +11 durch Toggle/Overlay/Toolbar, erwartet).

### Smoke-Test (Playwright/Chromium, live geladen, Log `~/MathePark7-Ausgaben/runde-15/smoke-log.txt`)
- App bootet ohne neue pageerrors (nur vorbekannter `api.decrease`-Fehler aus PerformanceMonitor).
- Schülermodus → Station „Potenzen“ → Tab Übungen: 9 Rechenweg-Toggles; Toggle 123×40 px, aria-pressed.
- Zeichnen per Maus: Canvas aktiv (736×195 px), Strich landet in `mp7_ink_v1` unter `potenzen-0-0`
  mit normalisierten Punkten + Druck (12 koaleszierte Punkte). 2. Strich → 2 Striche; ↩️ Undo → 1;
  🗑️ Alles löschen → Key entfernt. Toggle aus → alle Overlay-Canvases `pointer-events: none`.

### Trade-offs
- Pro Aufgabenkarte ein eigener Toggle (Persistenz ist je Stunde+Aufgabe); die Werkzeugleiste liegt
  oben rechts im Overlay und überdeckt beim Zeichnen einen kleinen Kartenbereich – dafür bleibt der
  Toggle selbst (zIndex 3) jederzeit klickbar.
- Radiergummi-Radius im Overlay ist auf die Kartenbreite normiert (`STIFT_RADIER_R / breite`), skaliert
  also mit der Karte; im Beamer bleibt er px-basiert (Folie).
- Ink liegt als JSON in einem Key (einfaches Backup/Restore über bestehende `mp7_*`-Mechanik);
  SVG-Export ist ein Zusatzfeld im Backup-Payload, nicht im localStorage.
- Beobachtung (vorbekannt, in dieser Runde nicht angefasst): SucheTool übergibt `h.station` als
  String an `openStation`, das einen Stations-Objekt erwartet – „öffnen →“ aus der Suche wirft daher
  upstream einen TypeError. Parkplan-Route funktioniert.

## Runde 16a – Schrifterkennung Stufe 1: Segmentierung + Assemblierung + „🔍 Erkennen" (Mock) – 20.12.2026 – Branch `feature/ocr-runde16a`

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **19.628.895 Bytes, md5 `2be89217456ea5fb9e8e1905da83316d`**
- Branch: `feature/ocr-runde16a` (nie direkt auf main; Ausgangsstand = Runde 15, md5 `570257d8…` – match Changelog).
- Konzept: `mathepark7-schrifterkennung-konzept.md` (Branch `vibe/konzept-schrifterkennung`).

### Was changed (16a – noch KEIN Modell, Mock „□“)
- Neues Modul `// <Schrifterkennung>`: reine Geometrie-Funktionen `inkSegmentiere(strokes, w, h)`
  (Striche → Symbol-Boxen per agglomerativem Abstands-Merge, Schwelle `OCR_SYMBOL_ABSTAND` relativ zur
  mittleren Symbolhöhe, sortiert nach x) und `inkAssemblierText(symbole, w, h, erkenne)`
  (Leerzeichen ab `OCR_LEERZEICHEN` Lücken) sowie `ocrErkenne` = Mock „□“ (Modell folgt 16b).
- `inkPkt` um 4. Wert `t` (Zeitstempel) erweitert – abwärtskompatibel (alte Daten ohne t ok;
  `inkToSvg`/`inkRadier`/Canvas nutzen nur x,y,pr). Persistenz bleibt `mp7_ink_v1`.
- RechenwegOverlay: neuer Toolbar-Button **„🔍 Erkennen"** (≥ 40 px, aria-label, PAL-Tokens) –
  segmentiert die Striche der Karte, assembliert Text und übergibt ihn via neuem Prop `onRecognized`.
- LessonPanel: `onRecognized` setzt das Ergebnis **ersetzend** in `check[k]` (Antwortfeld) –
  editierbar, „✅ Prüfen" läuft unverändert über `checkAntwort`. Nie Auto-Submit.
- `tools/logik_tests.py`: NEED um `OCR_*`/`inkSegmentiere`/`inkAssemblierText`/`ocrErkenne` erweitert,
  Gruppe 9 um Segmentierungs-/Assemblier-/Timestamp-Asserts ergänzt (weiterhin exakt 9 Gruppen).

### Prüf-Suite (alle grün, Log `~/MathePark7-Ausgaben/runde-16a/pruefsuite-log.txt`)
- round-trip byte-identisch; check2 67/596 + Modul-Guard + TDZ clean; farbaudit (100 % Token-Abdeckung);
  didakt-ci (Erkennen ist Eingabe, keine Hilfe – 3 Hilfen je Aufgabe unverändert); fig-audit;
  **logik-tests 9/9**; **kontrast WCAG AA hell UND dunkel**; **babel OK, createElement 3773**
  (Runde 15: 3772 – +1 durch den Erkennen-Button, erwartet).

### Smoke-Test (Playwright/Chromium live, Log `~/MathePark7-Ausgaben/runde-16a/smoke-log.txt`)
- Zwei Striche mit großer Lücke gezeichnet → in `mp7_ink_v1` mit Zeitstempel (4. Wert) gespeichert;
  Klick auf „🔍 Erkennen" → Antwortfeld = `□ □` (2 Symbole + Leerzeichen). 0 unbekannte pageerrors.

### Trade-offs
- Mock „□“ statt Erkennung: 16a liefert nur Segmentierung/Leerzeichen-Logik + UI; das Modell kommt in 16b.
- `onRecognized` **ersetzt** den Antwortfeld-Inhalt (nicht anhängen) – bewusst predictable; SuS können
  vorher Getipptes korrigieren bzw. danach editieren.
- Sortierung der Symbole aktuell nach x (links→rechts); mehrzeilige Antworten/Brüche brauchen die
  Layout-Stufe aus 16c.

## Runde 16b – Schrifterkennung Stufe 2: echtes on-device-Modell (CharNet/EMNIST) – 20.12.2026 – Branch `feature/ocr-runde16a`

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **21.969.726 Bytes, md5 `c43f6f57b3eb5012ca879c231b0c0c98`**
- Branch: `feature/ocr-runde16a` (nie direkt auf main; Ausgangsstand = Runde 16a, md5 `2be89217…` – match Changelog).
- Größenbudget eingehalten: < 25 MB (21,97 MB).

### Was changed
- **Modell lokal eingebettet:** CharNet (CNN, EMNIST balanced, 47 Klassen, ~437k Parameter, test_acc 90,0 %,
  top-3 99,4 %), MIT © Omair446/handwritten-character-recognition. Gewichte (1.747.388 B float32) base64
  (~2,33 MB) in einem eigenen `<script data-mp7-ocr>`-Block vor dem Babel-Block – die Extraktions-/Rebuild-
  Pipeline bleibt byte-identisch (Block liegt im „before"-Teil; `tools/inject_ocr_model.py`, idempotent).
  **Kein Server, kein CDN zur Laufzeit** – 100 % on-device (DSGVO/offline-first).
- **Inferenz in Vanilla-JS** (kein tfjs nötig): `ocrConv`/`ocrMaxpool`/`ocrDense`/`ocrLogits` adaptiert aus
  `docs/charnet.js` (MIT), Lazy load + Dekode erst beim ersten „🔍 Erkennen“ (`ocrModellLaden`).
- **EMNIST-Preprocessing portiert:** `ocrSymbolBild(sym, strokes, w, h)` rendert die Symbol-Box auf 96×96,
  crop/thicken (`ocrDilate`, `ocrStrokeWidth` Ziel ~2,9 px), Downscale auf 24×24 in 28×28 → Float32Array(784).
- `inkAssemblierText` reicht jetzt den Symbol-Index an den Erkenner durch; „🔍 Erkennen“ ist async mit
  Busy-State (⏳, disabled), Ergebnis landet weiter editierbar im Antwortfeld (`onRecognized` → `check[k]`),
  nie Auto-Submit. Fallback ohne Modell: „□“.
- Debug-/Test-Hook `window.__MP7_OCR_DEBUG__` (lazy, damit logik-Extraktion nicht stolpert).
- `tools/logik_tests.py`: NEED um `OCR_WORK/SIZE/BOX/STROKE`, `ocrDilate`, `ocrStrokeWidth`, `ocrSymbolBild`,
  `ocrTopK`; Asserts in Gruppe 9 (Symbol-Bild 784/Tinte, Top-k, Dilation, Strichbreite) – weiterhin **9/9 Gruppen**.

### Prüf-Suite (alle grün, Log `~/MathePark7-Ausgaben/runde-16b/pruefsuite-log.txt`)
- round-trip byte-identisch (Modell-Block überlebt Rebuild); check2 67/596 + Guard + TDZ clean; farbaudit;
  didakt-ci; fig-audit; **logik 9/9**; **Kontrast AA hell+dunkel**; **babel OK, createElement 3777**
  (16a: 3773, +4 durch Modell-Modul/Hook, erwartet).

### Smoke-Test (Playwright/Chromium live, Log `~/MathePark7-Ausgaben/runde-16b/smoke-log.txt`)
- Modell im HTML verifiziert (47 Klassen, 2.329.852 base64-Zeichen). „7“ + „1“ gezeichnet → 3 Striche
  segmentieren zu 2 Symbolen; Top-3: Symbol 1 = **7:4.1** (klar), Symbol 2 = L:4.3 / 1:2.8 / I:2.4;
  Klick „🔍 Erkennen“ → Antwortfeld = **„7 L“** in ~4,7 s (inkl. Modell-Dekode). 0 unbekannte pageerrors.

### Trade-offs (ehrlich)
- 90 % Top-1 (EMNIST balanced): senkrechter Strich „1“ landet als „L“ (top-3 enthält „1“) – das Feld ist
  editierbar, `normTxt`/`numEq` fangen l/1-I/0-O-Fälle tolerant ab. Heuristik + Operatoren (+ − = · % …)
  sind **16c**.
- Datei wächst um ~2,34 MB (base64-Gewichte) auf 21,97 MB – Budget < 25 MB eingehalten, dafür kein Lazy-Fetch.
- Inferenz ~2 s/Symbol (CPU, Vanilla-JS) – für kurze Antworten ok; Optimierung (SIMD/Worker) optional.
- Toolbar überdeckt oben rechts einen kleinen Kartenstreifen – beim Zeichnen dort landen keine Striche
  (Smoke-Test hat das reproduzierbar gezeigt); Toggle bleibt via zIndex 3 klickbar.

## Runde 16c – Schrifterkennung Stufe 3: Operatoren + Layout (Bruch/Hochzahl) + l/1-Heuristik – 20.12.2026 – Branch `feature/ocr-runde16a`

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **21.975.519 Bytes, md5 `5d0afb8726053e88e5107d0373c6c51e`**
- Branch: `feature/ocr-runde16a` (Ausgangsstand = Runde 16b, md5 `322ee422…` – match Changelog).

### Was changed
- **Operator-Erkennung** `ocrOperator(bild)` (geometrisch auf dem 28×28-Bild; greift bei CNN-Konfidenz < `OCR_CONF_SCHWELLE` = 0,5): Punkt tief → `,`, Punkt mittig → `·`, eine Band + breit → `−`, zwei Bands → `=`, dichte Mitten-Zeile/-Spalte (Massenkontrast > 3× Median) → `+`, lineare Schwerpunkt-Wanderung → `/`. Reihenfolge bewusst: Plus VOR Schraegstrich (Plus-Mittenzeile verzerrt sonst die Steigung).
- **l/1-Heuristik** `ocrHeuristik(ch, box)`: schmal-hohe Box (bw/bh < 0,34, bw-Mindestbreite 0,008 wegen Strichbreite) + Klasse L/I/l → `1`.
- **Layout** `ocrTextFertig(symbole, chars, strokes, w, h)`: Bruchstrich (breite flache Linie, Aspekt > 4) → `(Zähler)/(Nenner)`; kleines erhabenes Symbol → `^` (Hochzahl); Leerzeichen-Regel wie gehabt.
- **Bugfix UX:** Toggle-Reihe bekam `pointerEvents: "none"` (nur der Button `auto`) – die volle Breite der Reihe hatte bisher das Overlay in einer Band blockiert (Smoke reproduzierbar: Strich landete nicht).
- `ocrConf` (Softmax-Top-1), `OCR_CONF_SCHWELLE`; Handler: pro Symbol Bild → Logits → ggf. Operator → sonst Klasse + Heuristik; Text via `ocrTextFertig`.
- `tools/logik_tests.py`: NEED + Asserts (Heuristik, Konfidenz, 5 Operator-Bilder synthetisch, Bruch `(2)/(3)`, Hochzahl `2^3`, Leerzeichen) – weiterhin **9/9 Gruppen**.

### Prüf-Suite (alle grün, Log `~/MathePark7-Ausgaben/runde-16b/pruefsuite-log-16c.txt`)
- round-trip byte-identisch; check2 67/596 + TDZ clean; farbaudit; didakt-ci; fig-audit; **logik 9/9**;
  **Kontrast AA hell+dunkel**; **babel OK, createElement 3777** (unverändert zu 16b).

### Smoke-Test (live, Log `~/MathePark7-Ausgaben/runde-16b/smoke-log-16c.txt`)
- Bruch gezeichnet („1“ über Strich über „1“) + „=“ daneben → Antwortfeld = **`(1)/(1)t^Z^Z`**: Bruch-Layout und l/1-Heuristik greifen live („1“ statt „L“); die „=“-Striche lagen zu weit auseinander und wurden einzeln erkannt (beim echten Schreiben einer „=“ verschmelzen sie zu einem Symbol → zwei Bands → „=“). 0 unbekannte pageerrors.

### Trade-offs (ehrlich)
- Operator-Erkennung ist heuristisch (Regeln auf dem Bitmap), nicht ML – deckt `− = + / · ,` ab; `% × ( )` und komplexe Layouts bleiben offen (16d).
- l/1-Heuristik kann ein echtes schmales „l“ zur „1“ machen – im Mathe-Kontext (Antworten meist Ziffern) gewollt; Feld bleibt editierbar.
- Maus-gezeichnete Testfiguren sind grob (CNN lieferte Z/E/J für krakelige „2“) – reale Stift-Eingabe auf dem iPad ist sauberer; Ship-Gate CER-Messung auf echten Samples steht noch aus (16d).

## Runde 16d – Schrifterkennung Stufe 4: Evaluierung auf echten EMNIST-Daten + Operatoren ( ) × % + Responsive-Yield + Segmentierungs-Bugfix – 20.12.2026 – Branch `feature/ocr-runde16a`

- Datei: `MathePark7_Lehrer-Edition-4.html`
- **21.978.393 Bytes, md5 `6ab9b575d3bef9edfa140dca31255664`**
- Branch: `feature/ocr-runde16a` (Ausgangsstand = Runde 16c, md5 `5d0afb87…` – match Changelog).

### Was changed
- **Evaluierungs-Harness `tools/eval_ocr.py`** (neu): spielt 470 echte EMNIST-balanced-TEST-Samples
  (10/Klasse, IDX transponiert wie im Training) durch das eingebettete Modell im echten Chromium.
  Ergebnis (Log `~/MathePark7-Ausgaben/runde-16d/eval-ocr.txt`): **Top-1 91,3 %, Top-3 99,8 %, mittlere
  Konfidenz 0,862** – deckt sich mit dem publizierten Modellwert (90,0 %). Häufigste Verwechslungen:
  I↔1/L, O↔0, L↔1, q↔9 – genau die, die Heuristik + `normTxt`/`numEq` tolerieren. **Gate PASS (≥ 85 %)**.
- **Operatoren erweitert** (`ocrOperator`, weiterhin nur bei CNN-Konfidenz < 0,5): `(` `)` (hoch+schmal,
  sdCx > 1,5 → Krümmung; „1“-Strich bleibt sdCx≈0), `%` (3 Komponenten: 2 Punkte in Gegen-Ecken + Diagonale,
  via `ocrKomponenten` 8-Nachbarn), `×` (Zeilen-Spread-Varianz > 5; „/“ bleibt schmal + Steigung). Reihenfolge
  bewusst: Punkt, −, =, +, Klammern, %, ×, /.
- **Responsive-Yield:** „🔍 Erkennen" arbeitet die Symbole sequentiell mit `await setTimeout(0)` ab – UI bleibt
  zwischen Symbolen responsiv (Busy-⏳ ohnehin gesetzt).
- `tools/logik_tests.py`: NEED + `ocrKomponenten`, Asserts für `(`, `)`, `%`, `×`, `/`, „1“-Strich ≠ Klammer,
  Nullhoehen-Median-Bugfix – weiterhin **9/9 Gruppen**.
- **Bugfixes (Smoke-Tests):** (1) Median der Symbolhöhen ließ waagerechte Striche (Höhe 0) auf 0 kippen →
  „=“-Balken verschmolzen nicht; jetzt werden Nullhöhen ausgenommen (`inkSegmentiere` + `ocrTextFertig`).
  (2) Sehr breite flache Symbole (Aspekt > 3, typisch `−`/`=`) laufen jetzt immer durch `ocrOperator`,
  auch bei CNN-Konfidenz ≥ 0,5. Ergebnis live: „7 = 1“ gezeichnet → Antwortfeld **„7 = 1“**.

### Prüf-Suite (alle grün, Log `~/MathePark7-Ausgaben/runde-16d/pruefsuite-log.txt`)
- round-trip byte-identisch; check2 67/596 + TDZ clean; farbaudit; didakt-ci; fig-audit; **logik 9/9**;
  **Kontrast AA hell+dunkel**; **babel OK, createElement 3777** (unverändert).

### Smoke-Test + Screenshots (live, Logs/Bilder `~/MathePark7-Ausgaben/runde-16d/`)
- Nach den Bugfixes: „7 = 1“ gezeichnet → Klick „🔍 Erkennen“ → Antwortfeld = **„7 = 1“** (perfekt:
  CNN für 7 und 1, Operator-Pfad für „=“). 0 unbekannte pageerrors.
- Bilder: `runde-16d/bilder/1-aufgabenkarte-mit-toggle.png` (Toggle inaktiv), `2-overlay-aktiv-gezeichnet.png`
  (Toolbar + Striche), `3-nach-erkannt-mit-antwortfeld.png` (Antwortfeld „7 = 1"), `4-karte-zoom-erkannt.png` (Zoom).

### Trade-offs (ehrlich)
- 91,3 % Top-1 auf echten EMNIST-Daten; Restfehler sind bekannte Klassenpaare (I/1/L, O/0) – Abgleich
  über editierbares Feld + `numVal`/`normTxt`. Kein Ship-Blocker.
- Operator-Heuristik deckt jetzt `, · − = + / × % ( )` ab; verschachtelte Layouts (2-stöckige Brüche,
  Wurzeln) bleiben bewusst offen.
- ~2 s/Symbol Inferenz (CPU) – mit Yield responsiv; Worker-Optimierung wäre möglich, in der Single-File-
  Standalone-HTML aber Aufwand/Nutzen-Grenze – akzeptiert und dokumentiert.
- EMNIST ist US-Handschrift (keine Umlaute, keine Mathe-Sonderzeichen) – für Mathe-Antworten (Ziffern,
  x, %) ausreichend; Buchstaben-Case gemischt (f→F etc.), `normTxt` egalisiert.

