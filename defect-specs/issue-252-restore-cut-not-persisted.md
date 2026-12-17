# Issue 252 Restore cut message but red cut remains
2026-12-17 06:51-06:54 PST screenshots Episode254: clicking red cut "which is exactly the mission..." shows persistent "Restored cut" message, but red strikethrough remains visually after browser refresh; header still Cuts 12 (-36.9s). Restore not persisted/rendered state mismatch, false success.
Fix restore cut persistence hub/local, UI rerender from saved edit state, cut count/duration update, render uses restored sentence. Regression click restore -> refresh -> red gone/count changes.
Screenshot originals Windows Screenshots around 06:51/06:54, reference only.
Additional user item 2026-12-17: sting flow preview includes adjacent cut words/sentences, defeating purpose. Preview must honor adjacent cuts; evaluate compile cost/cache, likely short local slice.


## Build Summary
- **Date**: 2026-12-17 (WSL, agy)
- **Screenshots referenced**: `Screenshot 2026-12-17 065032.png`, `Screenshot 2026-12-17 065211.png` (2026-12-17 06:50–06:52 PST, reference only, not copied/committed).
- **Root Cause**:
  - `.tx-word.tx-cut` spans in `cockpit.html` had no `onclick` restore handler; `undoLastCut()` called `edit.cuts.pop()` and showed `"Restored cut"` **before** awaiting `savePodcastEditToServer()` without checking `res.ok`, and `save_podcast_edit` only wrote locally without hub mirroring.
  - `generate_sting_flow_preview` in `ingest/server.py` skipped cuts on the post-sting side only (ignoring cuts on the pre-sting side and outro) and omitted a cuts hash from its preview cache filename.
- **Changes**:
  - `ingest/server.py` (mirrored to `mdIngest`):
    - Upgraded `save_podcast_edit` to atomically write both local `src/ddma/docs/episodes/<id>/podcast_edit.json` and hub `dd_hub/episodes/<id>/podcast_edit.json`; upgraded `load_podcast_edit` to load the newest copy between hub and local.
    - Updated `POST /api/podcast/save_edit` to return `{"success": ok, "edit": saved, "message": ...}` with HTTP 500 on failure.
    - Added `_build_pre_slices(at_sec, pre_sec, cuts)` and wired it into both mid-roll and outro branches of `generate_sting_flow_preview` so sting flow previews honor adjacent cuts on **both** sides; added `cuts_sig` (MD5 of nearby cuts) to the cached preview filename so edits/restores never serve stale previews.
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Added `onclick="handleCutWordClick(...)"` (`title="Click to restore this cut"`, ignores drag selections) on `.tx-word.tx-cut` spans.
    - Added `restoreCutById(cutId, start, end)` and updated `undoLastCut()` and `savePodcastEditToServer()` to await server persistence and verify `res.ok && out.success !== false` **before** updating `currentPodcastData.edit`, re-rendering the transcript/counts, or showing `"Restored cut"` (shows persistent error and preserves the cut if save fails).
    - Added `&_t=${Date.now()}` cache-buster to `togglePlayFlowPreview`'s `/api/podcast/preview_flow` URL.
  - `ingest/tests/test_issues_251_252.py` (new, mirrored to `mdIngest`): regression tests covering hub+local `save_podcast_edit`/`load_podcast_edit` round-trip, `_build_pre_slices` skipping adjacent cuts, and live Node DOM execution of `restoreCutById` (both 500 failure and 200 persisted success).
- **Verification**:
  - Unit tests (`test_issues_251_252.py`, `test_issue_250_podcast_boundaries.py`, `test_issue_248_podcast_drive_sync.py`, `test_issue_247_loadpodcastdata_and_audit.py`, `test_cockpit_js_syntax.py`): **14/14 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
