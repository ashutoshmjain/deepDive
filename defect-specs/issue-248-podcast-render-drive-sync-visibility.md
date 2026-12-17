# Issue 248 Podcast render not on Drive / rclone sync visibility
2026-12-16 18:09 PST: rendered podcast_254.mp3 65,506 KB successfully, almost hour later not updated on Google Drive web. Drive check: only old Dec14 file 91,676,298 bytes modified Dec14 20:12 PST.
Diagnose local dd_hub/audio file, rclone bisync cron/process/log/lease/filters, why new render not pushed. Render/export success must distinguish local file ready vs Drive synced with size/mtime; persistent copyable sync status/error, retry action. No false success.
Accept new 65,506 KB file visible Drive with matching size/mtime, status observable, smoke pass.


## Build Summary
- **Date**: 2026-12-16 (WSL, agy)
- **Root Cause**:
  - `POST /api/podcast/render` (`render_podcast_pipeline`) only wrote the rendered MP3 to local `src/ddma/docs/episodes/254/podcast_254.mp3` (`67,078,233` bytes = `65,506 KB`, `2026-12-16 17:20:49 -0800`). It never staged the new render into `dd_hub/audio/podcast_254.mp3` or pushed it to Google Drive.
  - Because Issue 239 removed the standalone "Push Audio to Google Drive" button from Cockpit's right pane, `/home/amj/gdrive/dd_hub/audio/podcast_254.mp3` remained at the old Dec 14 file (`91,676,298` bytes, `2026-12-14 20:12:36 -0800`), so `rclone` bisync cron (`*/10 * * * * /home/amj/github/deepDive/rclone/sync-gdrive.sh`, running and healthy) had no new file in `dd_hub/audio/` to upload.
  - Cockpit also had no local-vs-hub-vs-Drive visibility or explicit Retry Drive Sync control.
- **Changes**:
  - `ingest/server.py` (mirrored to `mdIngest`):
    - Added `_probe_gdrive_podcast_file`, `get_podcast_sync_status(clean_id, check_drive=...)` (returns local, hub, `hub_stale`, and remote Drive size/mtime + `drive_synced`), and `sync_podcast_to_drive(clean_id)` (stages ID3-tagged MP3 + `podcast_<id>_meta.json` into `dd_hub/audio/`, pushes directly to `gdrive:dd_hub/audio/` via `rclone copyto --drive-chunk-size 8M`, and verifies remote size/mtime via `rclone lsl`; never falsely reports Drive synced on error or mismatch).
    - Wired `POST /api/podcast/render` to automatically call `sync_podcast_to_drive(clean_id)` after local render succeeds and return separate `local_ready`, `drive_synced`, `drive_error`, and `sync_status` fields.
    - Added `GET /api/podcast/drive_status` and `POST /api/podcast/sync_drive`, and included `sync_status` on `GET /api/podcast/data`.
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Added `#podcast-drive-sync-panel` inside `#podcast-export-deck-card` displaying Local, Hub (`STALE` badge if older than local), and Google Drive size/mtime, plus explicit `☁️ Sync / Retry Drive` (`#btn-sync-podcast-drive`) and `🔍 Check` (`#btn-check-podcast-drive`) buttons.
    - Updated `renderPodcast()` and `syncPodcastToDrive()` to distinguish local render ready from Drive synced/failed using persistent copyable status boxes (`setPersistentStatusBox` + `showToast`).
  - `ingest/tests/test_issue_248_podcast_drive_sync.py` (new, mirrored to `mdIngest`): added regression tests for stale-hub detection, honest Drive sync failure reporting (no false success), and Cockpit UI controls.
- **Live Drive Sync Evidence (`podcast_254.mp3`)**:
  - Local render: `/home/amj/github/deepDive/src/ddma/docs/episodes/254/podcast_254.mp3` — `67,078,233` bytes (`65,506 KB`), `2026-12-16 17:20:49 -0800`
  - Hub staged: `/home/amj/gdrive/dd_hub/audio/podcast_254.mp3` — `67,078,355` bytes (`65,506 KB`, with ID3 tags), `2026-12-16 18:14:19 -0800`
  - Google Drive verified (`rclone lsl`): `gdrive:dd_hub/audio/podcast_254.mp3` — `67,078,355` bytes (`65,506 KB`), `2026-12-16 18:14:19` (`drive_synced: true`)
- **Verification**:
  - Unit tests (`test_issue_248_podcast_drive_sync.py`, `test_issue_247_loadpodcastdata_and_audit.py`, `test_issue_246_replace_audio_and_messages.py`, `test_cockpit_js_syntax.py`): **9/9 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
