# Issue 293 — Parallel Manim status 404, P9 no Manim

## Evidence
- Dec 29 19:48 PST clip 253-9 locked rev389, Parallel checked, Mosaic 70%, Cutroom "Parallel Manim status unavailable — http 404", Beats P9 disabled not rendered.

## Investigate
- Hook fired? group persisted? /parallel-design-status 404 route/server vintage? Beats design started?
- Recheck after Mosaic completes before freeze.

## Fix requirements
- Status never 404 for locked clip; persistent reason; Manim available parallel; tests.
## Out of scope
- Mosaic/Publish/social.

## Build Summary (2026-12-30, deepDive 1b58594 base)
Diagnosis: the Dec-29 404 was a stale pre-292 server — the live plan had no
parallel_* fields and the route did not exist there. At remote head the chain
is intact (plan group -> Beats live state -> artifact fallback). Hardened
anyway: `_normalize_parallel_id` (episode_253/253/' 253 '/253.md all resolve;
locked-clip lookup compares stripped strings, no format crash), status
endpoint returns plan-unavailable (200) when the plan cannot load and
beats-unreachable instead of erroring when Beats is down, and persists
`parallel_design_updated_at` alongside group/status so every status carries
hook/group trace (hook_fired/group/memo/updated_at) with a persistent reason.
Changed: `ddma/scratch/run_curator.py` only (mirrored byte-exact to mdIngest).
Tests: `ddma/tests/test_issue_293_parallel_status_no404.py` (7 tests —
normalize matrix, locked lookup, trace fields, never-404 incl
plan-unavailable@200, no run triggers, persist fields). Full suites:
deepDive ddma 751 passed + 5 pre-existing failures re-proven identical on a
clean HEAD worktree (223 charmap/node-harness locale issue; 264/286/289/291
live-253-plan goldens vs user residue); ingest 110 passed + 7 pre-existing
(same proof, no refs to changed files); mdIngest ddma 732 passed + the same
223; mdIngest ingest 95 passed + 2 pre-existing narrative-streamline.
Smoke 17/17 PASS both clones. `check_fanout.py`: All pairs in sync.
No Mosaic runs, no Publish, no social, no transcription, no plan/data edits.
Residue untouched (26 deepDive + 8 mdIngest pre-existing entries, incl. the
in-flight 253-8 publish state).
