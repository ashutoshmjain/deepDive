# Issue 263 — Clips website consistency: root cause first (full spec, amended 2026-12-19)

Standing instruction (user, 2026-12-19 18:56 PST): always give full specs, there is no hurry. This replaces the first Issue 263 draft shown in chat; do not build from that draft alone. Not pushed — push only on user's word, after review. One builder at a time.

## Evidence (verified in pushed code, deepDive c11057d)
- Cutroom Episode 253, 2026-12-19 18:41-18:43 PST screenshots: clips 253-0 "What exactly is LOGIC", 253-1 "Reimagining Logic", 253-2 "Octonions and Alternativity", 253-3 "4D Bracket" all Locked, Mosaic check, Publish button present. User: 253 clips are not published yet because 252 is being published; 253 shall be video-first.
- Live https://deepdive.shutri.com/253.html after Issue 262: left-list player contains only 253-2, 253-3, 253-4.
- shutri.com Infographics, 2026-12-19 18:51 PST screenshot: Episode 253 Storyboard Chapters 0,1,2,3,4 all visible.
- Screenshot originals: Windows `C:\Users\ashut\OneDrive\Pictures\Screenshots`, exact filenames unknown, identify by date/time/content. Reference only; never copy/commit screenshots.

## Root cause (already traced — builder confirms, does not rediscover blind)
1. Issue 262 did not drop 253-0/1. The pre-262 page (deepDive 6a8deea, src/253.md) already had an old carousel with only 253-2/3/4, and 262 migrated exactly that set into the hardcoded `EP253_CLIPS` registry in `ingest/clips_player.py`. The player faithfully reproduced a pre-existing inconsistent set.
2. The website set is, de facto, "MP4 files present in the repo": only `src/ddma/docs/episodes/253/clips/253-2.mp4`, `253-3.mp4`, `253-4.mp4` are tracked; 253-0/1 MP4s are not in the repo. `ddma/carousel_sync.py:check_carousel_sync_status` even names this set `published_clips` (`_list_published_mp4_nums` scans the clips directory) — repo presence is being called "published", which it is not (user: none of 253 is socially published).
3. The two sync paths disagree about gating: `sync_carousel_card` (single-clip publish) requires plan `published:true` plus the MP4; `sync_episode_carousel` (backfill) adds a card for every MP4 present, with no published check. So how an MP4 lands in `src/.../clips/` — not Publish — decides website visibility. That is how unpublished 2/3/4 are public while ready 0/1 are absent.
4. Three different source sets, none reconciled: Cutroom plan (Locked/Mosaic ready: 0-4), shutri Infographics storyboard (chapters 0-4), website (repo MP4s / hardcoded registry: 2-4). No component reports the divergence; each surface silently shows its own set. Silent divergence is the bug family (false success / state mismatch).
5. Player-unaware sync is still live: `carousel_sync.py` has no player-format parsing. `_list_page_clip_nums` regexes `<video src=...>` so a player page reads as page_clips=[first clip only] (253: [2], missing 3/4); `_insert_card_into_text` finds no `video-carousel-container` in a player page and bootstraps a second old carousel above the player. Next 253 clip publish or backfill sync will duplicate the old carousel and/or report false missing. Same for 254's first clip.

## Decision order (user, 2026-12-19)
1. First fix the inconsistent behavior / root cause.
2. Then user takes the call on whether/what to gate at Publish, same strategy for deepDive website and shutri.com; Reels tab is the publish surface and stays as is.
3. This issue must not silently choose the gating policy. It makes the sets explicit, consistent under one named rule, and reports the divergence — so the gating call is made on facts.

## Fix requirements
- One explicit source set drives the website player list, derived from data (plan + repo MP4 presence), never a hardcoded per-episode registry as the only truth. `EP252_CLIPS`/`EP253_CLIPS` hardcoding is retired or demoted to a test fixture; 252 page output stays golden/byte-identical.
- Name the rule in code and Build Summary, e.g. "website set = clips with MP4 in src/ddma/docs/episodes/<ep>/clips/" (current de facto rule) — until the user's gating call changes it. Under that rule 253 stays 2/3/4 for now, but it must be a stated rule with the divergence reported, not an accident.
- Status/sync learn the player format: parse `data-clip` numbers (and/or the OPH_CLIPS array), report exact present/missing/extra; `check_carousel_sync_status` on 253 returns page_clips=[2,3,4], not [2]. Rename or relabel `published_clips` so repo presence is not called published (keep API compatibility or update all callers; state which).
- Publish/backfill sync on a player page updates the player block in place (generator-first, idempotent, byte-identical rerun, socials trailer preserved, no autoplay, square stage, caption). It never bootstraps an old carousel above/below a player. Old-carousel episodes (pre-252, unmigrated) keep existing behavior unchanged.
- Divergence report, persistent and copyable wherever surfaced (no toast-only): for the episode, list plan-ready clips (Locked/Mosaic), repo-MP4 clips, page clips, and the symmetric differences, with the rule used. A ready clip absent from the website and an unpublished clip present on the website are both named, never silently omitted/included.
- `sync_carousel_card` and `sync_episode_carousel` must apply the same named rule; if they intentionally differ, the difference is explicit in code, status output, and Build Summary.
- Trace and state in Build Summary: how 253-2/3/4 MP4s entered the repo (which commit/path — publish commit, backfill, manual), why 253-0/1 MP4s are absent, and what shutri Infographics reads for chapters 0-4 (source file/feed), so the gating call covers both sites.
- Persistent copyable status/error messages for any UI surface touched.
- Build Summary appended to this spec before commit/push, in the same commit as the code. Spec file saved in deepDive `defect-specs/` only (mdIngest code-only). Fix in deepDive, mirror shared code to mdIngest, push both, fanout verified, residue reported explicitly and left untouched unless in scope.

## Acceptance
1. Root cause confirmed/refuted with file/function/commit evidence for each of the five points above; any refutation stated plainly.
2. Episode 253: page set, repo-MP4 set, and status output agree exactly under the named rule; divergence vs plan-ready 0-4 and shutri 0-4 reported, not hidden.
3. Simulated next-clip add (e.g. 253-5 MP4 + plan entry) and simulated publish of an existing clip: player updates in place, no second carousel, no dropped clips, idempotent rerun byte-identical.
4. Episode 252 player unchanged/golden; an old-carousel episode fixture unchanged.
5. Tests cover: clips starting at 0, clips starting above 0 (253-2/3/4), gaps, player-format status parsing, sync-into-player, backfill vs publish rule parity, socials preserved, divergence report contents.
6. Full relevant suites + smoke 17/17 both repos; pre-existing failures named separately; tests actually executed are named (not just PASS).
7. Manual verification by user after pull/restart: 253 page, status/divergence output, next real clip publish is the live test.

## Out of scope
- Choosing the publish-gating policy for website/shutri/Reels (user's call after this fix).
- Publishing any 253 clip socially; changing Shutri Infographics UI; listen pages (stopped, Issue 261).
- Removing 253-2/3/4 from the website or adding 253-0/1 before the gating call, unless the named-rule consistency fix requires it — if so, stop and ask.

## Options for the later gating call (report costs, do not implement)
A. Website = repo-MP4 presence (status quo, now explicit): zero workflow change; unpublished clips leak whenever their MP4 lands in the repo; shutri stays all-chapters unless separately changed.
B. Website + shutri = plan-ready (Locked/Mosaic): matches Cutroom and current shutri; everything ready is public before social publish; 253-0/1 appear.
C. Website + shutri = Publish-gated (plan published:true): nothing public before social publish; 253 page empties until publish; requires publish flow to stage MP4 + page update atomically and a shutri-side gate.

## Decision 2026-12-19
Option A chosen: GitHub MP4 presence = public on deepDive website + shutri.com, exactly like Reels tab after push. Reels sees local repo before push. Publish button promotes clip to GitHub without out-of-turn dev push; user copies message to Clips distribution thread. Therefore Reels and Shutri behave right; deepDive website is inconsistent and must show every GitHub-present clip, including 253-0/1 when their MP4s are on GitHub, and no clip whose MP4 is absent. No publish gate.

## Build Summary — Option A (built 2026-12-20, Muse Windows)

Named rule (in code: `clips_player.WEBSITE_RULE`, surfaced in every status
response): website set = clips with MP4 committed to GitHub under
`src/ddma/docs/episodes/<ep>/clips/` (git-tracked, non-empty).

Root-cause confirmations (all five, with evidence):
1. 262 did not drop 253-0/1 — CONFIRMED. Pre-262 page (deepDive 6a8deea,
   `src/253.md`) already carried only 2/3/4; the migration reproduced that
   set verbatim (`ingest/clips_player.py` pre-263 `EP253_CLIPS` = plan titles
   for 2/3/4 exactly).
2. Website set was de-facto repo-MP4 presence, misnamed "published" —
   CONFIRMED. `carousel_sync._list_published_mp4_nums` scanned the clips
   directory; only `src/ddma/docs/episodes/253/clips/253-{2,3,4}.mp4` are
   tracked (`git ls-files`); user is publishing 252 first and 253-0/1 MP4s
   were never committed (`git log --follow` empty). Renamed to
   `website_clips`/`website_count` in status, server message, Cockpit badge
   and tests (callers updated: `ingest/server.py`, `ingest/cockpit.html`,
   `test_issue_231`).
3. Publish/backfill gating diverged — CONFIRMED and unified. Single-clip
   keeps plan `published:true` (it runs inside the publish flow; the MP4
   rides the same commit so GitHub presence is atomic); backfill never
   checks the flag. Both derive the set from the same rule; the difference
   is explicit in the module docstring, status output and here.
4. Three unreconciled sets — CONFIRMED and reported, not hidden. Live 253:
   plan-ready (locked+mosaic) = 0–6; website (tracked) = 2,3,4; page = 2,3,4.
   `check_carousel_sync_status` now returns `divergence_lines` (copyable) +
   machine fields (`plan_ready_clips`, `ready_missing_from_website`,
   `website_not_ready`); today: ready-missing-from-website = 0,1,5,6,
   website-not-ready = none, page in sync. Surfaced in the
   `/api/episode/sync_clips` JSON (persistent + copyable), appended to the
   endpoint message, and as the Cockpit badge tooltip.
5. Player-unaware sync — CONFIRMED and fixed. Old `_list_page_clip_nums`
   read 253 as [2] (first `<video src>` only); now parses `data-clip` +
   `window.OPH_CLIPS_<ep>` → [2,3,4]. `_insert_card_into_text` never runs
   on player pages; single-clip and backfill rebuild the player block in
   place via the generator (plan titles + two Issue-262 corrections, socials
   trailer preserved, byte-identical rerun). Old-carousel pages keep the
   card-insert path unchanged.

How 253-2/3/4 MP4s entered the repo: commit cf53afea ("publish: episode 254
via md² cockpit") — a bulk cockpit publish commit, not per-clip Curator
publishes. Why 253-0/1 are absent: never committed (user is publishing 252
first). Shutri Infographics chapters 0–4: no chapters feed exists in this
repo (only deepdive.shutri.com URL references) — shutri.com reads its own
site build, so the gating call must cover it separately; nothing in this
build touches it.

What changed (deepDive; mirrored byte-identical to mdIngest):
- `ingest/clips_player.py`: `EP252_CLIPS`/`EP253_CLIPS`/`EPISODE_DATA`
  retired; added `TITLE_CORRECTIONS` (exactly the two mock corrections),
  `WEBSITE_RULE`, `clip_label`, `build_derived_clips`,
  `derive_episode_clips` (git-tracked nums + repo plan titles). `__main__`
  derives instead of reading registries.
- `ddma/carousel_sync.py`: `website_clip_nums` (git-tracked, disk fallback
  reported), player-aware page parse, `_sync_player_page` (generator
  rebuild), player routing in both sync entry points, status rename +
  divergence report.
- `ingest/server.py`: "website clip(s)" message + divergence headline.
- `ingest/cockpit.html`: `website_count` badge + divergence tooltip.
- Tests: registries demoted to golden fixtures in `test_issue_260`
  (page assertions unchanged); `test_issue_231` key rename; new
  `test_issue_263_website_consistency.py` (12 tests: tracked-vs-untracked,
  disk fallback, player parse incl. starts-above-0 + gaps, status keys,
  divergence both directions, read-only status, in-place backfill +
  idempotence, simulated next-clip add, publish/backfill parity, old-page
  unchanged, ready definition) and
  `test_issue_263_website_player_set.py` (10 tests: corrections table,
  starts-at-0/above-0, correction scoping, fallback label, derived==golden
  for 252/253 incl. 253-6 exclusion, golden page blocks).

Verification:
- Live 253: website [2,3,4] git-tracked, page [2,3,4], in_sync, no writes
  from status or backfill (byte-identical rerun, `git status` clean on both
  pages). Simulated next-clip add covered by test (git fixture).
- 252 page unchanged/golden (derived block byte-identical to committed
  strip). 253-6 (untracked residue) correctly excluded.
- Suites: deepDive ingest 107 passed + 2 narrative pre-existing failures
  (re-proved on stashed HEAD); ddma 467 passed + 223-pill/H2-v5
  pre-existing (re-proved). mdIngest ingest 89 passed (+22 skips:
  deepDive-only src content) + same 2 narrative; ddma 467 passed + same 2.
  New 263 tests: 12/12 ddma both repos; 10/10 ingest deepDive (2
  media-gated skip in mdIngest).
- Smoke 17/17 both repos. `check_fanout.py`: All pairs in sync.

Not done (user calls after this fix): publish-gating policy for website /
shutri / Reels; publishing any 253 clip; shutri-side gate.
Residue left untouched: `ddma/plan.json`, `episodes.json` (+src copies),
`episode_252/plan.json` (+src), `episode_253/plan.json` (+src),
`episode_252/plan.meta.json`, `episode_252/storyboards/`,
`episode_253/` project dir, `src/.../253/clips/253-6.mp4`,
`ddma/clips/`, `ddma/temp_title_2.png`.
