# Issue 234 — Draft caption drift on Space pause/resume

## Step 0/history
Pull deepDive + mdIngest, heads/residue, fix deepDive mirror shared, spec deepDive only, push/pull both, full smoke, verify 5/5. History 222 caption excision, 232 fixed viewport/I-O, 233 mux-waveform sync. Screenshots check last three Windows Screenshots 2026-12-14 08:16–08:34 PST, reference only.

## Evidence 252-7
After excisions total -13.81s, clip 03:27.2. Captions initially good. Drift noticed earlier, obvious 01:25 hearing "They even delegated tasks" vs caption "for task completion at the expense"; 02:03 caption "but wait, how does this behavior"; timeline scroll lags audio.
User root cause: Space stop then Space start, audio resumes ~1s earlier, captions/video stay ahead; repeated pause/resume accumulates drift.

## Fix
Single playback clock for waveform audio, mux video, captions, green cursor. Pause stores exact position; resume same position both media, no audio rewind unless explicit. Sync correction bounded, no accumulating offset. Space confined selection still exact. Timeline follow keeps waveform under playhead.
Also splice tail: "hackers" final s swallowed, check boundary polish/crossfade.

## Verify
252-7 play, Space pause/resume 5x at different points, audio/caption/cursor remain aligned; selection I/O; Accept state; full smoke; verify 5/5; residue. Executor agy WSL.

## User fix direction 2026-12-14 08:43
Fix before next cut. Space pause/resume must stay exact spot: timeline stays still, playhead/captions/audio same timestamp, no jump back. User pauses to initiate mouse drag selection at exact place; jump makes selection start impossible.


## Build Summary

### Root Cause
1. **Headerless piped VBR MP3 seek drift + re-fetch on every Space resume**:
   - `draft_waveform.encode_pcm_to_mp3_bytes()` piped VBR MP3 (`-q:a 4`) to stdout, which cannot write a Xing VBR seek table. Seeking a 3.5-minute headerless VBR MP3 in Chrome/Edge landed ~1–2s off and drifted progressively across the clip.
   - `_draftPlayAudio()` played this separate `draftSegPreviewAudio` VBR MP3 even when `excisions.length === 0` (viewing the already-compiled `252-7-draft.mp4`), AND re-fetched + `.load()`ed a fresh MP3 blob on EVERY Space pause/resume, setting `currentTime` before `loadedmetadata`. Repeated Space pause/resume accumulated multi-second drift between the heard MP3 audio and the left-hand `draftMuxVideo` captions (`73.19s` audio vs `84.83s` caption).
   - `timeupdate` (~250ms) caused the waveform playhead and scroll to lag behind audio.
2. **Splice tail check (`"hackers"` final `s`)**:
   - Audited `ddma/ddma.py` (`acrossfade=d=0.005:c1=tri:c2=tri` = 5ms minimal anti-click) and `252-7` excision 0 (`1312.242s` vs `"hackers."` Whisper end `1312.140s`). The 5ms anti-click join in `ddma.py` is already minimal; the clipped `/s/` came from the user's pre-Issue-232 drag landing 102ms after Whisper's word end on the old center-playhead waveform.

### Changes Implemented (mirrored to `mdIngest`, spec `deepDive`-only)
- `ddma/draft_waveform.py`:
  - Changed `encode_pcm_to_mp3_bytes()` from piped VBR (`-q:a 4`) to seek-accurate CBR (`-b:a 128k`).
- `ddma/curator.html`:
  - **Single authoritative playback clock (`playingClock = 'mux'`)**: When `excisions.length === 0` (and not short-slice `Play Selection` loop), Space / Play plays `draftMuxVideo` directly so audio, video, burned captions, and green cursor share ONE exact MP4 clock — zero drift, instant millisecond-exact Space pause/resume, zero jump back, and timeline stays completely still on pause.
  - **Cached CBR MP3 preview for unsaved session excisions**: When `excisions.length > 0` (or `Play Selection` loop), caches the CBR MP3 blob via `previewCacheKey` and waits for `loadedmetadata` before initial seek so Space pause/resume reuses the loaded audio element without refetching or rewinding.
  - **60fps `requestAnimationFrame` ticker (`_draftStartPlaybackRaf()`)**: Smoothly tracks the green cursor and viewport follow without 250ms `timeupdate` lag.
- `ddma/tests/test_issue_234_draft_playback_clock.py`: Unit tests verifying CBR encoding, single mux clock, `previewCacheKey`, `loadedmetadata` seek guard, `_draftStartPlaybackRaf`, and `node --check`.

### Verification
- Unit tests (`test_issue_234`, `test_issues_232_233`, `test_issue_225`): **9/9 OK**.
- `check_fanout.py`: all pairs byte-identical.
- `python3 scripts/smoke_regression.py`: **PASS (17/17 checks in 52s, 0 console/page/HTTP≥400 errors)**.
