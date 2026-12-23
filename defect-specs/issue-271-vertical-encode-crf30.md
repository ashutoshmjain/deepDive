# Issue 271 — Vertical encode quality-targeted CRF30

## Evidence
- 253-1 vertical original 38MB, video 1.75 Mbps audio 193 kbps, Nostr upload rejected too large.
- Distribution re-encode libx264 -crf 30 -preset veryfast, AAC 96 kbps -> video 0.61 Mbps, 14MB, 1080x1920/30 unchanged, looks clean on Nostr. CRF26 gave 21MB still risky.
- Mostly black frames/thin lines/slow motion compress well quality-targeted.

## Requirements
1. Vertical stack encode uses libx264 CRF30 preset veryfast, AAC 96k, 1080x1920 fps unchanged. No fixed-bitrate bloat.
2. Horizontal encode unchanged unless same settings proven there; report if touched.
3. File size/duration/resolution in Render Both message + vertical panel.
4. Tests encode args pinned, existing 268-270 suites green, suites+smoke both, mirror, residue, Build Summary.
5. Manual re-render one vertical, size ~1/3, visual clean fullscreen.

## Out of scope
- Layout/kinds/captions, Publish, social distribution.

## Folded 2026-12-23
2. Vertical separate panel/card within right pane (like Cockpit Podcast tab panes), not part of configurator panel. Mock defect-specs/mocks/issue-271-vertical-panel-rerender.html.
3. One Re-render button only: re-render means both formats, parallel threads, per-format % progress. Remove separate Re-render + Render Both buttons.
4. Manim TOC scaled down in vertical: smaller text, rows compressed into safe zone above bottom ~25% platform hijack (Instagram caption/search/handle overlay covers last rows in screenshot 2026-12-23 10:23 PT). All 6 rows fully visible above overlay zone; host strip top already clears. Nostr no hijack, design for worst platform.
