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

## Runde 11 – Design-Tokens (Farbpalette konsolidiert)

(siehe unten – wird nach dem Edit ergänzt)
