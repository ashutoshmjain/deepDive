# Issue 247 loadPodcastData undefined after Replace upload
2026-12-16 manual test: Audio upload failed: loadPodcastData is not defined.
Code: cockpit calls loadPodcastData twice (upload success, accept success); actual loader is syncPodcastStudio(filename). Upload likely succeeded server-side, then UI refresh threw and falsely reported upload failed.
Why tests passed: endpoint tests + node --check only; syntax valid, no browser/DOM execution of handlePodcastAudioFileSelected/accept path, no undefined-function audit.
Fix calls to syncPodcastStudio, audit all called-but-undefined functions in cockpit, add browser/DOM regression executing replace-upload and accept success refresh with zero console errors. Success/failure message must distinguish upload result from refresh failure, persistent/copyable.
Accept manual Replace flow refreshes audit/buttons without false failure, smoke pass.
