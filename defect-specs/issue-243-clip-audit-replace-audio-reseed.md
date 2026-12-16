# Issue 243 Clip Audit, Replace Audio, Reseed, Search Highlights
Episode 254, 2026-12-16. Screenshots 06:42/07:15 PST check last three Windows Screenshots reference only. Mock mocks/issue-243-clip-audit.html (center+right panes only; left unchanged).

## Bug 1 — Clip durations discovered too late
Only 2 of 9 seeded clips under 3:00, worst 7:56.8, discovered after ~1h podcast fixing/export. Clip Audit must show count/durations/over-3:00/worst immediately after transcription, before sting/render work.

## Bug 2 — Possible missing Clip cue
User suspects Clip 20 or 21 absent. Audit spoken Clip+number sequence 10–22 individually; report missing/duplicate/out-of-order with timestamp/text. Research markdown has no cues; transcript is authority.

## Bug 3 — Stings placed at generic “clip”
Stings before “in the next clip…” or no clip word; 100% manual. Place only immediately before spoken Clip+number. Generic clip never triggers. Ambiguous/unmatched visible.

## Bug 4 — Replace audio does not reseed Cutroom
Flow: 1 Replace Audio (Archive Old) imports/archives only, no reseed. 2 Transcribe Audio. 3 Clip Audit. 4 Accept Audit + Place Stings + Reseed Cutroom regenerates plan from new cues, invalidates stale artifacts/status.

## Bug 5 — Search progression breaks after cut
Search Clip next-find works, but Cut selected speech breaks progression. Vim-style highlight all occurrences + count; highlights persist through cut/sting/listen/scroll; next/previous resumes; clear only explicit.

## Preserve existing good features
Four-sting chooser; place sting in front of cursor; click sting in transcript to listen flow; cut audio red crossed text; existing panes/style except center/right additions.

## Acceptance
User recasts 254 audio, manual test: replace→transcribe→audit upfront→accept→stings at Clip N→Cutroom reseeded; search highlights persist after cut; old state archived; full smoke pass. Builder appends Build Resolution before commit, mirrors mdIngest, pushes both, reports heads/residue.

## Explicit button states
First upload (no transcribed audio): Replace Audio (Archive Old) greyed out/hidden; Upload enabled, then Transcribe, Clip Audit, Accept/Reseed. Replace enabled only when transcribed audio already exists. No step may reseed before transcription+audit acceptance.


## Build Summary
- **Date**: 2026-12-16 (WSL, agy)
- **Changes**:
  - `ingest/clip_audit.py` (new, mirrored to `mdIngest`):
    - **Bug 1 (Upfront Clip Audit)**: `audit_transcript_clips(words)` computes total clips found, per-clip durations, over-3:00 count, and worst clip directly from `transcription.json` immediately after transcription, before sting/render work.
    - **Bug 2 (Spoken Clip+number Sequence Audit)**: Parses both Arabic digits (`0..99`) and English number words (`one`..`fifty`, hyphenated and two-word compounds like `twenty-one` / `twenty two`), auditing every cue number individually and reporting missing numbers, duplicates, and out-of-order cues with timestamps and transcript snippets. (On real Episode 254 `transcription.json`: `20 clips found`, `9 over 3:00`, worst `Clip 3 7:39.1`, missing `[4, 18, 19]`.)
    - **Bug 3 (Strict Clip+number Sting Placement)**: `build_stings_from_audit` places stings ONLY immediately before spoken `Clip N` cues (plus outro); generic `"clip"` mentions (e.g. `"in the next clip..."`) are recorded visibly in `generic_mentions` and never trigger a sting.
    - **Bug 4 (Reseed Cutroom from Audited Cues)**: `build_reseeded_plan_from_audit` regenerates canonical `plan.json` directly from the new audited cues with body-relative `_caption_words` + `_caption_words_sig` and strips stale `mosaic_run_id`/`published`/`rendered_duration`.
  - `ingest/server.py` (mirrored to `mdIngest`):
    - `GET /api/podcast/data` now includes `clip_audit` and `audit_accepted` read-only.
    - `start_auto_transcription_pipeline` no longer auto-places stings or auto-reseeds Cutroom before Clip Audit acceptance.
    - Added `POST /api/podcast/replace_audio`: archives old audio, `transcription.json`, `transcript.txt`, `narrative.md`, `podcast_edit.json`, `podcast_<id>.mp3`, `plan.json`, `plan.meta.json`, and `storyboards/` into timestamped `archive/<ts>/` folders (hub + local), imports the new audio file, and does NOT auto-transcribe or reseed.
    - Added `POST /api/podcast/accept_audit_and_reseed`: places stings strictly at spoken `Clip N` cues, marks `audit_accepted: true` in `podcast_edit.json`, and atomically writes reseeded `plan.json` to hub + local paths.
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Added `CLIP AUDIT — BEFORE STINGS / RENDER` card (`#podcast-clip-audit-card`) with missing/duplicate/order alerts, summary metrics, clickable cue table, and `Accept Audit + Place Stings + Reseed Cutroom` button (`#btn-accept-audit-reseed`).
    - Added explicit Source Audio button states (`updateSourceAudioButtonStates`): first upload (no transcription) shows `#btn-upload-audio` enabled and hides/disables `#btn-replace-audio`; once transcribed audio exists, shows `#btn-replace-audio` (`1 · Replace Audio (Archive Old)`) enabled.
    - **Bug 5 (Vim-style Persistent Search Highlights)**: Added `activeSearchQuery`, `applyTranscriptSearchHighlights(preservePosition)`, explicit `✕` Clear Search button (`#btn-tx-search-clear`), and scrollTop preservation across `renderPodcastStudioView` re-renders so highlights and `◀ ▶` navigation persist through cuts, undo, sting add/remove, and flow previews.
    - Preserved all existing good features: four-sting chooser (`openStingPopover`), place sting in front of cursor, click sting to listen flow (`togglePlayFlowPreview`), and cut red crossed text (`.tx-cut`).
  - `ingest/tests/test_issue_243_clip_audit.py` (new, mirrored to `mdIngest`): Added regression tests covering all 5 bugs, explicit button states, preserved features, and `node --check` JS syntax.
- **Verification**:
  - Live Episode 254 `transcription.json` audit: `20 clips`, `9 over 3:00`, worst `Clip 3 (459.1s)`, missing `[4, 18, 19]`, `20 stings` strictly at spoken cues + outro.
  - Unit tests (`test_issue_243_clip_audit.py`, `test_issue_238_cockpit_nav.py`, `test_issue_239_cockpit_right_pane.py`, `test_cockpit_js_syntax.py`, `test_narrative_streamline.py`): **15/15 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
