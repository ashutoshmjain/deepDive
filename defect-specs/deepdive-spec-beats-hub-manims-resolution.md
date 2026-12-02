e Code prompt — Issue 175: Beats Studio must resolve Manim from hub manims/ slot

## Standing instructions (do these first, before anything else)

1. **Save this spec into deepDive `defect-specs/` at the start of the job**
   as `defect-specs/deepdive-spec-beats-hub-manims-resolution.md`.
   deepDive only — mdIngest is code-only, no spec files there.
2. **Copy the evidence screenshot from the Windows Screenshots folder into
   deepDive `defect-specs/mocks/` at the start of the job** (deepDive only),
   renaming to `wsl-config-test-round2-beats-250-mosaic-only-no-manim.png`.
   All screenshots always stay in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots` (user never deletes
   screenshots). Original taken 2026-12-02 ~11:17 PST showing Beats Episode
   250 P8 Mosaic master + "No Manim yet"; exact original filename not
   recorded — find by date/time + content, never invent a filename.
3. **Append the build summary to the saved spec BEFORE any commit or push**,
   so the summary travels in the same commit as the code.
4. Pull BOTH clones first (deepDive + mdIngest), verify clean trees at the
   current heads, report residue explicitly. Fix in deepDive, mirror
   code/tests to mdIngest, push BOTH, then pull BOTH to verify.
5. Do not touch episode plans, content, media, hub files, or settings. Do not
   re-run Manim/Mosaic/transcription/publishing. Viewing Beats must not start
   a render.

## Where

WSL configuration testing Round 2. Beats Studio Episode 250 on WSL after
Issues 172/173 fix (deepDive `44e6dfbe`). Beats loads: 14 clips, P0–P8
Published, P8 Mosaic master plays — Issue 173 empty state resolved.

## Finding

User report: Beats loaded but showing only Mosaic, no Manim side. P8 Manim
panel says "No Manim yet", configurator shows deterministic ANCHOR default,
Design this clip offered — though 250-8 Manim came out well on Windows.

Verified WSL diagnostic:
- Hub `manims/250-0.mp4` … `250-8.mp4` all exist (4.5–7.9M).
- No hub `episodes/250/*manim*` or `*infographic*`; no local
  `ddma/clips/*manim*|*infographic*`.
- Local storyboards only clips 0–7; no clip_8 storyboard on WSL.
- Code at `44e6dfbe`: Manim artifact check (`archetype_studio.py`
  `_h2_manim_artifact_exists`, `beats_server.py` verify/readiness paths)
  looks only at local `ddma/clips/{ep}-{n}-manim|infographic.mp4` and hub
  `episodes/{ep}/{ep}-{n}-manim|infographic.mp4`. Storyboard/design check
  looks only at local repo `ddma/projects/episode_{ep}/storyboards/`.
  The hub `manims/{ep}-{n}.mp4` slot is never checked.

## Fix

1. **Resolve Manim artifact from hub `manims/{ep}-{n}.mp4`** in every Beats
   readiness/has_manim/has_beats/storyboard-panel path, alongside existing
   local/hub-episodes candidates. Existing hub Manim must show as Manim
   present/playable, never "No Manim yet".
2. **Configurator honesty:** when a hub Manim render exists but no local
   storyboard/design is present (250-8 on WSL), show the existing Manim and
   state design not available locally; do not present deterministic default
   as if no Manim exists, and do not offer Design as the only path.
3. **No render on view.** Resolution is read-only; Design/Re-render remain
   explicit user actions.
4. Preserve Issue 171 direction (Cutroom Manim is Beats-provenance only),
   Issues 172/173 hub-selection precedence, and Mosaic master playback.

## Verify

- V1 Fixture: hub `manims/{ep}-{n}.mp4` only (no local/hub-episodes Manim)
  -> has_manim/has_beats true, Manim panel shows existing render.
- V2 Fixture: hub Manim + no storyboard -> existing Manim shown, design
  unavailable stated, no deterministic-default-as-no-Manim, no render spawned.
- V3 Fixture: storyboard + hub Manim -> stored design shown as before.
- V4 Suites pass both clones; fan-out all pairs in sync.
- V5 Live WSL (user): pull both, restart, Beats Episode 250 P0–P8 Manim side
  present from hub manims; P8 no longer "No Manim yet"; no Design/Re-render
  clicked, no render started by viewing.

## Out of scope

- Editing `~/.bashrc` or any shell rc file.
- rclone/cron sync changes (suspended by user decision; manual one-way sync).
- Issues 168–171 (separate combined spec) and any Mosaic/Manim/publishing
  behavior change.

## Summary I -- Beats resolves Manim from hub manims/ (2026-12-02, build; WSL live V5 pending user)

### Root cause (confirmed in code at 44e6dfbe)
The hub `manims/{ep}-{n}.mp4` slot -- the reel the Manim compile syncs via
`ddma.py` (`hub_reel_folder = "manims"`, same bytes as local
`clips/{ep}-{n}-manim.mp4`) -- was checked by NO Beats read path. Every
Manim lookup covered only local `clips/` + hub `episodes/`, both empty on
the WSL clone, so 250-8 (whose render came out well on Windows and was
synced to `manims/250-8.mp4`) reported "No Manim yet". Not a sync gap, no
re-render needed.

### Fix (read-only; Design/Re-render remain explicit user actions)
- `archetype._h2_manim_artifact_exists`: hub `manims/{ep}-{c}.mp4` candidate
  added (drives `has_beats` + chapter openability).
- `beats.find_manim_clip_media`: hub manims group added last (panel playback;
  never before local/hub-episodes).
- `assembler.resolve_manim_infographic_for_merge`: hub manims candidate
  added last (same `-manim.mp4` bytes, consistent with the existing
  -manim fallback semantics; merge on the second machine now assembles
  instead of reporting missing Manim).
- `beats` storyboard endpoint: no longer 404s when the render exists without
  a local design -- returns 200 with `storyboard: null` + `has_storyboard:
  false` + artifact mtime + merge status, so the panel can show the existing
  render. (Only other caller, the strip refresh, already null-guards
  `merge_status` and now additionally sees correct merge states.)
- `beats` design_prompt: new `has_manim_artifact` + `manim_artifact_name`
  (via the same panel lookup).
- `beats.html` Manim panel: a missing/failed storyboard fetch no longer
  clobbers index-level `hasManim`; new `designMissing` state shows the
  existing render (title + preview video + merge state) with the note
  "Manim render on hub -- design not available locally (no storyboard)"
  instead of "No Manim yet"; no deterministic stages/focus invented.
- `beats.html` configurator: when a hub render exists but no local
  storyboard/design, a banner states the render file and that the
  Kind/fields are a fresh-design starting point, not the current render.
  Re-render still requires a stored design; Design stays available.
- `_h2_verify_manim_video_landed` deliberately UNCHANGED: it verifies a
  fresh render's outputs, and counting a pre-existing hub file would weaken
  that check.
- Preserved: 171 (Cutroom Manim is Beats-provenance only -- nothing here
  changes what Cutroom writes or reads), 172/173 hub-selection precedence
  (all new lookups go through the same `_hub_path`/selection-first
  resolvers), Mosaic master playback.

### Files changed
- deepDive: `ddma/beats_server.py`, `ddma/archetype_studio.py`,
  `ddma/spec_h2_composite_assembler.py`, `ddma/beats.html`,
  `ddma/tests/test_hub_manims_resolution.py` (new, 7 tests),
  `ddma/tests/test_spec_h2_composite_assembler.py` (hub isolation for the
  partial-coverage fixture -- see below), this spec, `defect-specs/mocks/`
  (Round-2 screenshot, verified by viewing: P8 Mosaic master + "No Manim
  yet" + deterministic ANCHOR configurator).
- mdIngest (code-only mirror, byte-identical): the 4 code files + 2 test
  files. No spec/mocks.

### V1--V4 (fixtures, all pass)
- V1 (manims-only hub): archetype sees the render despite stale env (Issue
  172/173 precedence holds); panel lookup serves `manims/250-8.mp4`; merge
  resolver returns it; local render still wins when present.
- V2 (hub Manim, no storyboard): artifact lookup succeeds while the
  storyboard file is absent (the exact client inputs for the designMissing
  state); all lookups leave hub+repo mtimes untouched (no render on view).
- V3 (storyboard + hub Manim): stored design path unchanged (anchor kind
  round-trips from the fixture storyboard).
- V4 (suites + fanout): deepDive 146 + 17 passed, mdIngest 38 + key suites
  passed; remaining failures are the 8 known pre-existing (cv2-missing QR,
  4 node-harness DOM, mosaic recovery, 2 narrative node-harness -- all
  re-proven on the stashed tree). One adjacent test needed a fixture
  correction, not a behavior change: the partial-coverage test builds a
  fixture project but leaked the dev machine's real hub (which legitimately
  holds `manims/250-1.mp4` now); it now isolates the hub resolver alongside
  the existing SCRIPT_DIR isolation, with assertions untouched.
  `check_fanout.py`: "All pairs in sync".
- V5 (live WSL, user): PENDING -- pull both, restart, Beats 250 P0-P8
  Manim side present from hub manims; P8 no longer "No Manim yet"; merge
  may now proceed locally for 250-8; no Design/Re-render clicked, no render
  started by viewing.

### Residue reported (not mine, not staged, not committed)
Same user in-progress publish work as at job start (episode_250 plan/meta/
src-plan/root plans modified, clip_8 storyboard untracked). Commits stage
only the Issue 175 file list.
