# Muse Code prompt — Hub-first build, all phases, one commit

## Standing instructions

1. Save this prompt into deepDive `defect-specs/` at job start as
   `defect-specs/deepdive-spec-hub-first-build.md` (deepDive only).
2. Copy evidence screenshots into deepDive `defect-specs/mocks/` at job start:
   `wsl-beats-250-9-hub-manim-merged-segment.png`,
   `wsl-beats-250-6-rerendering-merging.png`. Originals retained in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots`, taken 2026-12-03 ~05:55 PST;
   exact filenames not recorded — never invent.
3. Append build summary to saved spec BEFORE any commit/push.
4. Pull BOTH clones first, report residue. Fix in deepDive, mirror code/tests
   to mdIngest, push both, pull both to verify. **One commit per repo** trapping
   all phases for easy rollback. No plan/content/media/settings data changes.
5. Read assessment first: `defect-specs/deepdive-spec-hub-first-impact-assessment.md`
   (deepDive 68421d58). Implement its Phase 0→1→2→3 in order, test each phase,
   push once at end. User tests Windows bread-and-butter first, WSL only after.

## Decisions (defaults adopted)

1. Mosaic master home: `episodes/<ep>/` only as truth; `mosaics/`/`manims/`
   become derived export/mobile-review aliases, never source.
2. Segments: upload to hub on merge; reuse hub segment by content rule.
3. Jobs: hub-visible shadow, completed-wins reconciliation.
4. Lease: soft warn + read-only default + explicit takeover, not hard refuse.
5. Docker: bind-mount hub assumed; config-only difference.

## Build

- Phase 0: viewing read-only. Gate Beats auto-merge behind explicit/background
  action; content freshness (size+sha), not mtime; remove copy-on-read writes;
  cold clone shows published truth, zero writes on view.
- Phase 1: hub homes per slot; upload segments on merge; hub-shadow jobs;
  retire alias as truth after hash verification, keep derived export.
- Phase 2: Workspace agreement/presence panel, no behavior change.
- Phase 3: lease file + enforcement + takeover together, heartbeat 15–30s.

## Verify

Invariant tests: fresh/cold cache + hub only → published truth, zero writes on
view; stale env/jobs/cache → visible conflict, hub wins; second suite → banner/
read-only/takeover; distribution paths read episodes/ truth; suites + fan-out.
Report residue, rollback = one revert per repo. User tests Windows
bread-and-butter first, WSL only after.

## Build summary (all phases, one commit per repo)

Phase 0 (viewing read-only):
- Beats storyboard view defaults to `auto_merge=0`; spawn runs only on
  explicit `auto_merge=1` or the explicit merge-now path (unchanged).
  Same-failed guard compares content `inputs_fp`, mtime fallback kept only
  for pre-fingerprint records. Merge outcomes record `inputs_fp`.
- Merge freshness is size+sha content rule (`_segment_inputs_fingerprint`:
  names + sizes + storyboard sha + plan-duration math; sidecar stamps
  segment size + sha256). No mtime anywhere in the rule. Adopt path stamps
  a legacy segment only when its probed duration matches plan math ±1s.
- Transcription lookup returns the hub copy directly; the copy-on-read
  `shutil.copy2` into the repo is removed.
- Beats status line surfaces the content-rule reason (`needs_merge` reason
  from readiness, e.g. "local segment content changed (inputs differ)").
- Tests: `ddma/tests/test_hub_first_phase0.py` (8 tests).

Phase 1 (hub homes, upload, shadow jobs):
- Segment + sidecar upload to hub `episodes/<ep>/` on every merge (adopt and
  render paths; atomic tmp+rename; best-effort, never fails local merge).
- Readiness reuses a fresh hub segment by content rule (hub sidecar
  fallback): a cold clone shows merged from the hub copy with zero writes,
  no rebuild, no hub→local copy. Explicit merge always rebuilds (retrigger
  flows re-render first, and same-byte-size outputs must still produce a
  new segment) -- an early reuse shortcut was removed during verification
  after it broke the atomic re-render test.
- Hub-shadow jobs, completed-wins: Beats `beats_merge_outcomes.json` (terminal
  outcomes only; progress ticks stay in-memory) and Cutroom `mosaic_jobs.json`
  shadowed under hub `episodes/<ep>/`; merged/completed never downgraded.
- `mosaics/` alias retired as truth: zero read sites (only the compiled-reel
  exporter writes it + export comments). Live-hub hash verification
  (2026-12-03, G:\My Drive\dd_hub): 23 files byte-identical to the
  `episodes/<ep>/` masters, 7 differ (249-0/2/5/7/10/11/12), 7 have no
  episodes counterpart (245-17, 248-1/2/3, 249-1/6/9). The alias holds unique
  bytes, so it is KEPT as derived export, never sourced, nothing deleted.
- Tests: `ddma/tests/test_hub_first_phase1.py` (5 tests).

Phase 2 (agreement/presence panel, no behavior change):
- New read-only `GET /api/workspace/agreement` (`workspace_agreement()` in
  `ingest/server.py`): effective hub + source, per-source values
  (ingest/ddma/env) with agree/differ verdict, vault presence, Phase 1
  shadow activity, lease presence (path fixed, schema deferred to Phase 3).
- Landing Workspace card shows Agreement / Presence / Hub-writer rows; the
  loader only GETs and renders text. No writes, no enforcement, no new
  defaults. Route handler contains no write tokens (tested).
- Tests: `ingest/tests/test_hub_first_phase2.py` (7 tests).

Phase 3 (lease + enforcement + takeover together):
- New shared module `ddma/hub_lease.py` (stdlib only): `vault/lease.json`
  writer lease {host, app, pid, since, heartbeat}; heartbeat 20 s (in the
  15–30 s band); stale after 90 s; soft semantics — live foreign lease puts
  this process read-only, explicit takeover (`force=True`) only via the
  Workspace UI; stale leases acquirable; same-host apps share the lease.
- All three servers start a daemon heartbeat monitor on launch
  (beats/cutroom/workspace); no auto-steal, never raises.
- Enforcement: read-only processes skip hub shadows/uploads (Beats outcome
  shadow, assembler segment+sidecar mirror, curator jobs shadow); local work
  always proceeds. Pre-existing run-staging on the explicit merge path is
  unchanged.
- Explicit takeover: `POST /api/workspace/takeover` (ingest only) + landing
  "Take over hub writes" button with confirm; agreement panel shows writer
  detail + THIS-MACHINE-READ-ONLY note.
- Tests: `ddma/tests/test_hub_first_phase3.py` (10 tests: band, trio,
  stale, monitor, heartbeat loop, 2 enforcement gates, takeover route,
  panel).

Verification:
- Hub-first suites: 30/30 green in deepDive AND in mdIngest
  (phase0 8 + phase1 5 + phase2 7 + phase3 10).
- Assembler suite: 39 passed; 4 failed, all proven pre-existing via stashed
  rerun on the pristine tree (node harness + configurator DOM tests that
  fail identically at head 68421d58).
- Adjacent suites green: longform 19, preview_hide 9, carousel + 169/170/171
  22, heal_status 6, ingest selection 10, ingest phase2 7.
- Pre-existing failures (all stash-proven, untouched by this build):
  test_mosaic_pipeline_recovery 1 error (safe_load_json resilience),
  ingest narrative 2 (node DOM harness environment), hub_manims_resolution 1
  (environment-sensitive: clip-9 artifact resolves True with the real hub
  mounted), assembler 4 above.
- `scripts/check_fanout.py`: All pairs in sync (after mirror).
- Corrections made during verification (no existing-test assertions changed,
  except one fixture setup noted below):
  (a) The Phase 0 gate first blocked ALL view spawns, breaking the committed
  A5 contract (run lands after Manim -> next view auto-merges, covered by
  the per-clip merge test). Refined to `_h2_should_auto_merge`: explicit
  ?auto_merge=1 OR background trigger (first-time mergeable, landed run,
  changed inputs); same-inputs failures never re-spawn from a view.
  (b) Removed the merge reuse shortcut (see Phase 1 note above).
  (c) Curator `plan_file_lock` Lock -> RLock: the hub-shadow path re-enters
  the lock via `safe_load_json` in hub resolution, which self-deadlocked
  the recovery suite (faulthandler trace); cross-thread exclusion unchanged.
  (d) One existing fixture setup extended, assertions untouched: the
  assemble-refuses test now deletes the hub segment+sidecar too, since
  "unmerged" under hub-first means gone from both homes.
- Live hub mosaics verification table above; no hub writes except the
  build's own test fixtures (tmp dirs) — production hub untouched; no
  servers started; no Mosaic/Manim/transcription/publish runs.
- Residue (untouched, user's in-progress publish work): modified
  `ddma/plan.json`, `ddma/docs/plan.json`, `projects/episode_250/plan.json`
  + `plan.meta.json`, `src/ddma/docs/episodes/250/plan.json`; untracked
  `clip_8`/`clip_9` storyboards. Rollback = one revert per repo.
