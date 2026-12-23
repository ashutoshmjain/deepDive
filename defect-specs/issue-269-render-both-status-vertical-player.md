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
