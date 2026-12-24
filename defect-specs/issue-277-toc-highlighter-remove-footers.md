# Issue 277 — TOC all items + highlighter, remove longform footers

## Evidence
- User 2026-12-24 11:41 PT after TikTok/platforms check 253-2 vertical safe zone good.
- Longform footer bars overall + Manim side look promotional, platforms may suppress, removal cleaner.
- TOC rows accumulate: vertical bottom empty start, horizontal left empty start. Keywords upfront easier comprehension.

## Requirements
1. Longform horizontal: remove overall footer bar + Manim-side footer. No promo text. Geometry reclaim/center clean, other kinds unaffected unless footer shared.
2. TOC both formats: all line items visible from t=0; yellow highlighter moves to active item at its stage time; past items dimmed/readable, future normal. Timing from existing stage boundaries.
3. Vertical safe zones preserved top13/bottom27; horizontal TOC legible.
4. Cache/fingerprint invalidation for TOC/footer geometry change (276 lesson).
5. Mock defect-specs/mocks/issue-277-toc-highlighter-no-footer.html.
6. Tests t=0 all items, highlighter timing, no footer text/geometry, cache miss, suites+smoke both, mirror, residue, Build Summary.
7. Manual re-run clip horizontal+vertical, platforms check.

## Out of scope
- Other Manim kinds redesign, Patch/Publish/Mosaic/social.

## Build Summary (2026-12-24, deepDive + mdIngest code mirror)

STATUS — COMPLETE (code, tests, invalidation all landed and green; manual clip
re-render + platform check remain the user's Req 7).

1. **Footers removed (Req 1).** Fresh Manim templates: `_chrome_bottom` deleted
(plus dead `_format_focus`/`FOCUS_MAX_CHARS`/`SUB_ROW_FONT_SIZE`); LINKS and
generic call sites already called nothing. Longform: `segment_filter` emits no
drawtext (per-clip "N/total" gone), `CHROME_LABEL_*` constants removed,
`composite_frame_spec()["footer"]` is None. `chrome_249.png`/`chrome_250.png`
regenerated as pure-black 1920x1080 (verified: old-vs-new diff is exactly the
footer bbox (100,994)-(1820,1028) — rule line + labels only). Design-prompt
text (Python + beats.html JS mirror) no longer describes a footer; LINKS prompt
keeps its real top title. No promo text (`deepDive podcast`) is rendered
anywhere in the Manim pane or longform frame.
2. **TOC all-items + yellow highlighter, both formats (Req 2).** Horizontal and
vertical codegen now draw ALL rows from the first frame of every stage; the
active item carries a `SurroundingRectangle` in `TOC_HIGHLIGHT_COLOR`
(#F7D117) with black text, past rows dimmed #888888, future rows normal white;
no title/divider/footer. `toc_visible` stage metadata is still computed
(design layer unchanged) but codegen no longer consumes it. Timing still comes
from existing stage boundaries (each stage draws its own active item).
3. **Safe zones preserved (Req 3).** No row position changed in either format
(`test_rows_fixed_positions_in_frame` passes unmodified; horizontal rows keep
their y geometry).
4. **Cache invalidation (Req 4).** (a) Segment inputs fingerprint gains a
TOC-scoped `toc_template` key (= `TOC_TEMPLATE_VERSION`, now 2): TOC clips
re-merge, every other kind's sidecar still matches (no full re-merge).
(b) `_vertical_toc_design_fingerprint` now includes template version +
highlighter color. (c) Geometry probe inverted for the footer-free frame: the
former footer band must read black (mean <= 2.0) — stale footer-chrome segments
fail with "stale footer chrome, re-merge required" and are never adopted.
5. **Eye-icon verdict.** Issue 164/165 Hide eyes (inline SVG, toggle handler,
per-row hidden tags in beats.html) are untouched and independent of footers.
6. **Tests (Req 6).** New `TestIssue277CacheInvalidation` (TOC key scoping,
legacy-miss, vertical-key version sensitivity, chrome pure-black). Rewrote
`test_manim_fresh_footer.py` as no-footer/highlighter pins; updated 200/268
TOC codegen tests to all-visible + highlighter; updated assembler filter/vf
tests to no-drawtext; updated 179/180 legacy-adoption tests to the black-frame
rule (renamed stale test + new gutter-spill test). Runs — deepDive ddma: 616
passed, 1 skipped, 1 failed (223 pill: pre-existing cp1252 node-harness decode
crash on curator.html, which this job does not touch — reproduced on the
unmodified inputs). deepDive ingest: 114 passed + the 2 narrative failures 276
already recorded as pre-existing. mdIngest ddma: 613 passed, 10 skipped (9
pre-existing asset/content skips + the chrome-absent skip, same convention as
the strip tests), same 223 failure. mdIngest ingest: 93 passed + same 2
narrative. Smoke 17/17 PASS in both clones. `check_fanout.py`: All pairs in
sync. Live: servers restarted from the new tree by the smoke; served
beats.html carries the new prompt text and none of the old footer strings.

DEVIATIONS / REMAINING: no live Manim render in this job (user's Req 7:
manual clip re-render horizontal+vertical, then platform check). Old masters /
hub segments with footers will fail the new geometry gate until re-merged —
intended. No Mosaic/Manim renders, no Publish, no plan/storyboard/media
writes; all pre-existing residue (root plan.jsons, 252/253 plans + metas,
storyboards, 253-5.mp4, vf_1.txt files) untouched.
