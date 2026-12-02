# Muse Code prompt — Issues 172 + 173: stale DD_HUB_ROOT must not override Workspace selection

## Standing instructions (do these first, before anything else)

1. **Save this spec into deepDive `defect-specs/` at the start of the job**
   as `defect-specs/deepdive-spec-wsl-stale-dd-hub-env-override.md`.
   deepDive only — mdIngest is code-only, no spec files there.
2. **Copy the evidence screenshots from the Windows Screenshots folder into
   deepDive `defect-specs/mocks/` at the start of the job** (deepDive only),
   renaming to the descriptive mock names. All screenshots always stay in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots` (user never deletes
   screenshots):
   - `Screenshot 2026-12-02 100031.png` ->
     `wsl-config-test-round2-issue1-cutroom-mosaic-violet-250-5-250-6.png`
     (Issue 172: WSL Cutroom Episode 250 clips 250-5/250-6, blue
     "Manim available", violet "Mosaic", green "Published")
   - `Screenshot 2026-12-02 101257.png` ->
     `wsl-config-test-round2-issue2-beats-no-clip-data-250.png`
     (Issue 173: WSL Beats Studio "Episode 250 has no clip data yet")
3. **Append the build summary to the saved spec BEFORE any commit or push**,
   so the summary travels in the same commit as the code. Take the next
   summary number from the saved spec / repo convention; do not hardcode a
   number from this prompt.
4. Pull BOTH clones first (deepDive + mdIngest), verify clean trees at the
   current heads, and report any residue explicitly. Fix in deepDive, mirror
   code/tests to mdIngest, push BOTH, then pull BOTH to verify. Plan/data
   files live only in deepDive; mdIngest is code-only.
5. Do not touch episode plans, content, media, or user settings data. Do not
   re-run Mosaic, Manim, transcription, publishing, or distribution. Do not
   edit the user's shell rc files (`~/.bashrc` etc.) — see Required behavior.

## Context

WSL configuration-management testing, Round 2 (2026-12-02), live verification
of Spec H2 XXXII. WSL heads after pull: deepDive `05c59e0d`, mdIngest
`4413f9d`; fan-out all in sync. Windows servers stopped; WSL servers started
fresh at 09:30:01 PST. Hub data pulled manually one-way Drive -> WSL.
Selected workspace in `ingest/settings.json` is correct:
`"dd_hub_root": "/home/amj/gdrive/dd_hub"`.

Round 1 Issue 2 is resolved live: the Cockpit podcast master shows up fine on
WSL. Do not regress that.

## Issue 172 — Cutroom Mosaic violet on WSL for published 250-5 / 250-6

Clips 250-5 "Terminal Boundary" and 250-6 "Computers don't get infinity!" are
Locked + Published, `visual_source: "mosaic"`, with matching
`mosaic_run_id`s, and the exact Mosaic run files exist in the WSL hub:
- `/home/amj/gdrive/dd_hub/episodes/250/250-5-mosaic-eec97e65-9185-455e-8e7e-67bfeaa4c531.mp4`
- `/home/amj/gdrive/dd_hub/episodes/250/250-6-mosaic-73a5794c-5557-4662-a6d2-0dc565010f4b.mp4`

Expected: green "Mosaic ✓" (active source) + blue "Manim available".
Actual: violet "Mosaic", no check. `/get-project?id=episode_250` returned
`clip_statuses: {}` while plan entries for clips 5/6 were correct, so the UI
never receives `has_mosaic_file=true`. This is not a sync gap; do not re-run
Mosaic.

## Issue 173 — Beats Studio "Episode 250 has no clip data yet" on WSL

Same session, Episode 250 selected in Beats Studio: empty state "Episode 250
has no clip data yet. Render at least one clip in Cutroom first."
Expected: Episode 250 chapters/clips load from the selected hub.

## Root cause (verified live)

Direct resolver test in the WSL deepDive clone returned hub
`/mnt/gdrive/workspace`, not `/home/amj/gdrive/dd_hub`; both exact run-file
paths under that stale hub were absent. The shell environment has
`DD_HUB_ROOT=/mnt/gdrive/workspace`, persisted at `~/.bashrc` line 127 from an
old WSL test workspace. ddma-side resolvers prioritize env over
`ingest/settings.json`, so the Workspace UI selection is silently overridden:
selection wrote `ingest/settings.json` correctly, but did not clear/override
the stale env, did not warn about the conflict, and the selected workspace was
not the effective workspace.

User's words: workspace folder selection did not set up the dd_hub parameter
properly; after the fix, the stale bash memory of the old dd_hub must be
cleared out / made irrelevant by the product, with no manual WSL cleanup
required from the user. The current WSL state is left untouched as the
reproduction case.

## Required behavior

1. **Workspace selection is authoritative.** When `ingest/settings.json`
   contains a `dd_hub_root` selection, every app (Cockpit/Workspace, Cutroom,
   Beats Studio, Docs/mdbook paths that need the hub) resolves that selected
   hub. A differing `DD_HUB_ROOT` env var must not silently win.
2. **Stale env is cleared out for the apps.** On server startup and on
   workspace selection, remove/replace `DD_HUB_ROOT` in the server process
   environment so child processes (Cutroom, Beats, mdbook, workers) inherit
   the selected hub, never the stale shell value. The user must not need to
   edit `~/.bashrc`, unset anything, or clean WSL by hand for the apps to use
   the selected workspace. Do not edit shell rc files from product code.
3. **Env remains a seed/fallback only.** If there is no saved selection (or
   the saved path does not exist on this machine), `DD_HUB_ROOT` may seed /
   fall back as today, including first-run migration. Intentional headless /
   Docker use with no saved selection must keep working.
4. **Conflict is visible, never silent.** If env differs from the saved
   selection, log a clear warning naming both paths and which one won, and
   surface the effective hub (and ignored stale env) in the Workspace UI /
   settings status. No split-brain: all apps report the same effective hub.
5. **One resolver rule everywhere.** Inventory every `DD_HUB_ROOT` /
   `dd_hub_root` resolver (at minimum `ingest/server.py`,
   `ddma/scratch/run_curator.py`, `ddma/beats_server.py`,
   `ddma/archetype_studio.py`, plus any other caller found) and align them to
   the same precedence: saved selection > env seed/fallback > existing
   defaults. Direct launch of Cutroom/Beats with a stale env must also honor
   the saved selection.
6. **Preserve existing behavior:** Cockpit podcast master detection/playback
   (repo copy first, hub outbox fallback), Cutroom available-vs-active button
   semantics from Spec H2 XXXII, Beats unconfigured-hub banner/409 behavior
   when truly unconfigured, and the restart-after-workspace-change instruction.

## Verification

- V1 Reproduction: with `DD_HUB_ROOT` set to a stale/different folder and
  `ingest/settings.json` selecting a fixture hub, Cutroom status reports the
  fixture hub media (`has_mosaic_file=true` for a fixture clip) and Beats
  index loads fixture chapters — stale env present in the launching shell.
- V2 Child env: servers spawned by `ingest/server.py` inherit the selected
  hub, not the stale env; workspace selection updates the process env.
- V3 Seed fallback: no saved selection + valid `DD_HUB_ROOT` still resolves
  the env hub; saved-but-nonexistent path + valid env still falls back.
- V4 Conflict visibility: differing env vs selection produces the warning /
  UI status naming effective hub and ignored env.
- V5 Direct launch: Cutroom and Beats started directly with stale env still
  honor the saved selection.
- V6 No regression: Cockpit podcast master still detected/playable; existing
  suites pass in both clones; `scripts/check_fanout.py` all pairs in sync.
- V7 Live WSL check (user, after pull, stale `~/.bashrc` left untouched):
  250-5/250-6 show green "Mosaic ✓" + blue "Manim available"; Beats Episode
  250 loads chapters; Cockpit podcast master still shows. No Mosaic re-run,
  no plan rewrite, no publish.

## Out of scope

- Editing `~/.bashrc` or any shell rc file.
- rclone/cron sync changes (suspended by user decision; manual one-way sync).
- Issues 168–171 (separate combined spec) and any Mosaic/Manim/publishing
  behavior change.

## Summary I -- Workspace selection is authoritative (2026-12-02, build; WSL live V7 pending user)

### Rule implemented (one rule everywhere)
Saved workspace selection (`ingest/settings.json` `dd_hub_root`, the file the
Workspace UI writes) > legacy local save (`ddma/settings.json`, kept for
backward compat) > `DD_HUB_ROOT` env seed > existing per-file defaults
(None for Beats/archetype, `/workspace/dd_hub` then local default elsewhere).
Applied to all 9 `DD_HUB_ROOT`/`dd_hub_root` resolvers found by repo-wide
inventory: `ingest/server.py`, `ddma/beats_server.py`,
`ddma/archetype_studio.py`, `ddma/scratch/run_curator.py`, `ddma/ddma.py`,
`ddma/batch_archetype_pipeline.py`, `ddma/mosaic_runner.py`,
`ddma/manim_fresh_design.py`, `ingest/update_listen_buttons.py` (which also
lost its hard-coded `G:/` final default and its stale `/mnt/gdrive` family
is now outranked). Env is a seed/fallback only; a differing env never
silently wins.

### Stale-env handling (no shell edits, no manual cleanup)
On a selection-vs-env conflict the process env is repaired in-process (server
startup, workspace save, and inside resolvers so long-running processes
self-heal) so spawned children (Cutroom, Beats, mdbook, `ddma.py` workers,
ffmpeg) inherit the selection. One loud `WARNING` per distinct stale value
names both paths and which won; a process marker (`_DD_HUB_STALE_WARNED_FOR`)
keeps the warning from spamming per-request paths including archetype's
per-request reload. Provenance (`effective_hub_root`, `hub_source`,
`ignored_stale_dd_hub_env`) is served by ingest `GET /api/settings`
(`load_settings`) and Beats `/api/beats/index`, and the Workspace landing
card renders it (`Effective hub: <path> (<source>)` plus `ignored stale
DD_HUB_ROOT` when present). `~/.bashrc` untouched, as required. The marker
also feeds the UI field after in-process repair, so the page still shows the
shell's stale value until the user cleans it and restarts.
Preserved: podcast repo-first/hub-fallback detection+playback, Cutroom
available-vs-active buttons, Beats unconfigured banner/409s,
restart-after-workspace-change.

### Files changed
- deepDive (code + spec + tests + mocks): `ingest/server.py` (selection
  helper, `get_dd_hub_root` flip, `get_dd_hub_provenance`, `save_settings`
  env repair, `load_settings` provenance keys, `run_server` startup Hub
  line), `ddma/beats_server.py` (flip, reconcile, index provenance),
  `ddma/archetype_studio.py` (flip, reconcile), `ddma/scratch/run_curator.py`
  (flip, `main()` reconcile), `ddma/ddma.py` (flip), `ddma/batch_archetype_pipeline.py`
  + `ddma/mosaic_runner.py` + `ddma/manim_fresh_design.py` +
  `ingest/update_listen_buttons.py` (flip each), `ingest/landing.html`
  (hub-source line + render), `ddma/tests/test_hub_selection_precedence.py`
  + `ingest/tests/test_hub_selection_precedence.py` (new, 30 tests), this
  spec (summary), `defect-specs/mocks/` (2 Round-2 screenshots, verified by
  viewing: violet Mosaic + blue Manim available on 250-5/6; Beats empty
  state for 250).
- mdIngest (code-only mirror): the 10 code files + 2 test files, byte-identical.

### V1--V7
- V1 (repro, stale env + fixture hub): PASS at resolver + lookup level --
  Cutroom resolver returns the fixture hub in a stale-env subprocess and its
  `read_working_asset` resolves the fixture run-ID file (the
  `has_mosaic_file` primitive); Beats-side `_h2_hub_run_file_exists` finds
  the fixture run file despite stale env; warnings name both paths.
  Fixture-based (no user files touched). Full endpoint chapters await WSL.
- V2 (child env): PASS -- `save_settings` repairs the process env and a
  spawned child inherits the selection (asserted via subprocess output).
  `run_server`/`main()`/`__main__` reconcile at startup so Popen children
  (Cutroom/Beats/mdbook) inherit it.
- V3 (seed fallback): PASS -- no saved selection + valid env resolves env;
  saved-but-nonexistent + valid env falls back to env; truly unconfigured
  keeps each file's old terminal (None / local default).
- V4 (conflict visibility): PASS -- warning text asserts both paths +
  "saved selection wins"; provenance/UI payload asserts effective hub,
  source, and ignored stale env.
- V5 (direct launch): PASS -- Cutroom exercised via real subprocess with
  stale env in the launching env + fixture CWD (the WSL repro shape);
  Beats/archetype via resolver entry points with stale env.
- V6 (regression): PASS -- deepDive 133 + 20 + 22 passed with 8 failures,
  mdIngest 119 + 29 + 7 passed with 8 failures; ALL 8 failures re-proven
  pre-existing on the my-files-stashed tree (cv2-missing QR, 4 node-harness
  DOM, mosaic recovery, 2 narrative node-harness). `check_fanout.py`: "All
  pairs in sync" (after deleting one untracked regenerable stray,
  `mdIngest/ddma/scratch/ep249_equations_v2.json`, per XXXI precedent, and
  clearing test-run `.pytest_cache` dirs in both clones).
- V7 (live WSL, user): PENDING -- pull both, restart 4 servers, keep stale
  `~/.bashrc` untouched: 250-5/250-6 green "Mosaic [check]" + blue "Manim
  available"; Beats 250 chapters load; Cockpit podcast still shows; no
  re-run/rewrite/publish. The WSL run files were confirmed present by the
  user, so violet-after-fix would mean a second root cause -- report, don't
  re-run Mosaic.

### Residue reported (not mine, not staged, not committed)
deepDive tree holds the user's in-progress publish work:
`ddma/projects/episode_250/plan.json`, `plan.meta.json`,
`src/ddma/docs/episodes/250/plan.json`, root `ddma/plan.json` +
`ddma/docs/plan.json` (modified), new
`ddma/projects/episode_250/storyboards/clip_8_storyboard.json`
(untracked). Commits below stage only the 172+173 file list.
