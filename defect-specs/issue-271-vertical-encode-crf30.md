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

## Build Summary (2026-12-23, deepDive + mdIngest)
- Encode: `VERTICAL_CODEC = (libx264, veryfast, 30)` + AAC 96k in the
  vertical build only; horizontal keeps CRF20, no -b:a (pinned); no -r flag
  (source fps). TOC intermediate untouched (final-stack requirement only).
- TOC safe zone: TOP_Y 1.875→2.75, ROW_STEP 0.75→0.42, font 26→20; width
  cap 7.0 kept. 6 rows span Manim y +2.75..+0.65, all above the 27% hijack
  line (y +0.46). The layout tuple joined the TOC fingerprint, so the
  template change invalidates stale TOC renders (one-time re-render).
- Separate card: vertical section is static `#lf-vertical-card` in the
  right pane (own card per mock v2), no longer configurator HTML; it
  persists across configurator re-renders. Center pane untouched by 271
  (269 had already removed the center panel).
- One button: single "Re-render both formats" (Manim re-render from
  configurator → await design group → phase-2 merge of both formats).
  Removed Re-render button, `rerenderActiveClipManim`,
  `renderBothRetryFormats`, dead progress refs. `triggerRenderBoth` stays
  as the internal phase-2 step (keeps the 269 contract).
- Parallel worker: one thread per format in `_h2_run_render_both`
  (`_run_one_format` + join); failure isolation kept; per-format % via job
  dicts; progress card shows "Horizontal N% · Vertical M% — parallel
  threads" + two bars.
- Sizes: `j["bytes"]` on jobs; `segment_bytes`/`vertical_bytes` outcomes;
  group message, configurator message and panel show
  `name (res, dur, MB)`. Follow-up fix: the storyboard reattach picked
  explicit keys and dropped both byte fields (panel showed dur without
  size after any restart) — it now computes both live from the resolved
  files, so sizes are always current; pinned by a live reattach test.
- Superseded pins (spec authority, documented): 268 single-button label +
  retry-only-failed test (replaced with always-both pin); v5_v8 progress
  block retargeted to per-format bars; 270 placement test → separate card.
- Acceptance (isolated 18001 probe, current tree): 253-1 vertical-only
  re-render → done, 155.45s, 13,914,098 B (was ~38MB, ~1/3); ffprobe
  1080x1920, 0.61 Mbps video, 96k AAC; t=150 frame shows all 6 TOC rows
  above the hijack line, legible. NOTE: first attempt reused a stale TOC
  (cache key lacked layout) — fixed by the fingerprint change, which is
  why the layout is in the key now. No Publish clicked, no Mosaic.
  Port note: user batch restarted servers mid-job (10:38); acceptance ran
  on 18001 to stay deterministic; all my servers terminated.
- Results: ddma 560 passed deepDive (558 + 9 asset-skips mdIngest), same
  2 pre-existing env node/cp1252 failures both; ingest same 2 narrative;
  smoke 17/17 both; fanout in sync. Residue untouched.

## Folded 2026-12-23
2. Vertical separate panel/card within right pane (like Cockpit Podcast tab panes), not part of configurator panel. Mock defect-specs/mocks/issue-271-vertical-panel-rerender.html.
3. One Re-render button only: re-render means both formats, parallel threads, per-format % progress. Remove separate Re-render + Render Both buttons.
4. Manim TOC scaled down in vertical: smaller text, rows compressed into safe zone above bottom ~25% platform hijack (Instagram caption/search/handle overlay covers last rows in screenshot 2026-12-23 10:23 PT). All 6 rows fully visible above overlay zone; host strip top already clears. Nostr no hijack, design for worst platform.
