# Issue 282 — Beats merge cuts last word realities

## Evidence
- User 2026-12-25: Draft worked, Mosaic exact "realities", Beats processed/published 253-3 vertical commit 221035d, last word "realt" cut half.
- Issues 279/280 fixed Draft preview/guard/excision; Beats path regresses/truncates.

## Requirements
1. Root-cause trace durations: Cutroom Mosaic file, hub plan, Beats segment/vertical, audio stream end, TOC/stage duration, merge ffmpeg trim/pad.
2. Beats must preserve full Mosaic audio tail; no trim to Manim/TOC duration shorter than audio.
3. Regression test tail word/duration, suites+smoke both, mirror, residue, Build Summary.
4. Manual re-run 253-3 realities full both formats before publish.

## Out of scope
- Social repost decision, Patch/Publish click builder.
