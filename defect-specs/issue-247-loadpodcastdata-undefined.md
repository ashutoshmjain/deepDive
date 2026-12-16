# Issue 247 loadPodcastData undefined after Replace upload
2026-12-16 manual test: Audio upload failed: loadPodcastData is not defined.
Code: cockpit calls loadPodcastData twice (upload success, accept success); actual loader is syncPodcastStudio(filename). Upload likely succeeded server-side, then UI refresh threw and falsely reported upload failed.
Why tests passed: endpoint tests + node --check only; syntax valid, no browser/DOM execution of handlePodcastAudioFileSelected/accept path, no undefined-function audit.
Fix calls to syncPodcastStudio, audit all called-but-undefined functions in cockpit, add browser/DOM regression executing replace-upload and accept success refresh with zero console errors. Success/failure message must distinguish upload result from refresh failure, persistent/copyable.
Accept manual Replace flow refreshes audit/buttons without false failure, smoke pass.


## Build Summary
- **Date**: 2026-12-16 (WSL, agy)
- **Root Cause**:
  - `ingest/cockpit.html` called `loadPodcastData(selectedEpisode.filename)` inside `handlePodcastAudioFileSelected` and `acceptClipAuditAndReseed`, whereas the actual loader is `syncPodcastStudio(filename)`. After a successful server-side upload/replace, the UI refresh threw `ReferenceError: loadPodcastData is not defined` inside the same `try/catch` as the upload, falsely reporting `Audio upload failed: loadPodcastData is not defined`.
  - Full undefined-function audit across `ingest/cockpit.html` (all inline HTML handlers and bare `<script>` calls, cross-checked against `shared-settings.js`, `workspace-link.js`, `lightning-widget.js`) confirmed `loadPodcastData` was the only called-but-undefined function.
- **Changes**:
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Replaced both `loadPodcastData(selectedEpisode.filename)` calls with `syncPodcastStudio(selectedEpisode.filename)`.
    - Separated the server upload/accept `try/catch` from the UI refresh `try/catch` in both `handlePodcastAudioFileSelected` and `acceptClipAuditAndReseed` so a UI refresh error reports `"Audio uploaded OK (...), but UI refresh failed: ..."` (or `"Audit accepted & Cutroom reseeded OK (...), but UI refresh failed: ..."`) in a persistent copyable banner instead of falsely reporting upload/accept failure.
  - `ingest/tests/test_issue_247_loadpodcastdata_and_audit.py` (new, mirrored to `mdIngest`):
    - Static guard asserting zero `loadPodcastData` references and zero undefined inline HTML handlers in `cockpit.html`.
    - Live Node DOM execution harness running `handlePodcastAudioFileSelected` (replace success + button/audit refresh), `acceptClipAuditAndReseed` (accept success + `Accepted` pill), and upload-OK-but-refresh-error separation with zero console errors.
- **Verification**:
  - Unit tests (`test_issue_247_loadpodcastdata_and_audit.py`, `test_issue_246_replace_audio_and_messages.py`, `test_issue_243_clip_audit.py`, `test_narrative_streamline.py`, `test_cockpit_js_syntax.py`): **17/17 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
