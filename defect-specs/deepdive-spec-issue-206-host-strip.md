# Issue 206 — Copy vertical-clip host strip into Beats horizontal longform

Standing instructions:
0. Pull BOTH deepDive and mdIngest first; report heads/residue, never stash/delete.
1. Save spec in deepDive defect-specs/; mdIngest code-only.
2. Append build summary before commit/push.
3. Push all/pull all, mirror code/tests, verify both.
4. Screenshots reference only around 2026-12-10 17:43-17:48 PST; check last three Windows Screenshots, do not fetch/stage/copy/commit screenshot. No mock needed—vertical clip is reference.

## Verify before picking up shovels
Audit where vertical host strip and Beats horizontal host strip are rendered; identify shared component/assets vs duplicated drawing code. Report exact geometry/colors before editing. Reuse/copy vertical implementation rather than redraw approximation.

## Required match
- Bottom of microphone and SATOSHA/SATOSHI names on same line/baseline.
- Microphone extends upward from that line.
- Short broken connector line between microphone and each name.
- Microphone perfect white.
- Preserve horizontal layout/pane widths; scale/position strip as one unit, no distortion.

## Verify
Frame-compare Beats merged segment vs vertical clip host strip; footer unchanged; tests/fan-out/push/pull/residue.

## Build summary

### Audit (before any edit)
- Vertical strip: ASS ribbon in `ddma/ddma.py` `write_exact_ass`
  (1080x1920 canvas): names `SATOSHA`/`SATOSHI` Arial 17 bold color
  E2E8F0 on baseline y_ribbon=405 (an6 ends x=420 / an4 starts x=660);
  mic vector shape at 60% centered (540,404); stand-base on the name
  line; one `─` connector (color ASS BGR 475569 = RGB(105,85,71)) at
  x=475/605; mic blinks white↔dim.
- Horizontal strip: NO in-repo generator (trial `strip_v6.py` outside the
  repo); asset is the pre-rendered binary `ddma/assets/strip_249.mp4`
  (1920x120, h264, 60fps, 3.0s loop, streamed via `-stream_loop` in
  `build_segment_cmd`). v6 geometry: names "S A T O S H A"/"S A T O S H I"
  Arial 13 WHITE at x=590/1330 (HOST_NAME_LEFT_X/RIGHT_X), center y=85;
  filled-circle mic blinking (fill/stroke opacity 0.9/0.15) with base bar
  at y≈86; NO connectors. Measured: mic rows 28-86, names 78-91, gaps dark.
- Shared vs duplicated: only constants shared (`HOST_STRIP_*`,
  `HOST_NAME_*_X`); the drawing itself is a one-off binary, so the fix
  re-renders the binary from a script that copies the vertical
  arrangement — no code-path change, filter graph untouched.

### Fix
- New generator `strip_206.py` (scratch, Manim 0.22.0, same 1920x120 /
  60fps / 3.0s / black contract): names byte-identical (Arial 13 WHITE,
  x=±3.7u, y=85px); mic = same circle+stand+bar glyph shifted down so the
  stand-bar BOTTOM sits on the name cap-bottom line (y=91px), extending
  upward, solid white OUTLINE (fill 0, no blink → perfect white);
  connectors = `─` Arial 13 in vertical's #695547 on the name center line
  (y=85px) at x=775/1145 (midpoints mic↔names).
- Rendered once, installed byte-identical to `ddma/assets/strip_249.mp4`
  AND `strip_250.mp4` (episode-agnostic asset; prior pair differed only
  by render timestamps). `chrome_*.png` untouched (footer unchanged).

### Verify
- New strip pixels: names rows 78-91 centers 589.5/1329.5 (unchanged);
  mic rows 34-92 (bottom 92 vs name bottom 91 = same line); connectors
  13px at y 84-85, x-centers 774.5/1144.5; mic max channel 255.
- End-to-end: rebuilt 250-8's merged segment with the module's own
  `build_segment_cmd` + ffmpeg (no servers, no Mosaic, no renders; test
  file to sandbox temp only). New segment: strip region carries the new
  design exactly; footer rows byte-identical to the old segment; filter
  geometry unchanged (strip 0:0, art 220:130, mosaic 960:130, center
  "8/14"). Manim-pane content differs (current infographic vs whatever
  the old segment was built with — out of scope, inputs used as-is).
- New test `ddma/tests/test_issue_206_host_strip.py`: 2 passed (+4
  subtests) in deepDive; mirrored to mdIngest where it skips (no
  assets/ there — code-only mirror holds).
- Full suites: deepDive 356 passed / 9 failed = the exact 205-baseline
  set (7 pre-existing on clean HEAD + 2 proven environmental); mdIngest
  357 passed / 8 failed (same set minus the disk-state manims one, which
  passes there for lack of local renders). No new failures.
- Fanout: all 206 pairs in sync (test file). `check_fanout.py` shows only
  the pre-existing ignored-scratch FAIL (`ep249_equations_v2.json`,
  never touched, deliberately not mirrored). My own `.pytest_cache`
  copies removed from both clones before the check.
- Residue untouched (dirty plans/storyboards, 252 binaries, untracked
  helpers, `ddma/media/`, episodes 252/253). Commit covers only: the two
  strip binaries + 206 test + this spec (deepDive); test mirror (mdIngest).
