# Issue 279 — Draft selection preview misses words / tail bleed

## Evidence
- Screenshots 2026-12-24 14:29-14:31 PT Cutroom Ep253 P3: transcript ends "realities." green, next words "Clip 4..." unselected. Draft Audio2->Music4 selection 0.72s waveform sounds "clip 4", preview "no words — sound only".
- User: fix bug first, no hurry clip, already published two.

## Requirements
1. Selection preview shows transcript words overlapping selection incl guard/next-segment words, with times; never "no words" when voiced words overlap.
2. Trace mapping clip timeline -> episode transcript, transition scrub offset, precision bounds.
3. Tail bleed: mux ending at segment end must not include next clip announcement; guard word handling explicit.
4. Tests P3-like fixture realities/clip4, suites+smoke both, mirror, residue, Build Summary.
5. Manual P3 Draft selection shows clip/4, cut, Accept, tail clean.

## Out of scope
- Mosaic/Beats/Publish/social.
