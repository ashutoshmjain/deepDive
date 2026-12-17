# Issue 250 Podcast cut boundary retained words clipped

## Evidence
- 2026-12-16 19:34 PST Cockpit screenshot, Episode 254 Podcast tab: Raw Audio 46:13, Cuts 3 (-31.7s), Stings 11, Master Podcast 45:42, Rendered 64.0 MB.
- Screenshot original in Windows `C:\Users\ashut\OneDrive\Pictures\Screenshots` around 2026-12-16 19:34 PST; check last three screenshots, identify by content/time. Reference only; do not copy/commit screenshot.
- User hears impacted retained words after render: examples "I mean", "architecture", "Exactly". Examples only, not exhaustive; audit every cut boundary.

## Problem
Paragraph/text removal and sting embedding boundaries clip retained neighbor words. Existing transcript word timestamps alone are insufficient; no second Whisper run here.

## Rules
1. Existing transcript identifies retained word before cut, removed span, retained word after cut, and guard neighbors.
2. Acoustic RMS check on original audio finds true speech attack/tail and silence valley around transcript timestamps.
3. Preserve full retained word head/tail plus small natural silence pad.
4. Final splice at zero-crossing inside silence valley.
5. Speech full volume, hard boundary; never fade in/out on text.
6. Fades only on music/stings, fade-out; speech enters full volume. Sting strictly before spoken Clip + number.
7. If no clean silence valley/guard, fail/report ambiguous boundary visibly instead of silently clipping.
8. Acoustic resolver code remains `ddma/acoustic_bounds.py`, retired from render paths Issue 208, ingest-time only. Evaluate reusing RMS word start/end extension guarded by word identity; do not blindly restore old render behavior.

## Acceptance
- Audit all Episode 254 cut/sting boundaries, not only examples.
- Rerender: I mean / architecture / Exactly whole, no retained boundary clipping elsewhere.
- Regression tests boundary words, silence pad, zero-cross, no speech fade, music-only fade.
- Full smoke pass, mirror mdIngest, residue reported.
