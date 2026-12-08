# Issue 196 — Cutroom captions dialog shows one line

Standing: pull BOTH deepDive+mdIngest first, report heads/residue, never
stash/delete; save spec in deepDive defect-specs at start; append build
summary before commit/push; fan code/tests to both, spec deepDive only;
push all, pull all.
Screenshot: user-shared original already on Windows (Screenshot 2026-12-08
080451.png, Episode 252 Clip 1 Burned Captions modal, one line
`0:00:01.50 → 0:00:03.42 | yes, google is currently bogged`); reference
only, never copied/committed to GitHub.
History: read Issues 176,179-195 (176/180/185-188 have no spec files; 194
withdrawn). 252-0 and 252-1 dialogs showed one caption, yet compiled Mosaic
artifacts were perfect/full captions. Production path intact; defect is
dialog/browser state.
Hub-first, vault settings authority, footer rule, progress % on real-time
buttons, never trigger Mosaic/transcription/publish except manual action.

Finding to verify: modal populates from clip.caption_chunks via
formatChunksForTextarea; browser clip state apparently carries only first
chunk or stale/truncated chunks, while compile regenerates/uses full
caption data.

Fix:
1. Diagnose where caption_chunks is loaded/trimmed in Cutroom state/API;
   modal must load authoritative full chunks for the selected clip before
   display.
2. Show caption count + time coverage in the modal.
3. Guard Save: if displayed chunks cover materially less than clip duration
   / expected count, refuse save with clear warning; never overwrite full
   captions from a truncated view.
4. Revert restores authoritative saved chunks.

Verify: 252-0/252-1 modal shows all captions through clip end;
count/coverage sane; Save unchanged round-trips; forced truncated state
cannot save; compiled captions unchanged; tests/fanout/push all.

## Build summary

Root cause (verified): the captions modal rendered blind browser state
(`clips[]` in memory), never the saved plan. Forensics showed plan+hub full
for 252-1 (94 chunks, 1.7s→168.9s) while the dialog showed one line whose
provenance traces to episode 247 clip 16 (`yes, google is currently bogged`,
69 chunks, 1.5→3.5s) — stale cross-project browser state. No truncation path
exists in `openClipTextModal`/`formatChunksForTextarea`/Save
(length-preserving) or in `load_plan`/`fetchCompiledVideos` poll; the exact
stale bytes are unrecoverable (browser state gone), so the fix is defensive:
the modal now fetches authoritative saved chunks from disk (hub-first
`load_plan`) before display, and Save is gated against the authority.

Built:
- `ddma/scratch/run_curator.py`: `get_clip_captions(project_id, clip_num)`
  + `GET /get-clip-captions?id=&num=` (hub-first via `load_plan`;
  LookupError → 404 refuse on unknown clip). NOTE: first placed in
  `do_POST` by mistake — caught live (404 on GET), moved to `do_GET`.
- `ddma/curator.html` (`CAPTION_GUARD` block): pure helpers
  `captionGuardParseTime`/`captionGuardParseLines`/`checkCaptionSaveGuard`;
  `clipCaptionAuthority` store; modal fetch-first with Save disabled until
  authority loads; count+coverage subtitle
  (`94 captions · 0:00:01.70 → 0:02:48.85`); save gate first; Revert
  refetches authority (fallback = browser state, Save disabled); poll race
  guard `fetchPid !== activeProjectId`.
- Tests: `ddma/tests/test_issue_196_captions_dialog.py` (endpoint +
  authority, incl. tmp-plan fixture with CWD restore for run_curator's
  import-time chdir) + `ddma/tests/test_issue_196_captions_guard.py`
  (guard logic via node harness on the extracted CAPTION_GUARD block).

Verification:
- New tests: 14/14 pass in deepDive AND in mdIngest after mirror.
- Live endpoint (Cutroom restarted from this tree): 252-1 → 94 chunks
  (1.7→168.85, clip span 185.19→391.18); 252-0 → 0 chunks; clip 99 → 404.
- curator.html inline scripts: `node --check` clean (1 block).
- Full deepDive suite: 255 passed, 9 failed (junit accounting, all 9
  named) — every failure in files untouched by this change:
  `test_spec_h2_composite_assembler` ×4 (node-harness WinError 206 env),
  `test_mosaic_pipeline_recovery` ×2 (local-settings content assertion),
  `test_issue_184_mosaic_prompt_vault_precedence` ×1 (Windows venv-path
  form), `test_manim_fresh_design_directive` ×1, `test_hub_manims_resolution`
  ×1. None reference caption code. (Not re-proved on stashed base per
  no-stash rule; causes environmental by inspection.)
- `scripts/check_fanout.py`: "All pairs in sync" after mirror.
- Compiled captions untouched: no change to compile/Mosaic path; no
  re-render, no Mosaic/transcription/publish triggered.
- Live modal eyeball on 252-0/252-1 (full captions through clip end,
  forced-truncated save refusal in a real browser) NOT run — no browser
  automation in this job; endpoint + guard + unit cover the paths.
- Screenshot referenced only, never committed.

Mirror: code+tests fanned to mdIngest (byte copy per fanout protocol);
spec deepDive only.
