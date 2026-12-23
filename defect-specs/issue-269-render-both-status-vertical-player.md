# Issue 269 — Render Both status route in POST handler + no vertical player

## Evidence
- User Render Both P1 stuck 5% starting 5+ min, screenshot 2026-12-22 22:38 PT. Earlier stale-server JSON error 22:28 PT.
- Probe 2026-12-22: render_both_status beats_server.py:2472 inside do_POST (marker 2113), unreachable via GET poll, 404 forever; client silently retries 3s. Work completed ~2.5 min: horizontal 252-1-segment.mp4 22:35:42, vertical done 22:37:25, vertical_done 252-1-vertical.mp4 1080x1920 167.23s. Button lied, build fine.
- No vertical player panel in beats.html; only message naming file. User asked where vertical shows.

## Fix requirements
1. Move render_both_status block do_POST -> do_GET next to design_status, no logic change.
2. Poller harden: non-OK/content-type check before json, stop polling, persistent copyable error naming HTTP status + restart Beats server. Same for Render Both POST handler (stale server HTML 404).
3. Vertical player panel: center pane under horizontal segment player, 9:16 player when vertical_done with served vertical file, label "Vertical 1080x1920 — <filename> (<duration>s)"; absent/placeholder explicit when not rendered/failed/waiting with reason. Reload/reattach shows it from recorded outcome without re-render.
4. Tests: GET status route reachable (real HTTP handler test, not source grep), poller error path, vertical player present/absent states, existing 268 suite green. Full suites + smoke both, fanout mirror, residue report.
5. Build Summary before commit/push; spec deepDive only, mdIngest code mirror.
6. Manual: restart Beats, refresh P1, vertical player shows 252-1-vertical.mp4, Render Both reports done not stuck.

## Out of scope
- Vertical layout/kinds, Mosaic, Publish, distribution.

## Build Summary (2026-12-23, deepDive + mdIngest)
- Move: `render_both_status` now lives only in `do_GET` (after `design_status`);
  the full do_POST leftover was deleted (it was headless — its success tail was
  already gone, so a POST with a valid group fell through toward `merge_clip`).
  `render_both` (launch) stays POST. Verified: status string absent from the
  do_POST region, present in do_GET.
- Hardening: `triggerRenderBoth` and `renderRenderBothStatus` check `res.ok`
  and content-type before `json()`; a non-JSON/non-OK response stops the poll
  and renders a persistent copyable error (`showRenderBothError` ->
  `#lf-renderboth-message` + Copy button) naming the HTTP status and telling
  the user to restart the Beats server from the current tree.
- Player: `#lf-vertical-panel` under the horizontal player — 9:16
  `#lf-studio-vertical-player` + state line. `refreshVerticalPlayer`
  (called from the panel render with the storyboard `mergeStatus`) maps
  `vertical_done` -> `Vertical 1080x1920 — <file> (<dur>s)` + src
  `/api/beats/vertical_video?ep=&clip_num=`; `vertical_failed` -> red reason;
  `vertical_rendering` -> % ; `vertical_waiting` -> Mosaic note; absent ->
  "No vertical render yet — press Render Both". Fixed a param mismatch found
  by the test: the endpoint reads `clip_num` (clip_media convention), the
  client first sent `clip`.
- Tests: new `ddma/tests/test_issue_269_render_both_status_vertical.py`
  (10 tests: route placement, live GET unknown-group JSON 404, POST gone,
  vertical route wired, poller/POST hardening, server->page status vocabulary,
  player states). Live server is spun up in-process on 127.0.0.1:0.
- Results: new file 10/10 both repos; ddma suite 527 passed deepDive
  (525 mdIngest + 9 asset-skips by design) with the same 2 pre-existing
  environment failures in both (223 pill + H2-v5 node harness: harness
  decodes node UTF-8 stdout as cp1252; proven identical on HEAD content —
  node rc 0, assertions hold — curator.html untouched); ingest suite same 2
  pre-existing narrative node-harness failures; smoke 17/17 both;
  `check_fanout.py` "All pairs in sync".
- No Mosaic runs, no Publish, no distribution, no plan/data/media changes.
  User residue (plan jsons, storyboards, 253-5.mp4, mdIngest clips/temp png)
  untouched. Manual step left to user: restart Beats, refresh P1, confirm
  the vertical player shows 252-1-vertical.mp4 and Render Both reports done.
