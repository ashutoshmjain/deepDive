# Issue 248 Podcast render not on Drive / rclone sync visibility
2026-12-16 18:09 PST: rendered podcast_254.mp3 65,506 KB successfully, almost hour later not updated on Google Drive web. Drive check: only old Dec14 file 91,676,298 bytes modified Dec14 20:12 PST.
Diagnose local dd_hub/audio file, rclone bisync cron/process/log/lease/filters, why new render not pushed. Render/export success must distinguish local file ready vs Drive synced with size/mtime; persistent copyable sync status/error, retry action. No false success.
Accept new 65,506 KB file visible Drive with matching size/mtime, status observable, smoke pass.
