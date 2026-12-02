# Muse Code prompt — Issue 174: published Mosaic clips must not heal-compile or show Failed/95% on view

## Standing instructions (do these first, before anything else)

1. **Save this spec into deepDive `defect-specs/` at the start of the job**
   as `defect-specs/deepdive-spec-cutroom-published-mosaic-heal-status.md`.
   deepDive only — mdIngest is code-only, no spec files there.
2. **Copy the evidence screenshots from the Windows Screenshots folder into
   deepDive `defect-specs/mocks/` at the start of the job** (deepDive only),
   renaming to descriptive mock names. All screenshots always stay in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots` (user never deletes
   screenshots). Originals taken 2026-12-02 ~11:06 PST (250-7 Failed/Published,
   250-8 95%/Published) and ~11:09 PST (250-7/250-8 Published at 95% after
   restart); exact original filenames were not recorded — find by date/time +
   content, never invent a filename. Mock names:
   - `wsl-config-test-round2-issue3-cutroom-mosaic-failed-published-250.png`
   - `wsl-config-test-round2-issue3-cutroom-mosaic-95-published-250.png`
3. **Append the build summary to the saved spec BEFORE any commit or push**,
   so the summary travels in the same commit as the code.
4. Pull BOTH clones first (deepDive + mdIngest), verify clean trees at the
   current heads, report residue explicitly. Fix in deepDive, mirror
   code/tests to mdIngest, push BOTH, then pull BOTH to verify. Plan/data
   files live only in deepDive; mdIngest is code-only.
5. Do not touch episode plans, content, media, hub files, or user settings.
   Do not re-run Mosaic/Manim/transcription/publishing. A status read /
   project view must never start a Mosaic cloud run or a compile.

## Where

WSL configuration testing Round 2, after Issues 172/173 fix landed
(deepDive `44e6dfbe`, mdIngest `6422b3d7`) and was pulled on WSL with stale
`~/.bashrc` untouched. Cutroom Episode 250, `localhost:8000`.

## Finding

User report (2026-12-02): clips 250-1 through 250-7 show Failed at Mosaic,
250-8 in progress, though all are already published. After server restart,
every clip shows 95%.

Verified diagnostic:
- `ddma/projects/episode_250/mosaic_jobs.json` clips 1–8 all `failed`,
  compile-clip exit 1, each failing in ~0.15s.
- Local `ddma/clips/` holds only Mosaic sources
  `250-{n}-mosaic-{run_id}.mp4`; no local masters `250-{n}.mp4` on WSL.
- Hub `/home/amj/gdrive/dd_hub/episodes/250/` holds both Mosaic sources and
  masters `250-{n}.mp4` for clips 0–8.
- Code at `44e6dfbe`: heal Case 2 in `ddma/scratch/run_curator.py` — Mosaic
  source exists, local master `clips/{ep}-{n}.mp4` missing/invalid, so project
  load sets `auto-compiling` 95 and spawns compile workers for every published
  clip. Status path then lets disk-job failed/processing override existing
  Mosaic file ground truth (processing also clears `has_mosaic_file`), and
  `ddma/curator.html` checks processing/failed before completed/active.

Ground truth is published/completed. Viewing triggered compile work; heal
compiles have overwritten hub primaries before, so this must not happen on a
read/view path.

## Fix

1. **Published/completed ground truth wins.** If a clip is published, or its
   Mosaic source/master exists in hub or local cache, status is
   completed/active (green "Mosaic ✓" when `visual_source` is mosaic; blue
   "Mosaic available" otherwise), regardless of stale failed/processing
   disk-job records.
2. **No heal-compile on view.** Project load / status reads must not spawn
   compile workers for published clips or clips with an existing hub master /
   Mosaic source. Any genuinely needed compile is an explicit user action.
3. **Stale job records are reconciled, not obeyed.** Failed/auto-compiling
   records superseded by published/existing render are cleared or marked
   completed in status derivation; they must not mask the render in server
   status or UI precedence.
4. **Genuine current runs still show progress/failure.** A run started in the
   current session with no completed/published render superseding it still
   shows processing % and, if it truly fails, Failed with error.
5. Preserve Issues 172/173 hub-selection precedence, Cockpit podcast master
   detection, available-vs-active semantics, and manual Mosaic trigger as the
   only cloud-run start.

## Verify

- V1 Fixture: published clip + hub Mosaic source/master + stale failed job ->
  status completed, `has_mosaic_file=true`, UI green "Mosaic ✓", zero compile
  workers spawned on project load/status read.
- V2 Fixture: published clip + stale auto-compiling 95 job -> same completed
  result, no 95% shown, no compile spawned.
- V3 Genuine current run fixture: processing % shows; genuine failure with no
  superseding render shows Failed.
- V4 Suites pass in both clones; `scripts/check_fanout.py` all pairs in sync.
- V5 Live WSL (user): pull both, restart servers, open Episode 250 —
  250-1–250-8 show green "Mosaic ✓" + Published, no Failed, no 95%, no
  compile log lines from viewing; Beats 250 and Cockpit master still pass.

## Out of scope

- No changes to episode plans, content, media, hub files, or user settings.
- No Mosaic, Manim, transcription, or publishing runs of any kind.
- No Mosaic/Manim/publishing behavior change: the manual Mosaic trigger stays
  the only cloud-run start, and explicit user compile/retry paths are untouched.
- A status read / project view never starts a Mosaic cloud run or a compile.
- Issues 168-171, 172/173/175 mechanics, and the 172/173 precedence chain are
  not reworked; this fix only consumes them.

## Summary I — build (2026-12-02, deepDive; mirrored code-only to mdIngest)

What was built (server-side only, `ddma/scratch/run_curator.py`; no UI change
needed — `curator.html` already renders completed/active correctly once the
server stops feeding it stale failed/processing states, and its
`activeCompilingClips` flag is set only by explicit user compile clicks):

- `_clip_ground_truth_complete(ep_num, clip)` (broad, status derivation):
  published, or Mosaic source/master in hub or local cache, counts as complete.
  Read-only; never spawns work.
- `_hub_mosaic_evidence_complete(ep_num, clip)` (narrow, heal gating):
  published, or the HUB holds the clip's Mosaic source or finished master.
  Local-only evidence does not count here: an unpublished local-only render is
  not safe anywhere, so interrupted local work still heals via the pre-existing
  Case 1/2 workers. This keeps the `test_self_healing_recovers_stuck_95_percent_job`
  contract green unchanged.
- `_mosaic_job_is_live_now(project_id, clip_num)`: in-memory job with an
  active status started inside the 4h window (matches the stale purge).
- `_reconcile_mosaic_job_completed(...)`: marks stale failed/processing
  records completed when ground truth supersedes them; no-op when completed.
- `_effective_mosaic_clip_status(...)`: ground-truth-first override used by the
  `/get-project` disk-job loop, replacing the chain that let stale
  failed/processing records mask renders (and that cleared `has_mosaic_file`
  on processing, which painted hub-backed renders violet). Genuine live runs
  keep processing %; genuine failures with no superseding render keep Failed.
- Heal Case 1 (no source anywhere): skips the re-download worker and reconciles
  when hub-backed ground truth holds; otherwise unchanged.
- Heal Case 2 (source present, local master invalid): never spawns a compile
  on view when hub-backed ground truth holds (reconcile instead, unless a live
  run is active — spawning there would double-compile); local-only unpublished
  work still auto-heals as before.
- Case 3 unchanged.

Tests: new `ddma/tests/test_cutroom_published_heal_status.py` (6 tests, all
pass) — V1 published+hub files+stale FAILED reconciles to completed with zero
compile workers for ground-truth clips; V2 published+stale auto-compiling 95
reconciles; V3 live rendering run keeps processing and is never reconciled,
genuine failures with no render keep Failed; plus local-only unpublished clip
still fires the Case 2 worker (preserved contract). Full suites: deepDive ddma
152 passed + 6 failed, ingest 17 passed + 2 failed, mdIngest curator files 31
passed + 1 failed — every failure is the known pre-existing set (cv2 module,
mosaic load_settings env, 4 node-harness WinError 206, 2 narrative harness),
proven identical on the stashed base tree. `scripts/check_fanout.py`: All pairs
in sync.

Deviations/notes:
- Narrowed the no-compile gate to hub-backed evidence per the spec's literal
  fix #2 (published / hub master / hub source); status derivation stays broad
  per fix #1 (hub or local). Local-only interrupted work keeps healing.
- Evidence mock #2 (`...-mosaic-failed-published-250.png`) could NOT be staged:
  no screenshot in `C:\Users\ashut\OneDrive\Pictures\Screenshots` on
  2026-12-02 shows the Failed state (all 10:00-11:17 originals checked: correct
  state, Beats empty-state, Explorer grid, devtools console). Nothing invented;
  the 95% mock (`...-mosaic-95-published-250.png`, from 110923.png) plus the
  verified `mosaic_jobs.json` failed records carry the evidence.
- No servers were started for this job; no Mosaic/Manim/transcription/publish
  ran; no plan/content/media/hub/settings files touched (user residue plans
  and clip_8 storyboard left untouched).
- V5 live WSL check is the user's: pull both, restart servers, open Episode
  250 — expect 250-1..250-8 green "Mosaic (checkmark)" + Published, no Failed,
  no 95%, no compile lines from viewing; Beats 250 + Cockpit master unchanged.

Files: `ddma/scratch/run_curator.py` (fix),
`ddma/tests/test_cutroom_published_heal_status.py` (new, 6 tests),
`defect-specs/deepdive-spec-cutroom-published-mosaic-heal-status.md` (this
spec + Summary I), `defect-specs/mocks/wsl-config-test-round2-issue3-cutroom-mosaic-95-published-250.png`
(mock, deepDive only). Code/test files mirrored 1:1 to mdIngest.
