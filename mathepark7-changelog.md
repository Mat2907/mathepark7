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
