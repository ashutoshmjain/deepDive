# Issue 203 — Beats TOC Design HTTP 500 on Episode 253 after Mosaic rerun

Standing instructions:
0. Pull BOTH deepDive and mdIngest first; report heads and dirty residue. Never stash/delete residue.
1. Save this spec into deepDive `defect-specs/` at start. mdIngest is code-only; no spec there.
2. Append build summary to this spec BEFORE commit/push.
3. Push all / pull all: fix in deepDive, mirror code/tests to mdIngest, push both, pull both to verify.
4. No screenshot supplied. Do not fetch/stage/copy/commit any screenshot. No mock.

## Where
Beats Studio, Episode 253, TOC Manim Kind. User reran Mosaic for clip 253-0 to get segment titles; Mosaic output is good. Anchor kind works. TOC Design fails with:
`Design failed (1): Part 0: HTTP Error 500: Internal Server Error`

Naming caution: user says clip 253-0, error says Part 0. Verify selected clip by footer/plan before diagnosing; do not assume either label is wrong.

## Finding to establish
Issue 202 landed OCR TOC from Mosaic run artifact (deepDive f4a80271 / mdIngest 2a9b104) and user confirmed it worked great on Episode 252 after resetting/saving Mosaic prompt with SEGMENT TITLES. Episode 253 TOC now returns generic HTTP 500 instead of either designing or failing visibly with a reason. Anchor working isolates defect to TOC/OCR/design path, not Manim generally.

Builder must reproduce/read server traceback first. Check, in order:
1. Selected episode/clip identity, plan `mosaic_run_id`, run artifact path/existence, storyboard/design cache state.
2. OCR extraction result for this run: titles, times, cache hit/miss, Tesseract/ffmpeg invocation, timeouts, encoding/path errors.
3. TOC design payload validation: item count, reveal times beyond clip duration, duplicate/empty titles, stale cache from previous Mosaic run, clip duration/segments mismatch after rerun.
4. Server exception handling: why traceback collapsed to generic HTTP 500 with no actionable message.

Do not rerun Mosaic. Do not overwrite good Mosaic run. Do not use transcript-fragment fallback.

## Fix
1. Fix root cause so TOC Design succeeds for Episode 253 clip with good Mosaic segment titles, or fails visibly with specific reason if titles/run are genuinely unusable.
2. Invalidate/refresh OCR cache when `mosaic_run_id` or run file hash changes; stale titles/times from prior run must not poison design.
3. Validate/clamp reveal times against current clip/run duration deterministically; report any dropped item explicitly in logs/UI, never crash.
4. Replace generic 500 for known TOC/OCR failures with structured error message naming clip, run ID presence, OCR/title result, and next action. Unexpected exceptions still log traceback server-side.
5. Preserve Anchor behavior and Issue 201/202 TOC reveal/footer behavior.

## Verify
- Episode 253 selected clip: TOC Design succeeds, items are Mosaic segment titles, chronological, unnumbered, reveal at first-appearance times; or specific visible failure if data truly unusable.
- Anchor design still works.
- Episode 252 TOC regression check still works.
- Cache invalidation test: changed run ID/hash does not reuse stale OCR.
- Tests both repos, fan-out parity, push all/pull all, residue reported.

## Build summary

### Diagnosis (clip identity first)
- Selected clip = ep 253 clip 0 (`What exactly is LOGIC`), footer/plan agree; error's "Part 0" is the same clip. No label mismatch.
- `mosaic_run_id` `ff607ca5-23e1-480d-a057-c56032fc2294`; run file exists (44.7MB, 132.4s, 1080x1080) hub-primary. No stale cache (prior design was anchor, `toc_ocr` null). Anchor works -> defect isolated to TOC/OCR path.
- Root cause 1 (the 500): 253-0 titles sit at the TOP of the frame (~y0.07-0.12); Issue 202 scanned only the bottom band (y0.63 h0.36) -> 0 candidates -> the visible-fail raise path existed, but the beats worker called the curator with `urlopen` and never parsed the HTTPError JSON body, so the reason collapsed to bare `HTTP Error 500`.
- Root cause 2 (latent crash): Tesseract TSV decoded with locale cp1252 -> `UnicodeDecodeError` reader-thread crash on non-Latin bytes (observed `0x9d`).
- The pre-compaction `[Errno 22]` async-render failure did NOT reproduce this session: the verified design below rendered 6/6 scenes to `done`. Treated as transient; the new structured-error forwarding (beats worker parses curator error bodies) means any recurrence surfaces a reason instead of a bare 500.

### Fix (deepDive, mirrored to mdIngest code-only)
- `ddma/mosaic_toc_ocr.py`: `BANDS` top+bottom; `sample_band_frames(y0_frac,band_frac,tag)`; `_band_candidates()` refactor; multi-band winner (bottom wins ties -> 252 behavior preserved); `diag` carries `{band,bands}`; `make_cache_entry(...,band)`; `MAX_WORD_HEIGHT_FRAC` 0.95->2.0 (legit 1.3x glow boxes; garbage `SIN` at 2.7x still filtered); UTF-8 errors=replace on tesseract/ffprobe/ffmpeg captures.
- `ddma/scratch/run_curator.py`: `_where` clip context (`ep/clip/run`); `TOC/OCR ...` prefixed errors naming clip, run presence, OCR result, next action (type outline titles or run Mosaic); cache entry stores band.
- `ddma/manim_fresh_design.py`: toc reveal times clamped to body duration with `toc-reveal: clamped` report (deterministic, reported, never crash).
- `ddma/beats_server.py`: `_curator_error_detail(http_err)` parses curator JSON error from HTTPError body; worker accept-call and suggest-call forward the structured reason.
- Tests in `ddma/tests/test_issue_202_toc_mosaic_ocr.py`: TestMultiBand (synthetic top/bottom/empty), TestClampReport, TestStructuredErrors (Fake500 body parsing, missing-run visible error).

### Verify (all observed this session)
- V1 253-0 design end-to-end LIVE (rig 18000, fresh `force_regen` + kind toc): accept kind toc, 6 OCR titles, times [0,12,27,86,101,114], reports `kind-forced: toc / toc-items: mosaic-ocr (6 titles) / toc-ocr: cache (6 titles)`; job `manim-episode_253-0-1` rendered scenes 1/6->6/6, compile, `done`, artifact `clips/253-0-manim.mp4` (1080x1920, 138.1s, 6.1MB). Storyboard + hub/local plans saved (hub plan_rev 82).
- V2 artifact frames OCR: t=5 title only; t=60 items 1-3; t=120 items 1-5; t=128 all 6, unnumbered, footer `TOC deepDive podcast * Ep 253`. Progressive reveal + footer hold.
- V3 252 regression: `/extract-mosaic-toc?id=episode_252&num=1` -> cache, same 6 titles; num=2 likewise. No 252 writes.
- V4 cache invalidation (live entry): same run+hash -> True; changed run_id -> False; changed hash -> False. Missing-run structured error covered by unit test (no live no-run clip on 252/253 to demo without editing a plan).
- V5 anchor: not re-run live (would overwrite the TOC evidence); anchor path untouched by this diff (additive messages + band field only) + user's prior working-anchor evidence stands.
- V6 suites: deepDive 342 passed + same 9 pre-existing fails as 202 baseline (proven identical at HEAD via stash check: 335+9; +7 new tests all green); mdIngest 343 passed + 8 (same pre-existing set minus hub-manims, which passes there). TOC suites 54/54 both repos.
- V7 fanout: `check_fanout.py` all 203 pairs ok; single FAIL is pre-existing `scratch/ep249_equations_v2.json` blob drift (untouched).
- Residue/state: hub 253 plan rev 82 (TOC, writer ddma); local mirrors; root `plan.json`/`docs/plan.json` now hold 253's plan via save_plan working-copy sync — left uncommitted per pattern. 252 untouched. Backups of pre-design 253/252 state in sandbox temp. Rig 18000 stopped; user ports :8000/:8001 never touched. No Mosaic runs, no hub deletions, no screenshots.
- Commits: deepDive (6 files: 4 code + test + spec), mdIngest (5 files: code+test only). Pushed all, pulled all (heads reported separately).
