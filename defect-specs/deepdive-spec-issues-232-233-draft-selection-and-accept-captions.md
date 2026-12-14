# Issues 232–233 — Draft selection tool + Accept captions/state

## Step 0/history
Pull deepDive + mdIngest, heads/residue explicit, never stash/delete. Fix deepDive, mirror shared code/tests, spec/summary deepDive only, push/pull both, full smoke, verify 5/5. History Issues 220 select/remove, 222 caption excision/provenance, 223 duration, 225 Full Clip/selection words/Esc/confined playback. Screenshots check last three Windows Screenshots around 2026-12-14 06:28–07:07 PST, reference only, never copy/commit/fetch/stage.

## Live evidence 252-7 Runtime Monitor Evasion
Fast Audio + segment trim passed. Draft Full Clip 221.56s, clip 03:41.1. Selected 10.29s words: moving from the palisade research, let's look at another angle on this evasion. sabotaging a script is one thing, but what about actively hiding from the it department? Partial ~let's~ edge. Removal figures exact: scrub 211.27s, clip 03:30.8, removed 10.29s.
Second drag selection landed totally different place; center-fixed playhead/scrolling waveform recenters during selection. No I/O mark start/end.
Accept: compile progress on button, dialog reopened, removed audio gone, mux 03:31, scrub 211.28s. But no captions playing. Bottom-left reset Clip 03:41.1 / No removals yet.

## Fix 232 selection
Stable coordinate mapping: pointer x -> waveform time under current zoom/scroll, no recenter/seek during drag. Selection overlay exactly under pointer. Add I mark start, O mark end at playhead; arrows nudge; Esc clears. Full Clip and transitions. Selection Preview words match overlay.

## Fix 233 Accept
Accept persists excisions hub-first, rebuilds mux+captions, removed words absent captions, downstream shifted, partial edge retained. Reopened Draft carries current clip duration ~03:30.8 and Removed 10.29s, never reset original. Captions visible/playing in mux. Cache signatures include excisions; no stale caption/duration state. Dialog reopen behavior explicit/consistent.

## Verify
Real 252-7 path or disposable equivalent: drag second selection where pointer is, I/O selection, remove, Accept, captions present without removed words, duration/removed state correct, Mosaic green only run_id+artifact, full smoke, verify 5/5, residue.
Executor agy WSL.

## Questions agy must answer first
1. Confirm from code/live behavior whether Draft is effectively one selection -> removal -> Accept, and where multiple-excision state breaks.
2. Can cursor move across fixed timeline instead of timeline scrolling under center playhead? Was user wrong button/shortcut toggle, or no toggle exists? Prefer cursor-moving fixed waveform for Full Clip selection; scrolling only playback follow if needed.
3. Keyboard selection shortcuts explicitly requested: I mark start, O mark end, arrows nudge, Esc clear, Ctrl+X remove.


## Build Summary

### Answers to Questions First
1. **Is Draft effectively one selection → removal → Accept, and where does multiple-excision state break?**
   - Within a single Draft session before Accept, `_draftRepairedRelToClipTime()` and `/draft-accept` compose multiple removals, **except two bugs broke it in practice**:
     - **Zoomed drag jump (Issue 232)**: `_draftViewWindow()` had no independent scroll offset (`viewStart`) and always recentered the waveform around `cursorRelS` or `(selStartRel + selEndRel) / 2` on every `mousedown`/`mousemove`. Once zoomed (> 1x), any second drag shifted the viewport out from under the pointer.
     - **Round-2+ Accept coordinate drift (Issue 233)**: After Round 1 Accept persisted `clip["excisions"]` (e.g. `-10.288s` on `252-7`), `draft_waveform.build_mux_timeline_and_waveforms()` and `map_clip_excision_to_segments()` ignored already-persisted excisions, so Round-2 selections after the first cut would map off by `10.288s`.
2. **Can cursor move across a fixed timeline instead of scrolling under center playhead? Was there a toggle?**
   - **No toggle existed** — `_draftViewWindow()` was hardcoded to center-playhead (`center = selMid || cursorRelS`), so the user did not trigger a wrong mode.
   - **Fixed**: Replaced with a fixed-viewport timeline (`viewStart` + `zoom`). Clicking or dragging never shifts `viewStart`, and `mousedown` freezes `[dragVStart, dragVEnd]` for the entire drag. Playback-follow only pages `viewStart` if the playing cursor exits the visible window.
3. **Keyboard selection shortcuts**: Added `I` (mark selection start at playhead) and `O` (mark selection end at playhead, auto-swapping if `O < I`), alongside existing `←`/`→` (`Shift` fine), `Esc` (stop/clear selection, never closes), and `Ctrl+X`/`Del` (remove). Updated the on-screen shortcut legend.

### Root Cause of Issue 233 ("No captions playing" & bottom-left reset on reopen)
1. **Captions in `252-7-draft.mp4` ARE burned in and excised**: Verified on disk (`dd_hub/episodes/252/plan.json` has 110 shifted `caption_chunks` from `1.7s` to `201.22s` with the 10.29s sentence removed; frames extracted from `ddma/clips/252-7-draft.mp4` at `5.5s` and `15.0s` show crisp burned captions `"hidden security monitor,"` and `"institute published the evasion"`).
2. **Why no captions appeared while playing**: Pressing Space/Play on the right-side waveform played `draftSegPreviewAudio` while leaving the left `draftMuxVideo` paused at `0:00` (intro card, no captions). Added two-way Mux Video ↔ Waveform sync (`_draftSyncVideoToCursor()` + `_draftSyncCursorFromVideo()`) so scrubbing or playing the waveform advances `draftMuxVideo.currentTime` and displays live burned captions, and playing `draftMuxVideo` moves the green waveform cursor.
3. **Why bottom-left reset to `Clip: 03:41.1 / No removals yet`**: After `/draft-accept` persisted `excisions` on the server, `_draftOpenReadyDialog()` reset `draftStudioState.excisions = []` without syncing the persisted `clip.excisions` from the server onto the browser's in-memory `clips[clipIdx]`. Fixed by returning `persisted_excisions`, `persisted_removed_s`, `rendered_duration`, `audio_duration`, and `compiled_sig` from `/draft-waveform`, syncing `clips[clipIdx]` + `refreshClipDurationPill(clipIdx)` on open, and displaying `Removed: -10.29s (saved)` and `Ready · -10.29s` in Draft.

### Files Modified (mirrored to `mdIngest`, spec `deepDive`-only)
- `ddma/draft_waveform.py`: `build_mux_timeline_and_waveforms()` accounts for persisted `clip["excisions"]`; `_repaired_seg_offset_to_source()` + `map_clip_excision_to_segments()` step over persisted cuts for zero-drift Round-2+ excisions.
- `ddma/scratch/run_curator.py`: `/draft-waveform` returns `persisted_excisions`, `persisted_removed_s`, `rendered_duration`, `audio_duration`, and `compiled_sig`.
- `ddma/curator.html`: Fixed-viewport `viewStart` + frozen drag `[dragVStart, dragVEnd]`, `_draftZoomAround()`, wheel zoom/pan, `I`/`O` shortcuts + legend, two-way Mux↔Waveform caption sync, and persisted excision/duration state sync on reopen.
- `ddma/tests/test_issues_232_233_draft_selection_accept.py`: 3 unit tests covering Round-2 excision mapping, fixed viewport + `I`/`O` + `node --check`, and `/draft-waveform` persisted fields.

### Verification
- Draft unit tests (`test_issues_232_233`, `test_issue_225`, `test_issue_220`, `test_issue_222`): **18/18 OK**.
- `check_fanout.py`: all pairs byte-identical.
- `python3 scripts/smoke_regression.py`: **PASS (17/17 checks in 33s, 0 console/page/HTTP≥400 errors)**.
