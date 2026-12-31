# Issue 296 — Editing pre-lock gate

Editing active unlocked/pre-lock, disabled locked with reason. Tests/smoke/mirror.
## Out of scope
- Mosaic/Publish.

## Build Summary (2026-12-30, deepDive 9365994 base)
Inverted the 294 locked-only polarity on both layers (the 294 behavior is
superseded — editing is a pre-lock activity because it invalidates the
downstream Mosaic run and draft).
Server (`ddma/scratch/run_curator.py`, mirrored): `/clip-excise` and
`/clip-unexcise` now 403 with reason `locked` when the clip is locked
("Unlock clip to edit — editing invalidates the Mosaic run and draft");
unlocked clips proceed exactly as before. Reads (`/clip-words`,
`/clip-joins`, `/clip-join-audio`) stay open on locked clips — viewing
never requires unlock.
Client (`ddma/curator.html`, mirrored): the card Editing button is enabled
on `!isLocked` and disabled grey with the unlock reason once locked; the
modal guard refuses locked clips with the same reason; the modal subtitle
now reads "unlocked — pre-lock editing"; the delete-accepted message says
"no Mosaic run started".
Tests: new `ddma/tests/test_issue_296_editing_prelock_gate.py` (4 tests —
mutation 403/reason/message polarity, reads stay open, button/modal
polarity) and the 294 suite updated to the new polarity (gate test renamed
`test_routes_present_and_prelock_gated`, refusal reasons `unlocked`→
`locked`, button/guard assertions flipped). Live e2e on a scratch
episode-778 server (ephemeral port, isolated hub/workdir, real ffmpeg):
6/6 PASS — unlocked excise accepted (x1), locked excise/unexcise 403 with
reason, locked words/joins open, unlocked undo restores.
Full suites: deepDive ddma 759 pass + the same 5 pre-existing failures
(223 locale/node-harness; 264/286/289/291 live-253-plan goldens vs residue —
the only beats.html reader among them asserts header/nav/strip regions this
diff does not touch); ingest 110 pass + same 7 pre-existing. mdIngest ddma
740 pass + same 223; ingest/smoke per baseline. Smoke 17/17 both clones.
`check_fanout.py`: All pairs in sync.
No Mosaic runs, no Publish, no transcription, no plan/data edits. Residue
untouched.
