# Issue 266 — Diagram revamp: more shapes + diagram text actually drawn (fixes 177)

## Evidence
- Issue 177 (2026-12-03, clip 250-10): Diagram text `Sacred four --> Reality Engine`, label "shown on diagram — clear to use transcript", rendered Manim showed Ground zero rings + BUILDING REALITY only.
- Code audit 2026-12-22 (deepDive b2030b0/mdIngest 5fe26ef): text box only for kind=diagram (beats.html:790-805); design stores diagram_text, stages carry it, report says override, generated Manim contains no trace — renderer draws shapes only, all three diagrams (tunnel/numberline/groundzero). Transcript default equally invisible. Tests pin storage, none asserts text in generated code. Secondary: directive forcing non-diagram silently drops typed text.
- User decision 2026-12-22: worth doing with more diagram shapes; fix label text inside revamp; test on Beats for clip 252-14 (published this morning, bridge "What Is Obedience Paradox !").

## Shapes
Existing: tunnel, numberline, groundzero — keep, add text drawing.
New first batch (user-approved pick):
1. funnel — many inputs narrow to one output.
2. loop — feedback cycle, cause returns.
3. layers — architecture stack, foundation up.
4. gate — what passes, what blocked.
Later candidates not now: balance, tree, Venn, orbit.

## Fix requirements
1. Renderer draws diagram_text (custom override, else transcript stage text) on every diagram shape, existing + new. Text visible in generated Manim code and rendered frame; long text wraps/scales, never silently clipped.
2. Configurator diagram select lists 7 shapes with explicit names; prompt/design JSON enum updated everywhere (beats.html, design prompt, server validation, renderer dispatch) — no shape selectable that renderer cannot draw.
3. Silent-drop report: directive/prompt forcing non-diagram while diagram_text typed must surface persistent+copyable warning naming dropped text; same for any shape/text combination renderer cannot honor.
4. Tests assert generated code contains diagram text for each of 7 shapes (custom + transcript default), select options match renderer dispatch, silent-drop warning payload. Full suites + smoke both repos, fanout mirror, residue report.
5. Build Summary appended before commit/push; spec/mock deepDive only, mdIngest code mirror.
6. Manual test: user Beats clip 252-14, tries new shapes + text, verifies rendered frame.

## Acceptance
- 252-14 Beats: each new shape renders with typed text visible; existing three now show text too.
- No silent drop anywhere; warning persistent/copyable.
- Tests/smoke/mirror/residue reported.

## Out of scope
- Balance/tree/Venn/orbit shapes, formula/anchor/links/toc kinds, Mosaic, Publish, distribution.

## Build Summary (Option A — 2026-12-22, one builder)

Renderer (`ddma/manim_fresh_design.py`): every diagram branch now draws the clip's diagram text (custom override, else the stage's transcript text) as artifact content `_dtxt` at the top of the 740 pane (font 20, wrap 44, fit width 6.6, height capped 1.2, centered y=2.95). Four new shapes added alongside tunnel/numberline/groundzero (whose geometry lines are byte-identical): funnel (trapezoid + falling drop), loop (circle + MoveAlongPath bead), layers (3 stacked rectangles, foundation up), gate (posts + bar + passing dot). `DIAGRAM_KINDS` = the 7; unknown shapes still fall back to groundzero, now with a `diagram-unknown` report (was silent).

Enum sync: server prompt template, client prompt composer (`beats.html:608`), configurator select options (Tunnel/Numberline/Ground zero/Funnel/Loop/Layers/Gate), init clamp, and server default/query clamps in the design-prompt endpoint all carry the 7. No shape selectable that the renderer cannot draw.

Silent-drop: `design_clip_artifact` appends `diagram-text-dropped: typed text '<...>' not drawn (kind=<kind>); re-render with kind=diagram to show it` to reports + outcome (→ `directive_report`) and stores `design["diagram_text_warning"]` (always present, None when nothing dropped) whenever typed diagram_text meets a non-diagram final kind — directive-forced, kind-forced, and Gemini paths all funnel through the one end-of-function hook. Beats panel renders it as a persistent selectable block with a Copy button (clipboard + fallback); read/write guarded for non-window JS harnesses.

Supersession note: Issues 163/XXIX pinned "no stage text on any kind". 266 intentionally carves diagrams out (the pin encoded bug 177). Two existing tests updated to the new pin (footer `test_sentence_on_pane_all_kinds` diagram case split into `test_sentence_on_pane_diagram_draws_text`; v6 no-captions diagram case likewise); `_sent` overlay stays absent everywhere — verified.

Fixture drift from live publishes during the build (user published 252-13/252-14): GOLDEN_252 + detector pins grew 0..12 → 0..14 (plan titles verbatim: `252-13 Reality check !`, `252-14 Instruction Ambiguity`); 264 exclusion proof rotated 252-13 → untracked 253-5.mp4 (live proof preserved); 260 button counts 13 → 15, out-of-range index 13 → 15, active array widened.

Verification: new `ddma/tests/test_issue_266_diagram_revamp.py` 9/9 (custom + transcript-default text in code for all 7 shapes, compile() passes, select options == DIAGRAM_KINDS, drop-warning payload incl. directive-forced, unknown-shape fallback). deepDive: ddma 499 passed + 223/v5 (both stash-proven pre-existing); ingest 107 passed + 2 narrative (stash-proven pre-existing). mdIngest: ddma 497 passed + same 2; ingest 89 passed + same 2 narrative. Smoke 17/17 both repos; `check_fanout.py` All pairs in sync. No Mosaic, no Publish, no distribution. Residue untouched (6 user plan files in deepDive; untracked 253-5.mp4 + 252-13-era files left alone). Manual test left to user: Beats clip 252-14, new shapes + text; Issue 177 closes on his pass.

## His-call options
- A (recommended): 4 new shapes + text fix together.
- B: text fix only on existing 3, shapes later.
- C: shapes only, text later (not recommended — repeats 177).
