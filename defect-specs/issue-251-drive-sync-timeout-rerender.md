# Issue 251 Drive sync timeout on rerender
2026-12-17 06:22 PST: Local render ready 65,253 KB, Hub staged, Drive sync FAILED sync-gdrive.sh timeout 240s; rclone lsl timeout 60s.
Drive check: canonical meta updated 06:16, mp3 still old 67,078,355 bytes modified Dec16 18:31; no conflicts. Partial sync/false pair.
Diagnose bisync lock/process/log/network, why full sync/probe timeout, async/retry/status without blocking render, verify canonical pair size/mtime before success. No direct copyto race.
Accept new mp3+meta canonical Drive matching hub, no conflicts, smoke pass.
User note: machine slept overnight, no restart; rclone may be stale/dead. Diagnose sleep/wake recovery, stale lock/process.
Update 2026-12-17 06:52 PST (Drive API re-check): canonical pair actually landed — podcast_254.mp3 66,819,429 bytes (= 65,253 KB new render) + podcast_254_meta.json 904 bytes, both modified 06:24:20 PT, no ..path conflicts. Upload completed in background while sync-gdrive.sh/rclone probe timed out, and the 06:30 retry also reported FAILED. So this is a false-failure status, not a partial pair: on timeout, re-verify canonical Drive size/mtime before declaring FAILED — timeout does not prove upload failed. No re-render/re-sync needed for this file; after WSL/server restart, Check should show Local/Hub/Drive agreeing.
