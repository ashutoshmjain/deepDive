# Issue 275 — Vertical panel refresh, top safe zone, retain active clip

## Evidence
- Screenshot 2026-12-24 06:56 PT Ep253 P0: done message horizontal 253-0-segment.mp4 + vertical 253-0-vertical.mp4 10.07MB, but VERTICAL panel "No vertical render yet", Publish vertical greyed, no player. Refresh/clip switch showed it, looks great.
- Publish vertical 403 unlocked clip; lock in Cutroom then publish succeeded commit 5551cac. Cross-server gate worked.
- Common denominator Pixel screenshots 2026-12-24 (mobile, not Windows Screenshots, do not look/commit): TikTok top search eats host strip worst ~13%; YouTube host/TOC clear bottom title ~83%; Instagram host clear under Reels bar TOC clear bottom caption ~80%.
- Page refresh resets to P1.

## Requirements
1. Pipeline finish refreshes vertical panel active clip no manual reload/switch; player/filename/duration/size, Publish vertical enabled vertical_done.
2. Reattach/reload restores panel from outcome.
3. Top safe zone: shift everything down host below top 13%, Mosaic/TOC compressed, TOC above bottom 27%. Mock defect-specs/mocks/issue-275-vertical-top-safezone.html.
4. Page refresh retains last active episode+clip/state, not P1.
5. Tests finish refresh, safe-zone geometry, retain clip, suites+smoke both, mirror, residue, Build Summary.
6. Manual P0 panel, TikTok host clear, refresh stays clip.

## Out of scope
- Patch/Publish click/Mosaic/social/other layout.
