# Issue 250 Podcast cut boundary retained words clipped

## Evidence
- 2026-12-16 19:34 PST Cockpit screenshot, Episode 254 Podcast tab: Raw Audio 46:13, Cuts 3 (-31.7s), Stings 11, Master Podcast 45:42, Rendered 64.0 MB.
- Screenshot original in Windows `C:\Users\ashut\OneDrive\Pictures\Screenshots` around 2026-12-16 19:34 PST; check last three screenshots, identify by content/time. Reference only; do not copy/commit screenshot.
- User hears impacted retained words after render: examples "I mean", "architecture", "Exactly". Examples only, not exhaustive; audit every cut boundary.

## Problem
Paragraph/text removal and sting embedding boundaries clip retained neighbor words. Existing transcript word timestamps alone are insufficient; no second Whisper run here.

## Rules
1. Existing transcript identifies retained word before cut, removed span, retained word after cut, and guard neighbors.
2. Acoustic RMS check on original audio finds true speech attack/tail and silence valley around transcript timestamps.
3. Preserve full retained word head/tail plus small natural silence pad.
4. Final splice at zero-crossing inside silence valley.
5. Speech full volume, hard boundary; never fade in/out on text.
6. Fades only on music/stings, fade-out; speech enters full volume. Sting strictly before spoken Clip + number.
7. If no clean silence valley/guard, fail/report ambiguous boundary visibly instead of silently clipping.
8. Acoustic resolver code remains `ddma/acoustic_bounds.py`, retired from render paths Issue 208, ingest-time only. Evaluate reusing RMS word start/end extension guarded by word identity; do not blindly restore old render behavior.

## Acceptance
- Audit all Episode 254 cut/sting boundaries, not only examples.
- Rerender: I mean / architecture / Exactly whole, no retained boundary clipping elsewhere.
- Regression tests boundary words, silence pad, zero-cross, no speech fade, music-only fade.
- Full smoke pass, mirror mdIngest, residue reported.


## Build Summary
- **Date**: 2026-12-16 (WSL, agy)
- **Screenshot referenced**: `Screenshot 2026-12-16 193404.png` (2026-12-16 19:34 PST, reference only, not copied/committed).
- **Root Cause**:
  1. `ingest/server.py` (`render_podcast_pipeline`, line 1974) applied `afade=t=in:ss=0:d=0.020,afade=t=out:st=...:d=0.020` directly to human speech slices (violating Rule 5).
  2. Line 1972 used fast input-seek (`-ss` before `-i`) directly on compressed `.m4a` (AAC) audio, causing packet-boundary drift (~21–46ms + priming samples) at cut boundaries.
  3. Cut boundaries and sting split points sliced at raw Whisper word timestamps without RMS silence-valley or zero-crossing refinement (e.g., on Episode 254, Whisper gave `0.000s` gap between `"architecture," [39.60-40.16]` and `"which" [40.16-41.12]`, clipping the trailing `-ure` of `"architecture,"`; `"origins." || "I"` and `"manuals." || "Exactly."` sliced right against Whisper's raw edge).
- **Evaluation of `ddma/acoustic_bounds.py` (Rule 8)**:
  - `ddma/acoustic_bounds.py` spawns per-boundary `ffmpeg -ss ... -i ...` subprocesses (subject to AAC seek drift) and remains retired from `ddma` render paths per Issue 208. Instead of re-enabling it on `ddma` render paths, we implemented a dedicated `ingest/podcast_boundaries.py` module operating directly on a single full 44.1kHz stereo PCM WAV decode (zero AAC seek drift, exact sample-level RMS + zero-crossing snap, zero second Whisper run).
- **Changes**:
  - `ingest/podcast_boundaries.py` (new, mirrored to `mdIngest`):
    - `load_wav_mono`, `snap_sample_to_zero_crossing`, `find_silence_valley_and_zero_cross` (10ms frame / 5ms hop RMS envelope, `after_retained` / `before_retained` / `mid` modes, 50ms silence pad when gap permits, zero-crossing snap inside valley, `ambiguous` flag when `min_rms > 0.018`).
    - `refine_podcast_boundaries` (transcript-guarded refinement of every cut start/end and sting split point, including zero-gap Whisper boundaries).
    - `slice_and_concat_wav_hard` (sample-accurate PCM WAV concatenation with hard full-volume boundaries and ZERO speech fades).
  - `ingest/server.py` (mirrored to `mdIngest`):
    - Updated `render_podcast_pipeline` to decode source audio once to `source_pcm.wav`, refine all merged cuts and sting split points via `refine_podcast_boundaries`, slice via `slice_and_concat_wav_hard` (removing `afade=t=in/out` on speech while preserving `afade=t=out` strictly on music stings), write `last_boundary_audit.json`, and surface any ambiguous boundary count/timestamps visibly in the render message.
  - `ingest/tests/test_issue_250_podcast_boundaries.py` (new, mirrored to `mdIngest`): regression tests covering zero-gap Whisper tail preservation + silence pad + zero-crossing, ambiguous boundary flagging, and no speech `afade=t=in` / music-only `afade=t=out` invariant in `render_podcast_pipeline`.
- **Full Episode 254 Boundary Audit (3 cuts -> 2 merged, 11 stings — 0 ambiguous)**:
  - `cut_start[0]`: `0.000s -> 0.0000s` (start of file)
  - `cut_end[0]` (`'origins.' || 'I'`): `22.520s -> 22.8822s` (`+362.2ms`, `min_rms=0.00026`)
  - `cut_start[1]` (`'architecture,' || 'which'`): `40.160s -> 40.3170s` (`+157.0ms`, `min_rms=0.00045` — preserves full `-ure` tail)
  - `cut_end[1]` (`'manuals.' || 'Exactly.'`): `49.340s -> 49.7640s` (`+424.0ms`, `min_rms=0.00009`)
  - `sting[0..10]`: all 11 centered cleanly in silence valleys (`min_rms` `0.00000..0.00041`, zero ambiguous).
  - Note: after this code lands, user can click `Render Master (-16 LUFS Audio)` to regenerate `podcast_254.mp3` with the refined boundaries (which will also auto-sync via Issue 249 single-writer bisync).
- **Verification**:
  - Unit tests (`test_issue_250_podcast_boundaries.py`, `test_issue_248_podcast_drive_sync.py`, `test_issue_246_replace_audio_and_messages.py`): **9/9 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
