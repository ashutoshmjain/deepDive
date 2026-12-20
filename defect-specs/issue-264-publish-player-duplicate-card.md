# Issue 264 — Publish appends old carousel card above left-list player

## Evidence
Live test 2026-12-19 21:51–21:56 PST, Windows Cutroom, clip 252-11 “Executable Survival Stakes”.
- Pre-Publish probe: hub MP4 6,908,743 B + untracked Windows worktree copy, plan Locked, mosaic_run_id fb309868-a438-40b1-93fa-bcb5940863ad, published None; GitHub/page clips 0–10 only. Gate held.
- User clicked Publish. Commit 416480e “publish: clip 252-11 via ddma curator”: tracked MP4, plan/episodes updated, src/252.md +27 lines.
- Live https://deepdive.shutri.com/252.html screenshot 21:56 PST: old single autoplay card “252-11 Executable Survival Stakes” above TikTok/Instagram/YouTube buttons, then existing left-list player below still listing 252-0… (252-11 not in list visible). Duplicate surfaces; new clip not integrated into player.
- Screenshot original: Windows Screenshots folder, 2026-12-19 ~21:56, content live 252 page duplicate card; reference only, never commit screenshot.
- Repo check HEAD 416480e src/252.md: two VIDEO_STRIP blocks. Lines 5–30 old card for 252-11 + socials; lines 32–103 left-list player + socials. Before publish b8162d6 had one player block clips 0–10.

## Verified code facts
- ddma/carousel_sync.py sync_carousel_card() already contains player branch: if _page_has_player(text, ep_num), rebuild player in place via _sync_player_page(extra_nums=(clip,)), never bootstrap carousel.
- _page_has_player() requires both `oph-cliplist-wrap` AND `window.OPH_CLIPS_<ep>` in page text.
- Generated 252 player uses `oph-cliplist-wrap` and `window.oph_clip_select(...)`; verified generated block DOES contain `window.OPH_CLIPS_252` (line 44 pre-publish), so detector should match. Publish endpoint in ddma/scratch/run_curator.py calls carousel_sync.sync_carousel_card() before scoped commit. Therefore likely stale Windows server process running pre-263 code, import caching/path picking old carousel_sync, or another writer inserted card. Builder must prove actual running code/version/path, not assume detector mismatch.
- Alternative to rule out: publish path may call a different/older sync function (Rust utility or curator copy) bypassing carousel_sync player branch. Trace actual Publish call chain from button/endpoint to page write and name it in Build Summary.

## Root cause to confirm
Publish pipeline not player-aware end-to-end despite Issue 263 sync/status player-awareness: stale running process/import, or legacy writer bypass. Fix the actual path, not just backfill/status.

## Fix requirements
1. Pull both repos first; report heads/residue. Work deepDive, mirror shared code mdIngest, push both, no residue. One builder at a time.
2. Trace Publish call chain; single source of truth for page sync. Player pages must rebuild left-list player in place from GitHub-tracked MP4 set ∪ publishing clip; never append old carousel card, never create second VIDEO_STRIP block, never duplicate socials trailer.
3. Align detector with generator markers (or emit canonical marker from generator + migrate existing pages). Detection must work for current 252/253 pages as committed, not only future pages.
4. Repair src/252.md: one VIDEO_STRIP block, left-list player clips 0–11 including “252-11 Executable Survival Stakes”, one socials trailer, no old autoplay card. Preserve corrected titles clip0/clip10 and existing socials verbatim.
5. Idempotent: rerun publish/backfill/status on 252 → no change, in_sync true, website/page 0–11, divergence no longer names 11.
6. Non-player legacy pages: keep existing behavior or migrate only if already specified; do not break episodes without player. Missing page/plan/title/MP4 errors persistent + copyable, no silent card fallback on player page.
7. Publish gate unchanged: hub/Cutroom/Reels local until Publish; nothing to GitHub before Publish; bulk commit-all must not carry unpublished clip MP4s (guard/report if feasible in scope, else explicitly out of scope with reason).
8. Tests: regression fixture player page + publish new clip → one block, list includes new clip, no old card/social duplicate; detector matches committed 252/253 shapes; idempotent rerun; legacy page unchanged behavior; full smoke both repos. Name tests actually executed.
9. Append Build Summary to this spec before commit/push; save spec in deepDive defect-specs/ at start. mdIngest code-only.
10. Manual verification checklist for user: refresh live 252 after deploy, select 252-11 in left list, footer/caption correct, no top card; next real clip publish repeats cleanly.

## Acceptance
- Live 252 page one player, clips 0–11, 252-11 selectable/playable, socials once.
- Publish of next clip on player page rebuilds player only.
- Status/divergence agree GitHub/page/plan.
- Smoke/tests pass both repos or pre-existing failures named with clean-HEAD proof.

## Out of scope
- 253-0/1/5/6 promotion decisions; Shutri infographics source; distribution/social posting of 252-11; listen pages.
