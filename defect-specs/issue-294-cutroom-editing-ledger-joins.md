# Issue 294 — Cutroom editing + Issue 293 parallel 404

## Evidence
- Clip 253-9 editing Dec 29: 3:24.3→2:30.9, manual removed list requested, 5 joins, 4 discussion segments.
- Parallel Manim 404 P9 locked rev389 Mosaic70%.

## Requirements
1. Interior delete: select phrase/words, Delete, interval arithmetic, auto-merge contiguous discussion, duration live incl outro, persistent message.
2. Join audition: list joins with timestamps, Play join 3s before/after, next/prev.
3. Removed ledger: episode timestamps, text, seconds, per-cut Undo, survives reload/plan.
4. 293: status endpoint never 404 locked clip, hook/group trace, Beats P available parallel, persistent reason.
5. Deterministic no LLM, tests each, suites/smoke both, mirror, residue, Build Summary.
6. Manual next clip.

## Acceptance
- Delete/undo exact, joins audible, ledger accurate, parallel status live.

## Out of scope
- Auto hook/notation, Mosaic/Publish/social.
- Bug Dec29 P9: unchecking Strip final sting wiped edited TOC items. Configurator state persists across toggles.
- Detail: sting uncheck reset Kind TOC→ANCHOR, ate TOC lines. Kind/title/items persist/restore.

## Build Summary (2026-12-30, deepDive 1b58594 base)
Server (`ddma/scratch/run_curator.py`, mirrored byte-exact to mdIngest):
`/clip-words` (body-relative words via the compile-path mapping
`_apply_excisions_to_words_by_segment` on the episode transcript — identical
before/after compile, vintage transcript/stored/none; read-only),
`/clip-joins` (joins + removed-ledger + predicted duration; read-only),
`/clip-join-audio?join=i` (fresh canonical-audio slices [before-3,before] +
[after,after+3] with 5ms acrossfade, mp3; read-only), `/clip-excise`
(locked-gated 403; ranges in body seconds -> episode records with stable xN
entry ids + captured removed text; refuses music-only / would-empty-segment /
range-out-of-bounds / already-excised with reasons; same downstream
invalidation as /draft-accept + async Draft recompile skip_whisper),
`/clip-unexcise` (per-cut Undo by entry; unknown-entry refusal). Helpers
`_editing_body_pieces` (pill-exact walk incl 5ms/join deduction),
`_editing_joins` (interior cuts only; edge trims yield none),
`_editing_ledger` (entry-grouped, legacy rows solo, stored text, body +
episode ranges), `_editing_current_words`, `_editing_duration`
(body+intro+outro, last-clip rule). Verified against live 253-9 plan data:
389 transcript words identical to stored, body 145.2, duration 150.9 (pill
read 150.87 on an older plan revision — algorithm is line-identical to the
pill; delta is plan drift).
Modal (`ddma/curator.html`, mirrored): locked-gated "Editing" card button,
word click+click selection, Delete selection, joins list with Play/Prev/Next
audition, Removed parts with per-cut Undo, live duration line, persistent
copyable message line, Refresh/Close; manual-next-clip (no auto-advance).
Matches `mocks/issue-294-editing.html` (Delete selection / Join audition /
Removed parts + Undo).
Tests: `ddma/tests/test_issue_294_cutroom_editing_ledger_joins.py` (15 tests
— pieces/duration parity, join/ledger rules incl edge-trim + legacy rows,
transcript derivation via compile-path fn, endpoint presence/lock/refusals,
no Mosaic/transcription/publish triggers, read-only transcript access,
modal wiring + no auto-advance). Live e2e on a scratch episode-777 server
(ephemeral port, isolated hub/workdir, real ffmpeg): 13/13 PASS — excise
[5,7] -> x1/join@5.0/ledger "w10 w11 w12 w13"/192KB mp3 audition, all four
refusals + 403, unexcise restores hub plan to clean and words to 40.
Full suites + smoke as in the 293 summary (same runs; pre-existing failures
re-proven on clean HEAD; residue untouched). `check_fanout.py`: All pairs in
sync. No Mosaic runs, no Publish, no social, no transcription, no user
plan/data edits. The out-of-scope configurator sting/Kind bug was not
touched.
