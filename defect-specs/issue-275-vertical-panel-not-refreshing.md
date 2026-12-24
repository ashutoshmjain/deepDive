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

## Build Summary (2026-12-24, deepDive / mdIngest mirror)

STATUS — COMPLETE. All four requirements built; manual P0-panel check and Pixel screenshots are the user's live verification (Pixel shots stay out of the repo per instruction).

1. **Pipeline finish refreshes the vertical panel (Req 1).** New `refreshVerticalPanelFromOutcome(ep, cNum)`: re-fetches the storyboard merge outcome and calls `refreshVerticalPlayer` — but only when the clip is still active (guard inside, plus the existing guard in `refreshVerticalPlayer`). Wired at the end of `designRenderMerge` after both formats merge (awaited, before the toast). No manual reload or clip switch needed; switching clips mid-run suppresses the refresh for the old clip.
2. **Reattach restores from outcome (Req 2).** `reattachActiveBackgroundJobs` now also looks up the latest unfinished render_both group for the active clip (`GET render_both_status?ep=&clip_num=`, a server path that already existed) and resumes `awaitRenderBothGroup`; on landing it calls the same outcome refresh. Reload during a run restores the panel when the merge lands. (Design-group reattach already existed and is untouched; a design that lands via a reattached poll shows on the next panel render.)
3. **Top safe zone (Req 3).** New stack geometry in `spec_h2_composite_assembler.py`: 0–250 black (top 13% hijack — TikTok search), strip 250–490 (same 240 height, ribbon y 118→368), Mosaic center-crop 1080x518 at y=490 (was 1080x768), TOC box unchanged at y=1008 with rows ending above y=1402 (the 271 bottom-hijack proof still holds bit-for-bit). Filter, VERTICAL_SPEC, sidecar writer updated; `VERTICAL_SIDECAR_VERSION` 1→2 marks the new geometry. Existing vertical mp4s keep the old layout until re-run — no auto-invalidation (the user re-runs clips deliberately; documented, not silent).
4. **Retain active episode+clip (Req 4).** `ddma-beats-clip` localStorage map (ep→clip), written on every `selectLfChapter`, read on init and validated against the fresh openables (stored → lfActiveClipNum fallback → first openable). A plain refresh now keeps P0 (or wherever the user was); episode switching still works (?ep= wins for episode; the map then restores that episode's last clip).

TESTS: new `ddma/tests/test_issue_275_vertical_refresh_safezone.py` (11 tests — 3 server geometry incl. hijack bounds, 8 client retention/refresh/reattach incl. node round-trip through a localStorage mock). Retargeted: 268 layout pins to the new stack (250/490/518/ribbon 368/sidecar v2) + strip ASS `pos(420,368)`. Full runs deepDive: ddma 603 passed + 1 pre-existing 223 pill (curator.html, untouched); ingest 114 passed + 2 pre-existing narrative; smoke 17/17 PASS. mdIngest mirror: ddma 601 passed + same 223; ingest 93 passed + same 2 narrative; smoke 17/17. `check_fanout.py`: All pairs in sync.

DEVIATIONS: none. No Mosaic/Manim renders, no Publish click, no plan/storyboard/media writes ( probes were read-only renders of harness code, no ffmpeg run); Pixel screenshots intentionally not committed; user residue untouched (root plan.json, 252/253 plans + storyboards, 253-5.mp4, vf_1.txt files, mdIngest clips/temp png/vf_1.txt).
