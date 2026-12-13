# Issue 223 — Clip duration pill stale/wrong

## Step 0 / standing
Pull deepDive + mdIngest, report heads/residue, never stash/delete. Fix deepDive, mirror shared code/tests mdIngest, spec/summary deepDive only before push, push/pull both, full smoke, verify 5/5. No Mosaic trigger. Screenshot original: check last three in `C:\Users\ashut\OneDrive\Pictures\Screenshots` around 2026-12-13 05:48 PST, identify 252-6 pill `00:09|02:38`; reference only, never copy/commit/fetch/stage.

## History
Issues 218–222 landed; 222 distinct artifact slots/green requires run_id+artifact/caption excision. User basic test: transcript segment edit, no Whisper Audio, no Draft, Mosaic+Publish passed. Only duration pill wrong/stuck. He watches 3-minute threshold constantly.

## Finding / likely root
Pill: 🎬 video duration | 🎙 audio-body duration. Screenshot 252-6: `00:09 | 02:38` before edits, unchanged after edits; final clip ~2:45. Current curator.html `calculateClipVideoDuration()` returns stale `clip.rendered_duration` whenever present, overriding segment-derived body+5.5. Transcript segment edit deletes text/mosaic_run_id but not rendered_duration/audio_duration/render signatures. In-place edit handler updates `.clip-dur-input`/`.clip-audio-body-input`, not visible `.clip-duration-pill`. Diagnose/prove exact stale fields/paths; search every edit path (transcript trim, add/remove/reorder segment, sting duration/gap/fade/xfade, intro/outro, excision, title/bridge if duration-affecting).

## Fix invariants
1. Segments are ground zero. Pre-render predicted Clip duration derives live from current segments + intro/outro/stings/gaps/overlaps/excisions; never stale `rendered_duration`.
2. Any duration-affecting edit invalidates rendered/audio durations + downstream signatures consistently, hub-first.
3. Pill updates immediately in place after every edit, no reload/reopen/compile needed.
4. After compile/Mosaic/publish, displayed actual duration reconciles with artifact; label predicted vs actual if both shown. Never `00:09` for `2:38` body.
5. 3:00 threshold obvious: at/over 180s visually warn; exact seconds available (tooltip/title or pill), because `2:59.6` vs `3:00.4` matters.
6. Existing valid published clips not rewritten merely by viewing; read-only status.

## Verify
- Fixture clip body 158s + cards = predicted ~163.5s despite stale `rendered_duration=9`.
- Transcript trim/add/remove/sting/excision edits update pill immediately and persist invalidation.
- Reload shows same derived value; compile actual reconciles.
- Boundary `179.9`/`180.0`/`180.1` warning behavior.
- Full smoke PASS, verify 5/5, residue explicit. Executor agy WSL.


---

## Build Summary

### Root Cause Verified (Episode 252, Clip 6 — `"Allow Shut Down"`)
- **Screenshot (reference only)**: `Screenshot 2026-12-13 054227.png` (`2026-12-13 05:42:27 PST`) showed Clip `252-6` duration pill stuck at `🎬 00:09 | 🎙 02:38` despite segments totaling `~158.8s` body + `5.7s` cards (`~2:45` actual rendered).
- **Three exact defects in `ddma/curator.html` (+ `/draft-accept` in `ddma/scratch/run_curator.py`)**:
  1. `calculateClipVideoDuration()` returned `clip.rendered_duration` unconditionally whenever truthy, letting a stale/bogus `rendered_duration=9` override the segment-derived `164.5s` prediction.
  2. `calculateClipAudioDuration()` omitted music `silence_before`/`gap` (`+0.2s` default per sting), `clip.excisions` (and 5ms interior join), and audio `trim_start`/`trim_end`, and applied crossfade unconditionally instead of specifically on music→audio transitions.
  3. Transcript segment edits, `pasteSegment`, and inline `.music-duration`/`.music-silence`/`.music-crossfade`/`.audio-duration`/`.audio-crossfade` handlers did not invalidate `rendered_duration` / `audio_duration` / `_compiled_sig` and updated legacy `.clip-dur-input` instead of the visible `.clip-duration-pill`.

### Fixes Implemented (deepDive + mirrored to mdIngest)
- **`ddma/curator.html`**:
  - `calculateClipAudioDuration(clip)` now derives body duration live from segments + music `silence_before`/`gap` + music→audio `crossfade` + audio `trim_start`/`trim_end` + Draft `excisions` (mirroring `ddma.py cut`).
  - `calculatePredictedClipVideoDuration(clip)` adds `intro_offset` (`1.7s` = `1.5s` intro + `0.2s` gap) and outro net (`+4.0s` = `5.0s` outro − `1.0s` xfade; `0.0s` on last clip).
  - `getClipDurationMeta(clip)` trusts `rendered_duration` ONLY when finite, positive, backed by `_compiled_sig`/`published`, and within sanity tolerance (`max(8s, 15%)`) of segment-derived predicted duration; otherwise displays predicted duration and notes any ignored stale value in the tooltip.
  - Added `.clip-duration-pill.near-limit` (`>= 175.0s`, amber) and `.clip-duration-pill.over-limit` (`>= 180.0s`, red with `⚠️`) with `0.1s` precision (`mm:ss.t`) from `170s` upward and exact seconds in the tooltip.
  - `invalidateClipMedia(clipIdx)` now deletes `rendered_duration`, `audio_duration`, `_caption_words_sig`, and `_caption_words` alongside existing signatures.
  - Added `refreshClipDurationPill(clipIdx)` and wired it + `invalidateClipMedia(clipIdx)` into every edit path (transcript selection, paste, music duration/silence/crossfade, audio duration/crossfade).
- **`ddma/scratch/run_curator.py`**:
  - `/draft-accept` now also pops `rendered_duration` and `audio_duration` on excision/edit save so reload reflects derived predicted duration immediately until recompiled.
- **`ddma/tests/test_issue_223_clip_duration_pill.py`**:
  - 5 unit + Node-evaluated JS tests verifying stale `rendered_duration=9` rejection, valid compiled actual reconciliation + dual labeling, excision & last-clip outro derivation, `179.9`/`180.0`/`180.1` 3-minute boundary warnings, and `curator.html` JS syntax + invalidation wiring.

### Verification
- `ddma/tests/test_issue_223_clip_duration_pill.py`: **5/5 OK**.
- Full browser smoke harness (`python3 scripts/smoke_regression.py`): **PASS (17/17 checks, 0 console/page/HTTP>=400 errors)**.
- Fan-out parity (`scripts/check_fanout.py`): all pairs byte-identical across `deepDive` and `mdIngest`.
