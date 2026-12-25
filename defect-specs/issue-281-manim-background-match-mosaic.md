# Issue 281 — Match Manim background to Mosaic

## Evidence
- Screenshots 2026-12-24 20:41 PT horizontal+vertical: Mosaic pane subtle dark-grey rectangle vs Manim pure black, visible seam.
- User: can't change Mosaic, match Manim.

## Requirements
1. Sample Mosaic background color, set Manim/TOC canvas + stack background same.
2. Both formats, all kinds, no seam.
3. Cache invalidation.
4. Tests background color, suites+smoke both, mirror, residue, Build Summary.
5. Manual seam gone.

## Out of scope
- Mosaic render, Patch/Publish/social.

## Build Summary (281 implementation, 2026-12-25)
- Req 1 sampled bg: Mosaic artwork bg sampled from real pixels (ffmpeg frame
  extracts + PIL): 253-0 run t=60 mode #040404 (flat across the pane), both
  253-0 composites' mosaic panes mode #040404, 253-1/253-2 runs pure black.
  Finding: scene bg is BIMODAL (black vs #040404 sparse-grey scenes); the
  constant follows the complaint scenes per the spec ("can't change Mosaic,
  match Manim"). Canonical `MOSAIC_MATCH_BG = "#040404"`
  (manim_fresh_design.py). Applied to: horizontal Manim header + camera bg,
  vertical TOC header, vertical stack base (`color=c=0x040404`), chrome_249.png
  + chrome_250.png regenerated as solid (4,4,4) (verified solid-black before).
- Req 2 no seam: every canvas is the one grey (test pins exactly one bg literal
  across both headers). Horizontal: 740x740 Manim + chrome + Mosaic pane agree.
  Vertical: stack + TOC + mosaic padding agree.
- Req 6/7 vertical geometry: strip 240->120 (ribbon y 308), 20px host->Mosaic
  gap, square 720x720 mosaic at (180,390) via `scale=720:720` (no crop, no
  distortion, full frame; run-dim guard now requires square), TOC 1080x388 at
  y=1110 ending y=1498 = bottom-22% line (notch 422px). TOC template rescaled
  (TOP_Y 2.75->0.81, frame 2.8741u, step/font/rows/wash unchanged).
  TOC_TEMPLATE_VERSION 3->4, VERTICAL_SIDECAR_VERSION 2->3.
- Req 3 invalidation: canvas bg added to the vertical TOC fingerprint (with
  test-only override param); stack block carries the new geometry; horizontal
  geometry gate threshold 2.0->6.0 (accepts black ~0 and grey ~4 vintages,
  still rejects footer chrome); horizontal segments re-merge automatically
  after Manim re-render (manim_size in inputs fingerprint). No horizontal
  sidecar bump (avoids forced fleet re-merge; mixed-vintage frames are
  transient, see migration note).
- Req 4 tests: new test_issue_281 (13 tests: bg value/unity, chrome solids,
  stack arithmetic, 22% notch, TOC fit, filter strings, sidecar v3, fp
  stability/bg-coverage, gate black+grey pass / footer fail). Updated 12
  contract tests to the 281 geometry (268x5 incl. ribbon 308, 271x2, 275x2,
  179/180 gate message, footer template v4, spec_h2 chrome grey). Suites:
  deepDive ddma 652 pass + 1 pre-existing 223 node/charmap failure; mdIngest
  ddma 648 pass + same pre-existing 223; ingest same 2 pre-existing
  narrative-streamline failures both clones (proven pre-existing, zero
  coupling). Smoke 17/17 both clones. Fanout all pairs in sync.
- Proof renders (253-0, local build output only, no hub writes, no plan
  writes): vertical TOC re-rendered 1080x388 (corners #030303); vertical
  merged with geometry v3 (stack regions uniform #030303, lowest bright TOC
  row y=1492 < 1498, mosaic box verified by filter + content); horizontal
  infographic re-rendered 740x740 (corners #030303). Horizontal merge NOT
  re-run (filter unchanged apart from chrome input; next app merge picks up
  the new chrome + re-rendered Manim automatically).
- Known remaining boundaries (for the user's manual Req 5 check): (a) the
  host strip loop is still black (baked into strip_249/250.mp4, no in-repo
  generator) — a ~4-level edge at y=120 against the grey chrome; (b) sparse
  pure-black Mosaic scenes now show the inverse seam (black pane vs grey
  canvas) — transient per scene, content-dense scenes unaffected; (c) fleet
  migration order per clip: re-render Manim first, then Merge (a merge ahead
  of its re-render pairs grey chrome with a black Manim).
- Commits: deepDive (code+tests+spec+chrome PNGs) / mdIngest (code+tests
  mirror; no assets/spec dirs there). Residue untouched. No Mosaic runs, no
  Publish, no plan/storyboard/media writes.
6. Vertical Mosaic rectangle not square (275 crop 1080x518). Restore square-ish Mosaic pane within safe zones, compress TOC/host spacing, no distortion.
- Picture cut top/bottom by center crop; square pane shows full Mosaic frame.
7. Use space host->Mosaic, bottom safe notch down 27%->22%. Mock defect-specs/mocks/issue-281-vertical-square-mosaic.html.
