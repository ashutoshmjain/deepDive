# Issue 293 — Parallel Manim status 404, P9 no Manim

## Evidence
- Dec 29 19:48 PST clip 253-9 locked rev389, Parallel checked, Mosaic 70%, Cutroom "Parallel Manim status unavailable — http 404", Beats P9 disabled not rendered.

## Investigate
- Hook fired? group persisted? /parallel-design-status 404 route/server vintage? Beats design started?
- Recheck after Mosaic completes before freeze.

## Fix requirements
- Status never 404 for locked clip; persistent reason; Manim available parallel; tests.
## Out of scope
- Mosaic/Publish/social.
