# Spec H2 XXVII — Per-clip Manim+Mosaic merge on Manim arrival + "Assemble Master" replaces "Design artifacts" (Issue 160)

**Standing instructions (do these first, before any code):**
1. Save this spec file into deepDive `defect-specs/` at the start of the job (mdIngest is code-only, no spec files there).
2. Append the build summary to the relevant spec (`defect-specs/deepdive-spec-h2-composite-assembler.md`, next summary number) BEFORE any commit or push, so the summary travels in the same commit as the code.

**Repo discipline:** Pull BOTH deepDive and mdIngest first. Fix in deepDive. Mirror code across to mdIngest. Push both. Never fix in mdIngest directly on Windows. Plan/data files live only in deepDive; mdIngest is CODE-ONLY. One clone at a time; pull before starting; commit + push when done; GitHub is the backup. Report any residue (unintended modifications, stashes, untracked files) explicitly, never silently left.

**Build prompt header for the agent:** Read this spec at `~/github/` (the user will copy it there). The repo heads at the time of writing are deepDive `3536a295` / mdIngest `8d25bce7` (Issue 159 landed). Pull all first, then work from those heads.

---

## 0. The problem — "Design artifacts" is a trap

The "Design artifacts" button (Beats Studio, episode-wide) fans out one Manim design call per clip, processed **sequentially** by `_h2_run_design_group`, each with a **45-minute deadline**, and there is **no Cancel button in the UI** (the backend has a `cancelled` flag but no UI affordance to set it). A mistaken press starts a long batch that cannot be stopped. It also auto-designs any clip the user has not designed yet (`force_regen=True` for clips with no stored design), which is not what he wants when he designs Manim per-clip himself.

The user's ruling (2026-11-29): it is a trap. Replace it with a flow where the work happens **per clip, as Manim arrives**, and the episode-level action is a **fast stitch**, not a long batch.

## 1. The new flow

```
Per clip:
  publish Mosaic in Cutroom (run lands, mosaic_run_id recorded)
      → design Manim in Beats Studio ("Design this clip" / configurator Re-render)
      → "Manim ready"
      → MERGING (Manim artifact + Mosaic run by run_id → 1920×1080 composite segment)
      → segment ready — the player shows the clip's final longform segment

Episode:
  "Assemble Master" (replaces "Design artifacts")
      → stitches the already-merged per-clip segments, in clip order
      → the 1920×1080 master in the episode's longform slot
      → then the existing push endpoint + gate (unchanged) push it to dd_hub
```

The work is incremental and visible: after each clip's Manim arrives, that clip's longform segment exists and can be watched. There is no long batch anywhere. "Assemble Master" is a fast concat of already-built segments.

## 2. Part A — Per-clip merge on Manim arrival

### A1. Trigger
When a clip's Manim design+render completes (the point where the status today says "Manim ready"), the **next status is "merging"**. The merge runs automatically — no extra button, no extra click. It is part of the Manim completion path (the same path that today only reports "Manim ready").

### A2. What the merge does
Build that clip's 1920×1080 composite segment from the two pane contents, reusing the existing, proven assembler machinery — do not invent a new builder:
- `resolve_segment_inputs(ep, clip_num, run_id, manim_artifact_path, dd_hub_root, chrome_path, strip_path)` to resolve and guard the inputs.
- `build_segment_cmd(ep, clip_num, inputs, duration_s, out_path, total_clips=...)` to produce the ffmpeg command (the fixed filter graph: chrome base, Manim 740×740 left at (220,230), Mosaic run scaled exact 1080→740 right at (960,230), host strip, karaoke captions `caps_{n}.ass` burned in, footer center "N/total" — blank on clip 0, the intro — audio from the run artifact unchanged, duration from the run file via ffprobe).
- Run the ffmpeg command, then the segment is the clip's longform segment.

The segment file lives where the existing retrigger/segment path puts per-clip composite segments (the same location the `composite_retrigger` manim path re-stitches into). Do not invent a new location. If the current code has no single canonical per-clip segment path, define one in the assembler module and use it in both the merge and the retrigger path, and name it in the build summary.

### A3. Guards (Spec H2 §2 — unchanged, enforced here too)
- The Mosaic side is resolved through the plan's `mosaic_run_id` and the hub's canonical copy — never the job store (stale), never a generically-named body file, never a fresh Mosaic run without the user's word.
- If `run_id` is missing: refuse (never substitute the compiled clip). If the Manim artifact is missing: the clip is not-ready (never invent a left pane, never Mosaic-only). If the run file is missing: reported exception (re-download by run ID, never substitute).
- Segments are ground zero: the clip's `segments` list decides content/timing. Duration comes from the Mosaic run file via ffprobe. Never read the plan's `start`/`end`/`duration`/`audio_duration`/`rendered_duration` fields for timing.
- Run freshness: compare the run's recorded segments hash against the clip's current segments. A mismatch is a reported exception (stale run, needs a manual Mosaic retrigger) — never silently use the old run.
- **No intro/outro cards or stings in the longform.** The segment is built from the raw Mosaic run + Manim, not from the compiled vertical short — so the short's title/outro cards are not in it. The longform is continuous.

### A4. What the user sees
After the merge, the player shows the clip's final longform segment. The existing per-clip fallback (`applyPlaybackSource()` → `/api/beats/clip_media?ep=&clip_num=`) must serve the merged segment for that clip, so "Play Clip" plays the 1920×1080 composite (Manim left, Mosaic right, strip, captions, footer) — not the Mosaic short and not the Manim alone. The clip's status in the Manim panel reads "merged" (or the equivalent) once the segment exists, and the segment's duration is shown.

### A5. Missing Mosaic run
If the clip has no Mosaic run yet when its Manim arrives, the merge cannot run. The status reports **"waiting for Mosaic run"** (not an error, not a failure) and the clip shows that it is waiting on the Mosaic side. When the Mosaic run later lands (published/run in Cutroom), the merge runs automatically at that point — the run landing is the second trigger. The merge runs whenever a clip has BOTH a Manim artifact AND a Mosaic run, triggered by whichever arrives last.

### A6. Re-render keeps the segment in sync
When Manim is re-rendered for a clip (configurator Re-render, "Design this clip" again, or the Manim retrigger), the merge re-runs automatically so the segment is rebuilt from the new Manim + the same run. Duration and the hard-coded frame are unchanged (the retrigger lock). The segment is written to a temp file and renamed on success, so an interrupted merge never leaves a corrupt segment in place.

### A7. Progress — percentage on the initiating button, async background
The merge is a fast per-clip ffmpeg build (seconds to a couple of minutes). It must show live progress per the standing rule — **the percentage completion is shown ON the initiating button itself** (user, 2026-11-29: "as a rule all long running tasks must have a percentage completion on the initiating button"). The button that started the Manim ("Design this clip" / configurator Re-render) keeps showing the percentage through both phases — the Manim design/render percentage, then the merge percentage — until the segment is ready. Not just a "started" toast and a "complete" toast, and not a progress indicator somewhere else on the page: the number is on the button that started the work. **The merge runs as a server-side async background job** (user, 2026-11-29: "all such tasks that invoke % completion must run in an async background so that screen is never locked on user .. task must complete even if the user navigated away"). The screen is never locked: the user can navigate away (another tab, another app, close Beats Studio) and the merge keeps running on the server and completes. The status is reattachable — when the user returns to Beats Studio, the clip's status shows the merge outcome (segment ready, or the error). A server restart mid-merge must not corrupt the segment (temp + rename, A6).

## 3. Part B — "Assemble Master" replaces "Design artifacts"

### B1. The button
Replace the "Design artifacts" button (`#btn-design-artifacts`, `designArtifacts('episode')`) in Beats Studio with an **"Assemble Master"** button in the same header position. Same styling family as the other header buttons. The button's title/tooltip says what it does: stitch the merged per-clip segments into the longform master.

### B2. What it does
Stitch the already-merged per-clip segments, in clip order, into the 1920×1080 master in the episode's longform slot:
- Read the episode plan's clips in order.
- For each clip, take its merged segment (Part A output).
- Write the concat list (`write_concat_list` — one `file '<segment>'` per line, in clip order) and concat with ffmpeg (`-c copy`) into the master.
- The master lands in the episode's longform slot — the same location `find_master_video(ep)` resolves (hub-first from `dd_hub/video/`), so "Play Full", the push endpoint, and Patch all pick it up unchanged.
- This is a **fast stitch**, not a long batch. It shows live progress — **the percentage completion is shown ON the "Assemble Master" button itself** (user, 2026-11-29: "as a rule all long running tasks must have a percentage completion on the initiating button"). Not just a "started" toast and a "complete" toast, and not a progress indicator somewhere else on the page: the number is on the button that started the work. It completes in seconds-to-minutes, not 45 minutes per clip. **It runs as a server-side async background job** (user, 2026-11-29: "all such tasks that invoke % completion must run in an async background so that screen is never locked on user .. task must complete even if the user navigated away"). The screen is never locked: the user can navigate away and the stitch keeps running on the server and completes. The status is reattachable — when the user returns to Beats Studio, the button/status shows the outcome (master ready, or the refusal list).

### B3. Refuse, never silently partial
If any clip has no merged segment yet, **refuse with a clear list** of which clips are not merged and why (no Manim yet / no Mosaic run yet / merge failed). Never stitch a partial master silently. The user merges the missing clips (design Manim / run Mosaic) and retries Assemble Master. The refusal message names the clips and the reason for each.

### B4. After Assemble Master
The master is re-gated (Spec H §9) before any push, per the existing rule. Assemble Master writes the master; it does not push it. The existing "Push movie to dd_hub" button + gate are unchanged. A later per-clip re-merge (A6) marks the master stale (the existing `reassemble_note` / stale-master reporting) until Assemble Master is run again.

## 4. Part C — Remove the "Design artifacts" batch

- Delete the "Design artifacts" button from `beats.html` and its `designArtifacts('episode')` episode-wide path.
- Remove (or gate off) the episode-wide fan-out in `/api/beats/design_artifacts` — the endpoint must no longer accept an episode-wide batch (no `clip_num` → no batch). The per-clip path (`clip_num` present, "Design this clip" / configurator) remains and is the only way Manim gets designed.
- Remove the `H2_DESIGN_GROUPS` episode-wide group machinery if it becomes dead code (the per-clip job path does not need the group). If any of it is still used by the per-clip path, keep only what the per-clip path uses and delete the rest. Do not leave a dead episode-wide batch path that can be triggered by accident.
- The Manim retrigger (`compositeRetrigger('manim')`) stays as-is (it re-renders the Manim pane and re-stitches that clip's segment — which is now the same as the Part A merge; unify the two so they share the merge implementation, do not keep two segment-build paths).

## 5. Part D — What stays unchanged

- The per-clip Manim design path: "Design this clip" (status area) + the configurator (Kind / Equation / Diagram / Anchor / LINKS / Directive / Effective prompt) + Re-render. No change to how a Manim design is chosen or rendered.
- The Mosaic side: Mosaic runs happen in Cutroom only. Nothing here starts a Mosaic run.
- The composite frame (Spec H2 §1): 1920×1080, Manim 740×740 left at (220,230), Mosaic 740×740 right at (960,230), host strip top, karaoke captions, footer (Manim left / N/total center / Mosaic right, delimiter above, no invented copy), clip 0 shows no center text. Hard-coded style elements — changing them is a recode, never a retrigger.
- The push endpoint + gate (Spec H §8/§9): unchanged. Assemble Master writes the master; push/gate are separate.
- The player: with a master it plays the master; "Play Clip" seeks to the chapter span; with no master it falls back to per-clip media (which now serves the merged segment, A4).
- Patch: unchanged (it rebuilds one clip's composite segment and splices it into the master). After Part A, a Patch for a clip whose segment was just merged is the same operation as a re-merge + re-stitch; keep Patch as the master-splice path and the merge as the segment-build path.

## 6. Verification

- **V1 (per-clip merge on Manim arrival):** Pick a clip that already has a Mosaic run (e.g. 250 clip 5, "Terminal Boundary", which has a DIAGRAM design and a published Mosaic run). Design/re-render its Manim. The status goes "Manim ready" → "merging" → segment ready. The player plays that clip's 1920×1080 composite: Manim left, Mosaic right, host strip, karaoke captions, footer with "5/14" center. The segment file exists at the canonical per-clip segment location. Verify the segment's duration matches the Mosaic run file (ffprobe) and the audio is the run's audio.
- **V2 (waiting for Mosaic run):** Pick a clip with a Manim design but no Mosaic run yet (or simulate by using a clip whose run is absent). Design its Manim. The status reports "waiting for Mosaic run" (not an error). Then land a Mosaic run for that clip; the merge runs automatically and the segment appears.
- **V3 (re-render re-merges):** Re-render Manim for a clip that already has a merged segment (change the diagram text or the equation). The merge re-runs automatically and the player shows the new segment (new Manim, same Mosaic run, same duration). The old segment is replaced atomically (temp + rename) — no corrupt intermediate.
- **V4 (Assemble Master):** With all clips of an episode merged, run "Assemble Master". The master is produced in the episode's longform slot: correct clip order, correct total duration (sum of the run durations), 1920×1080, no intro/outro cards, no stings. "Play Full" becomes enabled and plays the master. Then remove (or un-merge) one clip's segment and run "Assemble Master" again — it refuses with a clear list naming the missing clip and the reason, and no partial master is written.
- **V5 ("Design artifacts" is gone):** The "Design artifacts" button is absent from Beats Studio. There is no episode-wide batch design path remaining (no endpoint accepts an episode-wide design fan-out). The per-clip "Design this clip" + configurator Re-render still work.
- **V6 (no regressions):** The existing suites pass in both clones (`ddma/tests/test_manim_fresh_design_directive.py`, `ingest/tests/test_narrative_streamline.py`, `ddma/tests/test_manim_fresh_tex.py`, plus the assembler tests). `scripts/check_fanout.py` reports "All pairs in sync." `git status` shows only code, test, and spec changes. No content file touched. No new untracked files.
- **V7 (user live check on Windows):** After pulling, the user designs Manim for a 250 clip with a Mosaic run, watches the status go "merging" and the player show the clip's final longform segment, then runs "Assemble Master" for the clips merged so far and confirms the master plays. (The full 250 master needs all 14 clips merged first — clips 6–13 still need Mosaic runs and Manim designs — so V7 is a partial-master check on the clips merged so far, plus the refuse path for the unmerged ones.)

## 7. Notes for the builder

- Reuse, do not re-invent: `resolve_segment_inputs` + `build_segment_cmd` + `write_concat_list` already exist in `spec_h2_composite_assembler.py` and are proven (the 249 V2 master was built with them). The merge (Part A) is a thin trigger + call into that machinery. Assemble Master (Part B) is a thin stitch over the already-built segments.
- The trigger point for the merge is the Manim completion path — find where "Manim ready" is reported today (the design/render completion) and hook the merge there, so it runs for every Manim completion (Design this clip, configurator Re-render, Manim retrigger) without duplicating the trigger.
- The per-clip segment location must be a single canonical path used by the merge, the retrigger re-stitch, the player fallback, and Assemble Master. Name it in the build summary.
- If the "waiting for Mosaic run" auto-merge on run landing (A5) is hard to trigger cleanly, the acceptable fallback is: the merge runs when the user next opens/designs that clip in Beats Studio (the status shows "waiting for Mosaic run" and a "Merge now" affordance appears once the run exists). Do not silently skip the merge. State which trigger was implemented in the build summary.
- Keep the change code-only. No storyboard/plan/metadata/media files are written by this job except the per-clip composite segment and the master themselves (those are the deliverables, not scratch). Verification renders go to a temp dir outside the repo and are deleted.
