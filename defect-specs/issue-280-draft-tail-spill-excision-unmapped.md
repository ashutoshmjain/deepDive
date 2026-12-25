# Issue 280 — Draft tail spill + excision unmapped errors

## Evidence
- Screenshot 2026-12-24 18:00 PT P3 Draft Removed 3.76s, errors selection [163.09,164.76] and [163.00,165.09] maps to no speech audio; nothing persisted. Clip 02:47.9.
- User: transcript bound realities, why spill first place; removing extra gives errors.

## Requirements
1. Root-cause trace spill: segment end vs precision end vs sting/outro assembly, why audio beyond realities included.
2. Excision of tail/sting/outro region maps/persists or explicit refusal before Remove, never error after removal state inconsistent.
3. Removed duration/state consistent Accept/Cancel/Undo.
4. Tests P3 tail, suites+smoke both, mirror, residue, Build Summary.
5. Manual P3 clean tail no clip4, no errors.

## Out of scope
- Mosaic/Beats/Publish/social.

## Build Summary (280 implementation, 2026-12-25)
- Req 1 spill trace: `build_spill_trace` (pure, read-only) compares the last
  audio segment's stored end vs the first next-segment word (overshoot verdict),
  reports the precision cut when the mux ran with precision, and lays out the
  sting/outro assembly after the speech, including the ~1s outro crossfade note.
  Wired into `/draft-waveform` as `spill_trace`. Never raises (unavailable +
  reason on bad input).
- Req 2 tail mapping: `split_selection_speech_tail` splits a clip-time selection
  into speech / tail / beyond; `map_tail_range_to_trim` converts the tail part
  into an end-trim excision on the last audio segment, snapping the trim point
  DOWN to a word boundary in EPISODE coords (anchor end or a tail word end at /
  before the mapped start — never mid-word, never below the anchor). Fixed one
  real bug here during testing: the snap first compared clip-coord word ends
  against episode-coord targets and always landed on the anchor; it now snaps on
  `ep_end`/`ep_start` (tail words carry both). Evidence range [163.00,165.09]
  maps to trim [809.40,812.0] (2.60s, removes "4, announces"); the part past
  tail coverage is named as dropped sting/music/outro. A trim at/past the stored
  end is refused ("nothing to trim"). `build_tail_map` (caption chunks +
  transcript + last plan audio seg + guard word) feeds Accept; missing
  transcript/anchor preserves pre-280 behavior. Accept (`run_curator.py`)
  threads `tail_map` through `apply_clip_excision`. Partial-path warning wording
  aligned to "(sting/music/outro region, no speech source)"; the refused branch
  now also surfaces the trim reason. No persist-format change (a trim is a
  regular excision entry with kind tail-trim).
- Client pre-check (`curator.html` `_draftSplitSpeechTail` /
  `_draftRefusalRegion` + gate in `_draftExecuteRemoveSelection`): refusal
  before Remove, scoped to Req 2 (tail/sting/outro). Selections starting inside
  the intro card keep pre-280 behavior (allowed locally; Accept warns as
  before) — this scoping was forced by the committed transition-scrub flow
  (Issue 219/220, smoke check 12), which removes intro-region sound and broke
  under the unscoped gate. Also restored HEAD `duration_s`
  (clipEnd-clipStart); the session's `duration_s: mappable` variant pushed 0
  for intro selections and left the pill at Ready. Both regressions were caught
  by smoke check 12 (failed 16/17 twice during the build, green 17/17 after).
- Req 3: Removed/Accepted/Cancelled/Undone state machine untouched; no second-
  Accept persistence change (edge noted in the session, left out of scope).
- Verify: new `ddma/tests/test_issue_280_draft_tail_spill_excision.py`, 11/11
  green in both clones (evidence trim, snap floor, speech-unchanged, music/
  outro/intro refusal contract, tail-map builder, spill-trace overshoot).
  Full `ddma/tests`: deepDive 638 passed + 1 pre-existing failure
  (test_issue_223_clip_duration_pill node/charmap decode — proven failing on
  clean HEAD with 280 code stashed); mdIngest 636 passed + same pre-existing
  223 failure (file untouched by mirror). `ingest/tests`: same 2 pre-existing
  narrative-streamline failures in both clones (proven on clean HEAD; zero
  coupling — ingest never imports the changed files). Smoke 17/17 in both
  clones. `check_fanout.py`: all pairs in sync.
- Residue untouched (all pre-existing modified/untracked plan, storyboard,
  transcription, mp4, vf_1.txt files left as-is). No Mosaic runs, no Publish,
  no Manim renders, no plan/storyboard/media writes. Manual P3 verification
  (clean tail, no clip 4, no errors) remains with the user.
- Commits: deepDive (code+tests+spec) / mdIngest (code+tests mirror, spec stays
  deepDive-only).
