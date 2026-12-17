# Issue 251 Drive sync timeout on rerender
2026-12-17 06:22 PST: Local render ready 65,253 KB, Hub staged, Drive sync FAILED sync-gdrive.sh timeout 240s; rclone lsl timeout 60s.
Drive check: canonical meta updated 06:16, mp3 still old 67,078,355 bytes modified Dec16 18:31; no conflicts. Partial sync/false pair.
Diagnose bisync lock/process/log/network, why full sync/probe timeout, async/retry/status without blocking render, verify canonical pair size/mtime before success. No direct copyto race.
Accept new mp3+meta canonical Drive matching hub, no conflicts, smoke pass.
User note: machine slept overnight, no restart; rclone may be stale/dead. Diagnose sleep/wake recovery, stale lock/process.
Update 2026-12-17 06:52 PST (Drive API re-check): canonical pair actually landed — podcast_254.mp3 66,819,429 bytes (= 65,253 KB new render) + podcast_254_meta.json 904 bytes, both modified 06:24:20 PT, no ..path conflicts. Upload completed in background while sync-gdrive.sh/rclone probe timed out, and the 06:30 retry also reported FAILED. So this is a false-failure status, not a partial pair: on timeout, re-verify canonical Drive size/mtime before declaring FAILED — timeout does not prove upload failed. No re-render/re-sync needed for this file; after WSL/server restart, Check should show Local/Hub/Drive agreeing.


## Build Summary
- **Date**: 2026-12-17 (WSL, agy)
- **Root Cause**:
  - `POST /api/podcast/render` and `POST /api/podcast/sync_drive` ran `rclone/sync-gdrive.sh` synchronously with a 240s timeout and `_probe_gdrive_podcast_file` with a 60s timeout and no TCP connect/socket timeout flags. After overnight sleep/wake or during slow full-`dd_hub` bisync, either call could time out while the upload actually landed (as confirmed at 06:24:20 PT: `podcast_254.mp3` `66,819,429` bytes + `podcast_254_meta.json` `904` bytes, zero conflicts), causing false `Drive sync FAILED` reports.
- **Changes**:
  - `ingest/server.py` (mirrored to `mdIngest`):
    - Added `DRIVE_SYNC_JOBS` / `DRIVE_SYNC_LOCK` and `start_async_podcast_drive_sync(clean_id)` so `POST /api/podcast/render` and `POST /api/podcast/sync_drive` stage to `dd_hub/audio/` and trigger single-writer `rclone/sync-gdrive.sh` asynchronously (900s safety cap, zero direct `rclone copyto`, never blocking render).
    - Added `--contimeout 15s --timeout 30s --retries 2` (and `RCLONE_CONTIMEOUT=15s RCLONE_TIMEOUT=60s` env for `sync-gdrive.sh`) so dead post-sleep TCP sockets fail fast and retry, and bumped probe timeout to 90s with `timed_out` boolean.
    - Updated `sync_podcast_to_drive` and `get_podcast_sync_status` to always re-verify the canonical Drive pair before declaring failure, and to return `state="pending_verification"` (never `FAILED`) on timeout when no conflict suffixes exist.
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Updated `renderPodcastDriveSyncStatus`, `renderPodcast`, and `syncPodcastToDrive` to display `Syncing...` and `Pending Check` (amber) vs `Drive Synced ✓` (green) vs `Conflict!` / `Drive Error` (red), and added `pollPodcastDriveStatus(cleanId)` (10s interval) while `state === 'syncing'`.
  - `ingest/tests/test_issues_251_252.py` (new, mirrored to `mdIngest`): regression tests proving timeout + landed canonical file returns `synced`, and timeout + probe timeout returns `pending_verification` (never `Drive sync FAILED`).
- **Verification**:
  - Unit tests (`test_issues_251_252.py`, `test_issue_250_podcast_boundaries.py`, `test_issue_248_podcast_drive_sync.py`, `test_issue_247_loadpodcastdata_and_audit.py`, `test_cockpit_js_syntax.py`): **14/14 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
