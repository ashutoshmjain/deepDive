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

## His-call options
- A (recommended): 4 new shapes + text fix together.
- B: text fix only on existing 3, shapes later.
- C: shapes only, text later (not recommended — repeats 177).
