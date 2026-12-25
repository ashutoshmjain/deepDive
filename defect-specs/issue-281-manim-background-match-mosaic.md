# Issue 281 — Match Manim background to Mosaic

## Evidence
- Screenshots 2026-12-24 20:41 PT horizontal+vertical: Mosaic pane subtle dark-grey rectangle vs Manim pure black, visible seam.
- User: can't change Mosaic, match Manim.

## Requirements
1. Sample Mosaic background color, set Manim/TOC canvas + stack background same.
2. Both formats, all kinds, no seam.
3. Cache invalidation.
4. Tests background color, suites+smoke both, mirror, residue, Build Summary.
5. Manual seam gone.

## Out of scope
- Mosaic render, Patch/Publish/social.
6. Vertical Mosaic rectangle not square (275 crop 1080x518). Restore square-ish Mosaic pane within safe zones, compress TOC/host spacing, no distortion.
- Picture cut top/bottom by center crop; square pane shows full Mosaic frame.
7. Use space host->Mosaic, bottom safe notch down 27%->22%. Mock defect-specs/mocks/issue-281-vertical-square-mosaic.html.
