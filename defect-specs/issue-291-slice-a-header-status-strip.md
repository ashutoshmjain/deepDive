# Issue 291 — Slice A shared header + status strip

Parent Issue 290 architecture. Evidence ux-review 2026-12-28.

## Requirements
1. Shared header all three: brand app name, episode select same component/options, nav Workspace/Cockpit/Cutroom/Beats/Docs current filled.
2. Status strip under header: Episode · locked n/m · vertical published n/m · master none/ready · page synced n/m, one manifest source, same numbers all apps.
3. Palette: orange selected, purple primary, green complete, amber partial, red blocked, grey unavailable.
4. No behavior/Mosaic/Publish change, older episodes protected, flag/fallback.
5. Tests header parity/status derivation, suites+smoke both, mirror, residue, Build Summary.
6. Manual all three same header/strip numbers.

## Out of scope
- Gating/dedupe/player (Slices B-D), Electron migration.
- Brand title exactly "Beats Studio", not SHUTRI BEATS.
