# Issue 273 — One button greyed on kind change + vertical stale across clips

## Evidence
- Screenshot 2026-12-24 05:20 PT Beats Ep253 P0 Anchor slot, vertical panel shows P1 video, text "No vertical render yet — press Render Both", Publish vertical greyed.
- User: button stays greyed even when changed Manim kind Anchor -> TOC. Vertical video from clip1 shows in all clips up to P6.

## Requirements
1. One button enablement recomputed on kind/configurator change; TOC selected with items enables Design+Render+Merge even without stored storyboard. Disabled only explicit reason shown persistent.
2. Vertical panel per-clip: switching clip clears/reloads that clip's vertical state; no P1 video under P0/P2-P6. Absent state no player or placeholder, never stale file. Cache-buster/clip key.
3. Stale text updated: no "press Render Both" (button gone), name one button.
4. Tests kind-change enable, clip-switch vertical isolation, absent state, suites+smoke both, mirror, residue, Build Summary.
5. Manual P0 Anchor->TOC button enables; P0-P6 vertical each own/absent.

## Out of scope
- Patch/Publish/Mosaic/social/layout.
