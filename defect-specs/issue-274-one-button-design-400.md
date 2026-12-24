# Issue 274 — One-button pipeline failed design HTTP 400 (stale server + bare client error)

## Evidence
- User live test 2026-12-24 ~06:17 PT, after Issue 273 (deepDive `23dfc86f`): pressed the one button, got "design HTTP 400".
- Servers started 12/23 10:38 PT; 273 committed 12/24 05:53 PT — the Beats server on :8001 ran pre-273 code.
- Probe (clip 99, refuses before queueing — zero side effects): current tree accepts kind+force_regen (`404 no such clip in plan`, pre-check passes); live :8001 refused the same payload `400 no stored design for clip 99 (run Design this clip first)` — the stale 272-era pre-check. The served page already had `computeOneButtonGate` (fresh 273 page vs stale server).
- Client bug: `designRenderMerge` threw `'design HTTP ' + status`, discarding the server's JSON reason — hence the bare 400.

## Requirements
1. Client names the server's reason: parse the design-POST error body (JSON error/message, else text, else a restart hint) into a persistent copyable pipeline message (existing `showDrmMessage` + Copy). No bare `design HTTP <status>` anywhere on the design path.
2. No server product change (the 273 pre-check is correct on the current tree). Restart Beats from the current tree and verify.
3. Tests: unit (body parsing incl. non-JSON/empty), live pre-check (kind+fresh clip99 → 404; rerender-only clip99 → 400 with the kind-picker message), page asserts. Suites+smoke both, mirror, residue untouched.
4. Restart :8001 from the new tree; verify the button path via safe clip-99 probes (no job queued, no render) + page tokens. No Publish/Mosaic/social.

## Out of scope
- Patch/Publish/Mosaic/social/layout, curator changes.

## Build Summary (2026-12-24, deepDive / mdIngest mirror)

STATUS — COMPLETE. Root causes verified, not assumed.

1. **Primary: stale Beats server.** The :8001 process (PID 73796) started 12/23 10:38 PT; Issue 273 landed 12/24 05:53 PT. The user's 06:17 PT test ran a fresh 273 page against a pre-273 server whose rerender pre-check refused any no-storyboard payload. Smoking gun (clip-99 probes, refuse-before-queue so zero side effects): same kind+force_regen payload → current tree `404 no such clip in plan` (pre-check passes) vs live :8001 `400 no stored design for clip 99 (run Design this clip first)` (stale refusal). No server product change — the 273 pre-check is correct.
2. **Secondary (real client bug): bare design error.** `designRenderMerge` threw `'design HTTP ' + status`, discarding the server's JSON reason. New `designPostError(res)` parses the body (JSON `error`/`message`, else up to 300 chars of text, else a restart hint) into `design refused (HTTP <status>): <reason>`; both non-OK and non-JSON branches use it. The existing catch already shows it persistently + copyable via `showDrmMessage`. Other phases already named reasons (render/design-status) — untouched.
3. **Restart + verify.** Killed PID 73796, restarted Beats from the new tree on :8001. Clip-99 probes on the restarted server: kind+fresh → 404 (pre-check passes, nothing queued); bare rerender → 400 with the kind-picker message. Served page: one button ×1, `computeOneButtonGate` present, no `press Render Both`, no `run Design this clip first`. Git status clean after all probes (no storyboard/plan writes). Full button path without a render was verified to the pre-check; pressing the button for a real clip (queues a design+render+merge) is the user's manual click.
4. **No curator changes, no Mosaic, no Publish, no plan/storyboard/media writes; residue untouched.**

TESTS: new `ddma/tests/test_issue_274_design_400.py` (6 tests — 3 node unit for the body parser incl. non-JSON/empty, 1 static pin that the design-POST branch uses it, 2 live pre-check via in-process `_LiveServer` on an ephemeral port). Full runs deepDive: ddma 593 passed + 1 pre-existing 223 pill (curator.html, untouched); ingest 114 passed + 2 pre-existing narrative; smoke 17/17 PASS. mdIngest mirror: ddma 591 passed + same 223; ingest 93 passed + same 2 narrative; smoke 17/17. `check_fanout.py`: All pairs in sync.

DEVIATIONS: none.
