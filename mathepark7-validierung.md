# MathePark 7 – Validierungs-Pipeline (mathepark7-validierung.md)

Master-Datei: `MathePark7_Lehrer-Edition-4.html` (Standalone-HTML, eine Datei).
Referenzstand Runde 10 (21.11.2026): **19.580.491 Bytes, md5 `ed0a0fe653d82af461a35054f0034cf8`**.

## Arbeitsmodus

- Nie direkt auf `main` arbeiten, sondern in eigenem Branch/Worktree
  (aktuell: `vibe/design-tokens-runde11`).
- Vor dem ersten Edit md5 der Master-Datei gegen die Referenz prüfen; bei Abweichung stoppen und melden.
- Kein npm/Bundling. React/three/drei/framer-motion laufen per Import-Map von esm.sh,
  JSX wird per Babel standalone (`@babel/standalone`, preset `react`) zur Laufzeit transformiert.

## HTML-Standalone-Pipeline pro Änderung

1. **Extraktion**: `tools/pruefsuite.py` (oder `mp7lib.extract_to_file`) zerlegt die HTML in
   `before | app.jsx | after` und schreibt den JSX-Quelltext nach `tools/.work/app.jsx`.
2. **Edit** an `tools/.work/app.jsx` (nie direkt in der HTML-Datei editieren).
3. **Rebuild**: `tools/rebuild.py` spitzt `app.jsx` byte-exakt zwischen die Script-Tags zurück.
4. **Prüf-Suite** (alle müssen grün sein), siehe unten.
5. **Round-Trip byte-identisch**: `rebuild(extract(html)) == html` – die Pipeline ist eine
   verlustfreie Injektion; zusätzlich muss nach dem Rebuild `extract(rebuilt) == app.jsx` gelten.
6. Ergebnis (Bytezahl + md5) als neue Runde in `mathepark7-changelog.md` eintragen und committen.

## Prüf-Suite (terminal)

```bash
python3 tools/pruefsuite.py          # kompletter Lauf (alles)
# einzeln:
python3 tools/check2.py tools/.work/app.jsx
python3 tools/farbaudit.py tools/.work/app.jsx
python3 tools/didakt_ci.py tools/.work/app.jsx
python3 tools/fig_audit.py tools/.work/app.jsx
python3 tools/logik_tests.py tools/.work/app.jsx     # braucht playwright + Chromium
python3 tools/kontrast_audit.py tools/.work/app.jsx
python3 tools/babel_check.py tools/.work/app.jsx     # braucht Netzwerk (unpkg.com) + playwright
```

Voraussetzung für `logik_tests.py` und `babel_check.py`: Python mit `playwright` und
installiertem Chromium (`python -m playwright install chromium`). `babel_check.py` lädt
`@babel/standalone` von unpkg.com (Netzwerk nötig).

| Check | Was geprüft wird |
|---|---|
| round-trip | Extraktion/Rebuild byte-identisch |
| check2 | Struktur (ein Babel-Modul, Import-Map, esm.sh), Zähler **67 Stunden / 596 Aufgaben**, Modul-Guard oben im Script-Block, TDZ-Scan (Deklarationsreihenfolge) |
| farbaudit | Design-Tokens: `PAL` (JS) == `--mp-c-*` (CSS), alle `var(--mp-c-*)` deklariert, Modus-Paare hell+dunkel, Token-Abdeckung |
| didakt-ci | jede Aufgabe hat Hilfestufen, AFB-Trio konsistent, Formeltypografie (kein ASCII-Minus/Mal in Aufgabentexten), Vektor-Markup balanciert, Stationen/Unterpunkte vollständig |
| fig-audit | Heft-Abbildungen (FIG_META/FIG_WIDGETS/HEFT_FIGS) konsistent, Halo-Technik (`paint-order: stroke`) |
| logik-tests | 9/9 Testgruppen über die reinen Logik-Helfer (ggT, sup/supS, deF, numVal/numEq, antwortTreffer/checkAntwort, teileVon, stepsFromLösung, isoKW, Formeltypografie+AFB) |
| kontrast-audit | WCAG-AA-Kontrast aller Token-Paare in **hell und dunkel** (Text ≥ 4,5:1, UI/groß ≥ 3:1) |
| babel | JSX-Transform via Babel standalone OK; **createElement-Zahl** wird notiert |

## Code-Regeln (Plattform-Blaupause)

- Kommentar-Marker `// <Titel>` statt Deko-Linien (`// ====` nur im bestehenden Bestand).
- IIFEs/Ternaries sparsam einsetzen.
- TDZ-Scan (Deklarationsreihenfolge) ist feste Prüfregel (check2).
- Modul-Guard oben in jedem Script-Block; bei neuen Modulen Schnittstellen-Doku im Dateikopf
  (Kontrakt, Parameter, Fehlerverhalten).
- Formeltypografie: echtes Minus (−) / Mal-Punkt (·) nur in der **Darstellung**, nie in der
  Antwortlogik (die rechnet mit Rohtext, siehe `normTxt`).
- Halo-Technik (`paint-order: stroke`) für Labels über 3D-Flächen.
