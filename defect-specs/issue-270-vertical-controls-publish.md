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

## Build Summary (2026-12-23, deepDive + mdIngest)
- Move: center-pane `#lf-vertical-panel` deleted; the vertical section now
  renders at the end of the right-pane configurator (below Render Both,
  after an `<hr>`): VERTICAL 9:16 header, 9:16 video (native controls,
  max-width 270px), tiny dotted-square fullscreen icon overlaid bottom-right
  (`&#x26F6;`, `1px dotted #fff`, per mock v2), state + note lines, Publish
  vertical button (green, Cutroom style), progress + persistent message lines.
- Fullscreen: `toggleVerticalFullscreen()` (requestFullscreen with webkit
  fallback, toggle-off via exitFullscreen). Design decisions: server
  enforces the plan lock (403) since Beats chapters carry only a derived
  lock flag; no draft gate (no vertical baseline); no manifest/carousel
  changes (horizontal listing untouched); hub preferred over local on
  publish (hub is primary); plan records `vertical_published`,
  `vertical_published_url`, `vertical_published_duration`.
- Publish vertical: curator `POST /publish-vertical?id=&num=` (locked-gate,
  hub-first resolve of `{ep}-{n}-vertical.mp4`, refuse when missing — never
  renders, never substitutes; copy to `src/.../clips/`, ffprobe duration,
  plan fields via save_plan, scoped git add/commit/push of the vertical file
  + plan copy with remote-aware already-published idempotency, returns
  `{url, clip, commit, already_published}`). Beats `POST
  /api/beats/publish_vertical` validates then forwards (180s timeout; 502
  JSON when curator unreachable). Client: click-only (no confirm, mirroring
  Cutroom), disabled with reason per vertical_status, Publishing state +
  per-clip re-click guard, persistent copyable URL+commit message. No
  render/merge/assemble path calls publish (pinned by test).
- Tests: new `ddma/tests/test_issue_270_vertical_publish.py`, 17 tests —
  curator route/gate/no-render/no-manifest/URL+commit/hub-first; forwarder
  placement + no-auto-publish + live 400 validation; client panel move,
  fullscreen icon, controls, default-disabled, click-only; node harness
  evals `refreshVerticalPlayer` states (done/enabled+src, failed/waiting/
  rendering/absent disabled+reason) and fullscreen. 269 file still 10/10.
- Results: ddma suite 544 passed deepDive (542 + 9 asset-skips mdIngest),
  same 2 pre-existing env node/cp1252 failures in both; ingest same 2
  pre-existing narrative failures; smoke 17/17 both; fanout in sync. No
  Mosaic/social/publish runs; residue untouched. P1 live verify is the next
  step after push; Publish vertical NOT clicked (left to user).

## Amendment 2026-12-23
- Vertical panel moves center -> right pane below Manim configurator/Render Both; center empty space removed.
- Fullscreen tiny dotted-square icon overlaid on video corner, not a big button. Native controls remain.
- Mock v2 defect-specs/mocks/issue-270-vertical-controls-publish.html (v2 layout).
