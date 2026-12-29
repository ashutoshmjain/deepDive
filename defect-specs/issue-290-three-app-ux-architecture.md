# Issue 290 — Three-app UX architecture (Cockpit/Cutroom/Beats)

## Evidence
- DOM inventories + diff 2026-12-28 ~/workspace/deepdive/ux-review/ (ep253, read-only extension).
- Heads deepDive b717e83, mdIngest 724f6e9, clean.

## Architecture
1. Shared shell component: header brand/episode select/nav all apps current-filled/Docs, left width, System Settings, collapse.
2. One status strip all apps from one manifest: locked/published/master/synced n/m, green complete amber partial red blocked.
3. One primary next-action purple button/app, disabled+reason persistent copyable; badges never clickable, actions verb buttons.
4. Pipeline breadcrumb Research→Podcast→Clips→Beats→Publish; remove mismatched tabs.
5. Gating: enabled iff succeeds now (Assemble/Push/Patch/locked actions).
6. Dedupe entries, destructive text+confirm, warnings in words, implementation leaks to details/copy.
7. Player consolidation Beats 1 player H/V/Segment; palette orange selected purple primary green complete amber partial red blocked grey unavailable.
8. Older episodes protected, no Mosaic/Publish behavior change, flag/fallback.

## Slices (his call order)
A header+status strip. B gating/false-green. C dedupe+labels. D player+palette.
Each slice own spec/build/test/smoke/mirror/residue/Build Summary, manual check.

## Acceptance
- Same numbers/nav/status all three, no false-green, one primary/app, legacy unchanged.

## Out of scope
- New features, Mosaic/Publish/social, redesign content.
