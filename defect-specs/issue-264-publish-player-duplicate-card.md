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

## Build Summary (built 2026-12-20, Muse Windows)

Trace — the actual Publish call chain (named, at head b8162d6):
Cutroom Publish button → Curator `POST /publish-clip`
(`ddma/scratch/run_curator.py`, handler step d3, lines 6122–6133) →
`carousel_sync.sync_carousel_card(repo_root, ep_num, clip_num)` (imported
*inside* the request handler, line 6124) → player branch rebuilds the
player in place; then a SCOPED commit (`rel_clip`, plan copy, manifests,
`src/<ep>.md` only — lines 6135–6180). No other page writer sits on this
path: the only other `VIDEO_STRIP` writers in the repo are
`migrate_episode_page` (manual CLI migration tool, not publish) and the
legacy builder inside `sync_episode_clips_and_markdown` (see below).

Root cause verdict — stale curator process, proved three ways (no guessing):
1. Symptom == the old code path exactly. The top block is a single-card
   bootstrap (`_insert_card_into_text` no-container branch: insert after H1
   when no `video-carousel-container` exists) — the pre-263 behavior on a
   player page. The current HEAD code cannot produce this shape: player
   pages route to `_sync_player_page`, which never bootstraps.
2. The detector matches the committed pages. `_page_has_player` requires
   `oph-cliplist-wrap` + `window.OPH_CLIPS_<ep>`; the pre-publish 252 page
   has both (line 44 `window.OPH_CLIPS_252`), verified live: detector True,
   parse [0..10] pre-publish. A current-code curator would have rebuilt.
3. Mechanism: the handler's `import carousel_sync` executes per request but
   is served from `sys.modules` — the first import in the process lifetime
   wins. A curator started before the 263 code landed serves the old
   `sync_carousel_card` for every publish until restarted. Fix recorded in
   the handler comment (d3): restart the curator after pulling sync changes.

Second live defect found and fixed — duplicate route: TWO
`if path == "/api/episode/sync_clips"` handlers existed in
`ingest/server.py`. The first (legacy `sync_episode_clips_and_markdown`,
which rebuilds an old-carousel strip from all disk MP4s) shadowed the
player-aware 263 handler, which was dead code — every Cockpit "Sync Clips
to Page" click rebuilt the old carousel over the player. Now ONE route:
file/plan sync (`rebuild_strip=False`) + carousel_sync backfill + status +
divergence message. The legacy strip builder survives only behind
`rebuild_strip=True` for explicit callers; both endpoint call sites
(`/api/episode/sync_clips`, `/api/git/push`) pass False (pinned by test).
`/api/git/push` additionally runs the carousel_sync backfill (warn-only).

Req 7 guard (report-only, additive): `staged_unpublished_clip_warnings`
(new, `carousel_sync.py`) scans staged `clips/*.mp4` against plan
`published:true` (skips plan-less clips, never raises, explicit `hub_root`
param). `/api/git/push` reports warnings in `clip_warnings` + message after
`git add`, never blocks. Feasible and done — no out-of-scope remainder.

Repair (Req 4, done in-repo): excised the bootstrapped lines 5–30 block
from `src/252.md`, ran the player backfill → ONE strip block, clips 0–11
with "252-11 Executable Survival Stakes", single socials trailer, no
autoplay/`oph_play_toggle`, clip-0 "(ASI)"-drop and clip-10
"Elolution"→"Evolution" corrections preserved. Rerun: changed=False,
in_sync, website==page==0–11, divergence names nothing.

Tests executed (all run, not just claimed):
- New `ddma/tests/test_issue_264_publish_player_nodup.py` (7 tests):
  single sync_clips route; legacy builder retired from endpoints (all live
  call sites pass `rebuild_strip=False`); detector matches committed
  252 (0–11) + 253 (2–4) shapes (skips in mdIngest: deepDive-only pages);
  publish-new-clip fixture → one block, clip in list, no old
  container/social-dupe/autoplay, idempotent byte-identical rerun;
  missing-markers → success False + error, no silent fallback, no write;
  staged-guard warns unpublished / silent on published+plan-less;
  old-carousel page keeps card path. 7/7 deepDive; 7/7 mdIngest.
- Updated `test_issue_260` golden to 0–11 (Req 4 end state; page
  assertions otherwise unchanged).
- Full suites: deepDive ingest 107 passed + 2 narrative pre-existing
  (re-proved on stashed HEAD in 263); ddma 474 passed + 223-pill/H2-v5
  pre-existing (re-proved). mdIngest ingest 89 + same 2 narrative
  (24 skips: deepDive-only src); ddma 473 + same 2 (8 skips).
  One real find along the way: the staged-guard test failed ONLY in full
  suite — ambient hub plan leaked via hub-first lookup. Fixed properly:
  `staged_unpublished_clip_warnings(repo_root, hub_root=None)` pins the
  lookup; test passes an empty hub (hermetic). Not a product-code
  workaround — the endpoint passes the real hub root.
- Smoke 17/17 both repos. `check_fanout.py`: All pairs in sync.

Commits: code mirrored byte-identical deepDive→mdIngest (carousel_sync,
server, run_curator comment, 264 test; 260 fixture). `src/252.md` repair
is deepDive-only (site content, mdIngest has no src pages). Residue left
untouched: `ddma/plan.json`, `episode_252/plan.json`,
`src/.../253/plan.json`, `plan.meta.json`, `storyboards/`,
`episode_253/` project dir, `253-6.mp4`, mdIngest `ddma/clips/`,
`temp_title_2.png`.

Manual checklist for user (Req 10): pull both, restart ALL FOUR servers
(curator especially — stale-process rule), refresh live 252 after deploy:
one player, 252-11 selectable in left list with correct footer/caption, no
top card; next real clip publish must rebuild the player only (watch the
curator log "Carousel sync: card added (player block rebuilt)").
