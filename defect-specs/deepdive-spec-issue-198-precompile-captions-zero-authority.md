# Issue 198 — Pre-compile captions: zero authority, stale textarea

Standing: pull BOTH first/report residue; save spec deepDive defect-specs;
summary before push; code/tests fan both, spec deepDive only; push/pull all.
Screenshot reference only
(`Screenshot 2026-12-08 113612.png`, Ep253 Clip1 Burned Captions modal,
~2026-12-08 11:36 PST); do not copy/commit screenshot; no mock.
History: Issue 196 authority fetch fixed 252-1 (94 chunks, live-verified).
252-0 published/no action. 253-1/253-2 authority 0 chunks before compile;
subtitle says 0/no coverage, textarea retains stale one line
(`0:00:01.50 → 0:00:03.42 | yes, google is currently bogged` — the same
247-16 ghost line) and Save appears enabled.

Fix:
1. On modal open/fetch, clear textarea immediately; authority result is sole
   display state. Zero chunks => blank textarea, explicit "No saved captions
   yet — generated at compile" state, Save/Revert disabled unless generated
   preview exists.
2. Preferred: generate authoritative preview chunks server-side from clip
   segments/transcript words using same chunker/timing compile will use,
   label "generated preview, not saved"; editing+Save persists chunks. If
   generation unavailable, blank+disabled is mandatory.
3. Never display prior clip/project text under new clip title/subtitle; race
   guard by episode+clip request token.

Verify: 253-1/253-2 no stale line; either full generated preview through clip
end or blank/disabled; switching clips cannot leak text; 252-1 still 94;
Save cannot persist stale/zero accidental overwrite; tests/fanout/push all.

## Build summary

Screenshot confirms the defect: subtitle `0 captions · no coverage`
(authority = 0 chunks) with the stale ghost line
`0:00:01.50 → 0:00:03.42 | yes, google is currently bogged` still in the
textarea and Save enabled. Both Issue-196 browser-state fallbacks (open
catch, Revert catch) are removed — they could display prior clip/project
text under a new title.

Built:
- `ddma/ddma.py`: `extract_clip_words(..., no_transcribe=False)` — gates
  the final faster-whisper fallback. Compile never sets it (behavior
  unchanged). `generate_clip_captions(..., no_transcribe=False)`
  passes it through.
- `ddma/scratch/run_curator.py`: `preview_clip_captions(project_id,
  clip_num)` + `GET /get-clip-captions-preview?id=&num=`. Deep-copies the
  clip, runs the same chunker/timing compile uses (intro 1.5, segment
  body_dur, has_outro) over transcription.json-mapped words only
  (force_whisper=False, audio None, no_transcribe=True). Never writes the
  plan, never mutates saved state, never transcribes. LookupError → 404;
  saved-chunks or no-words → `{preview: false, reason}`. 110 lines added,
  compile route untouched.
- `ddma/curator.html`: `loadAuthorityIntoModal` (shared by open + Revert) —
  clears textarea to `''` + disabled on open; count>0 renders authority;
  count==0 fetches preview (renders `generated preview, NOT saved` +
  enables) else blank + `No saved captions yet — generated at compile` +
  disabled; failure blanks + UNVERIFIED + disabled. Request token
  `episode#clip` (`clipCaptionReqToken`) on every async continuation —
  stale cross-clip/project responses never render. Save persists preview
  edits via `mapPreviewSave` (timestamps + line count locked to preview).
  Guard: zero authority without preview always refuses.

Verification:
- Live (Cutroom restarted from this tree): 253-1 preview 84 chunks
  (1.5→156.75s, real transcript words); 253-2 preview 168 chunks
  (1.5→289.09s); 252-1 preview refused (already saved); clip 99 → 404;
  253-1 authority still 0 after preview (nothing persisted). 253 plan mtime
  moved but content clean (1/2 still 0 chunks, no sig/words keys) — the
  pre-existing hub→local cache refresh in `load_plan`, not a chunk write.
- New tests 17/17 (guard 11 + preview 6); caption files total 31/31 in
  deepDive AND mdIngest after mirror.
- curator.html inline scripts `node --check` clean.
- Full deepDive suite: 272 passed, 9 failed — junit-verified identical to
  the Issue-196 baseline 9 (H2 node-harness ×4, mosaic recovery ×2,
  venv-resolve ×1, manim directive ×1, hub manims ×1), all in untouched
  files, environmental.
- `check_fanout.py`: "All pairs in sync".
- Issue-196 contract change (mandated by this spec): zero-authority Save
  without preview now refuses — the two old tests asserting round-trip/add
  (`test_empty_clip_round_trips`, `test_added_line_allowed`) were updated
  to the refusal, documented here.
- No Mosaic/transcription/publish triggered; no browser-modal eyeball run
  (no browser automation in this job); screenshot referenced only.

Mirror: code+tests fanned to mdIngest (byte copy); spec deepDive only.
