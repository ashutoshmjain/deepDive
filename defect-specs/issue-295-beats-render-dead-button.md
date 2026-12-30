# Issue 295 — Remove render confirm dialog

## Evidence
- Design+Render+Merge opens native confirm, extension cannot see. No external API decision like Mosaic.
## Fix
- Remove confirm entirely, one click starts, persistent progress. Audit native confirm/alert, in-page only destructive.
- Other 253-10 defects listed, testing caveat, user verdict.
## Out of scope
- Mosaic/Publish/social.

## Build Summary (2026-12-30, deepDive a2f0309 base)
Removed both native confirms in `ddma/beats.html` (mirrored byte-exact to
mdIngest): `designRenderMerge` (Design + Render + Merge) and `remergeOnly`
(Re-merge) — one click now starts; the submittable-gate refusal, the
`lfOneButtonBusy` double-click guard, the in-page `lf-drm-progress` bar and
the persistent copyable `lf-drm-message` result were already in place and are
unchanged. Rationale per the issue: a browser extension cannot see a native
dialog, and these are local deterministic renders, not an external API
decision like Mosaic.
Tests: `ddma/tests/test_issue_295_beats_render_no_confirm.py` (4 tests —
zero confirm/alert in beats.html; gate-first + busy-guard + progress +
persistent message in both flows; button singularity/placement/gate intact).
Neighbor suites (272/268/271/274/275) pass — 60/60 with the new file.
Full suites: deepDive ddma 755 pass + the same 5 pre-existing failures
(223 locale/node-harness; 264/286/289/291 live-253-plan goldens vs residue —
none read beats.html except 291's header/nav/strip assertions, which are in
untouched regions); ingest 110 pass + same 7 pre-existing (no refs to changed
files). mdIngest ddma 736 pass + same 223; ingest 95 pass + same 2 narrative
ones. Smoke 17/17 both clones. `check_fanout.py`: All pairs in sync.
Native-dialog audit (this job converts Beats only): beats.html 0 confirm /
0 alert. curator.html unchanged — 8 confirms (2 settings-dirty guards,
Mosaic reuse-vs-fresh cost decision, snapshot restore, permanent clip
delete, 2 Mosaic retry/use-existing, hide clip) + 26 alerts (all
validation/error notices, incl. lock-first guards). ingest/cockpit.html
unchanged — 9 confirms, all destructive/overwrite guards (delete draft,
archive+import, 5 overwrites, return-to-mempool, retranscribe). Cutroom and
Cockpit conversions are separate jobs; the Mosaic-cost and destructive
confirms are the legitimate-keep candidates.
Other 253-10 defects: none found in plan state — clip 10 is locked with
storyboard + Mosaic run present and unpublished, so the one-button gate
should pass. Testing caveat: no live click-test in this job — the running
Beats server predates the edit, so the user must restart Beats from the
current tree first, then press the button on 253-10. User verdict: open —
pending the user's live check.
No Mosaic runs, no Publish, no social, no transcription, no plan/data edits.
Residue untouched (pre-existing dirty plans + untracked storyboards/mp4s in
deepDive; ddma/clips + temp files in mdIngest).
