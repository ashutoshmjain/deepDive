# Issue 195 — Longform: remove final music sting

Standing: pull both, report residue; save spec deepDive defect-specs,
summary before push; no mock (audio).
History: read Issues 176,179-193 (176/180/185-188 have no spec files;
Issue 194 withdrawn — sting legitimately in Mosaic, outro stripped).
New requirement: longform also excludes the final sting.

Finding: a clip's Mosaic run ends with a music sting (outro music) that
belongs to the short, not the longform. The merged longform segment
currently carries that trailing sting into the master.

Fix:
1. In segment merge, detect the trailing music sting from plan audio
   segments (last segment music_file / sting after final speech). Compute
   longform_end = sting start / last speech word end, whichever the plan
   proves; never clip speech.
2. Trim BOTH Manim and Mosaic visuals + audio to longform_end in the merged
   segment. Internal stings unchanged. Shorts/Mosaic run/plan unchanged.
3. No trailing sting: segment unchanged. Ambiguous/overlap: report, do not
   guess-cut speech.
4. Re-merge affected segment, Patch/Assemble master; durations/chapters
   update.

Transition: automated cut at sting start / last speech + ~0.35s natural
tail, 100ms audio fade-out to avoid click; visuals cut same frame; next
segment starts immediately. No crossfade into next clip.

Choice: Beats merge area toggle "Strip final sting", default ON, persisted
per clip; shows seconds to trim; changing marks segment stale and Re-merge
applies. OFF keeps full Mosaic length.

Visual transition: bake 500ms video-only fade-out at segment end during
merge; audio not faded except 100ms anti-click. Next segment hard-starts;
Assemble/Patch remain stream-copy.

Verify: segment ends after last spoken word, no final sting, transition to
next clip clean, internal sting still present, footer/duration correct,
fanout/push all.

## Build summary

## Build summary (2026-12-07, Issue 195 landed)

What was built (all in the H2 merge path; shorts/Mosaic runs/plans untouched):
- `ddma/spec_h2_composite_assembler.py`:
  - `clip_strip_toggle` (default ON; explicit False keeps full length) and
    `detect_trailing_sting_trim` (status strip / no_trailing_sting /
    ambiguous_overlap / unproven / off). Cut = min(sting start,
    last speech + 0.35s); overlap or missing proof -> report, never cut.
  - `segment_filter(..., strip_end_s)`: baked 500ms video-only fade-out at
    the cut + 100ms audio anti-click fade (`[aout]`); plain path byte-identical.
  - `build_segment_cmd`: `-t` = stripped target, audio map `[aout]` when
    stripping else unchanged `2:a?`.
  - Fingerprint carries `strip{on,status,end,trim}` so toggle flips and new
    proof invalidate old segments (existing full-length segments read stale,
    Re-merge applies). Sidecar version 1 -> 2; v1 hub sidecars no longer
    verify (cold-clone gate + sidecar-truth gate + strip-equality check).
  - `clip_longform_duration_explained`: merged-segment probe preferred, then
    run probe, then segments fallback. `patch_expected_master_duration`
    helper for the gate.
  - `merge_clip_segment` computes strip from the probed run duration, adopts
    only against the strip target, returns `sting_strip`; readiness reports it.
- `ddma/beats_server.py`: `/api/beats/set_strip_final_sting` (hub-first plan
  write — the loader prefers the hub plan, so the flag is written where it
  is read; 409 under a foreign lease); storyboard `merge_status.sting_strip`;
  `composite_timeline` chapters use segment durations; Patch gate accepts the
  expected delta (old master - old segment + new segment, +/-0.10s) with
  legacy same-duration fallback.
- `ddma/archetype_studio.py`: `_h2_composite_durations` accepts
  run-file-probe + merged-segment sources (segment lengths drive windows).
- `ddma/beats.html`: "Strip final sting (-N.NNs)" checkbox in the merge area
  (default checked; shows trim seconds; ambiguous/overlap states render as an
  explanatory note, toggle hidden when no trailing sting) + `triggerStripToggle`
  with panel refresh. No other player/panel changes.
- Tests: `ddma/tests/test_issue_195_strip_final_sting.py` (21 tests: detection
  incl. exact clip-0 numbers, min-cut, overlap/unproven/off, filter/cmd shape,
  fingerprint flip, chapter preference, gate math). 179-fixture sidecars
  bumped to v2 + strip keys (format bump only; assertions unchanged).
- mdIngest: byte-identical mirror of all 6 files (fanout gate).

Verification (episode 250, all 14 clips carry trailing conclusion stings):
- Detection canary clip 0: run 151.0s, sting at 145.5, last speech 145.29 ->
  cut 145.5, trim 5.5s.
- Re-merged all 14 via the app merge endpoint (clip 12 through the hub
  manims/ fallback): each `merged` with strip 5.50-5.72s, durations
  129.17-166.67s. No Mosaic runs triggered (merge reads run files only).
- Segment content (clip 0): 145.5s, 1920x1080; internal Bluesy sting loud at
  14-19s (mean -14.2dB); speech intact through 145.29; tail fades (video
  brightness 4.0 -> 0.0); audio has no 500ms fade (tail mean -22.2dB,
  speech-level) with 100ms anti-click.
- Toggle round-trip on clip 0: OFF -> needs_merge (stale) + strip=off;
  ON -> merged again. Endpoint persists to the hub plan (loader-consistent).
- Assemble: 14/14, master 2190.247s vs expected 2190.226s (was 2268.552s;
  -78.3s of stings removed). Chapters cursor-exact, all `merged-segment`,
  sum 2190.226s.
- Frames from the master: joint 0->1 shows the 500ms fade then a hard,
  full-bright clip-1 start (footer 1/14, Manim/Mosaic labels correct);
  mid-clip footer correct; final frame (2189.5s) shows clip 13 in fade with
  footer 13/14 — master ends 0.37s after the last spoken word, no sting.
- Master tail audio quiet (mean -26.8dB, max -10.2dB) — no conclusion music.
- Patch clip 1 live: success, master unchanged at 2190.247s (expected-delta
  gate holds for no-change patches).
- Suites: deepDive ddma 231 passed + 6 pre-existing failures (proven identical
  on the unmodified tree via stash: venv, QR, 4 node-harness DOM); the 3
  179-adoption failures my gate first caused were fixed by the v2 fixture
  bump (19/19 now). manims-resolution failure also proven pre-existing.
  deepDive ingest 64 passed + 2 known pre-existing. mdIngest focused suites
  52/52. Fanout: "All pairs in sync." (includes the t_clip-name hotfix and
  hub-first toggle fix, found during rollout and mirrored).
- Deviations: none from the spec. Two rollout-found fixes (both in summary
  scope): strip computation ran before `t_clip` existed in merge scope
  (renamed to `clip`); toggle first wrote the local plan while the loader
  reads hub-first (now writes hub-first, 409 when read-only).
- Not done: 248/249 not re-merged (their next merge strips automatically);
  user live check of the toggle checkbox in Beats Studio pending.

Residue (pre-existing, untouched except intended): hub plan 250 now carries
`strip_final_sting` flags (intended persistence); hub holds 14 stripped
segments + sidecars + new master (existing upload paths). Untouched: local
plan.json files, episode_250 local plan edits, clip storyboards, episode_253/,
src 253/, locked prog.txt, old stash.

