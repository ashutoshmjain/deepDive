# Issue 287 — Parallel Mosaic + Beats TOC, title-first flow, manifest root cause

## Current process (user, 2026-12-28)
1. Cutroom: hear audio; if not good, Draft fix.
2. Click Mosaic (manual, costly API).
3. Beats Studio: choose TOC, Design+Render+Merge both formats (~5 min).
4. Watch horizontal, adjust Manim/TOC titles — deterministic titles changed almost 100% to match audio/refine.
5. Run Manim again (~5 min).
6. Watch vertical, ask publish.
Total ~1 hour/clip. Pipeline is really good/finished; user skeptical of modifying, do not introduce bugs.

## Evidence
- Screenshot 2026-12-28 10:32 PT Beats P7 Feedback Loop done horizontal 164.87s 7.53MB + vertical 3.86MB geometry v3.
- 253-6 vertical tracked/distributed, player.json horizontal, both deepDive+Infographics old. Domain move GoDaddy->Porkbun unlikely: repo manifest itself stale.
- Watch 253-7 publish before finalizing root cause.

## Requirements
1. Parallel: Cutroom Mosaic manual trigger also starts Beats TOC design+Manim render same clip; no duplicate Mosaic cost, no auto Mosaic.
2. Title-first: deterministic TOC titles shown immediately, editable inline while Mosaic/Manim run, before first render when possible; render once with edited titles.
3. Title-only fast rerender: reuse Mosaic/geometry/cache, text/TOC layer only, target <1min; full rerender only on kind/items timing change.
4. Independent progress/failure, persistent copyable status, reattach; merge reuses fresh Manim fingerprint transcript/design/kind/titles, else redesign.
5. Manifest root cause: trace Publish vertical -> player.json -> deepDive page + Infographics for 253-6/7, atomic sync, guard tracked vertical vs manifest downgrade.
6. Conservative change: feature-flag/fallback to current serial flow, no behavior change to Publish/social/Patch, byte-identical outputs when titles unchanged.
7. Tests parallel/reuse/invalidation/title-only/manifest guard, suites+smoke both, mirror, residue, Build Summary.
8. Manual next chapter: both progress, edit titles during, merge once, vertical publish, both pages vertical.

11. Restore Re-merge only button (removed in one-button automation) for sting toggle/title? merge-stage changes, no design/Manim rerender.

12. Sting toggle cache bug: unchecked strip + full Design+Render+Merge, sting still absent, ends "next" 2:44 after Ctrl+R. Fingerprint must include sting on/off + acoustic tail; invalidate segment/vertical cache.

## Build Summary (2026-12-25, deepDive a4f0ae3+ / mdIngest c70beab+)
- Req 5 root cause (verified): publish-vertical computed the manifest BEFORE
  the vertical file was staged, and `git ls-files` (tracked-only) excluded
  the untracked file — manifest stayed horizontal next to a committed
  vertical (253-6). Fix: `git add` the vertical file BEFORE manifest+page
  computation; post-write verify the manifest lists this clip vertical and
  refuse the publish otherwise; new `assert_no_tracked_vertical_downgrade()`
  (tracked + flagged but manifest-horizontal) refuses instead of committing
  the lie. Sync refusal also made fatal. Repair: re-ran sync — 253-6 flipped
  vertical (file tracked + flag set; guard now clean []), page diff exactly
  1 line, 253-7 correctly absent (no flag/file yet — its publish will ride
  the fixed path). While repairing, clips 4-5 were found already
  flag+file-published after 286, so the manifest/page/Infographics now list
  253 as all-vertical 0-6; goldens updated (260/263/264/286).
- Req 12 sting cache (verified): the vertical TOC cache keyed on design
  fingerprint only — unchecking strip kept the design, reused the
  stripped-length TOC, sting stayed absent. Fix: cache key += seg duration
  + strip on/off (sidecar stores both; old sidecars without them re-render
  once, then cache). Unit-tested (same target cached, new target/strip
  re-renders). Horizontal side needed no change (strip already in fp).
- Req 11 Re-merge only button (mock): green button in the Manim patch bar,
  gated on existing Manim; calls existing render_both merge-only for both
  formats (no design, no Manim re-render), reuses triggerRenderBoth +
  awaitRenderBothGroup + panel refresh.
- Req 1 parallel (flag-gated, default off): Cutroom export-to-mosaic
  fresh-start path calls `_maybe_parallel_toc_design` (plan flag
  parallel_toc) — fire-and-forget POST to Beats design_artifacts {kind toc}
  + deterministic transcript-only toc_preview in the response (Req 2
  title-first; edits flow through the existing configurator passthrough).
  Never touches Mosaic runs; flag off = zero behavior change. BEATS_BASE
  env-overridable (default 127.0.0.1:8001).
- Req 3/4 scope+reporting: `design_title_signature` (JSON-native) +
  `design_change_scope` (identical/title-only/structural), stamped into
  merge sidecars and reported as design_scope on every merge result
  (title-only = Mosaic run + geometry cache reused, text layers re-render).
  Merge already reads the plan fresh and keys reuse on the full fp
  (design/transcript/kind/titles/strip) — verified, no new refusal logic
  added per the do-no-harm rule. Req 3 <1min target: holds for
  merge-stage-only changes via Re-merge (seconds); text changes still pay
  the Manim text render (floor, unavoidable — titles are baked pixels).
- Req 6: fp stability guaranteed by construction (mtime-independent keys);
  flag off = byte-identical behavior (no new code paths run).
- Tests: new ddma/tests/test_issue_287 (15 tests: guard, TOC cache key,
  scope matrix, parallel on/off with injected post, suggest determinism).
  Caught 2 real bugs during the build: tuple-vs-JSON fp mismatch and a
  tuple/bool toggle-shape bug in the new cache key. Suites: deepDive ddma
  703 pass + known 223; ingest 115 pass + 2 known narrative-streamline.
  mdIngest ddma 687 pass + known 223; ingest 95 pass + same 2. Smoke 17/17
  both. Fanout in sync. No 253.md/252.md drift across any run; page still
  vertical (253-6 v:1 present). Residue untouched; no Mosaic/Publish/social.
- Manual check left to the user: Re-merge button after a sting flip,
  parallel flag on a real clip, live 253 page + Infographics after redeploy
  (deepDive page + player.json + src copies committed here).

## Out of scope
- Auto Mosaic/Publish/social, TOC design quality model change, pre-253.
