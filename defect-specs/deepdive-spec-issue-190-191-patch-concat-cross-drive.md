# Issues 190–191 — Patch: segment concat, cross-drive safe

Standing instructions:
0. Pull BOTH deepDive and mdIngest first; report heads and dirty residue. Never stash/delete residue.
1. Save this spec into deepDive `defect-specs/` at start. mdIngest code-only, no spec.
2. Append build summary to spec BEFORE commit/push.
3. Copy mock `issue-190-patch-slower-than-assemble-master.png` into deepDive `defect-specs/mocks/` at start. Screenshot original: check last three in `C:\Users\ashut\OneDrive\Pictures\Screenshots`, identify by content/time (~2026-12-06 13:28 PST, Beats Ep250 Patching 56s).

## History lesson — last 3 days, agy on WSL (read before coding)
You are returning after 3 days. Read the landed specs + appended build summaries in deepDive `defect-specs/` for Issues 176, 179–189, especially:
- Issue 176 hub-first: dd_hub is truth, cache derived, viewing read-only, lease/takeover. Landed deepDive cb561639 / mdIngest baa76665.
- Issues 179/180: WSL Beats Manim provenance + Workspace links closed.
- Issue 181: post-push verification script, verify 5/5.
- Issue 182: automated two-way dd_hub rclone bisync, 30s lease + 10m sync.
- Issue 183: P10 segment hub divergence; D2 re-merge on WSL worked. Elaborate fix deferred unless true recurrence.
- Issues 184–187: clip 250-12 on WSL exposed vault-bypass prompt/credentials and bare-python typer/Manim failures. Fixes: hub vault first via load_settings(), resolve_python() venv probing. Landed deepDive bc2e1c1a / mdIngest a89a580.
- Issue 188: dirty tracked plan churn blocks pull. OPEN—DEFERRED; report residue, never stash/delete.
- Issue 189: rclone dry-run destroyed bisync listings; isolated dry-run workdir + guarded auto-resync. Landed deepDive 43d2d144 / mdIngest ef87c4a; Windows pulled both.
- Result: clip 12 WSL→hub→Windows validated, clip 13 perfect on Windows, Episode 250 concluded, 37:48 master assembled <30s. Some Manims/transitions still to redo before release candidate.
Rules that still bind: pull all/push all, fix deepDive + mirror code mdIngest, specs/mocks deepDive only, hub vault settings authority, identify video by footer bar, progress % on real-time buttons, never trigger Mosaic/transcription/publish except user manual action.

## Where
Beats Studio Patch path, Windows. Issue 190 screenshot + Issue 191 error:
`[WinError 17] ... C:\...\ddma\scratch\250-patch\250-longform-master-new.mp4 -> G:\My Drive\dd_hub\video\podcast_250.mp4`

## Finding
1. Assemble Master stream-copy concats ready segments, <30s for 37:48.
2. Patch re-encodes master head+tail before splice; Part 0 tail is nearly whole movie, minutes.
3. Final move uses rename/replace across C:→G:, impossible on Windows.

## Fix
1. Patch = replace the one merged segment in ordered segment list + same stream-copy concat Assemble uses. No head/tail re-encode.
2. Write/copy result to temp file in destination directory on G:, verify duration/size, then atomic replace within G:. Clean temp on failure; old master intact on failure.
3. Audit Patch/Assemble/Push moves for same cross-drive rename pattern; fix shared helper if present.
4. Keep progress % on Patch button; honest label.

## Verify
V1 Patch Ep250 Part 0 completes in Assemble-class time, not minutes.
V2 Patched master duration ~37:48, plays start/transition/end, footer identifies clips.
V3 Destination `G:\My Drive\dd_hub\video\podcast_250.mp4` updated; no WinError 17.
V4 Failure path leaves old master intact.
V5 Fan-out code/tests both repos; specs/mocks deepDive only; push all, report residue.

## Build summary

Fix (all in `ddma/beats_server.py::_h2_patch_clip`, + honest labels in
`ddma/beats.html`, mirrored code-only to mdIngest):
- Patch no longer re-encodes head/tail. It puts the freshly merged clip
  segment in place of that clip in the ordered per-clip segment list (ALL
  plan clips, hidden included -- Patch preserves the master, never drops
  content the way Assemble's hide-skip does) and rebuilds the master with
  the same stream-copy concat Assemble Master uses. Refuses with the
  missing-part list when any non-patched clip has no merged segment
  (mirrors Assemble's refuse philosophy; cannot conjure bytes).
- Cross-drive safe (Issue 191): the new master is written to a temp file
  `podcast_{ep}.mp4.part.mp4` IN THE DESTINATION directory (same drive as
  the master), verified (size + duration gate +/-0.10s vs old master),
  then atomically replaced within that directory. On ANY failure path the
  temp is cleaned and the old master is intact; the legacy path (concat to
  local scratch + `replace` C:->G:) is gone, so WinError 17 is impossible.
- Audit: every other `os.replace` in the tree is same-directory
  (beats outcome shadow, hub lease, engines' `.tmp.mp4`, run_curator
  safe_save/shadows/hub download, `render_longform_parallel` dst+".tmp").
  No shared helper exists (each site does its own same-dir tmp+replace);
  nothing else to fix.
- Labels honest: button "Patch (~30s)", title/toast "(~30s, concat — no
  re-encode)"; the live elapsed-seconds timer on the button stays as the
  progress feedback (the endpoint is synchronous; no new job system).

Verify (all PASS):
- V1 PASS: live Patch Ep250 Part 0 through the real code path in 20.5s
  (was minutes), Assemble-class time.
- V2 PASS: patched master duration 2268.552s, identical to pre-patch
  (37:48); frame spot-checks by footer bar -- t=10s Part 0 (no center
  number, intro) with new "WHAT EXACTLY IS INFINITY?" ANCHOR content +
  "deepDive podcast · Ep 250" Manim footer; t=160s clip "1/14"
  (Manim/Mosaic panes, strip, footer); t=2260s clip "13/14"
  ("Boundless Horizon, Concluding", LINKS QR). Start/transition/end play.
- V3 PASS: `G:\My Drive\dd_hub\video\podcast_250.mp4` updated in place
  (132,205,170 -> 133,471,973 bytes, Part 0 re-merged); no WinError 17;
  no stray temps in the destination dir.
- V4 PASS (fixture tests): simulated merge failure and missing-segment
  refusal both leave the old master byte-identical with no temp leftovers.
- V5: new `ddma/tests/test_patch_concat_cross_drive.py` (3 tests) green in
  both repos; touched-area suites green in both repos (phase0 8, phase1 5,
  phase3 10, assembler merge/assemble incl. V1/V4, preview_hide 9,
  longform 19); node --check on the page: ALL OK. The only failures
  anywhere are the 4 known pre-existing assembler failures (stashed-proven
  at the hub-first head: node harness + configurator DOM env issues,
  untouched by this build). Fanout all in sync.

Residue left untouched: modified plan files (`ddma/plan.json`,
`ddma/docs/plan.json`, `projects/episode_250/plan.json` + `plan.meta.json`,
`src/ddma/docs/episodes/250/plan.json`), untracked clip_8/9/10/11/13
storyboards + `scripts/prog.txt` (locked by a dead process handle), the
user's `_quaternion_conjugate_research_extractor` draft, and the legacy
`ddma/scratch/250-patch/250-longform-master-new.mp4` from the user's earlier
failed Patch run (evidence of the old path, not this build's output).
