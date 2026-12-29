# Issue 292 — Parallel Manim default-on with Cutroom toggle

## History / failure
- Issue 287 built parallel TOC flag-gated default off, plan flag only, no UI toggle. Code review missed it. Live P8 Dec 29: Mosaic finished, Beats No Manim yet, Kind ANCHOR, manual Design+Render+Merge required. Total mess.

## Requirement
1. Cutroom Mosaic click automatically starts Beats Manim/TOC design+render parallel, default ON, visible toggle in Cutroom to disable.
2. Manim (~5 min) completes before Mosaic (~1 hr); progress/status persistent in Cutroom+Beats, reattachable.
3. User can edit TOC lines while Mosaic runs; title edits fast rerender.
4. When Mosaic lands: merge ready one click or auto-merge if TOC unchanged/approved; sting toggle Re-merge only.
5. Independent failure: Manim fail never blocks Mosaic and vice versa, persistent copyable reasons.
6. Tests default-on/toggle/progress/merge, suites+smoke both, mirror, residue, Build Summary.
7. Manual next clip.

## Out of scope
- Mosaic/Publish/social behavior.
- Better design (user Dec 29): Lock in Cutroom makes clip available in Beats Studio immediately. Two parallel threads: Mosaic in Cutroom; user designs Manim in Beats (TOC/Anchor choice), sting toggle, merge when Mosaic lands.
- TOC rule: first line always clip title/clicked item (highlighted on IG/TikTok/YouTube scroll, no intro card).
- TOC edits persist across sting toggle/rerun; never revert to proposal.
