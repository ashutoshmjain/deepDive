# Issue 294 — Cutroom editing + Issue 293 parallel 404

## Evidence
- Clip 253-9 editing Dec 29: 3:24.3→2:30.9, manual removed list requested, 5 joins, 4 discussion segments.
- Parallel Manim 404 P9 locked rev389 Mosaic70%.

## Requirements
1. Interior delete: select phrase/words, Delete, interval arithmetic, auto-merge contiguous discussion, duration live incl outro, persistent message.
2. Join audition: list joins with timestamps, Play join 3s before/after, next/prev.
3. Removed ledger: episode timestamps, text, seconds, per-cut Undo, survives reload/plan.
4. 293: status endpoint never 404 locked clip, hook/group trace, Beats P available parallel, persistent reason.
5. Deterministic no LLM, tests each, suites/smoke both, mirror, residue, Build Summary.
6. Manual next clip.

## Acceptance
- Delete/undo exact, joins audible, ledger accurate, parallel status live.

## Out of scope
- Auto hook/notation, Mosaic/Publish/social.
- Bug Dec29 P9: unchecking Strip final sting wiped edited TOC items. Configurator state persists across toggles.
- Detail: sting uncheck reset Kind TOC→ANCHOR, ate TOC lines. Kind/title/items persist/restore.
