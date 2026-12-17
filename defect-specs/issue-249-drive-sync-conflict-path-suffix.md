# Issue 249 Drive sync conflict ..path1/..path2 + probe timeout
2026-12-16 18:37 PST manual: Drive probe rclone lsl timed out 20s. Drive API: no canonical podcast_254.mp3; podcast_254.mp3..path1 and ..path2 both 67,078,355 bytes modified 18:14:19; meta canonical plus ..path1/..path2. Direct rclone copyto raced bisync cron, conflict renaming removed canonical name. False drive_synced verification.
Fix single-writer sync: coordinate lock with bisync or stage hub only and trigger/wait bisync, never direct copyto racing cron. Probe exact file, adequate timeout/async status, detect conflict suffixes and report not synced. Recover canonical mp3/meta safely, cleanup conflicts only after size/hash verify.
Accept canonical podcast_254.mp3 + meta on Drive, no new conflict suffixes, probe reliable, smoke pass.
Cleanup decision 2026-12-16: after canonical MP3/meta restored and verified, archive/remove old/conflict copies and corresponding metadata so distribution agent sees exactly one canonical pair.


## Build Summary
- **Date**: 2026-12-16 (WSL, agy)
- **Root Cause**:
  - Issue 248's `sync_podcast_to_drive` wrote `podcast_254.mp3` + `podcast_254_meta.json` locally into `dd_hub/audio/` AND then ran `rclone copyto` directly against `gdrive:dd_hub/audio/`, bypassing `rclone bisync`. Both Path1 and Path2 changed relative to `bisync`'s prior listing, causing the next 10-minute cron pass to rename them to `..path1` and `..path2` and delete the canonical `podcast_254.mp3` filename on Drive.
  - `_probe_gdrive_podcast_file` used `rclone lsl` with a 20s timeout and no `--max-depth 1`, timing out when Google Drive took ~26s, and did not scan for `..path1`/`..path2` conflict suffixes.
- **Changes**:
  - `ingest/server.py` (mirrored to `mdIngest`):
    - Replaced direct `rclone copyto` in `sync_podcast_to_drive` with **single-writer sync**: stages locally to `dd_hub/audio/`, rejects sync when local `..path*` conflict files exist, waits for `/tmp/rclone_bisync.lock` (`_wait_for_bisync_lock_release`), and invokes `rclone/sync-gdrive.sh` so `bisync` is the sole writer to Google Drive and keeps `.path1.lst`/`.path2.lst` coherent.
    - Upgraded `_probe_gdrive_podcast_file` to pass `--max-depth 1`, `--include "podcast_<id>*"`, 60s timeout, and return `conflicts` (all `..path*` suffixes) alongside canonical `exists`/`meta_exists`/`size`/`mtime_iso`.
    - Updated `get_podcast_sync_status` to scan local `dd_hub/audio/` for `..path*` conflicts (`_find_local_podcast_conflicts`) and require `len(conflicts) == 0` for `drive_synced=True` (never falsely reporting synced when conflicts exist).
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Updated `renderPodcastDriveSyncStatus` to display any `conflicts` in red and set the status pill to `Conflict!` whenever `..path*` files are present locally or on Drive.
  - `ingest/tests/test_issue_248_podcast_drive_sync.py` (mirrored to `mdIngest`):
    - Added regression tests asserting conflict suffixes force `drive_synced=False` even when canonical size matches, single-writer sync invokes `sync-gdrive.sh` (never direct `rclone copyto`), and `--max-depth` + `Conflict!` UI are present.
- **Canonical Restore & Conflict Cleanup Evidence (`podcast_254`)**:
  - Verified all three MP3 copies (`podcast_254.mp3`, `..path1`, `..path2`) were byte-for-byte identical: `67,078,355` bytes, MD5 `098a2c1ea1290f85396cc8db4ea460f6`.
  - Under `/tmp/rclone_bisync.lock`, archived all 4 local conflict copies (`podcast_254.mp3..path1/..path2`, `podcast_254_meta.json..path1/..path2`) to `/home/amj/rclone-backups/dd_hub/issue-249-conflicts-*`, ensured canonical pair on Drive, deleted all 4 remote conflict copies, and ran `rclone/sync-gdrive.sh --resync` (exit 0).
  - Final local `/home/amj/gdrive/dd_hub/audio/podcast_254*`:
    - `podcast_254.mp3` — `67,078,355` bytes (`65,506 KB`), `2026-12-16 18:31:01.436778917 -0800`
    - `podcast_254_meta.json` — `904` bytes, `2026-12-16 18:31:01.460778912 -0800` (MD5 `7c88d16a882bfa145f05032ea817cff5`)
  - Final remote `gdrive:dd_hub/audio/podcast_254*` (`rclone lsl --max-depth 1`):
    - `67078355 2026-12-16 18:31:01.436000000 podcast_254.mp3`
    - `     904 2026-12-16 18:31:01.460000000 podcast_254_meta.json`
  - Zero conflict suffixes remain locally or on Drive.
- **Verification**:
  - Unit tests (`test_issue_248_podcast_drive_sync.py`, `test_cockpit_js_syntax.py`): **6/6 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
