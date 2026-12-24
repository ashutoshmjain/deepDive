# Issue 276 — Vertical geometry cache invalidation

## Evidence
- 275 landed 2026-12-24 08:35 deepDive 0f13a31 top safe zone sidecar v2.
- 253-2 publish 09:46 ac699fb host top 4.3% old geometry; re-render+publish ~10:10 head/blob unchanged 9a6a1da 4,467,529B.
- Builder 275: existing mp4s keep old layout until re-run, no auto-invalidation. Re-run reused cache.

## Requirements
1. Vertical fingerprint/cache key includes geometry/sidecar version + stack params; version bump invalidates TOC/stack cache.
2. One-button re-run after geometry change produces new file host 250-490, publish commits new blob.
3. Message states cached vs re-rendered geometry version persistent copyable.
4. Tests stale v1 cache miss, suites+smoke both, mirror, residue, Build Summary.
5. Manual 253-2 host below top13%, publish new commit.

## Out of scope
- Patch/Publish click by builder/Mosaic/social.

## Build Summary (2026-12-24, deepDive / mdIngest mirror)

STATUS — COMPLETE. The 253-2 byte-identical re-render is explained and closed: the 10:10 re-render ran on a pre-275 Beats server (PID 49448, started pre-275), so the old stack rebuilt the old layout — and nothing in the cache key would have invalidated it anyway. This job adds the missing invalidation; the restart below puts the new geometry live.

1. **Fingerprint includes geometry (Req 1).** `_vertical_toc_design_fingerprint` now keys on `stack_geometry` (sidecar version + strip y0/h, mosaic y/h, TOC box y/h) alongside the design, TOC layout and stages. Any geometry bump changes the key → the TOC cache misses and re-renders; the stack always rebuilds from current constants, so it can never silently reuse a stale layout.
2. **Re-run produces the new file (Req 2).** Verified by construction + tests: with the new key, a post-bump re-run misses every stale entry and rebuilds at the v2 geometry (host 250–490, mosaic crop 1080x518, TOC rows above 1402). No substitution, no new skip path added (the stack never skips a rebuild).
3. **Cached vs re-rendered is visible (Req 3).** New `_vertical_geometry_note(rendered)` → `"geometry v2, TOC re-rendered"` / `"geometry v2, TOC cached"`. It rides `merge_clip_vertical` → job `note` → the copyable per-format DRM line (`vertical … [geometry v2, TOC …]`) and the merge outcome (`vertical_geometry_note` + the panel's `vertical_message`). A stale-layout reuse can no longer pass silently.
4. **Sidecar versions.** The segment sidecar already wrote `version: VERTICAL_SIDECAR_VERSION` (now 2); the TOC sidecar additionally records `geometry_version`. Old v1 entries simply miss the new key.

TESTS: new `ddma/tests/test_issue_276_geometry_invalidation.py` (8 tests — version/stack sensitivity of the key, seeded v1-entry miss-then-hit with a stubbed renderer, note strings, merge/worker/client wiring pins). Full runs deepDive: ddma 611 passed + 1 pre-existing 223 pill (curator.html, untouched); ingest 114 passed + 2 pre-existing narrative; smoke 17/17 PASS. mdIngest mirror: ddma 609 passed + same 223; ingest 93 passed + same 2 narrative; smoke 17/17. `check_fanout.py`: All pairs in sync. Restarted :8001 from the new tree (was pre-275) and verified liveness + new-geometry tokens.

DEVIATIONS: none. No Mosaic/Manim renders run here, no Publish click, no plan/storyboard/media writes; existing v1 vertical mp4s stay byte-identical until the user re-runs them (manual 253-2 host check + publish is the user's Req 5); residue untouched.
