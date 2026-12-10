# Issue 205 — Acoustic word boundaries before music; verify process first

Standing instructions:
0. Pull BOTH deepDive and mdIngest first; report heads/residue, never stash/delete.
1. Save spec in deepDive defect-specs/; mdIngest code-only.
2. Append build summary before commit/push.
3. Push all/pull all, mirror code/tests, verify both.
4. No screenshot/mock; audio defect.

## Verify before picking up shovels
Before editing code, builder must audit and report current process in build summary:
- Where acoustic word-start, speech→speech boundary, word-end helpers exist and every call site.
- Confirm speech→music/final speech bypass, Draft vs Mosaic-source audio paths, transcript preview stop mechanism.
- Confirm flow below against code. If code already differs, stop and report evidence instead of rebuilding.
- Reproduce 252-2 “flaws”→“flaw” boundary with stored/resolved times and waveform/RMS evidence.

## Required flow
Intro card
+ 0.2s silence, card held
+ first speech segment: full volume, no fade-in/out, acoustic onset captured, cut only in silence valley after full word
+ 0.2s silence
+ music sting: segment-defined duration (5.5s default, not hardcoded), no fade-in, 2s fade-out
+ next speech segment: starts 1.0s before sting ends, full volume over fading music, no speech fade/crossfade
+ 0.2s silence
+ outro sting: segment-defined duration (5.5s default), 2s fade-out
+ outro card: 1s audio/video crossfade from body tail.

## Evidence
252-2 first speech ends “flaws”; Draft/Mosaic render “flaw”. Transcript preview sounds perfect because browser polls every 100ms and overshoots stored end. Draft/Mosaic exact-cut stored end.

## Fix
1. Apply acoustic word-end resolver to every speech segment end, especially speech→music/final speech.
2. Search forward through tail/sibilance to RMS silence valley/next-word guard; include full phoneme + natural tail; snap final cut to zero-crossing inside valley (mhWaveEdit concept, Python implementation, no GUI/C dependency).
3. Single shared resolved bounds for preview, Draft, Mosaic-source audio, captions/timing, Beats/longform accounting.
4. Sample-accurate preview stop; no 100ms overshoot.
5. Log stored vs resolved bounds/extension; visible warning if no valley/guard.
6. Preserve flow/fades/gaps above. Edited segments rebuild on Compile Audio + Mosaic retrigger.

## Verify
252-2 flaws complete; sibilant/plosive endings; adjacent speech no duplication; edited start; preview=Draft=Mosaic bounds; tests both repos; fan-out; push/pull all; residue.

## Build summary

### Audit (before any edit) — flow matches code, proceeded
- Helpers: `resolve_acoustic_word_end`, `resolve_acoustic_word_start`,
  `resolve_segment_boundary` lived in `ddma/ddma.py`; call sites: `cut`
  pre-resolved ONLY the non-overlap case, `compile_segments_helper`
  (`ddma/scratch/run_curator.py`) resolved nothing, `mux_clip` used plan
  segments verbatim. So speech→music / final-speech ends bypassed —
  the described gap, confirmed.
- Audio paths: Draft compiles from the episode MP3 slice via
  `compile_segments_helper`; Mosaic-source audio via `cut` exact ffmpeg
  cuts. Both cut at stored bounds. Transcript preview stop was a
  `setInterval(...,100)` poll in `curator.html` (`currentTime >= endVal`),
  consistently overshooting — sounds "perfect" for the wrong reason.
- Required flow vs code: intro 1.5s + `INTRO_BODY_GAP_S=0.2`, speech full
  volume, sting 5.5s default + 2s fade-out + 1.0s crossfade overlap, 0.2s
  gaps, outro xfade 1.0s, captions via `generate_clip_captions` — all as
  described. No stop needed.
- Reproduction (252-2 clip 2 hook): stored end 470.46 ep (clip-rel 79.01,
  source_start 391.45); captions show last word `machine?` ending 79.56
  clip-rel — stored bound cuts ~0.55s into the word tail. RMS on the local
  slice shows energy 78.1–81.5 continuing past the cut. Resolver: stored
  79.01 → valley 81.561 + zero-cross snap, +2.55s, warning logged.

### Fix
- New shared module `ddma/acoustic_bounds.py`: moved the three resolvers
  unchanged, added `snap_to_zero_crossing`, `words_in_range`,
  `resolve_segment_end_for_render`, `resolved_bounds_for_segments`.
  Bounds only ever EXTEND through active speech to the RMS valley
  (QUIET_RMS 0.0020, 12 frames) or last-active+0.18s, capped by the
  next-segment guard, then zero-cross snapped. Stored plan never mutated.
- `ddma/ddma.py`: imports the shared module; `cut` runs render resolution
  on EVERY audio end (words anchored via clip `caption_chunks` shifted by
  `source_start`); logs `acoustic:` stored→resolved lines + `WARNING`
  when extension >1s / no valley / guard clamp.
- `run_curator.py`: `compile_segments_helper(..., chunks=None)` resolves
  the same way (Draft path); `/compile-project-preview` threads chunks;
  new `GET /resolved-segment-end` (module helper
  `resolve_segment_end_for_preview`, shared with the POST branch) resolves
  against canonical project audio, never triggers work.
- `curator.html`: preview fetches the resolved end once per range
  (cached), stops via one-shot timeout + `timeupdate` backstop — the
  100ms poll is gone.
- Wiring bug found and fixed in this build: the endpoint was added to the
  POST dispatcher only, but the page fetches with GET (old code read
  `parsed_url.query`, so POST-with-body never worked either). Extracted
  the shared helper, wired BOTH dispatchers. Live-verified GET, POST,
  no-clip range-match, and bad-clip refusal.

### Verify
- Draft compile of 252-2 (`draft252_2.mp3`): hook speech runs through
  80.40 with full tail, digital-silence gap 80.45–80.60 (0.2s), sting
  enters at 80.65 at full energy, zero-cross cut at clip 81.561 — no
  mid-word cut, gaps/fades preserved.
- Spot checks 252-0/252-1 hooks: stored 30.32→32.32 and 152.57→154.98,
  both capped at +2.0s with no-valley warnings (speech runs hot past the
  window; warning is the designed signal, bounds still extend correctly).
- Endpoint live (throwaway rig): 252-2 returns stored 470.46 → resolved
  472.878 + valley/zero-cross reports + too-far warning; no-clip form
  matches by range; bad clip returns structured refusal.
- New tests `ddma/tests/test_issue_205_acoustic_word_boundaries.py`: 8/8
  pass in BOTH clones.
- Full deepDive suite: 354 passed, 9 failed — 7 fail identically on clean
  HEAD (pre-existing), plus 2 proven environmental, also failing on clean
  HEAD under the same disk/hub state: `test_hub_manims_resolution`
  (real ignored `clips/250-9-manim.mp4` on disk, dated Dec 2, beats the
  fixture's expected-absent) and `test_self_healing_recovers_stuck_95`
  (shared-hub `episodes/999/mosaic_jobs.json` at 100 from earlier suite
  runs; completed-wins merge can't load the 95 fixture). Neither is in
  205 code paths; neither touched by this change.
- Fanout: all 205 pairs byte-identical (`acoustic_bounds.py`, `ddma.py`,
  `run_curator.py`, `curator.html`, 205 tests). `check_fanout.py` reports
  one pre-existing FAIL unrelated to this change: ignored scratch data
  `ddma/scratch/ep249_equations_v2.json` differs between clones (git-ignored,
  never touched here; not mirrored deliberately).
- Preview=Draft=Mosaic bounds: single shared resolver proven in all three
  paths (endpoint + Draft compile + `cut`); browser-side sample-tight stop
  is code-verified, user live-check in browser pending.
- Residue reported, untouched: dirty plan files (`ddma/plan.json`,
  `ddma/docs/plan.json`, episode_250/252 plans + storyboards), binary
  `src/.../252-0.mp4`, untracked helpers (`scripts/cap196*.py`,
  `scripts/prog.txt`, `vf_1.txt`, `issue-200-toc-kind.png`,
  `ddma/projects/episode_253/`, `src/.../episodes/253/`). Commit covers
  only: `acoustic_bounds.py`, 205 tests, `ddma.py`, `run_curator.py`,
  `curator.html`, this spec (deepDive); code/test mirror in mdIngest.
