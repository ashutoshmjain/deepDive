# Issue 286 — Infographics vertical stage 253 onward

## Evidence
- Screenshot 2026-12-25 16:44 PT Infographics ep253 square old Mosaic+captions, chapters 0-4.
- deepDive page fixed 283-285 vertical-first 9/16.

## Requirements
1. Infographics >=253 consumes player.json: last published vertical first, Cutroom fallback, clip0.
2. 9:16 stage vertical, horizontal fallback layout switch, taller chapter index.
3. No old square/caption source when vertical published; rerender no pickup until Publish vertical.
4. Tests manifest/page parity, suites+smoke both, mirror, residue, Build Summary.
5. Manual Infographics 253-0..3 vertical, 4/6 fallback.

## Out of scope
- Pre-253, social, Export Master redesign.
