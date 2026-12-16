# Issue 241 Beats P4-P6 design caption failure
Screenshot 2026-12-15 19:51 PST check last three Windows Screenshots reference only.
Episode 252 Beats Studio P4 sycophancy gradient, P5, P6 cannot start design. Error: Design failed (1): Part 4: clip 4: no caption data — reported exception per spec H section 4. Storyboard no equation/anchor labels, No Manim yet.
Investigate caption data provenance for published clips 4-6, why missing, restore/regenerate from hub artifacts without recutting duration. Design must start or fail with actionable recovery.
Accept P4/P5/P6 design starts, Manim renders, smoke pass.


## Build Summary
- **Date**: 2026-12-15 (WSL, agy)
- **Root Cause**:
  - In `dd_hub/episodes/252/plan.json`, Part 4 (`sycophancy gradient`, `mosaic_run_id=c318b431-23bf-4851-bae6-843dea8b840f`, `252-4-mosaic-*.mp4` = `140.333s`) had valid `segments` (4 segments) and `dd_hub/episodes/252/transcription.json` (8,531 words), but `_caption_words` was absent because segment edits in Cutroom clear `_caption_words` and subsequent Mosaic export did not write `_caption_words` back to `plan.json`. (Parts 5 and 6 already had 395 and 446 `_caption_words` respectively.)
  - `beats_server.py` (`POST /api/beats/design_artifacts`) and `spec_h2_composite_assembler.py` (`extract_clip_body_words`, `detect_trailing_sting_trim`) read only `clip.get("_caption_words")` literally, failing with `"clip 4: no caption data — reported exception per spec H section 4"` without checking `dd_hub/episodes/<ep>/transcription.json` segment mapping.
- **Changes**:
  - `ddma/spec_h2_composite_assembler.py`:
    - Added `resolve_clip_caption_words(clip, ep, ddma_dir, dd_hub_root)`: reads `clip["_caption_words"]` first, otherwise deterministically maps body-relative words from hub/local `transcription.json` + `clip["segments"]` (+ `clip["excisions"]`) via `ddma.extract_clip_words(..., no_transcribe=True)` without running Whisper and without recutting duration.
    - Added `persist_recovered_caption_words(...)`: explicit write-path atomic backfill of ONLY `_caption_words` and `_caption_words_sig` in hub `plan.json` (respecting `_hub_writes_allowed()`, never called on read-only view, never mutating `segments`, `mosaic_run_id`, or duration).
    - Updated `extract_clip_body_words` and `merge_clip_segment` (for `detect_trailing_sting_trim`) to use `resolve_clip_caption_words`.
  - `ddma/beats_server.py`:
    - Wired `resolve_clip_caption_words` + explicit `persist_recovered_caption_words` into `POST /api/beats/design_artifacts`.
    - Added actionable recovery guidance to `_h2_run_design_group` when caption data is truly absent from both `plan.json` and `transcription.json`.
  - `ddma/tests/test_issue_241_beats_caption_provenance.py`: Added 3 regression tests covering direct plan words, deterministic hub `transcription.json` recovery + sting strip + atomic hub backfill, and truly-missing caption failure.
  - Mirrored all 3 files to `mdIngest` (`check_fanout.py`: all pairs in sync).
  - Restored Episode 252 Part 4's 318 body-relative words (`0.0s..133.48s`) on `dd_hub/episodes/252/plan.json` from `dd_hub/episodes/252/transcription.json` without recutting duration; verified P4 (`318 words`, `strip` at `133.83s`), P5 (`395 words`, `strip` at `145.45s`), and P6 (`446 words`, `strip` at `153.43s`) all pass `validate_clip_captions` and `detect_trailing_sting_trim`.
- **Verification**:
  - Unit tests (`test_issue_241_beats_caption_provenance.py`, `test_spec_h_composite_longform.py`, `test_issue_195_strip_final_sting.py`): **43/43 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
