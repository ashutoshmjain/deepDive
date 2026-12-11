# Issue 207 — Restore exact Yeti mic + blink in Beats host strip

Standing: pull both/report residue; spec deepDive only; summary before push; push/pull all; screenshot reference only check last three Windows Screenshots ~2026-12-10 18:45 PST, never copy/commit.
Verify first: locate vertical clip mic asset/rendering and blink timing; audit Issue 206 strip asset. Names/connectors/baseline are correct—do not change.
Fix: reuse exact vertical Yeti microphone shape/asset, perfect white, stand-base on name line, extends upward, blinking live indicator at vertical cadence/opacity. No ball/golf-tee outline substitute.
Verify frames across blink cycle, names/connectors/footer unchanged, tests/fan-out/push/pull/residue.

## Build summary

### Audit (before any edit)
- Reference screenshot 18:44 (ep 253 in Beats Studio): circle-outline
  "ball/golf-tee" mic — rejected. Names/connectors correct, untouched.
- Vertical Yeti lives ONLY as the ASS vector `mic_shape` in
  `ddma/ddma.py` `write_exact_ass` (no image asset anywhere): capsule
  dome + U-cradle + stem + base bar, rendered at 60% centered (540,404),
  blinking ON 0.48s white FFFFFF / OFF 0.32s dim 334155 (period 0.8s).
  Blink frames measured on 252-0: ON-state Yeti rows 368-401, cols
  521-539 (18x33px, bottom at name-top); OFF mean ≈ (80,63,51).
- The 206 strip's circle mic is a different glyph (strip_v6 heritage) —
  nothing to salvage; replace the mic, keep names/connectors/baseline.

### Fix
- New generator `strip_207.py` (scratch): parses the EXACT ASS path
  (same control points: capsule bezier dome/bottom-curve, cradle
  crescent, stand polygon) into Manim VMobjects via
  `set_anchors_and_handles` (lines → 1/3-2/3 handles, exact straights),
  y-flipped, filled white. Scaled as one unit (native h=58 → 36px,
  ~20px wide, same absolute size as vertical), stand-base bottom on the
  name cap-bottom line (y=91px), extending upward. Blink updater
  replicates vertical cadence exactly: (t%0.8)<0.48 → white, else
  #554133 (ASS BGR 334155 → RGB(85,65,51)).
- Rendered (Manim 0.22.0, 1920x120/60fps/3.0s/black — same contract) and
  installed byte-identical to `ddma/assets/strip_249.mp4` +
  `ddma/assets/strip_250.mp4`. Names/connectors/canvas/chrome untouched.

### Verify
- Strip frames: ON (ss=0.2): mic rows 54-92 (bottom 92 vs name bottom 91
  = same line), max channel 255; OFF (ss=0.6): mic mean (79.8,62.8,50.6)
  ≈ (85,65,51), names still 255. Blink phases line up with the 0.48/0.8
  cadence. Names rows 78-91 / connectors y 84-85 unchanged.
- End-to-end: rebuilt 250-8's segment with the module's own
  `build_segment_cmd` + ffmpeg. Strip region carries the Yeti exactly;
  footer glyphs identical to the old segment modulo x264 encoder noise
  (max Δ8, zero px above Δ12); filter geometry unchanged. Manim-pane
  content differs (current infographic vs old build inputs — out of
  scope, same as 206).
- Tests: extended `ddma/tests/test_issue_206_host_strip.py` with Yeti
  rows + OFF-dim assertions (3 passed + 6 subtests deepDive; mirrored to
  mdIngest where it skips — no assets/). Full suites: deepDive 357
  passed / 9 failed = the exact 205/206 baseline set (7 pre-existing on
  clean HEAD + 2 proven environmental); mdIngest 358 passed / 8 failed
  (same minus the disk-state manims one). No new failures.
- Fanout: test file in sync both clones. `check_fanout.py` shows only the
  pre-existing ignored-scratch FAIL (`ep249_equations_v2.json`, never
  touched). Own `.pytest_cache` copies removed from both clones.
- Residue untouched (dirty plans/storyboards, 252 binaries, untracked
  helpers, `ddma/media/`, episodes 252/253). Commit covers: the two
  strip binaries + strip test + this spec (deepDive); test mirror
  (mdIngest).
