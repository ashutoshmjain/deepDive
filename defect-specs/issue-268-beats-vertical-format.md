# Issue 268 — Beats Studio vertical format (host strip + Mosaic + Manim TOC), Render Both

## Idea (user, 2026-12-22)
Longform is Manim left + Mosaic right. Stack them for vertical video. Mock v9 approved: defect-specs/mocks/issue-268-vertical-beats.html (from vertical-beats-mock-v9).
Decisions: no captions, no clip title, no bridge footer, host strip top centered, inset below platform top controls (checked 252-14 Short/Reel 2026-12-22: title bottom-left outside frame desktop, YouTube top corners play/mute + Ask/menu, centered strip safe both), Mosaic above Manim, Manim TOC rows add gradually. Trigger: one "Render Both" button only, right pane below Manim configurator; horizontal + vertical render together from one design.

## Layout 1080x1920
1. Host strip 1080x240 top, centered, inset below top 10-12% platform controls. DO NOT invent a new host strip: reuse ditto the host strip currently used in Mosaic videos in Cutroom — same assets, same SATOSHA 🎙 SATOSHI nodes, same style/animation/active-speaker behavior, only repositioned centered in the vertical frame. No other text.
2. Mosaic 1080x768.
3. Manim TOC 1080x912, rows add gradually as clip progresses, active row highlighted.
Safe margins: nothing critical in left-top platform-title zone or bottom platform UI zone; TOC rows inset 48px sides.

## Fix/feature requirements
1. Beats right pane below Manim configurator: single button exactly "Render Both". No separate horizontal/vertical buttons. Disabled/busy states explicit, live % on button, async, reattachable, persistent copyable success/failure naming both output files.
2. One design pass feeds both composites: existing horizontal longform unchanged byte-for-byte layout; vertical stacked as above. Manim TOC timing/rows identical source data both formats.
3. Vertical output file naming distinct (e.g. <clip>-vertical.mp4), stored hub alongside horizontal, never overwrites horizontal/Mosaic master. Audio identical, no captions burned vertical.
4. Failure isolation: one format fails, other still completes, message names failed format + error, retry renders only failed format if design unchanged.
5. Tests: layout dimensions/order asserted, host strip centered, TOC rows timing, Render Both endpoint/button states, failure isolation, horizontal unchanged golden. Full suites + smoke both repos, fanout mirror, residue report.
6. Build Summary appended before commit/push; spec/mock deepDive only, mdIngest code mirror.
7. Manual test: user Beats clip (252-14 or next), Render Both, checks vertical frame + horizontal unchanged.

## Acceptance
- Render Both produces horizontal + vertical 1080x1920, layout v10, TOC rows add, host strip centered.
- Tests/smoke/mirror/residue reported.

## Out of scope
- Captions vertical, title/bridge overlays, distribution/Publish, Mosaic rerun, other Manim kinds in vertical (TOC first; diagram/equation/anchor vertical later if wanted).
