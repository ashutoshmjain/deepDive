# Issue 278 — TOC highlight contrast/height + Manim footer remains

## Evidence
- Screenshots 2026-12-24 13:07 PT horizontal+vertical 253-3: yellow rectangle over white text unreadable (active item invisible), rectangle tall touching rows, Manim-side footer "TOC / DEEP DIVE PODCAST EP253" still visible horizontal.

## Requirements
1. Highlight readable: translucent grey/yellow highlight BEHIND white text (user: black text won't read on black canvas if bar misaligns). Contrast-tested, active item clearly legible both formats.
2. Highlight height < row step, padding, no touching rows above/below.
3. Remove Manim-side footer fully (277 missed), overall footer already gone verify.
4. Cache invalidation.
5. Tests contrast/text-on-top, height, no footer, suites+smoke both, mirror, residue, Build Summary.
6. Manual horizontal+vertical active item readable.

## Out of scope
- Other kinds/Patch/Publish/Mosaic/social.
