# Issue 270 — Vertical player media controls + Publish vertical

## Evidence
- User screenshot 2026-12-23 07:50 PT Beats P1 vertical panel working, video came out very well. Ask: media controls such as full screen view and Publish button just like Cutroom; both publish options stay.

## Requirements
1. Vertical player native controls: play/pause, seek, volume, fullscreen. Explicit Full screen button too if native control insufficient in panel size.
2. Publish vertical button in vertical panel, Cutroom Publish semantics: promotes vertical MP4 to GitHub/listing only on click, persistent copyable success/failure with URL/commit, never auto.
3. Both publish options stay: existing horizontal/Cutroom Publish unchanged, vertical Publish additional. Neither removes/replaces other.
4. Button states explicit: disabled with reason when vertical absent/failed/waiting/rendering; enabled when vertical_done file exists; publishing state %/spinner, re-click guard.
5. Tests controls/fullscreen/publish states/gate, suites+smoke both, mirror, residue, Build Summary before push.
6. Manual P1: play/seek/fullscreen vertical, Publish vertical only on user click.

## Out of scope
- Social distribution, Mosaic rerun, vertical layout/kinds.

## Amendment 2026-12-23
- Vertical panel moves center -> right pane below Manim configurator/Render Both; center empty space removed.
- Fullscreen tiny dotted-square icon overlaid on video corner, not a big button. Native controls remain.
- Mock v2 defect-specs/mocks/issue-270-vertical-controls-publish.html (v2 layout).
