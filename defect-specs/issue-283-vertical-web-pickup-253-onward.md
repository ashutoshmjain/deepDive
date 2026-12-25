# Issue 283 — Web pickup Beats verticals 253 onward

## Evidence
- Live 2026-12-25: deepDive 253 player horizontal 1,2,3,4,6 only, no 0/verticals. Shutri Infographics no 253.
- GitHub has 253-0/1/2/3 vertical + horizontal 1,2,3,4,6.
- User: going forward Beats Studio verticals publishing; 253 onward enforce pickup vertical from Beats publishing GitHub; Cutroom existing fallback.

## Suggestion / Requirements
1. Player source priority per clip >=253: *-vertical.mp4 if published, else Cutroom horizontal *.mp4 fallback, else absent.
2. Include clip 0 when vertical exists. Titles from plan/manifest.
3. deepDive episode page + Shutri Infographics both consume same manifest/player data; add 253+ episodes.
4. Publish vertical/horizontal updates manifest atomically; no manual src edit.
5. Tests priority/fallback/0, suites+smoke both, mirror, residue, Build Summary.
6. Manual 253 page shows 0-3 vertical, 4/6 fallback, Infographics 253.

## Out of scope
- Pre-253 migration, social.

## Build Summary (283 implementation, 2026-12-25)
- Req 1/2 priority: `player_manifest()` (carousel_sync) resolves per clip
  for ep >= 253 (`VERTICAL_EPISODE_MIN`): published vertical
  (`-vertical.mp4` git-tracked + non-empty AND plan `vertical_published`
  flag) wins, else Cutroom horizontal fallback, else absent. Clip 0
  included when its vertical exists. Below 253 the horizontal-only rule
  is byte-identical to before (pre-253 migration out of scope).
- Req 7 last-published-only: the vertical key is the explicit Publish flag,
  never file presence — a re-render alone never picks up (pinned by test:
  file-without-flag and flag-without-file both stay absent). Replacing a
  published vertical reuses the same path (overwrite + same commit).
- Req 3 one source: `src/ddma/docs/episodes/<ep>/player.json`
  ({episode, clips[{num,title,src,format}]}, titles verbatim from plan)
  feeds both the episode page block and Shutri Infographics. No Infographics
  code in this repo (zero existing references) — the committed JSON at the
  stable path is the contract it fetches; only 253+ episodes are backfilled
  in this job.
- Req 4 atomic: Beats publish-vertical rewrites manifest + rebuilds the
  page block before its scoped commit (clip + plan copy + manifest + page,
  `sync` reported in the endpoint response); Cutroom horizontal publish
  writes the manifest via sync_carousel_card and its scope carries
  player.json. `_sync_player_page` now builds from the manifest set with
  vertical src overrides (clips_player gained optional src_overrides;
  default None = old output exactly).
- Req 6 verified live in tree: 253 backfill (same functions, no manual src
  edit) — page buttons 0-4,6 with OPH_CLIPS_253 = 0v,1v,2v,3v,4h,6h; clip 5
  absent (no vertical, no horizontal); player.json committed alongside.
- Req 5 tests: new test_issue_283 (9 tests: priority, fallback, clip 0,
  absent, <253 floor, file-without-flag, flag-without-file, page rebuild
  srcs, manifest idempotency/titles). Updated 2 contract tests the spec
  redefines (264: 253 page is now [0,1,2,3,4,6]; 270: publish-vertical owns
  manifest+page sync, horizontal carousel regen stays out).
- Suites: deepDive ddma 666 pass + 1 pre-existing 223 node/charmap failure;
  mdIngest ddma 662 pass + same 223; ingest same 2 pre-existing
  narrative-streamline failures both clones (one transient 9-fail ingest
  observation did not reproduce across 3 re-runs — environmental, same
  charmap family); smoke 17/17 both clones; fanout all pairs in sync.
- Commits: deepDive (code+tests+spec+253 page+player.json) / mdIngest
  (code+tests mirror; no spec/website dirs there). Residue untouched. No
  Mosaic runs, no Publish clicks (only code paths), no social. Manual 253
  page + Infographics check stays with the user.
7. Last published vertical only: redesign/re-render (often for horizontal) does NOT auto-pickup; web updates only on explicit Publish vertical, replacing prior published vertical.
