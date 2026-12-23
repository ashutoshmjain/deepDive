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

## Build Summary (2026-12-22, one builder)

Layout (1080x1920 full-bleed, verified on real output): y 0–240 host strip (Cutroom Mosaic HostRibbon/MicShape events, same Arial styles/x/fonts/blink, recentered y=118 — corners stay empty so centered content clears platform corner controls); y 240–1008 Mosaic (center crop of the 1080x1080 run, offset 156); y 1008–1920 rows-only TOC. No captions/title/bridge/footer anywhere. Audio identical (run audio, same seg target incl. Issue-195 strip).

Strip reuse, not invention: `vertical_strip_ass_text` emits the identical HostRibbon/MicShape style lines and header event shapes as `ddma.write_ass_file` (pinned by a test comparing both files' literals), mic blink loop identical; only y repositioned (drift fails the test loudly). Burned via the same libass path as the Mosaic compile.

Render Both: one `Render Both` button below the Manim configurator (single copy asserted; no horizontal/vertical buttons); endpoint accepts formats filter (default both); background thread runs formats sequentially with per-format jobs (%, stage, path, message, error); failure isolation verified live (252-14 diagram: vertical failed naming format + actionable reason, group finished, horizontal untouched, outcome `vertical_failed` recorded + hub-shadowed). Retry = POST formats:[failed one]; unchanged design reuses the cached vertical TOC (fingerprint of design+stages). Horizontal leg reuses `_h2_merge_clip_after_manim` unchanged (byte-for-byte layout preserved); outcome keys additive (`vertical_*`), rank/shadow extended so one format never masks the other.

TOC render: new rows-only codegen (fixed row slots, active-row bright, 48px-side inset honored via 7.0u cap) + 1080x912 Manim driver; no title/chrome/footer in code (asserted). Same storyboard stages drive both formats.

Live verify (252-10, TOC, 6 items/6 stages): vertical_toc.mp4 rendered 1080x912 (driver dims-checked), stack 1080x1920 120.37s aac; frames show strip centered, Mosaic diagram, rows adding gradually with active bright; hub holds `252-10-vertical.mp4` + `252-10-vertical-toc.mp4` alongside the horizontal segment. Side effect of the isolation probe (reported, by design): 252-14's merge outcome now carries truthful `vertical_failed` (it is diagram-designed); flips to done on a TOC re-render.

Verification: new `test_issue_268_vertical_both.py` 18/18 (geometry, filter, cmd, strip-ditto, codegen rows/progressive/no-chrome, TOC refusals incl. full merge path with temp run, waiting-for-mosaic, button singularity, retry rule via node, rank both-formats). deepDive: ddma 517 passed + 223/v5 (both stash-proven pre-existing on this head); ingest 114 + 2 narrative (stash-proven). mdIngest: ddma 515 + same 2; ingest 93 + 27 skips + same 2 narrative. Smoke 17/17 both; fanout in sync. No Mosaic rerun, no Publish, no distribution. Residue untouched. Manual test left to user: Render Both in Beats (252-10 fast path cached; 252-14 shows the expected vertical refusal while horizontal completes).
