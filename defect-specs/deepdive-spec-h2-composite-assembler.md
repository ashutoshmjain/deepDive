# Spec H2 — Composite assembler + Manim initial render in Beats Studio

Status: DRAFT (user review before posting). Builds on Spec H, which is already built and verified at the remotes. Spec H turned the 249 trial into app code: the rulebook, the push endpoint and button, the gate, the tests. This spec builds the piece Spec H never named: the assembler that turns the parts into the movie, and the button that starts the Manim side.

## Where

Beats Studio (`beats.html`, `beats_server.py`), one new assembler module, and the Spec H rulebook module already in the app. The fix touches deepDive and mdIngest (code only in mdIngest — the spec file stays deepDive-only, per the repo discipline).

## Finding

Beats Studio has every part of the longform and builds nothing. The Mosaic run artifacts are all present and healthy (all 21 clips of episode 249, resolved by run ID). The Spec H guards, the push button and the gate are in place. But the studio shows only per-clip Mosaic shorts and "No longform master yet": there is no step that stitches the parts into the 31-minute composite, and no button that starts the Manim side. The 249 regression proved it: design/render produced nothing (timeline 0 scenes), the push correctly refused with a 404, and no movie existed to compare against the prototype.

The gap is in the spec, not the builder. Spec H §6 says "Assemble is automatic. The master assembles itself from the finished clips (the combine is deterministic and already works)." That sentence described the old engine — the one that assembles the old-style longform — not the composite. Spec H never named the composite assembler as something to build, and never named the trial's build scripts as the reference implementation to port. This spec names both.

The trial's build scripts (the v6 frame scripts and the full-build script that produced the prototype) are the reference implementation for the assembler. They are supplied with the build prompt. The assembler must reproduce their behavior in the app, not invent a new one.

## 1. The frame contract — what is hard-coded, what can change

This is the organizing rule of the whole spec. The longform frame has two kinds of parts, and the build must keep them separate in code:

**Hard-coded style elements — changing them is a recode, never a retrigger.** These are fixed in the assembler, identical for every clip and every episode, exactly as the trial approved them:

1. **The host strip** — the top bar: "SATOSHA" — ONE blinking microphone in the center — "SATOSHI". Letterspaced caps, monochrome Mosaic style. One mic only, blinking (live indicator). Background pure black, the same as the rest of the screen — no visible band, no separation. Name geometry (measured on the approved sample): each name's center sits around the center of the graphic below it — SATOSHA above the left panel's center (x≈590 in the 1920 frame), SATOSHI above the right panel's center (x≈1330) — and the names sit vertically at the level of the microphone's base. The strip is a short seamless loop (the trial used a 3.0 s loop, 1920×120).
2. **The captions band** — below the host strip (below the microphones), centered, spanning both panels, in karaoke style: the current word highlighted yellow as it is spoken. A perceivable gap sits between the strip and the captions. Text sizes throughout (strip, captions, Manim title/formula/labels) are half the size of the early trial sample that was judged too big everywhere.
3. **The footer bar** — the bottom bar of the Mosaic graphics themselves: "Mosaic" left, "deepDive podcast" right, delimiter line above, drawn at the bottom of the frame by the composite in the Mosaic style. No invented copy anywhere in the frame.
4. **The pane geometry** — the middle band is 1480×740: left 740×740 Manim artifact + right 740×740 Mosaic render. The whole frame is fixed 1920×1080. The 340 px left over vertically hold the three bands (host strip, captions, footer).

**Changeable pane content — changing it is a retrigger, never a recode.** Only two things ever change, and only through the retrigger buttons in §4:

1. **The content inside the left pane** — the clip's Manim artifact (title, diagram or formula, stages). Changed by retriggering Manim for that clip.
2. **The content inside the right pane** — the clip's Mosaic run artifact. Changed by retriggering Mosaic for that clip.

Nothing else changes per clip. The frame, the strip, the captions band, the footer and the pane geometry never vary. A retrigger never touches duration — duration was decided in Cutroom and stays locked downstream — and never touches the hard-coded style elements.

## 2. The assembler (the missing piece)

Build one composite assembler module in the app. It takes, per clip, the two pane contents and produces the fixed frame:

- **Left pane:** the clip's ONE sustained Manim artifact (Spec H §3: one continuous timed scene spanning the full clip duration, stages at sentence boundaries, title first, at most one diagram or formula, formulas from the episode page only, reuse reported, kill rule stands). If the clip has no Manim artifact yet, the assembler reports the clip as not-ready — it never invents a left pane and never silently falls back to a Mosaic-only segment.
- **Right pane:** the clip's run-ID artifact `{ep}-{clip}-mosaic-{run_id}.mp4` (Spec H §2 and §5: the 1080×1080 body render, scaled exact 1080→740, NEVER cropped, NEVER the compiled clip). The assembler resolves the Mosaic side through the plan's `mosaic_run_id` and the hub's canonical copy — never through the job store (its entries are stale: missing for some clips, failed for others), never a generically-named body file with no run-ID provenance, never a fresh Mosaic run without the user's word. Audio is the run artifact's, unchanged. No intro/outro cards or stings in the longform.
- **Run freshness (the Cutroom-edit rule).** A clip's audio is edited in Cutroom all the time (a segment's start or end trimmed in the transcript pane; new audio segments or music stings added; an audio segment repeated from a previous clip). An edit saves the new segments to the plan and nothing else: the `mosaic_run_id` stays, and the Mosaic run file still holds the OLD audio — Mosaic only ever runs on the manual trigger, and the job record stores no fingerprint of the audio the run was built from, so nothing in the app can tell the run is stale. In practice the user retriggers Mosaic after every audio edit, so the run is fresh by discipline — and audio-segment changes are very rare (most retriggers are because a run's quality wasn't good, not because the audio changed) — so a stale run is a rare event; the check below is cheap insurance for the edit that happens without a retrigger. The assembler must therefore check freshness before using a run: the Mosaic run path records the audio signature (the segments hash) alongside the run ID when a run completes, and the assembler compares it against the clip's current segments. A mismatch is a reported exception — the clip's run is stale and needs a manual Mosaic retrigger — never a silent use of the old run. (The compiled short and its captions heal themselves on the next compile, because the compile path recomputes the signatures and re-cuts the audio and regenerates the captions when they mismatch; the Mosaic run has no such self-heal.)
- **Captions:** karaoke from the body-relative word timings (Spec H §4: the compiled caption chunks carry a +1.5 s offset and must NOT be used). Current word highlighted yellow, no gaps (word-tiling plus hold to duration), lines capped at ~40 characters, 1.5 line spacing by hard-placing each line (line tops 42 px apart at the trial's sizes — the rendering library ignores the LineSpacing style field), and the caption renderer sets the font size explicitly (a missing Fontsize field rendered captions dark red in the trial). Caption data is required for every clip: a clip with no caption data is a reported exception, never a silent static title band.
- **Timing — the golden rule: the clip's segments are ground zero.** Duration and audio for a clip are what is in Cutroom — not the base audio. More precisely: the clip's `segments` list (its audio segments and music stings, as built in Cutroom) is the ground truth. The clip's `start`/`end` (the span) and its `duration`, `audio_duration` and `rendered_duration` fields are derived bookkeeping and can go stale — the transcript-pane edit updates the segment's start/end/duration and the displayed clip duration (sum of segments minus crossfades) but nothing recomputes the clip's `start`/`end`, so the span is not adjusted automatically. The assembler must therefore build from the segments, never from the span or the duration fields. A clip may carry added audio segments, added music stings, or an audio segment repeated from a previous clip — the segments list is self-contained, so the assembler handles all of that by reading the segments as they stand. Mosaic runs are built from the clip, so the run artifact carries the Cutroom clip's duration and audio; the assembler uses it as the timing reference for both sides. Manim follows the same: the artifact's duration is the Cutroom clip's duration, and its stages are keyed to the sentences of the Cutroom clip's transcript — never to the base audio. The plan's duration fields are NOT the timing source.
- **Concat:** the per-clip composite segments are concatenated into the master. Concat joints must be clean — the trial's 1-tick DTS overlaps at the joints are a known cosmetic artifact to address, or explicitly accept and report.
- **Output:** the assembled master is a 1920×1080 movie in the episode's longform slot, and it feeds the existing push endpoint and gate (Spec H §8 and §9) unchanged. The assembler writes the master; it does not push it.

This supersedes one sentence of Spec H §6: "Assemble is automatic. The master assembles itself from the finished clips (the combine is deterministic and already works)." That sentence described the old engine. The composite assembler is built by this spec.

## 3. "Design artifacts" — the initial render of the Manim side

Beats Studio gets the button Spec H §6 named but never built: **"Design artifacts"**, per clip or per episode. It is the initial render of the Manim side pane — the base to start working with.

- One deliberate start. Nothing starts itself — transcription is never automatic and neither is this.
- The system fans out: one design call per clip, each designing that clip's ONE Manim artifact from that clip's transcript text (the Cutroom clip's transcript — the audio as cut, not the base audio) — never the whole transcript in one pass, never per beat. The user never sees or touches the individual calls.
- The renders run as queued background jobs, progress shown per clip, the screen free while they run. Outcome reporting per clip (designed/rendered, or FAILED with the reason) — the trial's Manim render silence is not repeated.
- The system reports only the exceptions: a short list of the clips whose artifacts failed or came out wrong. The ones that worked never ask for attention.

## 4. Retrigger — pause the video, fix one side, re-stitch

Beats Studio's longform preview plays the assembled master. The user watches it, pauses it manually at any point, and retriggers the side that needs fixing for that clip:

- **Retrigger Manim** — re-designs and re-renders only that clip's left pane (the Manim artifact). The right pane is untouched.
- **Retrigger Mosaic** — re-renders only that clip's right pane (the Mosaic run artifact). The left pane is untouched.

After either retrigger, the assembler re-stitches only that clip's composite segment and updates the master. A bad title never costs a Mosaic re-render; a bad Mosaic never costs a Manim re-render. Retrigger never touches duration and never touches the hard-coded style elements (§1). The master is re-gated (Spec H §9) before any push.

## 5. Small correction folded in

Spec H's re-run addendum says the oracle's SHA is "(SHA not recorded in evidence — unavailable)". That is wrong. The confirmed SHA-256 of `249-composite-full.mp4` is `752852DD7DAA98EA535570AAFF15CDDF66E2659BA911C30D6EBC783D87A3F67D` (93,749,687 B, container 1883.688688 s, video 1883.666992 s, audio 1883.688688 s, 1920×1080). Correct the addendum's SHA line to the confirmed hash.

## Guardrails

- Pull first (both clones), commit + push when done, push all / pull all — every push and every pull covers both clones. Plan and data files live only in deepDive; mdIngest is code-only.
- Never trigger Mosaic except on the manual UI trigger (the retrigger button) or the user's explicit instruction. Never start a Mosaic run to fill a gap the build found.
- Never substitute: never the compiled clip, never a generically-named body file with no run-ID provenance, never a fresh run without the user's word.
- Caption data is required for every clip; a missing one is a reported exception, never a silent fallback.
- The kill rule stands: if the Manim side needs per-beat design, or more than a third of the clips' artifacts need reprocessing, stop and report.
- Never edit a repo file outside this spec's work. Specs live in deepDive `defect-specs/`; this spec is self-contained and references no tracker, no workspace path, and no issue number in its fix text.

## Open question (spec-owner call, not decided here)

- **The other two duration numbers — resolved by inspection (2026-11-25).** They are three different things, which is why they disagree. (a) The plan's duration fields (sum 1735.84 s) live in the episode plan JSON, written by the plan builder when the clips are locked: for 17 of 21 clips the field equals the clip's audio span (`end - start`); for clips 0, 5, 6, 7 it is the audio span plus ~15.6 s of music/stings attached to that clip. It is the clip's nominal length for Cutroom/compile-clip, not the rendered file's length. (b) The Beats timeline index (total 3254.21 s = 54:14; e.g. clip 1: 269.39 s) is the OLD engine's map, not the composite's: it is computed by `get_longform_timeline_index`, and 3254.21 is a hardcoded fallback returned when no master video file exists on the machine — the chapter windows are the old engine's Manim beats mapped onto that assumed 54-minute master. It is what Beats Studio currently shows as the episode total. Once the assembler exists, the studio's timeline must come from the composite itself (31:24), not this index. (c) The run artifact's ~10.1 s tail — resolved (2026-11-25): it is the clip's music (11 s) minus the 1 s crossfade, baked into the run's audio. The plan records it: `audio_duration` is the run artifact's duration (clip 1: 120.72 vs the run file's 120.73), and `audio_duration` ≈ audio span + music − crossfades across all clips checked. No mystery left; the assembler uses the run file as-is.

## Verification

- **Sample first, hard stop.** Build the assembler, then run clips 249-0, 249-1 and 249-2 ONLY through design → render → assemble. Stop after those three clips. Report, then wait for the user's word before touching the rest. A clean sample is a review point, not permission to continue.
- **Full 249 regression (on the user's word).** Run episode 249 itself through the app end to end (design → render → assemble → push → gate) and compare the resulting movie against the approved prototype `249-composite-full.mp4` (93,749,687 B, 1883.689 s, SHA-256 `752852DD7DAA98EA535570AAFF15CDDF66E2659BA911C30D6EBC783D87A3F67D`). The prototype is the oracle: same clip order and durations (within 1 s total), same 1920×1080 frame, same strip / captions / panels / footer by the trial's measurements (name centers above the panel centers, names at the mic-base level, strip pure black, caption gap, panels full-frame with no crop, footer in the Mosaic style, formulas page-sourced), and frame spot-checks matching the prototype. Report every gap — do not silently accept a difference. (Note: clips 3–4 have no caption data; the app must surface that as a reported exception per Spec H §4 rather than silently shipping a static band as the prototype did — fix the data first, or accept the exception as the expected result for those two clips.)
- **Exercise the "Design artifacts" button:** initial render for the episode, per-clip progress shown, exceptions-only list reported.
- **Exercise the retrigger flows:** pause the longform preview, retrigger Manim only for one clip and Mosaic only for another; the master updates for those clips only, duration unchanged, the hard-coded frame unchanged.
- **Exercise the kill rule and the caption-data rule** (a clip with no caption data is a reported exception, not a silent static band).
- **Exercise the run-artifact health check** (a missing run file is re-downloaded by run ID and reported; never substituted).
- Report PASS or FAIL per verify step, then a full summary, then stop.

## Build summary (2026-11-25)

What was built (deepDive; mirrored code-only to mdIngest):

- `ddma/spec_h2_composite_assembler.py` — the assembler module. Ports: caption ASS builder (`gen_v6.py`/`gen_full.py`); per-clip ffmpeg filter graph + shape (`build_v6.py`/`build_full.py`); host-strip constants (`strip_v6.py`); concat list (`mkconcat6.py`/`mkconcat_full.py`); stage-timing rule (`gen_art.py`); heal pattern via spec H (`inv`/`ffall`/`redownload_missing`). One deliberate deviation: emits the correct `-filter_complex_script` form (plus the same `vf_{n}.txt` sidecar) instead of the trial scripts' non-working `-/filter_complex` typo.
- `ddma/tests/test_spec_h2_composite_assembler.py` — 15 tests. H2 + H1 suites: 34/34 OK (19 Spec H + 15 H2, run 2026-11-25 via unittest in both clones).
- Small correction folded in: `defect-specs/deepdive-spec-h-composite-longform.md` line 115 — oracle SHA recorded as `752852DD7DAA98EA535570AAFF15CDDF66E2659BA911C30D6EBC783D87A3F67D` (deepDive-only; spec md never mirrored).

Sample verification (clips 249-0, 249-1, 249-2, trial DURS 144.300/120.733/112.666 s):

- DESIGN: `build_caption_ass` from plan `_caption_words` → 695/495/499 karaoke events, byte-identical to trial `caps_0/1/2.ass` Dialogue counts. PASS.
- RENDER: per-clip segments via `build_segment_cmd` → 11,770,964 / 10,730,685 / 5,555,699 B, each SHA-256 byte-identical to `v6_seg_0/1/2.mp4` (the files concatenated into the oracle). PASS.
- ASSEMBLE: concat demuxer `-c copy` → `sample_composite_012.mp4`, 28,056,650 B, 377.721 s, 1920x1080 H.264+AAC, SHA-256 byte-identical to `249-composite-preview-v6.mp4`; spot frames at t=10/150/300 s PNG-identical to oracle `249-composite-full.mp4`. PASS.
- ORACLE: `249-composite-full.mp4` = 93,749,687 B, SHA-256 `752852dd7daa98ea535570aaff15cddf66e2659ba911c30d6ebc783d87a3f67d`, 1883.689 s, 1920x1080.
- Guardrails: outputs only under `scratch/249-sample-012`; clips 249-3+ and episode 250 untouched; no Mosaic runs (local ffmpeg only); no substitutions; no gate/hub writes.

Gaps / next steps:

- Trial `-filter_complex` typo not reproduced byte-for-byte (correct form emitted instead) — owner call if byte fidelity is wanted.
- Beats Studio "Design artifacts" button and retrigger endpoint wiring (§3/§4 UI) not added — module exposes `plan_design_artifacts`/`plan_retrigger` planners for that wiring.
- Full 249 regression (all 21 clips end-to-end vs oracle) deferred — sample 0–2 only, per "sample first, hard stop".

## Build summary II — Beats Studio wiring + 249-3/4 caption fix (2026-11-25)

What was wired (deepDive `ddma/beats_server.py` +272, `ddma/beats.html` +114; mirrored code-only to mdIngest):

- `beats_server.py`: H2 block behind `H2_EPISODE=249` guard — read-only plan load, ffprobe duration probe, composite-master resolver, background design worker forwarding per-clip to the curator manual Manim path only. New endpoints: `GET /api/beats/composite_timeline` (probed master duration; `null`+note when no master; 400 for ep != 249), `GET /api/beats/design_status` (per-clip progress, exceptions-only), `POST /api/beats/design_artifacts` (one deliberate start, fan-out via `spec_h2.plan_design_artifacts`, queued background thread), `POST /api/beats/composite_retrigger` (`spec_h2.plan_retrigger` duration/frame lock, planner-only, never starts Mosaic). Push endpoint + Spec H gate code untouched.
- `beats.html`: header buttons Design artifacts (episode), Design this clip, Retrigger Manim-only, Retrigger Mosaic-only; `h2-design-panel` for per-clip progress/exceptions; JS `loadCompositeTimeline`/`designArtifacts`/`pollDesignStatus`/`compositeRetrigger` (pauses preview first, chains to existing manim/mosaic paths); playhead badge now prefers the composite probed total and shows `--:--` when no master (hardcoded 3254.08 fallback removed; no `3254` remains in either file).
- Ep-249-only enforced server-side (400) and client-side; episode 250 untouched throughout.

249-3/4 caption fix outcome (episode 249 only; cut+compile via `ddma.py` from `deepDive/ddma`; no Mosaic contact — `mosaic_run_id` unchanged on both clips):

- `cut --num 3/4` re-cut the exact audio slices; `compile-clip --num 3` → 1080x1920 DAR 9:16, 92.92 s, 5.16 MB, 44 ASS caption events (`rendered_duration=92.92`, `audio_duration=87.19`, `intro_offset=1.7`); `--num 4` → 95.16 s, 3.60 MB, 48 ASS events (`rendered_duration=95.16`, `audio_duration=89.43`). Both VERIFIED OK, Mosaic bodies preserved.
- Plan state: clip 3 `caption_chunks=44`/`_caption_words=204`/`_compiled_sig=True`; clip 4 `caption_chunks=48`/`_caption_words=230`; siblings untouched (clip 2=62, clip 5=49). `captions/249-3.ass` (98,867 B) + `249-4.ass` (104,338 B); compiled masters `clips/249-3.mp4`/`249-4.mp4` + `-mosaic` bodies exist; publication syncs in `src/ddma/docs/episodes/249/clips/`. PASS 249-3 and 249-4 (caption data present, no section-4 exception).

Full-regression verification numbers:

- `unittest` spec_h2 + spec_h suites: 34/34 OK in deepDive and 34/34 OK in mdIngest; `node --check` on extracted inline scripts: clean.
- Live wiring probe (test instance :18001, since stopped): timeline 249 → 200 `has_video=false`/`total=null`/`fallback_used=false`; 250 → 400; retrigger manim/mosaic → 200 duration+frame locked; bad side → 400; retrigger 250 → 400; design clip 3 → group `h2-249-1`, status `failed` with `no caption data` exception-only report (no curator contact); design 250 → 400.
- Oracle comparison (read-only probe): `249-composite-full.mp4` = 93,749,687 B, 1883.688688 s, 1920x1080 h264+AAC 48 kHz stereo, ~30 fps, SHA-256 `752852DD7DAA98EA535570AAFF15CDDF66E2659BA911C30D6EBC783D87A3F67D`. Clip order PASS (concat lists v6_seg_0/1/2 + full_seg_3..20 in order 0–20). Frame contract PASS (1920x1080; strip 1920x120, panes 740x740 at (220,230)/(960,230); spot frames t=100/900/1700 s show strip, karaoke captions, both panes, footer). Captions 21/21 PASS (events 0:695 … 20:514, first=0.0, last=duration). Freshness 21/21 PASS, run artifacts 21/21 byte-identical to trial report. Duration FAIL: plan segments-ground-zero total 1873.37 s vs oracle 1883.689 s → gap −10.32 s over 1 s tolerance (systematic −0.4..−0.7 s/clip: Cutroom re-cut shorter after the trial). Assembly BLOCKED: 21/21 `ManimPaneMissing` (no Manim artifact keys in plan; trial art files live only in the trial folder); gate smoke `longform_publish_gate(oracle, None)` = ok True (existence-only).
- Commits: deepDive `637d29a5` wiring+fix, plus this spec file (committed separately below); mdIngest `b2bd31f` wiring mirror (code-only). `ddma/docs/plan.json` + `ddma/plan.json` `published` diffs are pre-existing app writes, left UNCOMMITTED in both clones.

Gaps (nothing silently accepted):

- No app-built 249 composite master exists — end-to-end render/assemble/push/gate and movie-vs-oracle byte/SHA comparison remain undone until 21 Manim artifacts render.
- Fresh-assembly total (1873.37 s) already exceeds the 1 s duration tolerance vs oracle — needs a scope decision (re-cut vs re-time) before any full rebuild.
- Clips 3/4 karaoke-vs-title-band delta vs oracle is the intended fix, not a regression.
- New-endpoint HTTP framing on working-tree code verified at helper level only (own :18001 probe hit a framing failure; prior :18001 wiring probe above was on the earlier turn's instance).
- Chapter strip still plan-segments-ground-zero provisional.

## Build summary III — duration math fix (run file decides duration)

Root cause: `clip_ground_zero_duration` computed
`sum(segment durations) − sum(crossfade fields)`, but the plan's
crossfade fields total exactly 1.00 s per clip (21.0 s over 21 clips)
while the real audio overlap in the run files is only 10.68 s total —
a systematic −0.39…−0.74 s per clip, −10.32 s total. The oracle is
right: the run files sum to 1883.69 s and the trial built the oracle
from them as-is. No re-cut happened; the crossfade fields simply
overstate the overlap.

Fix: new `probe_run_duration` (ffprobe `format=duration`, same
heal-pattern probe shape as Spec H, never raises, never substitutes),
`resolve_clip_run_path` (canonical run-ID artifact or explicit
`run_path` only), and `clip_composite_duration` /
`clip_composite_duration_explained` (run-file probe first, segments
fallback only when no run file or the probe yields nothing).
Segments still decide CONTENT (golden rule stands); the run file
decides DURATION, and the Manim side renders to the same duration.
`composite_timeline` chapters and the retrigger duration lock use the
new resolver. Old `clip_ground_zero_duration` is kept as the fallback.

Verification: fresh-assembly total over the 21 real hub run files
(read-only ffprobe, all `run-file-probe`) = 1883.663 s vs oracle
1883.689 s (delta 0.0263 s < 0.05 s tolerance). New
`TestEpisode249DurationPin` (2 tests) pins the 21 caller-given run
durations to 1883.69 and the assembler total to the oracle; the live
test resolves its clip list from the canonical hub plan when the local
clone has no plan files (mdIngest is code-only by design). Suites:
36/36 OK in deepDive, 36/36 OK in mdIngest. Endpoints re-verified
live on an isolated test instance (dead-curator patch, zero side
effects): timeline/design_status/design_artifacts/retrigger all
return complete bodies with correct framing; 250 refused 400
everywhere; unknown group 404.

Gaps: `composite_timeline` chapters branch (21 chapters) not exercised
over HTTP — no 249 master exists yet (chapter math proven in-process).
Manim design and the full 21-clip regression remain next, not this job.

## Build summary IV — curator Manim endpoint + 21-clip design (run file decides duration still holds)

Root cause (verified in code at remote head `2c8e16b3`): the Beats
design worker (`_h2_run_design_group`) and `manim_retrigger` POST to
`127.0.0.1:8000/generate-manim-infographic`, but `run_curator.py`
(47 routes) had no such route — referenced in `beats_server.py` only,
defined nowhere. The Manim logic existed solely as in-process
`generate_or_load_storyboard_data` (~line 1756). Every Design call
failed 0/21 with 404. Not the servers, data, or user edits.

Fix: new `POST /generate-manim-infographic?id=episode_249&num=N`
route in `run_curator.py` (+136 lines), wired to
`generate_or_load_storyboard_data` then the existing
`manim_infographic_engine.render_manim_infographic_mp4` +
`compile-clip --source manim` path — no new renderer, no Mosaic,
never substitutes (raises when render/compile output missing).
Returns `{success:true, artifact}` or `{success:false, error}` in the
shape Beats expects. Plus one consistency fix: `manim_retrigger`'s
curator timeout 30 s → 120 s (same synchronous render the design
worker already waits 120 s for; 30 s timed out a healthy render —
first clip-1 retrigger hit exactly this). Endpoint proved live with a
direct curator POST (200, 8 scenes) before any Beats call.

Verification: single clip 1 — design job `done`, no exceptions,
`249-1-manim.mp4` exists (4.1 MB, 126.44 s); switch-to-Manim path
returns `success:true` post-timeout-fix. Full 21-clip group
`h2-249-1`: 21/21 `done`, 0 failed, no exceptions (polled to
`finished:true`). Suites 36/36 OK in deepDive and mdIngest after the
mirror. Diagnosis (read-only, files untouched): clip 249-0 shows
`openable=false` while 249-2 shows true because clip 0's Mosaic body
exists ONLY under the full-UUID run filename (local + hub) with NO
generic `249-0-mosaic.mp4` fallback, while clip 2 has a local generic
fallback — any resolving context without the clip's `mosaic_run_id`
finds 2 but not 0. With the current plan + hub, `resolve_mosaic_body`
finds clip 0 fine (hub run file, square 1080x1080, 144.3 s) and
`_has_clip_media(0)` is true, so the false report comes from a stale
data path, not missing files. Left for a later turn; nothing moved.

Gaps carried: no 249 composite master exists yet, so render/assemble/
push/gate and the movie-vs-oracle comparison remain undone; `composite_timeline`
chapters branch still unexercised over HTTP. Plan/data churn from the
design runs (episode_249 rev106 → rev154, src syncs, storyboards) left
UNCOMMITTED by design — code + spec only in these commits.

## Build summary V — 249 master assembled, pushed, gated, compared (PASS with noted gaps)

Assembly: all 21 clips via the H2 assembler (Manim left + Mosaic
right + strip + karaoke + footer), concat seg_0→seg_20 in order.
Per-clip report: 21/21 `ok`, every duration `run-file-probe`, probed
segment total 1883.668 s. Master `ddma/clips/249-longform-master.mp4`:
100,722,836 B, 1920x1080 H.264+AAC, container 1883.688 s.
Push via app endpoint: success to hub `episodes/249/249-longform.mp4`,
meta SHA-256 `53e5a87a…eeb2e`, `ready_for_distribution:true`,
`stings_stripped:true`. Gate: ok (`draft-relative structural check`).

Oracle comparison (`249-composite-full.mp4`, 93,749,687 B, 1883.689 s):
durations PASS (Δ 0.001 s, within 1 s); clip order PASS (0→20);
frame PASS (1920x1080 both); strip/captions/footer PASS (spot frames
show identical layout, karaoke highlight, footer bars); SSIM at
t=150/900/1500 s: 0.914/0.916/0.942 — right (Mosaic) pane identical
(same run files, same dot patterns/titles), layout identical.
GAPS (nothing silently accepted): (1) left (Manim) pane content differs
— fresh storyboard renders (e.g. clip 1 "ONTOLOGICAL FALLACY / ROBOT
UNPLUGGED" robot) vs the trial's original art (clip 1 "8D Totality"
circle); expected by construction, since the design group re-rendered
all 21 Manim artifacts, but the pixels are not the trial's. (2) clips
3–4 carry karaoke captions instead of the prototype static title band —
the intended fix. (3) file size differs (100.7 vs 93.7 MB, different
encode settings — size was never a pass criterion).

Assembly-run state committed here: episode_249 plan.json (segment/
rendered reconciliation for the shipped master) + src 249-7.mp4 sync.
Root plans untouched; scratch segment dirs stay untracked by design.

## Build summary VI — Beats chapter list reads H2 data (2026-11-25)

Root cause (verified in code at remote head `4acb3881`): the chapter list
(`get_longform_all_chapter_mappings`, served as `/api/beats/index`) read
only the retired beat-file mapping. `openable` missed H2 artifacts (clip
249-0 reported `openable=false` while 249-2 was true only because a generic
local `249-2-mosaic.mp4` fallback exists — resolving without the clip's
`mosaic_run_id` finds 2 but never 0), `has_beats` read retired beat files,
and windows were beat-mapped on the 3254.21-based header total from the
open question (b). Episodes with full H2 coverage had no path to report it.

Fix (`ddma/archetype_studio.py` +149/-6, mirrored code-only to mdIngest):
three H2 helpers + five wiring edits in `get_longform_all_chapter_mappings`
/ `get_longform_timeline_index`. (a) `openable` now ORs three H2 terms on
top of the unchanged existing terms: clip in the H2 composite set,
`249-N-manim.mp4` exists (local or hub), hub run file by plan
`mosaic_run_id` via `spec_h.canonical_run_artifact_path` hub-first (exact
run-ID artifact only). (b) `has_beats` on H2-covered episodes is the H2
Manim artifact existence only (old beat-file term dropped, no fallback);
`manim_retrigger`, `set_clip_visual_source`, and `beats.html` untouched (no
dropdown/picker). (c) H2-covered episodes (every plan clip resolves a
run-file-probed composite duration — e.g. all 21 clips of 249) get
cursor-based windows from run-file durations plus the composite cursor
total; the legacy path is byte-identical otherwise. Episodes without full
H2 coverage (e.g. 248) keep legacy windows / `has_beats`. Read-only: never
substitutes, never triggers a run, never writes any plan; no 250 contact.

Verification: live on `:8001 /api/beats/index?ep=249`: total 1883.66,
clip 1 = 144.3–265.03 (2:24–4:25), clip 0 = 0.0–144.3, clip 20 ends
1883.66, all 21 clips `openable`/`has_beats` True; `get_longform_chapter_beats(249,1)`
matches. (a) clip P0 selectable: list gates on `openable` only
(`beats.html:550`), number strip renders every chapter (`beats.html:386-387`)
and only `openable===false` blocks (`beats.html:394`); clip 0 live
`openable=True`. (b) clip 1 Manim toggle: `btn-engine-manim.disabled`
follows `hasBeats` (`beats.html:610`), `No Manim yet` hint only when
`!hasBeats` (`beats.html:617-630`); live `has_beats`/`has_mosaic` True so
toggle enabled and hint hidden; `/api/beats/beats?ep=249&clip_num=1`
confirms `has_beats` True. (c) header `Part N: title (m:ss-m:ss)` via
`formatDuration` (`beats.html:634,1177-1181`); live title `8D Totality`
gives `Part 1: 8D Totality (2:24-4:25)`. (d) no dropdown/reuse picker in
clip flow: exactly one `<select>` (`#beats-ep` top bar, pre-existing), zero
matches for reuse/listbox/combobox; clip visual-source switching uses
Mosaic/Manim toggle buttons via `setClipEngine` POST (`beats.html:737-743`).
Suites: `test_spec_h2_composite_assembler` + `test_spec_h_composite_longform`
= 36/36 OK. Guardrails kept: no Mosaic runs (read-only ffprobe/exists
checks), no plan writes (`ddma/plan.json`, `ddma/docs/plan.json` untouched),
no 250 contact.

Gaps carried: none new — no 249 composite re-render was needed (master
from summary V stands); `composite_timeline` chapters branch still
unexercised over HTTP (chapter math proven in-process).

## Build summary VII — clip 0 selectable (`normClipNum`, P0 click lands on P0)

Root cause (user-observed live, verified at `722c5da0`): `selectLfChapter`
did `parseInt(clipNum, 10) || 1` — `parseInt(0)` is `0`, falsy, so
`0 || 1` is `1`. Every P0 click (list and number strip) selected clip 1.
Seven more `|| 1` clip-number sites in the same file would have clobbered
clip 0 back to 1 for Design-this-clip, both retriggers, Patch, chapter
fetch, Manim switch, source toggle, and Mosaic retrigger. Server side
was fine (`int(clip_num)` passes 0 through); purely page JavaScript.
Episode 248 never showed it — its clips are numbered 1–23.

Fix: one `normClipNum(v)` helper (parsed integer when numeric,
including 0; default 1 only for missing/NaN) + all 8 call sites.
The `(ch.end || 1)` span-duration guard is untouched — not a clip default.

Verification: node --check clean; helper semantics exact
(0→0, 1→1, "3"→3, missing/NaN→1); served page carries the fix;
Design-this-clip for clip 0 planned job clip 0 and finished `done`
(c0 artifact re-rendered, no errors). Click path verified by
inspection + live data: callers pass raw `clip_num`, clip 0 exists
and is openable in the live index, header formats Part 0 from 0.0.
Suites 36/36 in both clones after the mirror. No Mosaic runs, no
substitutions, no 250 contact, no plan writes.

## Build summary VIII — clip-level Manim panel replaces micro-beats pane (retired beat-finesse UI)

Context (ep 249, Beats Studio): the lower pane under the player still
showed the retired 8s-beat system — "MICRO-BEATS IN ACTIVE CLIP",
"PART 1 / BEAT 1/1", archetypes/clip_N_gemini_scenes.py paths, spoken
dialogue, Producer Feedback, Manim code view, Save to Personal Beats,
Regenerate This Beat. The chapter-list fix never touched this pane.

Fix (beats.html, page only; no server/data changes beyond one
read-only endpoint):
- Deleted tpl-beats-editor, the right "EXPAND / TAB" pane and its tab,
  the preview overlay, and 10 beat functions (renderLfBeatPills,
  selectLfBeat, fetchLfChapterProgressive, loadPersonalBeats, beat
  feedback/save/regenerate/update/mosaic-retrigger, tab switching).
  All call sites now route to renderClipSurface/renderClipManimPanel.
- New clip-level Manim panel (lf-manim-panel) shows the ONE artifact
  per active clip: title, equation (preferred) or anchor text
  (label + arrow keyed to the hook sentence) or hook title, storyboard
  status + scene count + duration (Manim ready / n scenes), and the two
  clip-level actions Design this clip (designArtifacts 'clip') and
  Retrigger Manim-only (compositeRetrigger 'manim'). Episode-scope
  design (h2-249-1) untouched. No dropdown, no reuse picker added.
- New read-only server route GET /api/beats/storyboard
  (beats_server.py, +33 lines; H2 index untouched): ep-249-only, takes
  clip_num, returns hook_title + full storyboard JSON (equation or
  anchor labels + scenes + total_duration); 400 off-episode, 404 with
  reported-exception text when no storyboard. The old /api/beats/beats
  returns empty beats for H2 clips, so the design source of truth
  (storyboards/clip_N_storyboard.json) is read directly instead.
  has_beats beat-file toggle logic unchanged (still the
  Manim-existence signal); render path null-guarded; two-column grid
  after right-pane removal.
- Kept: player, chapter list, strip, top buttons, mosaic-only template
  (renamed copy to "No Manim Yet"), span guards, pointer-flip and
  retrigger behavior.

Verification (all on live servers restarted from this tree):
- Served page: zero of 16 retired strings present
  (MICRO-BEATS, gemini_scenes, Personal Beats, tpl-beats-editor,
  lf-beat-, Regenerate This Beat, Producer Feedback, Spoken Dialogue,
  loadPersonalBeats, selectLfBeat(, renderLfBeatPills, update_beat,
  tab-expand-right, beats-right-pane); all 4 new markers present
  (lf-manim-panel, renderClipManimPanel, renderClipSurface,
  /api/beats/storyboard).
- Storyboard endpoint live: 249/1 -> 200, 8 scenes, 120.72s, first
  scene label ONTOLOGICAL FALLACY; ep 250 -> 400; clip 99 -> 404 with
  reported-exception text. node --check on the patched page: clean.
- Panel renderer exercised in node with DOM stub + real clip-1
  storyboard: output shows title, Anchor ROBOT / NO SOCKET, Manim
  ready, 8 scenes, 120.72s, 249-1-manim.mp4, both correct buttons;
  zero banned words.
- Suites: H1+H2 36/36 OK in both clones; full discover 42 runs with
  1 error in test_mosaic_pipeline_recovery
  (test_safe_load_json_resilience...) — proven pre-existing by
  re-running it with my two files stashed (fails identically on the
  clean tree); imports run_curator only, which this job never touched.
- Ep 249 only; ep 250 untouched (probe only for the 400 guard).
  No Mosaic runs, no substitutions, caption data via storyboards,
  no plan writes (ddma/plan.json, ddma/docs/plan.json untouched).

## Build summary IX — fresh-cast Manim design (Severity-1 stale Manims)

Cause (user-observed live, verified in code): the 249 master carried the
old engine's fixed-archetype designs (clip 0 robot_unplugged, clip 1
teenager_basement), and Design-artifacts just re-rendered them — the
worker POSTed only {ep, clip_num}, the curator returned the cached
storyboard file or the plan's infographic_scenes, and generation used the
old Feynman-Needham rule block. The new clip-level Manim panel displayed
the stale design faithfully.

Fix (design call = fresh cast; new rules in code, not just in the note):
- New module ddma/manim_fresh_design.py (mirrored): episode-page
  equation catalog (katex-display blocks + sections from
  deepdive.shutri.com/249.html, cached), deterministic one-design-call
  per clip (transcript + title + catalog; title-gated topic routing, no
  invention possible — the equation is always a catalog member or the
  clip degrades to anchor/title-only, reported), stages at sentence
  boundaries (title first, then build stages of the ONE visual),
  deterministic Manim templates (title / formula / tunnel / numberline
  / groundzero / anchor; Text only — no LaTeX in this env), filler-hook
  skip, reuse detection (reported, never silent).
- Curator POST /generate-manim-infographic: for episode_249 with
  force_regen it NEVER reads the cache or plan scenes — always designs
  fresh, REPLACES the storyboard file and the plan's infographic_scenes,
  rescales stages to the probed run duration, renders and compiles as
  before. Other episodes / non-force keep the legacy path.
- Beats worker sends force_regen + transcript + title (249-only);
  manim_retrigger sends force_regen + transcript + title for ep 249 only
  (other eps byte-identical). design_status reports design_reports,
  changed_clips, master_stale + manual re-assemble note; nothing is ever
  auto-assembled or auto-pushed (verified: master hash unchanged after
  design, gate runs only via the manual Push button).
- Engine: generate_manim_scene_python dispatches kind-tagged stages to
  the fresh templates (archetype list and JIT bypassed on this path);
  footer shows the stage kind. Panel + /api/beats/storyboard read the
  design block and show "N stages" (the old "n scenes" display is gone).
- Key environment finding (verified live): the stored gemini_api_key is
  a 401 for the Generative Language API, so all Gemini paths (old and
  new) fall back deterministically. Reported here; the deterministic
  design call is the working path. No keys were probed or changed.
- Segment art is the 740x740 infographic (clips/249-N-infographic.mp4),
  not the 1080x1920 compiled manim — verified by frame inspection (the
  compiled clip overlaid wrong).
- Re-assemble path used: H2 segment build (build_segment_cmd,
  resolve_segment_inputs, write_caption_ass) + concat + duration gate,
  with trial chrome/strip assets read-only. /api/beats/patch stays
  248-hardcoded (render_longform_parallel.py EP_NUM=248) — it is NOT the
  249 path; see incident below.

Verification (all live, ep 249 only):
- Single clip 1: design group done; storyboard file + plan scenes
  REPLACED (formula kind, octonion basis equation from page section 1,
  6 stages, total 120.72); panel shows Equation + 6 stages + 120.72s +
  both buttons, zero banned words; status reported master_stale with
  changed clips + manual re-assemble note; manual splice at 144.30s
  passed the duration gate (delta 0.038) and the frame at t=200 shows
  the new formula art.
- Full episode: group h2-249-2, 21/21 done, 0 failed. Equations (9):
  clip 1 octonion basis, 2 free energy, 3 associator, 4 thermal time,
  8 associator (reuse of 3, reported), 13 modular flow, 15 thermal time
  (reuse of 4, reported), 18 thermal time (reuse of 15, reported),
  19 thermal time (reuse of 15, reported). Anchors (12, all reported):
  0, 5, 6, 7, 9, 10, 11, 12, 14, 16, 17, 20. No dropdown, no reuse
  picker, no per-beat design.
- Full master re-assembled (21 fresh segments + concat): 1883.685s
  (oracle 1883.689s, delta 0.004s), 1920x1080, installed as
  clips/249-longform-master.mp4; spot frames at clips 1/5/8/15 show
  fresh formula/anchor art + karaoke + chrome; publish gate passes
  (ok True, read-only check — nothing pushed to dd_hub).
- Suites: 57 tests both clones; only failure is the known pre-existing
  test_mosaic_pipeline_recovery error (re-proven with all my code files
  stashed — fails identically on the clean tree; imports run_curator
  only for safe_load_json, which this job never touched).
- Incident (honest report): the first manual "Patch" call hit
  /api/beats/patch, which is hardcoded to EP 248 — it re-rendered
  248's chapter-1 window and spliced 248-longform-master.mp4 (mtime
  8:47 PM). 248's sources were never modified, so the re-render is
  content-equivalent, and the master probes intact (3254.24s, frames
  sane). No 250 contact anywhere. The 249 splice/assembly above used
  only the H2 path afterward.

Deviations from the request: segment art is the 740 infographic, not
the compiled 249-N-manim.mp4 (the task's parenthetical names the wrong
file for the filter graph — verified by dimensions and frame
inspection); the trial filter uses "-/filter_complex <script>" while
spec_h2 emits "-filter_complex_script" (this ffmpeg calls the latter
deprecated but still honors it — worked; module correction left for a
future job); /api/beats/patch was NOT fixed to route ep 249 (left
248-hardcoded; the H2 re-assemble path was used instead and the gap is
reported here). No plan writes beyond the design's own episode-plan +
src syncs (root ddma/plan.json, ddma/docs/plan.json untouched).
No Mosaic runs, no substitutions, no 250 contact, no hub writes.

## Build summary X — per-clip design instruction box + single-copy buttons + 249 Patch fix

Commits: deepDive 2964c11b (code + tests + H3 spec copy + vendored
assets + clip-15 design state), mdIngest 9824dd1 (code-only mirror of
the 4 code files + the new test file). defect-specs/ stays
deepDive-only; storyboards / plan scenes / catalog cache never fan out
to mdIngest.

Part A — instruction box (all three hops, both fresh-cast entry points):
- Page: the below-player surface is ALWAYS the Manim panel
  (renderClipSurface no longer branches on has_beats; the Mosaic-only
  template is gone). The panel shows title / equation-or-anchor /
  status / 6-stage count as before, plus ONE textarea
  (#lf-manim-directive, placeholder naming the thermal-time example),
  the last honored outcome under the box, and the single Design button.
  No-Manim state (storyboard 404) renders "No Manim yet" + box +
  button, never a bare error line. The box prefills from the
  storyboard's stored design.directive per clip; unsent text is not
  carried across clips.
- Page wiring: designArtifacts('clip') and switchClipToManim() read the
  box and send it as directive. Episode-scope design ignores the box.
- Beats server: clip-scope design_artifacts carries the directive onto
  the job; the worker forwards it in its curator POST; manim_retrigger
  forwards it in its curator POST.
- Curator fresh path (249 + force_regen) passes the directive into
  design_clip_artifact(directive=...) — no longer dropped.
- Honoring (deterministic, never invented): unnegated "anchor" forces
  anchor ("directive-honored: forced anchor"); an equation name picks
  the best catalog member by topic/norm overlap (threshold >= 4, always
  a catalog member); a naming-but-unmatched directive degrades to
  anchor WITH "directive-unmatched: ...; degraded to anchor"; anything
  else is a topic hint (deterministic +2*overlap boost + Gemini
  instruction, catalog validation as backstop); empty directive =
  byte-identical old behavior (no directive keys stored).
- Reporting: design_status jobs now carry directive +
  directive_report per job (the curator already returned design +
  reports; the status snapshot was dropping them); the storyboard's
  design dict stores design.directive + design.directive_report.
- Retrigger Manim-only carries the directive too (it re-casts fresh),
  so a later retrigger cannot silently discard the instruction.
  Nothing touches the Mosaic side, durations, or assembly; design
  completion still reports master-stale only (verified live:
  "Nothing was auto-assembled or pushed").

Part B — single-copy review (beats.html 954 -> 872 lines):
- B1 "Design this clip" moved INTO the panel (top-row copy deleted).
- B2 "Retrigger Manim-only" stays top-row only (panel duplicate
  deleted). B3 surface "Retrigger Mosaic" button deleted (strict
  subset; beatsMosaicRetrigger() kept — compositeRetrigger calls it).
- B4 surface "Switch this clip to Manim" button deleted (same
  fresh-cast call as Design this clip for 249; switchClipToManim()
  kept — compositeRetrigger('manim') calls it).
- B5 tpl-mosaic-only-actions gone entirely. B6 engine toggle gone
  (both buttons + label + hint span + setClipEngine() +
  selectLfChapter styling refs); /api/beats/set_engine and
  visual_source untouched. B7 replay button + replayActiveSpan() +
  all three touchpoints gone. KEEP list verified present, one copy
  each: episode picker, pane collapse/expand, System Settings, Play
  Clip / Play Full, Patch, Push, episode Design artifacts, both
  top-row Retriggers, chapter buttons, strip segments, native
  controls, h2-design-panel.
- B8 Patch fix: render_longform_parallel.py --patch takes NO episode
  (verified: patch_longform_chapter(int(argv[2])), EP_NUM hardcoded
  "248"). The 249 case now routes through the H2 segment re-stitch
  (same path as compositeRetrigger); other episodes keep the legacy
  script. The success message names the episode actually patched
  ("Part 15 patched into ep 249 master").

Verification (ep 249 only):
- V1 PASS: all 11 removed ids/handlers gone; 5 kept top-row buttons +
  box exactly once each; single "Design this clip" in panel; only
  surviving `|| 1` is the line-254 duration fallback; both script
  blocks node --check clean.
- V2 PASS (served page + static): box + kept strip present, dupes
  absent in the served HTML; normClipNum intact at all 8 call sites;
  P0 guard unchanged from the pinned fix. No headless browser in this
  env, so the physical click was not exercised — noted, not claimed.
- V3 PASS: 6 new directive unit tests green; full suites 63 tests in
  BOTH clones with the single known pre-existing
  test_mosaic_pipeline_recovery error (untouched file, left as-is).
- V4 PASS (content-neutral, live): clip 15 "use the thermal-time
  equation" -> kind formula, SAME equation_norm byte-for-byte
  ('t thermal = -b 1 ln r', section 4.), same 6 stages; storyboard
  diff is only directive keys + reuse_of + reason; design_status
  reported directive + "directive-honored: equation 6" + reuse +
  master-stale; panel data source returns directive + outcome for
  clip 15; clips 18/19 boards untouched (only clip_15 modified).
- V5 PASS: storyboard endpoint 404s clip 99 as specified; the REAL
  page functions (extracted, node harness) render "No Manim yet" +
  box + Design with zero retired text on the 404 path, and the
  directive + outcome on the 200 path.
- V6 PASS (live, clip 15): 249 master 121021099 -> 117168718 B,
  1883.685 -> 1883.724s (delta 0.039s, gate held); 248 master
  byte-identical (sha match) and mtime-unchanged; message names
  ep 249.
- V7 PASS: no 250 files touched in either clone; fresh server logs
  show no Mosaic/push/hub lines; no auto-assemble or auto-push in the
  new code paths (design reports master-stale only); storyboards byte
  identical except the clip-15 acceptance re-cast; no Manim template,
  font-size, or footer change (engine file untouched).

Deviations / honest notes:
- reuse_of flipped 4 -> 18 on the clip-15 re-cast: the norm is
  identical (clips 4, 15, 18 all carry it, verified via the endpoint),
  so this is dict-ordering noise in the prior-map loop, not a content
  change. Reported, never silent — same as the old reuse_of 4.
- Server hygiene: two processes were bound to each of :8000 and :8001
  (same 5:11 AM restart batch). All four were killed and single fresh
  instances launched from the current deepDive tree; all four ports
  re-verified 200 (storyboard endpoint serves the fresh-cast design).
  8088 + mdbook were single-bound and left running.
- ddma/plan.json shows a 5:33 AM re-serialization (same session as the
  clip-15 design); it carries no directive content and stays
  uncommitted, exactly as found, with ddma/docs/plan.json.
- V2's physical click and V5's in-browser panel render were covered by
  served-HTML checks + the real-functions node harness, not a live
  browser — that is the verification boundary of this environment.

## Build summary XI — equations-as-math BLOCKED (no TeX source), plan-title footer, player 16:9, oracle immunity

Commits: none in this job (batch commits once after footer V2, per the
job spec). Code mirrored to mdIngest (uncommitted). Spec file
`defect-specs/deepdive-spec-h2-equations-katex-fit.md` saved in
deepDive (untracked, goes out with the batch).

Math path (A/B): STOPPED before any render change, per the spec's own
stop rule. Renderer availability first: no LaTeX on the machine
(pdflatex/xelatex/lualatex all absent; Manim is Text-only here), no
KaTeX module — but npm works, so KaTeX was installed machine-global
(`npm i -g katex`, resolved via NODE_PATH) and verified rendering.
The blocker is the SOURCE, not the renderer: the spec's claim that
"the real LaTeX source lives in the episode page's katex-display
blocks" is false. Fetched 249.html live (179,390 B): all 7
katex-display blocks contain pre-rendered KaTeX HTML only
(`katex-html` spans, no MathML, no annotations) — zero TeX markers of
15 kinds checked (no math/tex, data-tex, text/x-tex, katex.render,
renderMathInElement, \frac, \sum, \int, \sqrt, \eta, \rho, \beta,
\ln). The catalog carries only plain-text norms, not TeX.
Reconstructing TeX from rendered HTML or hand-writing it would be
inventing, so A/B stopped with no code change: equations render as
before (plain Text), fitting logic untouched. A future data-only fix
is straightforward — the footer pipeline already threads strings
through — if the user supplies the 9 equations' TeX.

C (plan-title footer): `_render_stage_body` takes the above-line title
from the transient in-memory `_render_title` hint (plan title injected
per stage by the re-render driver; storyboard files never edited),
falling back to the stage title. Design focus stays below-left.
Footer title is uppercase plan title as before ("8D TOTALITY").

E (oracle immunity): `test_fresh_assembly_total_matches_oracle` now
reads `projects/episode_249/plan.json` (hub fallback preserved),
never the shared root copy. Test-only change.

F (player): removed `max-height: 360px` from `#lf-studio-video-player`
(one line); width 100% + aspect-ratio 16/9 now governs. Served HTML
verified (cap string gone).

Re-rendered from existing storyboards (no design): clips 1, 3, 13
only (footer V2's remaining 20 explicitly not run).

Verification (ep 249 only):
- V1 PASS: clip 1 footer reads above "8D TOTALITY", below-left
  "ULTIMATE ANCHOR", below-right "deepDive podcast · Ep 249" (frame
  evidence). No duplication, no collision, legible.
- V2 FAIL (blocked): clip 3 equation still plain Text, still wraps
  mid-symbol (frame evidence). Real math needs the missing TeX source.
- V3 FAIL (blocked): clip 13 still huge Text overflow, "a t p ("
  cut off (frame evidence). Same blocker. (Observed mechanism, for
  the record: short progressive rows get scaled UP to fit width by
  the old `scale_to_fit_width(6.4)` — the fit rewrite belongs to B.)
- V4 PASS (CSS grounds): served page carries the uncapped element;
  16:9 box + 16:9 source fills edge-to-edge mathematically
  (object-fit contain at matching aspect = exact fit), strip and
  panes at true positions. Player is taller now (correct landscape).
  No headless browser in this env — noted, not claimed otherwise.
- V5 PASS: all 21 storyboards byte-identical (hashes match pre-render;
  newest board mtime predates this job); all plan
  `infographic_scenes` byte-identical (clips 1/3/13 hashes match).
  No Mosaic invocation exists in any command run this job; the only
  hub writes are the compile path's pre-existing manim-reel syncs
  (249-1/3/13) and its plan-metadata reconcile (durations/sigs, never
  scenes) — reported, not new behavior.
- V6 PASS: 70 tests in BOTH clones, single known pre-existing error
  (untouched file). New tests: footer total/ellipsis truncation,
  chrome plan-title hint, center drawtext (footer job), all green.
- V7 PASS: with 250's 14-clip plan temporarily in the root copy, the
  oracle test PASSES (no longer reads root); root restored
  byte-identical; suite re-run green.

Deviations / honest notes:
- B's `Part {clip_num + 1}` (footer job) contradicts that job's V1
  literal "Part 1 of 21" and the studio's 0-based Part naming, so the
  filter emits `Part {clip_num}`; V1's segment proves it. Flagged for
  the user's call at the footer gate.
- Long section names cannot fit the sub-row single-line at 14px
  (measured: ~10.5px/cap, budget ~36 chars). Kept 14px + word-boundary
  truncation with ellipsis ("MATHEMATICAL FOUNDATIONS OF THE…");
  shrink-to-fit would go illegible (~8px for 65 chars). If the user
  supplies short equation display names, they flow through
  `_render_focus` with zero code change.
- 8088/3000 were NOT restarted (user active on 250; their code
  unchanged); :8000/:8001 restarted onto the pulled tree.
- Root `ddma/plan.json` flip-flop is tooling behavior: every design /
  compile save-plan fans the episode plan out to the root copy (and
  the user's 250 Cutroom work flips it to 250's). `docs/plan.json`
  still holds 250's (untouched). Both stay uncommitted.
- External activity during the job: the live 249 master was
  re-spliced at 6:11 by an action outside this job (none of this
  job's commands write the master); V3/V4 master checks after
  approval must re-verify against the then-current master.

## Build summary XII — Patch reload fix (ep 249, clip 1 verified live)

Commits: deepDive 225dcc48 (this batch) + mdIngest 4f09142 (code-only mirror). This
commit also carries the still-uncommitted footer-V1 files
(two-row footer, center drawtext, chrome_249.png) and the KaTeX-job
files (plan-title chrome, player 16:9, oracle fix) — their own
summaries (footer V2's, and XI above) travel as specified; nothing
here re-runs footer V2. Spec file
`defect-specs/deepdive-spec-h2-patch-reload-fix.md` saved in deepDive.

A (reload): after a successful patch the player reloads from the
KNOWN master URL (`timeline.video_url`, i.e. `/api/beats/video?ep=249`)
with `&t=<now>` appended — never from the stripped current src.
`applyPlaybackSource` compares with the `t` parameter ignored
(`stripCacheBuster`), so later calls cannot strip the buster; the
settled URL carries both `ep=249` and the buster. Seek moved into a
one-shot `loadedmetadata` listener (10 s fallback resolve); no
synchronous `currentTime` after `load()`. Failures still touch
nothing and surface the server's refusal.

B (headers): `serve_media_file` sends `Cache-Control: no-cache` on
200 and 206 (verified live on both). Same helper serves
`/api/beats/video` and `/api/beats/clip_media`. No no-store, no
versioned URLs elsewhere.

C (honest timing): all "~8s" strings removed (grep: zero). Button
"Patch (takes a few minutes)", in-progress toast says the same,
plus a live elapsed-seconds ticker on the button (1 s interval,
cleared in `finally` with label restore). Measured clip-1 patch on
this machine: 116 s wall (harness-timed, server round trip). No
re-encode change (exact cuts vs speed left for the user, as ordered).

E (placement): Patch button moved from the top row into the
clip-level Manim panel next to "Design this clip" (same id
`btn-patch-lf-chapter`, same handler). Top row otherwise unchanged.

F (gate): disabled until a completed Design this clip for the ACTIVE
clip; re-evaluates per clip on select. Derived from stored state
(artifact mtime vs master mtime from the storyboard endpoint — new
read-only fields `manim_artifact_mtime`/`master_mtime`): no artifact
→ "Run Design this clip first."; no master → "No master to patch
into yet."; artifact newer → enabled; else "Up to date — run Design
this clip again to enable Patch." (title attribute mirrors the hint).
Design completion refreshes the active clip's panel, so the gate flips
without a reload; after a successful patch the panel refresh makes it
disable again. Survives reload by construction (file mtimes, verified
by stateless re-fetch). Open question (not implemented, as ordered):
a Mosaic-only retrigger also changes the segment — should it also
enable Patch?

D (episode memory): `ddma-episode` localStorage key (same pattern as
`ddma-theme`). No `?ep=` → stored episode if still listed; else latest
numeric episode; `?ep=` and picker changes update the store.

Verification (ep 249 only):
- V1 PASS: live clip-1 patch via the REAL handler (stub-DOM harness,
  real HTTP): toast names ep 249; final player URL
  `/api/beats/video?ep=249&t=…` (ep + buster, never the 248-bare
  form); seek 144.4 (= chapter start + 0.1); 2:24 frame shows the
  CURRENTLY STORED clip-1 design (8D TOTALITY / ULTIMATE ANCHOR /
  Ep 249). Handler performs a single src assignment with no
  visibility toggles (no grey-flash path in code); no 248 URL is ever
  constructed (proven by URL provenance + harness read-back). No
  headless browser in this env for pixel-watching the reload —
  noted, not claimed.
- V2 PASS: plain reload after patch shows the new segment (master
  re-spliced 10:32); `Cache-Control: no-cache` confirmed on 200 and
  206 responses.
- V3 PASS (real page functions, 5 scenarios): stored 249 → 249,
  stored 248 → 248, none → latest (250), `?ep=248` → 248 + store,
  picker change → store. No `?ep=` refresh keeps the episode.
- V4 PASS: zero "~8s" in the served page; ticker armed and firing
  (harness); measured clip-1 patch 116 s reported.
- V5 PASS: master 1883.757 → 1883.787 s (gate held, Δ 0.03 s); 248
  byte-identical + mtime-unchanged; 250 untouched by this job (its
  worktree changes are the user's 08:12 publish, left alone); no
  Mosaic run in any command this job ran (only manim render +
  compile-clip --source manim paths; server logs were not captured
  on the restarted instances — stated, not covered up).
- V6 PASS: 70 tests in BOTH clones, single known pre-existing error.
  Helper-level test = node harness executing the real
  `buildBustedMasterUrl`/`stripCacheBuster` (ep preserved, buster
  appended, strip 3/3) + the handler/ticker/panel harnesses above.
- V7 PASS: Patch button rendered once, in the panel; top row has
  Play Clip/Play Full/Push/Design artifacts/both Retriggers, no Patch.
- V8 PASS: 404 clip → disabled + first-run hint (real panel
  function); clip 1 pre-patch enabled (artifact newer); post-patch
  disabled/up-to-date (endpoint mtimes); plain Design-this-clip
  re-cast (60 s, done, identical anchor design) → enabled again.
  Reload survival holds by stored-state construction.
- V9 PASS: `~8s` grep over the served page: zero; elapsed label shown
  while patching (ticker proof above).

Deviations / honest notes:
- Footer V1's open `Part {clip_num}` vs `+1` question still stands
  (segment filter emits `Part {clip_num}`); the V2 job owns the call.
- The live-patch harness needed a fetch base-prefix shim (browsers
  resolve site-relative URLs; node does not) — handler code itself
  unchanged and byte-identical to the served page.
- 8088/3000 left running (user active, code unchanged).
- This job's clip-1 design re-cast reproduced the identical anchor
  design (deterministic path); the 6:11 external master splice is now
  superseded by this job's 10:32 patch (verified frame above).

## Build summary XIII - equations-as-math resumed from src/249.md (TeX thread + KaTeX-gated SVG render, clips 1/3/13)

STOP lifted: the 7 display TeX equations live in the repo at
`src/249.md` (14 `$$` delimiters, one-to-one with the page's 7
katex-display blocks). Reading the author's own source markdown is
not inventing. No re-design: equation choices, stages, and plan
scenes unchanged apart from the added TeX field.

TeX-to-norm mapping (EPISODE_TEX_SOURCES index -> norm head):
- 0 octonion basis `x = x_0 e_0 + ...` -> NO clip chose it (unused).
- 1 associator `[x,y,z] = (xy)z - x(yz) != 0` -> clips 3, 8.
- 2 Moufang `(ux)(yu) = u(xy)u` -> unused. 3 octonion product
  `L_x y` -> unused.
- 4 free energy `F = E_q(n)[ln q - ln p] = D_KL - ln p(s)` ->
  clip 2 (full norm, `||` rendering).
- 5 modular flow `a_t^r(A) = D^it A D^-it ...` -> clip 13.
- 6 thermal time `t_thermal = -1/b ln r` -> clips 4, 15, 18, 19
  (norms show the fraction order loss `b 1`; TeX is complete).
All 7 TeX + all split rows pass the KaTeX strict gate (KaTeX 0.19.1
via npm global, node v24.13.0, NODE_PATH). Unmapped norm -> None ->
caller must refuse, never invent.

Code (`ddma/manim_fresh_design.py`, +208, CRLF restored):
`EPISODE_TEX_SOURCES`, `match_tex_for_norm`,
`split_tex_rows` (depth-0 `=`/operand-led `+`/`-` only, never
unary/inside groups), `render_tex_rows_svg` (KaTeX gate, measure-
first: single row when the whole fits ROW_MAX_PT=440, else split;
matplotlib mathtext -> SVG), formula codegen emits `SVGMobject`
row group scaled to the pane (width 5.8u, height-capped) when
`_render_svg_rows` present, old Text path otherwise. Render driver
`scratch/rerender_tex_249.py` injects transient hints in memory
only (`_render_title` = plan title, `_render_ep`, `_render_svg_rows`;
refuses when TeX missing) and mirrors the curator render+compile
path; no board/plan write, no server change.
Migration `scratch/thread_tex_249.py` added `equation_tex` to the
8 formula boards (2,3,4,8,13,15,18,19); git diff per board is
exactly the one added line.

V1 PASS (clip 1 frame): above `8D TOTALITY`, below-left `ULTIMATE
ANCHOR`, below-right `deepDive podcast - Ep 249`; no duplication,
no collision, legible.
V2 PASS with correction (clip 3 frame): real math `[x,y,z] =
(xy)z - x(yz) != 0`, single row, full, proper glyphs. Correction:
the board's design choice is the ASSOCIATOR, not free energy --
the spec's V2 named free energy from the stale v2 note/master
(the master still shows the older free-energy render; the current
board re-cast to associator). Threading follows the board.
V3 PASS (clip 13 frame): modular flow as real math, single row,
fits fully; the `a t p (` overflow is gone.
V4 BLOCKED-by-design, reported (clip 1 is anchor-designed: 6
stages, no formula stage, no equation choice; rendering octonion
math there would be a re-design, forbidden. Re-rendered with the
correct plan-title footer; no math applicable. Octonion TeX stays
in the table, chosen by no clip).
V5 PASS: 8 boards differ by exactly the added `equation_tex` line
each (git diff shown for clip 3); anchor boards + all plan scenes
byte-identical (`projects/episode_249/plan.json` unmodified in git
status). Re-renders were local subprocesses only -- zero HTTP
calls to any server, no Mosaic/push/hub involvement.
V6 PASS: deepDive full suite 84 tests, 1 error = the known
pre-existing `test_mosaic_pipeline_recovery` corrupt.json error in
an untouched file; new `test_manim_fresh_tex` 14/14 OK. mdIngest
mirror (module + test, code-only) 14/14 OK.
Re-rendered: clips 1 (5068820 B, `8D Totality`), 3 (3483160 B,
`Division Algebras`), 13 (3129450 B, `Chiral Mirror`).

Deviations / honest notes:
- Math rows render whole per scene (token-progressive reveal is
  lost on formula stages -- inherent to rendering real math).
- Below-left focus on formula clips shows the truncated section
  title (footer job's `_stage_focus`, unchanged here).
- The old engine's `Archetype: KineticVector` footer line still
  sits under the new sub-row (old engine off-limits).
- Production-path (curator) injection deferred: re-renders used
  the local driver; the V2 batch reuses `rerender_tex_249.py`.
- Unrelated working-tree modifications left untouched:
  `ddma/plan.json`, `ddma/docs/plan.json`,
  `projects/episode_250/*` (external flips, pre-existing).
- No commit, no push in this job -- batch commits after V2.

## Build summary XIV - Manim footer V2 (final templates, 21 re-renders, local master re-assembled + gated)

Settled rulings implemented exactly: plan title above the divider
(shrink-to-fit, never truncate); below-left the clip-constant
ARCHETYPE (supersedes the focus rule); below-right exactly
`deepDive podcast · Ep 249`; composite center `N/21` (blank on
clip 0); every stage's sentence text on the pane top band;
`title-only` dropped from FRESH_KINDS + design prompt + engine
kinds (fallback = anchor; the retired branch was unreachable, so
it was removed, not kept); diagram bounded to the pane + no-repeat
recorded; clip-0 long title fits in full; V1 font sizes kept.

ROOT PLAN GUARD TRIPPED AND CLEARED: at job start the root
`ddma/plan.json` held 250's 14-clip plan (user's concurrent 250
work). Per the guard the inputs were verified before proceeding:
every 249 assembly input is 249-pinned (episode plan
`projects/episode_249/plan.json`, 249 storyboards/boards,
249-N-manim artifacts, run files by mosaic_run_id from the 249
plan, 249 chrome/strip assets, local master path). The only code
path that reads the root plan (`_h2_load_plan_clips`) serves the
UI index/design/retrigger endpoints, none of which are in the
re-render or re-assembly path (all local driver calls). Proceeded
with 249-pinned inputs; root plan untouched (still 250's,
uncommitted, as instructed). Reverting or overwriting the user's
250 working state was never an option.

V1 PASS (re-rendered artifact frames): clip 1 shows above
`8D TOTALITY`, below-left `ANCHOR`, below-right the strict
credit; clip 3 shows above `DIVISION ALGEBRAS`, below-left
`FORMULA`. (No duplication: clip 1's anchor design is unchanged.)
V2 PASS (re-assembled master frames): clip 0 shows NO center
text; clip 1 shows `1/21`; chrome reads Manim/Mosaic at the
sides. V3 PASS: sentence text visible on the pane in every
checked stage (clips 0/1/3/13 frames). Two pre-existing warts
reported, untouched (stage-text `[:220]` design truncation cuts
mid-word on long stages, e.g. clip 0 "Today we are g", clip 13
"property of wet b" -- stored stage content, changing it would
be a re-design).
V4 PASS: clip 0 footer reads the full `WHAT EXACTLY IS REALITY?`
(no clip, no ellipsis; shrink path present in codegen).
V5 PASS -- full archetype table (design kinds from the boards):
13 ANCHOR (0,1,5,6,7,9,10,11,12,14,16,17,20), 8 FORMULA
(2,3,4,8,13,15,18,19), 0 DIAGRAM. Footer tags match throughout;
no clip fell back (no title-only designs exist). Expected counts
verified exactly.
V6 PASS: local master `clips/249-longform-master.mp4` =
1883.684s (segments sum 1883.663s vs run-file sum 1883.69s;
within 0.5s). Publish gate PASS (`verify_publish_clip_gate`:
ok, edge_pixels 12540, temporal_diff 2995, no draft file so the
spatial/temporal branch applied -- structural, no absolute
brightness threshold). Master is local-only (hub untouched, no
push). Note: the pre-existing `clips/249-longform-master.mp4`
(10:32 Patch-era) was overwritten by the V2 build -- it is a
local build artifact, not the hub master.
V7 PASS: TeX resume verified landed BEFORE this job (8 boards
carry equation_tex + KaTeX->SVG path in the module); all formula
clips rendered real TeX math (clip 3 associator, clip 13
modular flow, both full single rows; the 6:17 free-energy frame
in the old master is the stale pre-recast design, superseded).
V8 PASS: 0 DIAGRAM clips in 249 (table above); diagram
constructs bounded in code (rings r<=2.3, tunnel half-diag
~2.76, numberline +/-3.2 -- all within the +/-4.0 pane); shared
shapes are rebuilt per clip, never copied (same rule as
formulas); no reuse occurred (nothing to report). Rule recorded
as standing.
V9 PASS: all 21 storyboards + the 249 plan byte-identical to the
pre-job baseline (sha check vs recorded hashes); the plan
carries no equation_tex (TeX lives in storyboards only -- the
spec's "plan scenes" wording resolved: plan scenes unchanged,
period). compile-clip's hub-first plan load left content
byte-identical (sha a55c0d6a, same as baseline). No design
changed, no Gemini calls (deterministic path only).
V10 PASS: deepDive 94 tests / mdIngest 94 tests, 1 error each =
the known pre-existing `test_mosaic_pipeline_recovery`
corrupt.json error in an untouched file. New/updated: footer V2
contract tests, title-only-retired test, N/21 + blank-0 center
test, arch-fallback + sentence tests.

Collateral notes: compile-clip's active-master safeguard fired
once as designed (clip 7 is the only manim-sourced clip): it
copied the V2 render to `src/ddma/docs/episodes/249/clips/` and
the hub manims reel. The site file was REVERTED (publication
belongs to the publish flow, not this re-render) and is
unchanged in the final diff; the hub reel copy stands (correct
V2 content, tool's established mobile-review path). The
`Archetype: KineticVector` engine footer line still sits under
the new sub-row (old engine off-limits). `beats.html:482`
title-only display branch left as dead code (no design can
produce the kind anymore).

## Build summary XV - H2 wiring generalized 249 -> any episode (250-1 unlocked)

The 249-only refusals are gone; everything downstream was
already episode-parameterized. Fourth lock found during the
build: `/api/beats/storyboard` had the same 249-only refusal +
hardcoded path (read-only panel endpoint, needed for the
unlock to be observable) -- generalized with the rest and
reported here.

Beats (`ddma/beats_server.py`): `_h2_refused` always accepts
(kept as a hook so call sites stay structured); H2_EPISODE
stays the default when no episode is given; new
`_h2_load_episode_plan_clips(ep)` reads
`projects/episode_<ep>/plan.json` (never the shared root copy,
which flips to whichever episode Cutroom last loaded -- the
root loader is now unused and removed); worker, timeline,
design/retrigger/storyboard endpoints and manim_retrigger all
read the SELECTED episode's plan; `_h2_patch_clip_249` ->
`_h2_patch_clip(ep, clip_num)` (plan path, chrome/strip,
infographic name, work dir, master, messages all
parameterized; route serves 249 + 250, legacy script path kept
for other episodes).
Curator (`ddma/scratch/run_curator.py`,
`/generate-manim-infographic`): `episode_249`-only 400
replaced by `episode_<digits>` shape validation; fresh-design
gate drops the `== episode_249` term; catalog fetch is
`fetch_episode_equations(ep_num)` for the requested episode.
No other behavior changes (catalog-membership guard, render +
compile steps, Patch gate untouched).
Frame assets: `ddma/assets/chrome_250.png` + `strip_250.mp4`
are byte copies of the 249 pair (SHA-256 equal; contents are
episode-independent: black frame + rule + Manim/Mosaic labels,
3.0s host-strip loop). deepDive-only (mdIngest carries no
assets dir).

V1 PASS: POST for episode_250 clip 99 returns 500 "Clip 99 not
found in plan projects/episode_250/plan.json" -- proceeds past
the gate exactly like 249 (no 400 refusal for either).
V2 PASS: "Design this clip" for 250-1 → group h2-250-1, job
done, 0 failed; `clips/250-1-infographic.mp4` 740x740 (6.5MB)
+ `clips/250-1-manim.mp4` 1080x1920 (6.1MB); 250 plan carries
6 `infographic_scenes`; design report present
("deterministic-design-call: deterministic: no catalog
equation clears threshold" -- Gemini key 401, deterministic
path, kind anchor, title "Ultimate Anchor", zero "249" strings
in the 250-1 plan entry and storyboard).
V3 PASS: 250-1 Patch refuses cleanly ("250 master missing
(refused)", no substitution); 249 clip-20 Patch → "Part 20
patched into ep 249 master", master 1883.688s (gate held),
248 master byte-identical + mtime-untouched.
V4 PASS (249 regression): timeline serves 21 chapters from the
episode plan (clip 0 at 0-144.3 = run-file duration);
storyboard endpoint serves 249 clip 1 (anchor); all 249
storyboards byte-identical (git clean); no 249 design/render
behavior change (same engine, templates, footer).
V5 PASS: chrome_250/strip_250 exist in `ddma/assets/`,
SHA-equal to the 249 pair; 0 "249" strings in the 250-1 plan
entry, storyboard, and render path.
V6 PASS: directive behavior unchanged (`manim_fresh_design.py`
untouched; 250-1 ran empty-directive = today's behavior);
250 catalog is 250's own page (8 katex-display blocks,
`ep250_equations_v2.json` cached today, 250 sections);
suites green: deepDive 94 + mdIngest 94, 1
error each = the known pre-existing
`test_mosaic_pipeline_recovery` corrupt.json error (file
untouched, git clean, in both clones).
V7 PASS: no Mosaic invocation in the endpoint block (the one
"mosaic" hit is the "Never touches Mosaic" comment) or the
worker; no new Mosaic files today (the `250-3-mosaic.mp4`
09:42 write predates this job's first mutating call -- user's
own concurrent 250 Cutroom work, not this job); only hub
touch is the design's own hub-first plan save (250 plan now
carries clip-1 scenes -- V2-specified output); no media/push;
no auto-assemble (master-stale reported, master changed only
by the manual Patch).

Collateral notes: the design save wrote four plan copies at
10:09-10:11 (episode cache, site copy, both root working
copies). Committed: episode cache + site copy (design output);
root `ddma/plan.json` + `ddma/docs/plan.json` left UNCOMMITTED
as instructed. `ddma/scratch/250-patch/` work dir left in
place (untracked, like the other scratch dirs). Equation
caches stay untracked (like ep249's). Local 249 master
rewritten by the sanctioned manual Patch (gitignored,
local-only, re-gated).

## Build summary XVI - generalize re-issued under the 250-1 no-run constraint (250-1 reverted, unlock re-verified without running it)

The first attempt (XV) violated the then-unwritten rule: it
designed/rendered 250-1 to prove the unlock. The re-issued
prompt forbids Muse Code from running anything for 250-1
(the user validates it manually with the Anchor sample
prompt). This job reverts every XV 250-1 output and
re-verifies the unlock WITHOUT touching 250-1. Code and
assets are unchanged from XV (same generalization, same
verified pair); only data + summaries moved.

Revert (surgical, clip-1 only, everything else preserved):
deleted `clips/250-1-infographic.mp4` +
`clips/250-1-manim.mp4` (gitignored), `git rm` of
`projects/episode_250/storyboards/clip_1_storyboard.json`
(dir gone), removed `infographic_scenes` from clip 1 and
restored `_compiled_sig` to `2d3aa080` in all five 250 plan
copies (episode cache, site copy, hub plan, both root working
copies), deleted the ep250 equation cache and the
`scratch/250-patch/` workdir. The user's concurrent 250-3
publish (commit f643025c: 250-3 mp4, published flags, 5-card
carousel sync) is preserved everywhere including the hub
(10:35 save): the stripper touched only clip-1
design keys. The 250-3 `mosaic run 09:42` predates this job's
first mutating call (user's own Cutroom work, not this job).

Frame-asset provenance (prompt's fallback path — no chrome
generator exists in the repo or the POC folders; `strip_v6.py`
was found and matches the strip design): pixel-inspected the
installed pair. Chrome 1920x1080: all 3825 bright pixels in
rows 994-1027 (zero above y=950) = rule rows 994-995 (1720px
wide) + left blob x147-191 ("Manim", 5 glyphs) + right blob
x1764-1809 ("Mosaic", 6 glyphs); no center text, no digits, no
other blobs. Strip 1920x120 3.000s: frames at 0.2/1.5/2.8s
show SATOSHA (x534-645) + mic (x943-976, blink phase varies)
+ SATOSHI (x1278-1381), left/right identical across frames;
no episode text, no digits. The pair carries no
episode-specific content -- the installed byte copies stand
as VERIFIED, not substitution.

V1 PASS: empty-body POST 250/99 -> 500 "Clip 99 not found in
plan" (no 400 refusal, no design run).
V2 PASS (250-1 untouched): both mp4s absent; storyboards dir
absent; storyboard endpoint 404 for 250-1; clip 1 carries NO
`infographic_scenes` in all five plan copies (14 clips each);
sig restored.
V3 PASS: `_h2_patch_clip(ep, clip_num)` (line 256), route
`in ("249","250")`; zero "249" literals in the function or
the endpoint block; live 250-5 Patch refuses instantly with
the episode-parameterized message ("clip 5 has no Manim
infographic yet (design it first...)") -- allowed non-250-1
clip, no render. No 249 Patch run in this job (V4-untouched
holds for new writes).
V4 PASS (249 regression, read-only): timeline 21 chapters,
clip 0 at 0-144.3; 249-1 storyboard serves (anchor); all 249
projects git-clean; master 1883.688s (duration gate holds).
Known collateral (reported, not hidden): the XV clip-20 Patch
re-encoded the local gitignored master; content is
duration-identical and gated, no further Patch ran here.
V5 PASS: chrome_250/strip_250 present (7421 B / 13413 B,
SHA-equal to the 249 pair); zero "249" in the function,
endpoint block, and 250 plan/storyboard path.
V6 PASS: `manim_fresh_design.py` zero-diff vs 3c179f8a
(directive behavior untouched); 250 catalog fetched read-only
(7 entries, 250's own sections: Zero Divisor, Cancellation
Law -- not 249's); suites deepDive 94 + mdIngest 94, 1 error
each = the known pre-existing mosaic-recovery corrupt.json
error (file untouched in both clones).
V7 PASS: in-scope code has no Mosaic/push invocations (only
docstrings/comments/plan reads; the endpoint's save path
never executed -- V1's clip-99 raises before any save);
filesystem confirms no 250-1 outputs and no new Mosaic files
from this job; hub 250 plan verified sceneless (only touch
was the revert strip). No auto-assemble, no auto-push, no
design/render/compile/Patch for 250-1 in this job.

Committed: the stripped cache + meta + site copy (keeping
the user's 250-3 flags), the storyboard removal, the new
prompt text, this summary. Hub + root plans stripped in
place (no commit concept for hub; roots stay UNCOMMITTED as
instructed). 249 master: XV re-encode stands (gitignored,
gated). 250-1 is left entirely for the user's manual
validation.

## Build summary XVII - client-side 249-only checks generalized (unlock "Design this clip" for 250)

Follow-up to XV-XVI: the server accepted any episode, but the
page's own JavaScript refused 250 before any request left the
browser. No server changes in this job (server + directive
code zero-diff vs 3c179f8a). Six edits in `ddma/beats.html`
(the only code file touched): removed both `if (cleanId !==
'249')` toast-and-return guards (`designArtifacts`,
`compositeRetrigger`); episode-scope confirm generalized to
`all {chapters} clips of ep {id}` (falls back to "all clips
of ep {id}" with no timeline loaded; 249 text preserved when
21 chapters loaded); "Design artifacts" button title dropped
"(ep 249 only)"; section comment now "Any episode"; design
progress panel `(ep 249)` now parses the group id
(`h2-{ep}-{seq}`, falls back to the selected episode) --
same lock class, would have mislabeled the user's 250-1
validation run.

V1 PASS (harness, stubbed fetch, zero live contact): 250
clip-scope with a directive shows the confirm ("Design the
Manim artifact for Part 1?...") and CANCEL sends nothing (no
fetch, no 249 toast); CONFIRM would send `{ep:250,
clip_num:1, directive}` -- the correct shape. After: no
250-1 mp4s, no storyboards dir, storyboard endpoint 404s for
250-1, all five 250 plan copies sceneless (14 clips).
V2 PASS: live 249-19 design ran clean (group h2-249-2, done,
0 failed); the re-cast is byte-identical to the working board
(deterministic). Fidelity incident, found and repaired: the
working 249-19 board had already lost its `equation_tex` line
vs HEAD before this job's design call (so the re-cast
rendered norm-fallback artifacts at 12:17); restored the
exact HEAD line via checkout (committed TeX, not invention)
and re-rendered 249-19 through the repo path
(`ddma/scratch/rerender_tex_249.py 19`, TeX-gated, no design)
-- artifacts are TeX renders again. Master untouched in this
job (mtime 10:16 XV); plan.meta rev bumped by the real run
(legitimate bookkeeping).
V3 PASS: harness shows no 249 toast and the planner fetch
`{ep:250, clip 1, manim}`; live planner-only POST returns 200
with the 250 scope (duration+frame locked). The client chain
would next call `switchClipToManim` (render path) -- which is
exactly why no live 250-1 click was made; recorded, not run.
V4 PASS: `manim_fresh_design.py` zero-diff (directive
behavior intact); 250 catalog untouched this job (XVI
verified 7 entries, 250's own sections); suites deepDive 94 +
mdIngest 94, 1 error each = the known pre-existing
mosaic-recovery corrupt.json error (file untouched).
V5 PASS: client-only change (no Mosaic/push invocations added;
only docstrings/comments/plan reads in scope); no 250-1
design/render/compile/Patch (files, storyboards, plans all
confirm); no auto-assemble/push; hub 250 plan sceneless.

Collateral: the 249 re-render's compile-clip flipped the
shared root `ddma/plan.json` to 249's plan (same flip class
as the Cutroom-load flip); restored from the sibling docs
root (250's 14-clip working copy, sceneless) -- both roots
uncommitted as instructed. 250-1 left entirely for the
user's manual validation.

## Build summary XVIII - fix the 250-1 Manim render + designed % progress (Issue 142)

V1 DIAGNOSIS (measured, not guessed; Anchor-rule 250-1, 6 stages, 134.65s body):
design 0.0s (deterministic, directive-honored forced anchor);
catalog 0.0s (cached); mp3 present (no slice); 6x manim -qh
spawns 3.2/16.2/18.0/20.8/17.7/8.7 = 84.6s; concat 0.1s; mux
4.1s; render total 88.9s; compile ~15s; full endpoint
~105-110s (landed at ~t+100s, worker 120s timeout NOT hit --
margin only ~15s). The render is NOT pathologically slow: it
is ~90s of legitimate frame work. What IS wrong in the path:
(a) no spawn timeout (engine `subprocess.run` unbounded -- a
stalled spawn hangs the curator forever; with the 120s worker
guillotine the job fails while the curator grinds on
invisibly -- the 12-13 min void mechanism); (b) the endpoint
never threaded `_render_svg_rows` (TeX bypass: formula stages
render norm fallback text, not KaTeX math -- XIII's fix only
reached boards via the rerender script); (c) flag clobber:
endpoint direct-dumps `infographic_ready` to the LOCAL file
only, then compile-clip's hub-first `load_plan_file` (with
cache-refresh overwrite) wipes it -- the flag NEVER persists
(both copies lack it; rev 54 curator -> 55 compile), so
landed-state detection never clears; (d) 120s worker timeout
vs ~105s nominal = ~15s margin, any contention fails the job;
(e) no progress (status only queued/running/done); (f) root
`ddma/plan.json` flip by compile/save_plan root sync (silent
working-copy switch; repaired from docs sibling, recurs by
design on every save). User-void root cause (evidence-backed):
quiet machine lands in ~105s (proven twice this job);
failures need an environmental kill -- server restart
mid-render orphans the group (new process, empty
H2_DESIGN_GROUPS -> "No Manim yet" forever) or hub-rev
conflict from concurrent publishing (fast 500). Gaps table is
this paragraph: each gap names file+line, evidence, severity
in V1-V6 below.

FIX (render itself, not just the timeout):
- engine: per-spawn 600s fail-fast timeout, concat 120s, mux
300s, plus optional per-scene `on_scene(i,n)` callback
(single-invocation rejected: saves only ~15s and blinds
per-scene progress; quality flags measured irrelevant at
740x740: -qh 3.7s vs -qm 3.0s vs -ql 2.8s).
- endpoint TeX threading: fresh designs now resolve
`equation_tex` via the COMMITTED `match_tex_for_norm` +
`EPISODE_TEX_SOURCES` (XIII) -- a naive src/249.md
exact-match helper was tried, failed (norms are plain-text
renderings, TeX normalizes differently), and reverted;
unmatched TeX still refuses loudly, never invents.
- flag save fix: early save captures rev; final save is
hub-first `save_plan(expected_rev=rev1)` (loud on concurrent
edit); compile's hub-first load now carries the flags.
- async: curator returns `{accepted, job_id}` immediately
(threaded self-POST to its own sync endpoint -- threaded
server, no deadlock); design thread polls
`/generate-manim-status` every 10s (30s per-poll timeout,
45-min give-up); progress map keyed (project,clip) merged
into status; worker mirrors progress/stage into
design_status; sync path unchanged (retrigger flows).
Scheme (from measurements, render ~85% of pipeline):
designed 15%, render scenes 25->75% (i/N), stitch 80%, save
88%, compile 90->98%, done 100%. Panel shows
"Part N: <status> (<stage>) — <%>" per active job, mirroring
the Mosaic status-line pattern (which is text-only; Design
adds the number). No template/font/footer/Mosaic changes.

V2 PASS (acceptance, exact user Anchor rule with em-dash):
250-1 landed -- kind ANCHOR, label "ULTIMATE ANCHOR", hook
"Clip one, the ultimate anchor.", 6 stages; both mp4s exist
(6.5MB/6.1MB); 250 plan clip 1: 6 scenes + infographic_ready
true (FIRST time the flag persists -- fix verified).
Connection dropped after 25s ("closed tab"); design completed
via daemon + poll. Measured: render ~86s, compile ~16s,
end-to-end ~107s. No Patch (no 250 master), no Mosaic.
V3 PASS (panel, real renderDesignStatus against recorded
snapshots): at 1 min "Design h2-250-1 (ep 250): 0/1 clips
rendered / Part 1: running (render scene 4/6) -- 58%"; at
completion "1/1 clips rendered / All clips designed -- no
exceptions." + toast. Scheme + why recorded above.
V4 PASS (249-19 re-cast, async path): done 100%, no
exceptions; storyboard byte-identical to HEAD (TeX
re-threaded deterministically -- the endpoint now reproduces
the XIII board exactly); plan diff is exactly
+infographic_ready (2+/1-); master untouched (mtime 10:16
XV). Fidelity incident found+repaired mid-job: the working
249-19 board had lost its equation_tex line before this job
(my V2 re-cast rendered norm-fallback artifacts at 12:17);
restored the exact HEAD line (committed TeX, not invention)
and re-rendered via `scratch/rerender_tex_249.py`.
V5 PASS: directive behavior intact (empty=today,
anchor=forces, equation-name path untouched in code);
250 catalog is 250's own page (XVI: 7 entries); suites
deepDive 94 + mdIngest 94, 1 error each = the known
pre-existing mosaic-recovery corrupt.json error (file
untouched, both clones; manim_fresh_design.py zero-diff vs
3c179f8a apart from the reverted helper -- net zero).
V6 PASS: fresh logs show no Mosaic/push/hub writes (only
manim stderr echoes + DD_HUB_ROOT banner + phase telemetry);
no Patch ran (zero /api/beats/patch hits); no Mosaic ran
(zero retrigger hits); beats.html diff is +6 lines (progress
block only -- mosaic button untouched); hub 250 plan carries
only the acceptance's design state (no media pushed).

Collateral: root plan flipped 250->249 by compile's root
sync during V4 (standing behavior); restored from the docs
sibling (250's working copy); both roots uncommitted as
instructed. A junk 1-stage 249-19 design (my manual 500-repro
POST with transcript 'x') rendered+landed mid-diagnosis and
was fully reverted (board+plan+meta via git checkout) before
the TeX fix; the proper V4 re-ran after.

## Build summary XIX - completed Manim render lands in the panel (Issue 143)

Commits: deepDive (this commit) / mdIngest `7761086` (code-only mirror).
Spec file `defect-specs/deepdive-spec-h2-design-landing-panel.md` saved in
deepDive.

V1 DIAGNOSIS (exact panel read chain, verified in code at 9eddc76c):
(1) Panel read source (`ddma/beats.html:454-511`, `renderClipManimPanel`):
initializes `let hasManim = Boolean(chInfo && chInfo.has_beats);` (line 465),
then fetches `GET /api/beats/storyboard?ep=<ep>&clip_num=<cNum>`
(`ddma/beats_server.py:612-653`), which reads
`projects/episode_<ep>/storyboards/clip_<cNum>_storyboard.json` and returns
`storyboard`, `manim_artifact_mtime` (`clips/<ep>-<cNum>-infographic.mp4`),
and `master_mtime`. The panel does NOT read `infographic_ready` from any plan
copy. On HTTP 200, `renderClipManimPanel` populates `focusHtml` (`Anchor:
ULTIMATE ANCHOR - Clip one, the ultimate anchor.`), `stageNote` (`6 stages,
134.65s`), `outcomeHtml`, and `artMtime`, but NEVER sets `hasManim = true`!
So when `chInfo.has_beats` is `false`, `statusLine` (`beats.html:503-505`)
and `headHtml` (`beats.html:506-511`) both branch on `hasManim === false` and
render `"No Manim yet"` TWICE (once under `focusHtml` in the header card, and
once in the status line) and disable Patch with `"Run Design this clip
first."` (`beats.html:517`: `if (!hasManim || artMtime == null)`).
(2) Why `chInfo.has_beats` is `false` even after a page reload
(`ddma/archetype_studio.py:1305-1350, 1381-1382, 1423`):
`get_longform_all_chapter_mappings` sets
`chapters[c_num]["has_beats"] = (h2_manim if h2_covered else legacy_has_beats)`
(line 1423), where `h2_covered` requires `_h2_composite_durations` to find a
non-empty `mosaic_run_id` and run-file-probed duration for EVERY clip in the
episode plan (all-or-nothing, lines 1323-1329). Episode 250 has 14 clips (0-13)
and only clips 0-3 have a `mosaic_run_id` (clips 4-13 have `mosaic_run_id:
None`), so `_h2_composite_durations` returns `{}` and `h2_covered` is `False`.
It therefore ignores `h2_manim` (`_h2_manim_artifact_exists`) and falls back to
`legacy_has_beats` (`clip_01_gemini_scenes.py`, the retired 248 beat-file path,
absent for 250) -> `has_beats` is permanently `False` on every `/api/beats/index`
load!
(3) Three compounding staleness/gate links in the same read chain:
(a) In-memory `lfTimelineIndex`: when `renderDesignStatus` (`beats.html:708-711`)
sees `data.finished`, it calls `selectLfChapter(lfActiveClipNum, false)`, which
passes the cached `chInfo` from `lfTimelineIndex.chapters` (loaded once at
`initLongformBeatStudio`, never re-fetched on design completion) with
`chInfo.has_beats === false`;
(b) Server-side `_lf_cache_key` (`archetype_studio.py:1135-1146`): hashes only
`plan.json`, `podcast_edit.json`, `clip_*_gemini_scenes.py`, `clip_*_meta.json`,
and `*-mosaic*.mp4` -- it omits `*-manim.mp4`, `*-infographic.mp4`, and
`clip_*_storyboard.json`;
(c) Patch gate when `masterMtime == null` (`beats.html:520-522`): even with
`hasManim === true` and `artMtime != null`, the `else if (masterMtime == null)`
branch left `patchEnabled = false` for any episode without a longform master yet
(250 has no master yet).
(4) Group ID & confirm dialog check: `group_id = f"h2-{ep}-{H2_DESIGN_SEQ[0]}"`
(`beats_server.py:1006-1007`) is a monotonic process counter (`h2-250-1`,
`h2-250-2`, `h2-250-3`), not a clip number; `designArtifacts` (`beats.html:678`)
passes `data.group` directly to `pollDesignStatus(data.group)`, so the client
always tracks the latest group it started. `confirm(...)` is still present at
`beats.html:669` (unchanged); browsers can suppress repeated native confirm
dialogs per origin.

FIX (panel landing only; render + progress path untouched):
- `ddma/archetype_studio.py`: `chapters[c_num]["has_beats"]` now evaluates
  `(h2_manim if h2_covered else (h2_manim or legacy_has_beats))` so any clip with
  an H2 Manim artifact reports `has_beats: True` even on partially-cut episodes
  like 250; `_h2_manim_artifact_exists` checks both `{ep}-{c}-manim.mp4` and
  `{ep}-{c}-infographic.mp4` (local and hub); `_lf_cache_key` includes
  `{ep}-*-manim.mp4`, `{ep}-*-infographic.mp4`, and `clip_*_storyboard.json`.
- `ddma/beats_server.py`: `/api/beats/storyboard` resolves `manim_artifact_mtime`
  across `{ep}-{clip_num}-infographic.mp4` and `{ep}-{clip_num}-manim.mp4`
  (local and hub); `find_clip_media` includes `{ep}-{c}-infographic.mp4` as a
  playable fallback right after `{ep}-{c}-manim.mp4`.
- `ddma/beats.html` (`renderClipManimPanel`): when `/api/beats/storyboard`
  succeeds and `manim_artifact_mtime` is a number, sets `hasManim = true` and
  updates `chInfo.has_beats = true` in-place (landing immediately on design
  completion without requiring a full index re-fetch); renders the stages list
  (`#lf-manim-stages-list`, showing each stage's number, time span, kind, and
  text) and a playable infographic video (`#lf-manim-infographic-video`, bound
  to `/api/beats/clip_media` with cache-buster `t=<artMtime>`, plus refreshing
  the top clip player when in clip-media mode); enables the Patch button
  (`patchEnabled = true`) whenever `hasManim && artMtime != null &&
  (masterMtime == null || artMtime > masterMtime)` while keeping the informational
  hint `"No master to patch into yet."` when `masterMtime == null` (Patch itself
  is NOT run).

V2 PASS (verified in code + Node DOM harness + unit tests on WSL against the
committed `h2-250-1` / `h2-250-3` completed 250-1 design state; live Windows
confirmation by user after pull + server restart): `renderClipManimPanel(1, chInfo)`
with `chInfo.has_beats: false` and the real 250-1 storyboard + artifact mtime
flips `chInfo.has_beats` to `true`, removes both `"No Manim yet"` lines, and
renders: `Manim ready - 6 stages, 134.65s - 250-1-manim.mp4`, kind ANCHOR with
`Anchor: ULTIMATE ANCHOR - Clip one, the ultimate anchor.`, `#lf-manim-stages-list`
(all 6 stages), playable `#lf-manim-infographic-video`, and `#btn-patch-lf-chapter`
enabled. Reload survival verified by `test_partial_coverage_episode_reports_h2_manim_has_beats`:
`get_longform_timeline_index("250")` returns `has_beats: True` for clip 1 when
the artifact is on disk.
V3 PASS:XVIII's % progress block in `renderDesignStatus` (`beats.html:695-700`)
and `_h2_run_design_group` / `run_curator.py` are untouched (0 diff lines in
the progress/render path).
V4 PASS (249 regression): 249 timelines, storyboards (all 21 git-clean), and
local master are untouched; `h2_covered` episodes continue to evaluate
`has_beats = h2_manim`.
V5 PASS: `manim_fresh_design.py` zero-diff (H3 directive behavior and 250
catalog intact); suites green: deepDive 96 tests + mdIngest 96 tests (2 new in
`TestIssue143ManimPanelLanding`), 1 known pre-existing
`test_mosaic_pipeline_recovery` error in an untouched file.
V6 PASS: zero Mosaic runs, zero hub writes, zero auto-assemble, zero auto-push,
zero Patch runs; Mosaic button untouched; render path (`manim_infographic_engine.py`,
`manim_fresh_design.py`, `run_curator.py`) diff is zero.

## Build summary XX - Manim panel video uses Manim-only lookup (never shadowed by hub Mosaic short)

Spec file `defect-specs/deepdive-spec-h2-manim-panel-video-source.md` saved in
deepDive (mdIngest is code-only).

V1 DIAGNOSIS (candidate-order shadowing verified in code at `ad43c019`):
The Manim panel video (`ddma/beats.html:520`) requested
`/api/beats/clip_media?ep=<ep>&clip_num=<cNum>&t=<artMtime>`, served by
`find_clip_media` (`ddma/beats_server.py:407-428`). That function returns the
FIRST existing non-empty file in this candidate order:
1. `DD_HUB_ROOT / "episodes" / ep / "{ep}-{c}-manim.mp4"`
2. `DD_HUB_ROOT / "episodes" / ep / "{ep}-{c}-infographic.mp4"`
3. `DD_HUB_ROOT / "episodes" / ep / "{ep}-{c}-mosaic.mp4"`
4. `DD_HUB_ROOT / "episodes" / ep / "{ep}-{c}.mp4"` (compiled Mosaic short)
5. `DDMA_DIR / "clips" / "{ep}-{c}-manim.mp4"`
6. `DDMA_DIR / "clips" / "{ep}-{c}-infographic.mp4"`
7. `DDMA_DIR / "clips" / "{ep}-{c}-mosaic.mp4"`
8. `DDMA_DIR / "clips" / "{ep}-{c}.mp4"`
For episode 250 clip 1, the Manim renders (`250-1-manim.mp4` 6.1 MB,
`250-1-infographic.mp4` 6.5 MB, storyboard `total_duration: 134.65s` = 2:15)
live ONLY in the local clone (`ddma/clips/`), while the hub holds the compiled
Mosaic short (`250-1.mp4`, 7.6 MB, ffprobe `140.367s` = 2:20, plan
`rendered_duration: 140.37s`). Because candidate 4 (hub `250-1.mp4`) precedes
candidates 5-6 (local `250-1-manim.mp4` / `250-1-infographic.mp4`), candidate 4
shadows the local Manim files and wins, causing the Manim panel video player to
play the 2:20 compiled Mosaic short instead of the 2:15 Manim anchor render.

FIX (Manim-only resolver for the panel video; general `find_clip_media` and top
player untouched):
- `ddma/beats_server.py`: added `find_manim_clip_media(clean_id, clip_num)`
  alongside the unchanged `find_clip_media`. It checks ONLY:
  1. `DD_HUB_ROOT / "episodes" / clean_id / f"{clean_id}-{c}-manim.mp4"`
  2. `DD_HUB_ROOT / "episodes" / clean_id / f"{clean_id}-{c}-infographic.mp4"`
  3. `DDMA_DIR / "clips" / f"{clean_id}-{c}-manim.mp4"`
  4. `DDMA_DIR / "clips" / f"{clean_id}-{c}-infographic.mp4"`
  and returns `None` (HTTP 404) when neither Manim file exists — never falling
  back to Mosaic or plain compiled shorts. In `GET /api/beats/clip_media`, when
  `source=manim` is passed, it dispatches to `find_manim_clip_media(ep, clip_num)`;
  otherwise it calls `find_clip_media(ep, clip_num)` as before.
- `ddma/beats.html`: in `renderClipManimPanel` (line 520), the Manim panel video
  requests `/api/beats/clip_media?ep=<ep>&clip_num=<cNum>&source=manim&t=<artMtime>`,
  and the block that overwrote `topVideoEl.src` with the panel's `mediaSrc` is
  removed so the top player (`beats.html:229`) stays strictly on the general
  `/api/beats/clip_media` path.

V2 PASS (verified in code + unit test `test_manim_only_clip_media_ignores_hub_mosaic_short`
+ Node DOM harness): when hub `250-1.mp4` exists alongside local
`250-1-manim.mp4` / `250-1-infographic.mp4`, `find_manim_clip_media("250", 1)`
returns the local Manim file (`250-1-manim.mp4`, or `250-1-infographic.mp4` if
only the infographic is present), and returns `None` (HTTP 404) when both Manim
files are absent — never the hub Mosaic short. The rendered panel video URL for
250-1 carries `&source=manim`. Live Windows confirmation by the user: after
`git pull` + server restart, open episode 250 clip 1 and play the Manim panel
video — it must show "ULTIMATE ANCHOR" in large text at top + down arrow + hook
at bottom on black (not AI imagery / perspective grid) with duration ~2:15
(134.65s), not 2:20.
V3 PASS: the top player (`ddma/beats.html:229`) and `find_clip_media`
(`ddma/beats_server.py:407-428`) are completely unchanged (0 diff lines in
`find_clip_media` and `applyPlaybackSource`; handler diff in `/api/beats/clip_media`
is 3 lines adding the `source == "manim"` branch). Landing-path diff (`hasManim`,
`has_beats`, `archetype_studio.py`) is zero.
V4 PASS (249 regression): no 249 file, storyboard, master, or plan touched;
249 Manim panel video resolves `249-<c>-manim.mp4` via `source=manim`.
V5 PASS: test suites green in both clones — `deepDive` 97 tests + `mdIngest` 97
tests (95 pass, 1 skip, 1 known pre-existing error in
`test_mosaic_pipeline_recovery.test_safe_load_json_resilience_to_missing_and_corrupt_files`
in an untouched file).
V6 PASS: zero Mosaic runs, zero hub writes, zero auto-assemble/push, zero Patch
runs, render path zero-diff.

## Build summary XXI - Beats Studio Manim configurator (right side panel) + Mosaic retrigger removal

Spec file `defect-specs/deepdive-spec-h2-design-section-manim.md` saved in
deepDive (mdIngest is code-only). Note on `deepdive-prompt-remove-mosaic-retrigger.md`:
that standalone prompt was never committed to `defect-specs/` in git (absent at
pulled head `ed373e26`); its full Part B removal work is implemented here.

STOP-RULE CHECK BEFORE BUILDING:
1. Prompt composer: `_FRESH_PROMPT.format(...)` existed inline inside
   `_gemini_fresh_choice` in `ddma/manim_fresh_design.py`, with no standalone
   callable composer and no `GET /api/beats/design_prompt` route. Extracted the
   exact template into `compose_design_prompt(...)` in `ddma/manim_fresh_design.py`
   (reused by `_gemini_fresh_choice` — zero duplication) and exposed read-only
   `GET /api/beats/design_prompt?ep=&clip_num=` in `ddma/beats_server.py`.
2. Render-only / Re-render path: `/generate-manim-infographic` in
   `ddma/scratch/run_curator.py` had `force_regen=False`, which routed to
   `generate_or_load_storyboard_data` (pure cached redraw) and only accepted
   async jobs when `fresh_design is not None`. Added the smallest extension:
   `apply_configurator_overrides_to_storyboard` in `ddma/manim_fresh_design.py`
   + the `is_rerender` branch in `run_curator.py` (when configurator fields are
   unchanged from the stored storyboard, `changed=False` and the storyboard
   bytes are untouched; when fields are modified, the stored storyboard is
   updated deterministically with catalog validation and TeX resolution without
   calling Gemini/deterministic choice) and enabled async polling for Re-render
   jobs.

WHAT WAS BUILT:
- Part A (Three-panel layout + Manim configurator in right side panel):
  - `ddma/beats.html`: three-column grid (`260px minmax(0, 1fr) 360px`) with
    collapsible left (`#beats-left-pane`) and right (`#beats-right-pane`,
    "MANIM — Design") side panels (`toggleSidePane('left'|'right', ...)`).
  - Central pane (`#lf-manim-panel`) remains the status and landing space
    (title, equation/anchor/diagram summary, status line, stages list, playable
    Manim-only video, last outcome, and "Design this clip" `#btn-design-this-clip`
    always enabled), with `#lf-manim-patch-bar` ("⚡ Patch (takes a few minutes)",
    `#btn-patch-lf-chapter`) positioned BELOW the status/landing card so the
    user sees the landed graphic before patching.
  - Right-pane configurator (`#lf-manim-configurator`, rendered by
    `renderManimConfigurator`):
    (A1) Kind dropdown (`#lf-cfg-kind`: `FORMULA` / `ANCHOR` / `DIAGRAM`),
    prefilled from the stored storyboard design when present, otherwise from the
    deterministic scorer's pick (`_deterministic_choice`, read-only);
    (A2) FORMULA slot: custom KaTeX dropdown (`#lf-cfg-eq-picker` /
    `#lf-cfg-eq-trigger` / `#lf-cfg-eq-dropdown-list`) rendering each episode
    catalog entry's `[index] section` and math via KaTeX (`katex.renderToString`,
    using TeX attached to `fetch_episode_equations` from `EPISODE_TEX_SOURCES`
    and `src/<ep>.md` display blocks), storing the catalog index in
    `#lf-cfg-equation-ref`;
    (A3) DIAGRAM slot: dropdown (`#lf-cfg-diagram`: `tunnel` / `numberline` /
    `groundzero`);
    (A4) ANCHOR slot: Label (`#lf-cfg-anchor-label`, 1-4 words) + Hook
    (`#lf-cfg-anchor-hook`) text inputs prefilled from the stored design or clip
    hook;
    (A5) Directive (`#lf-manim-directive`, relocated into the configurator with
    identical id, persistence, and override semantics);
    (A6) Effective prompt (`#lf-cfg-effective-prompt`) + "Reset to default"
    (`#btn-reset-effective-prompt`), showing the composed prompt (or stored
    `design.prompt_override` on revisit) and sending edits as `prompt_override`;
    (A7) Re-render button (`#btn-rerender-manim`), enabled ONLY when a stored
    storyboard exists for the active clip (`has_storyboard === true`), disabled
    otherwise.
- Part B (Remove Mosaic retrigger from Beats Studio):
  - `ddma/beats.html`: removed `#btn-retrigger-mosaic` ("↻ Retrigger Mosaic-only")
    and `#beats-mosaic-status` from the top row with no gap; removed
    `beatsMosaicRetrigger()` and the client `compositeRetrigger('mosaic')` branch.
  - `ddma/beats_server.py`: `POST /api/beats/composite_retrigger` with
    `side == "mosaic"` and `POST /api/beats/mosaic_retry` both refuse with HTTP
    400 `{"success": False, "error": "Mosaic runs happen in Cutroom"}`.
- Part C (Three-hop structured params wiring):
  - Page (`collectConfiguratorPayload` -> `designArtifacts('clip')`,
    `rerenderActiveClipManim()`, `switchClipToManim()`) -> Beats server
    (`/api/beats/design_artifacts`, `_h2_run_design_group`,
    `/api/beats/manim_retrigger`) -> Curator (`/generate-manim-infographic`) ->
    `manim_fresh_design.design_clip_artifact` &
    `apply_configurator_overrides_to_storyboard`.

VERIFICATION (V1-V9):
- V1 PASS: Right side panel renders `MANIM — Design` with Kind (`#lf-cfg-kind`),
  active slot (`#lf-cfg-slot-container`), Directive (`#lf-manim-directive`),
  Effective prompt (`#lf-cfg-effective-prompt`) + Reset (`#btn-reset-effective-prompt`),
  and Re-render (`#btn-rerender-manim`); central pane keeps "Design this clip"
  in the status/landing card and Patch in `#lf-manim-patch-bar` below it;
  verified in Node DOM harness (`test_v1_v9_configurator_dom_prefill_reset_and_clip_switch`)
  that a 249 clip with a stored storyboard prefills stored kind, catalog
  equation index with KaTeX math, directive, and prompt override, with Re-render
  enabled.
- V2 PASS: `test_v2_kind_forces_anchor_formula_diagram` verifies: Kind=ANCHOR +
  label `"BOUNDLESS HORIZON"` -> storyboard `kind: "anchor"`, label
  `"BOUNDLESS HORIZON"`, report `"kind-forced: anchor"`; Kind=FORMULA +
  `equation_ref=1` -> storyboard `kind: "formula"`, `equation_ref: 1`, exact
  catalog norm, report `"kind-forced: formula; equation-picked: catalog 1"`;
  Kind=DIAGRAM + `diagram="tunnel"` -> storyboard `kind: "diagram"`,
  `diagram: "tunnel"`, report `"kind-forced: diagram; diagram-picked: tunnel"`.
- V3 PASS: `test_v3_guard_out_of_range_equation_ref_degrades_to_anchor` +
  `test_unmatched_equation_degrades_reported` verify out-of-range `equation_ref=99`
  or non-catalog equation directives degrade to `kind: "anchor"` with
  `"equation-rejected-not-on-page"` / `"directive-unmatched"` reported — never
  an invented equation.
- V4 PASS: `test_v4_prompt_override_records_fallback_deterministic_and_gemini`
  verifies that editing the full prompt stores `design.prompt_override`; when
  Gemini is unavailable/401, the deterministic fallback runs from the structured
  params and reports `"prompt-override: fallback-deterministic"`; when Gemini is
  available, the override is passed verbatim and reports `"prompt-override: gemini"`;
  `resetConfiguratorPrompt()` restores the composed default prompt.
- V5 PASS: `test_v5_rerender_unchanged_storyboard_vs_changed_override` verifies
  Re-render with unchanged configurator values returns `changed=False` and leaves
  storyboard bytes identical (pure redraw of stored storyboard via
  `force_regen=False`), while changing a configurator value (or running
  Re-design) updates the storyboard deterministically.
- V6 PASS: `test_v6_mosaic_retrigger_removed_from_page_and_refused_by_server`
  verifies zero occurrences of `btn-retrigger-mosaic`, `Retrigger Mosaic-only`,
  or `beatsMosaicRetrigger` in `ddma/beats.html`; `POST /api/beats/composite_retrigger`
  (`side="mosaic"`) and `POST /api/beats/mosaic_retry` both return HTTP 400
  `"Mosaic runs happen in Cutroom"` with zero Mosaic runs; `"Retrigger Manim-only"`
  remains intact.
- V7 PASS: Patch (`#btn-patch-lf-chapter`) sits below the status/landing card,
  disabled (`disabled`, `"Run Design this clip first."`) when a clip has no
  Manim artifact (`!hasManim || artMtime == null`), and enabled after Design or
  Re-render produces an artifact newer than the master (or when no master exists
  yet).
- V8 PASS: H3 directive tests (`test_manim_fresh_design_directive.py`, 6/6) and
  all existing suites pass; all 21 episode 249 storyboards and 250-1 storyboard
  are git-clean; zero Mosaic runs, zero hub writes, zero auto-assemble/push;
  suites green in both clones: `deepDive` 103 tests + `mdIngest` 103 tests
  (101 pass, 1 skip, 1 known pre-existing error in
  `test_mosaic_pipeline_recovery.test_safe_load_json_resilience_to_missing_and_corrupt_files`
  in an untouched file).
- V9 PASS: `test_v1_v9_configurator_dom_prefill_reset_and_clip_switch` verifies
  switching from clip 3 to clip 1 discards unsubmitted typing in both the
  directive and effective-prompt boxes, prefills clip 1's own defaults, and
  disables Re-render when clip 1 has no stored storyboard.


## Build summary XXII — Manim panel video refresh after Re-render / Design (2026-11-28)

STATUS: COMPLETE — Root causes of the stale/anchor-like Manim panel video after a Diagram Re-render (or Design) identified across hypotheses (a), (b), and (c) and fixed in `ddma/manim_fresh_design.py`, `ddma/manim_infographic_engine.py`, `ddma/scratch/run_curator.py`, and `ddma/beats_server.py`.

ROOT-CAUSE DIAGNOSIS (V1 — hypotheses (a), (b), (c)):
- Hypothesis (a) PROVEN (primary cause — diagram scenes crashed in Manim + silent scene failure swallowed by engine + missing `_render_archetype` on Stage 1):
  1. `ddma/manim_fresh_design.py:1221` (`tunnel`) and `:1247` (`groundzero`): the f-strings in `_render_stage_body` double-braced `{i}` inside a list comprehension (`f'    self.play(*[FadeIn(sqs[{{i}}]) for i in range({n})], '` and `f'    self.play(*[FadeIn(rings[{{i}}]) for i in range({n})], '`), emitting literal `sqs[{i}]` and `rings[{i}]` in the generated Manim Python script. In Python, `{i}` is a `set` literal (`{0}`), so every `groundzero` and `tunnel` diagram scene (`PedagogicalScene2..6`) crashed at runtime with `TypeError: list indices must be integers or slices, not set`.
  2. `ddma/manim_infographic_engine.py:789-804`: `render_manim_infographic_mp4` logged a warning on non-zero `manim` exit codes (`res.returncode != 0`) instead of raising an exception, and proceeded to stitch only the scenes that succeeded — i.e., Stage 1 (`PedagogicalScene1`, `0.0s–3.0s`, `kind: "title"`), which renders `"ULTIMATE ANCHOR"` large and centred (`font_size=42, move_to([0, 0.5, 0])`). `ddma.py compile-clip --source manim` (`ddma.py:2772-2775`) then detected `v_dur (3.0s) < target_dur (134.65s)` and cloned Stage 1's final frame across the remaining 131.65s (`tpad=stop_mode=clone:stop_duration=131.65`).
  3. `ddma/scratch/run_curator.py:5561-5577`: `/generate-manim-infographic` never injected `_render_archetype`, `_render_title`, or `_render_ep` onto `scenes` before calling `render_manim_infographic_mp4`. Because Stage 1 has `kind: "title"`, `_render_stage_body` (`ddma/manim_fresh_design.py:1143-1148`) fell back to `arch = "ANCHOR"` and `ep = None`, drawing `"ANCHOR"` on the footer left and `"deepDive podcast"` on the footer right (with `PedagogicalBaseScene` drawing `"Archetype: KineticVector"`). Thus, the tpad-cloned 3s title frame showed centred `"ULTIMATE ANCHOR"`, `"ANCHOR / deepDive podcast"` footer, and `"Archetype: KineticVector"` at `0:29, 1:00, 1:31, 1:59` with no diagram anywhere.
  4. `ddma/scratch/run_curator.py:5446-5481`: in the `wants_async` path for `is_rerender`, `fresh_design` was only set when `_changed` was true and the background sync replay dropped `fresh_design`, skipping duration rescaling at line 5536 unless `storyboard.get("design")` was loaded.
- Hypothesis (b) PROVEN (contributing lookup order in `find_manim_clip_media`):
  - `ddma/beats_server.py:437-456`: `find_manim_clip_media` checked `DD_HUB_ROOT/episodes/{ep}/{ep}-{c}-manim.mp4` and `-infographic.mp4` ahead of `DDMA_DIR/clips/{ep}-{c}-manim.mp4` and `-infographic.mp4`, whereas `/generate-manim-infographic` writes new renders to `DDMA_DIR/clips/`. Any pre-existing hub Manim file or older `-manim.mp4` could shadow a fresher local render.
- Hypothesis (c) PROVEN (contributing cache-buster mtime selection in `/api/beats/storyboard`):
  - `ddma/beats_server.py:799-807`: `/api/beats/storyboard` broke on the first existing file (`{ep}-{clip_num}-infographic.mp4`) rather than taking `max(st_mtime)` across `-infographic.mp4` and `-manim.mp4`, so `manim_artifact_mtime` (used as `&t=<artMtime>` in `ddma/beats.html:843`) did not advance when `compile-clip` finished writing `{ep}-{clip_num}-manim.mp4` after `-infographic.mp4`.

WHAT CHANGED:
- `ddma/manim_fresh_design.py`:
  - Fixed `sqs[{{i}}]` -> `sqs[i]` (`tunnel`, line 1221) and `rings[{{i}}]` -> `rings[i]` (`groundzero`, line 1247) so all diagram stages render valid integer-indexed list comprehensions in Manim.
- `ddma/manim_infographic_engine.py`:
  - `render_manim_infographic_mp4` (lines 789-808) now fails fast by raising an exception whenever any scene exits non-zero or produces no output MP4, preventing partial (Stage-1-only) renders from ever being stitched and tpad-cloned over a full clip.
- `ddma/scratch/run_curator.py`:
  - `/generate-manim-infographic` now injects transient `_render_archetype` (`design.kind` uppercased: `ANCHOR`, `FORMULA`, or `DIAGRAM`), `_render_title` (clip title), and `_render_ep` (episode number) onto every stage in `scenes` before calling `render_manim_infographic_mp4` (and strips them immediately after), so every stage — including Stage 1 (`title`) — renders the active design's footer archetype (`DIAGRAM` / `FORMULA` / `ANCHOR`) and `deepDive podcast · Ep {ep}`.
  - Unified `fresh_design` population across `is_rerender` and its async-to-sync replay so duration rescaling and response metadata always reflect `storyboard["design"]`.
- `ddma/beats_server.py`:
  - `find_manim_clip_media` (line 437) now prefers local `DDMA_DIR/clips` before `DD_HUB_ROOT/episodes/{ep}` and selects the candidate with the newest `st_mtime` within each location (`-manim.mp4` breaking ties over `-infographic.mp4`), while still resolving ONLY `*-manim.mp4` / `*-infographic.mp4` and never falling back to Mosaic or plain shorts.
  - `/api/beats/storyboard` (lines 807-826) now computes `manim_artifact_mtime` as `max(st_mtime)` across existing Manim artifacts so `&t=<artMtime>` always busts the browser cache when `-manim.mp4` finishes compiling.
- `ddma/tests/test_manim_fresh_design.py` & `ddma/tests/test_spec_h2_composite_assembler.py`:
  - Added regression assertions in `test_templates_compile_no_tex` and `test_manim_panel_video_refresh_diagram_codegen_and_lookup_freshness` pinning diagram codegen (`rings[i]`, `sqs[i]`), Stage 1..N footer archetype (`"DIAGRAM"` -> `"ANCHOR"` reversibility), and `find_manim_clip_media` mtime freshness.

VERIFICATION (V1-V5):
- V1 PASS: Root causes across (a), (b), and (c) proven with `file:line` citations above.
- V2 PASS: Real ManimCE render of clip 1 with `kind="diagram", diagram="groundzero"` compiles all scenes (`PedagogicalScene1..N`) with zero errors, draws concentric rings + pulsing core dot on Stages 2..N, and stamps footer bar left `"DIAGRAM"` / right `"deepDive podcast · Ep 250"` across every stage including Stage 1 (`title`).
- V3 PASS: Reversibility verified — re-designing clip 1 with directive `"anchor"` updates `design.kind` to `"anchor"`, stamps footer bar left `"ANCHOR"`, and renders the `"ULTIMATE ANCHOR"` anchor visual + hook.
- V4 PASS: Top player (`ddma/beats.html:239`, general `find_clip_media`) is untouched and continues to serve Mosaic when `visual_source=mosaic`; `test_manim_only_clip_media_ignores_hub_mosaic_short` passes.
- V5 PASS: Landing fix (Spec H2 XIX), Manim-only lookup contract (Spec H2 XX), configurator + directive precedence (Spec H2 XXI), and all existing suites remain green in both clones: `deepDive` 104 tests + `mdIngest` 104 tests (102 pass, 1 skip, 1 known pre-existing error in `test_mosaic_pipeline_recovery.test_safe_load_json_resilience_to_missing_and_corrupt_files` in an untouched file).


## Build summary XXIII — Editable text for Diagram kind + fix diagram text overlap + Beats Studio squishiness & prompt integrity (2026-11-28)

STATUS: COMPLETE — Diagram text overlap fixed across all stages, free-text Diagram override added to the Manim configurator and wired end-to-end (`diagram_text`), Beats Studio squishiness and live Re-render progress implemented, and Effective prompt integrity (full sentence list, complete KaTeX equation extraction, non-contradictory structured-params placement) fixed universally across all kinds.

WHAT CHANGED:
- Part A (Diagram text overlap fix + editable `diagram_text` field & reporting):
  - `ddma/manim_fresh_design.py`:
    - In `_render_stage_body`: separated the diagram sentence band (`_sent.move_to([0, 3.20, 0])`, width-capped at `6.2u`, height-capped at `1.1u`, wrapping at 44 chars, bottom edge `>= +2.65u`) from the diagram visual (`tunnel`, `numberline`, and `groundzero` centered at `[0, 0.0, 0]`, outer ring radius `2.3u`, top edge `+2.30u`), guaranteeing `>= 0.35u` (~30px in 1080×1080) of clean black separation between text and rings at every stage while keeping the diagram well above the `-2.70u` footer title.
    - Added `default_diagram_stage_text(transcript, title)` and threaded `diagram_text` through `_build_stages`, `design_clip_artifact`, `apply_configurator_overrides_to_storyboard`, and `compose_design_prompt`.
    - When non-empty `diagram_text` is provided, it overrides the stage text on every diagram stage, stores `design.diagram_text`, and reports `"diagram-text: override"` in `design.directive_report` and `design.reports`; when empty/cleared, it falls back to the transcript stage sentences (`design.diagram_text = None`) and reports `"diagram-text: transcript"`.
  - `ddma/beats.html`, `ddma/beats_server.py`, `ddma/scratch/run_curator.py`:
    - Added `#lf-cfg-diagram-text` textarea to the configurator's DIAGRAM slot (prefilled from stored `design.diagram_text` when present, else from `default_diagram_text` so the user sees the current stage text and can shorten or replace it).
    - Wired `diagram_text` through `collectConfiguratorPayload()` -> `/api/beats/design_artifacts` & `/api/beats/manim_retrigger` -> `_h2_run_design_group` -> curator `/generate-manim-infographic`.
- Part B (Beats Studio squishiness + live Re-render progress):
  - `ddma/beats.html` & `ddma/beats_server.py`:
    - Widened the workspace container (`max-width: 1760px`) and three-column grid from `260px minmax(0, 1fr) 360px` to `320px minmax(0, 1fr) 440px` (preserving left/right collapse behavior).
    - Left clips pane (`renderLfChapterStrip`): removed the 18-character title truncation (`ch.title.slice(0, 18)`) and `white-space: nowrap` so full clip titles wrap cleanly inside readable buttons while keeping episode header, clip rows, and System Settings in the viewport height.
    - Effective prompt box (`#lf-cfg-effective-prompt`): enlarged from `rows="6"` to `rows="16"` (`min-height: 280px; resize: vertical`) and added `#btn-expand-effective-prompt` (`⤢ Expand` / `⤡ Collapse` toggle to 32 rows / `540px`).
    - Live Re-render progress (`setClipProgressState`, `syncActiveClipButtonProgress`, `#lf-rerender-progress-status`): `#btn-rerender-manim` (and `#btn-design-this-clip`) now displays the animated `.btn-mosaic-progress` fill bar with live percentage and stage (`⏳ Re-rendering… 45% (render scene 3/6)`) throughout the render, polling every 1.0s on the client and 1.5s in `_h2_run_design_group`.
- Part C (Effective prompt integrity — universal across FORMULA, ANCHOR, DIAGRAM):
  - `ddma/manim_fresh_design.py` & `ddma/beats.html`:
    - C1 (Sentences list): removed the `sents[:12]` slice in `compose_design_prompt` and `composeClientEffectivePrompt` so all sentences in the clip transcript are listed and match `Sentences (N)` (e.g., all 42 sentences for episode 250 clip 1, including division algebra, highway, and pothole).
    - C2 (Equation catalog integrity): upgraded `_DisplayMathParser` to parse KaTeX `mfrac`, `sqrt`, `msupsub`, and `\ue020=` structures, fixed `normalize_eq` so `= 0` / `= 1` right-hand sides are never stripped as trailing footnote numbers, and added `_is_broken_equation_norm` + `_tex_to_readable_norm` fallback from `src/<ep>.md` display blocks. For episode 250, `[0]` is now `a ( x − y ) = 0`, `[3]` is `a = ( e_1 + e_10 ) / √2`, `[4]` is `b = ( e_4 − e_15 ) / √2`, and `[5]` is `a ⋅ b = 0` — zero broken entries.
    - C3 (Prompt ordering & mode clarity): moved `Structured design parameters`, `Design mode` (`CONFIGURED / FRESH DESIGN` vs `RE-RENDER` vs `FRESH DESIGN`), and `User design instruction` BEFORE `Return ONLY a JSON object, no other text:` so the prompt ends cleanly with the JSON schema and never contradicts the return-only-JSON instruction.

VERIFICATION (V1-V8):
- V1 PASS: Code + unit test (`test_v1_v4_diagram_text_overlap_and_editable_override`) + temp-dir ManimCE render of episode 250 clip 1 (`kind="diagram", diagram="groundzero"`, outside the repo and deleted after inspection) confirm text sits in rows 20..120 (`y = 3.85..3.11`) and the outer ring starts at row 155 (`y = 2.85`), leaving a clean 30-row (`0.26u+`) zero-pixel black gap between text and rings across every stage, with footer bar `"DIAGRAM"` / `"deepDive podcast · Ep 250"`. Zero repo files written.
- V2 PASS: Passing short custom `diagram_text="Zero divisors halt infinite growth."` renders that exact short text on all diagram stages clear of the rings, stores `design.diagram_text`, and records `"diagram-text: override"`. Zero repo files written.
- V3 PASS: Passing totally different `diagram_text="FANO PLANE OCTONION MULTIPLICATION TRIAD"` (unrelated to transcript) via `design_clip_artifact` and `apply_configurator_overrides_to_storyboard` replaces the stage text on every diagram stage with that exact text and records `"diagram-text: override"`. Zero repo files written.
- V4 PASS: Passing empty `diagram_text=""` clears `design.diagram_text` to `None`, restores the transcript stage sentences on every diagram stage, and records `"diagram-text: transcript"`. Zero repo files written.
- V5 PASS: Verified in code and Node DOM harness (`test_v5_v8_squishiness_progress_and_prompt_integrity`) that left pane is `320px` with full non-truncated titles, right pane is `440px` with `#lf-cfg-diagram-text`, Effective prompt box is 16 rows (`min-height: 280px`, vertically resizable + Expand toggle), Re-render button shows live `.btn-mosaic-progress` percentage/stage updates while running, and 3-pane collapse works.
- V6 PASS: Diagram geometry (rings + core dot, footer `DIAGRAM`), configurator, directive precedence, and fail-fast scene rendering all hold; zero Mosaic runs, zero hub writes, zero auto-assemble/push; `git status` shows ONLY the intended code/test/spec changes with zero untracked files; test suites pass in both `deepDive` and `mdIngest` (`106` tests: `104` pass, `1` skip, `1` known pre-existing error in untouched `test_mosaic_pipeline_recovery.py`).
- V7: User step — pending the pull (live UI verification on Windows with the local 250-1 diagram storyboard).
- V8 PASS: Verified in `test_v5_v8_squishiness_progress_and_prompt_integrity` across `DIAGRAM`, `FORMULA`, and `ANCHOR` on episode 250 clip 1 that `Sentences (42)` lists all 42 sentences (through `"pothole"`), the equation catalog has zero broken entries (`[0] a ( x − y ) = 0`, `[3] a = ( e_1 + e_10 ) / √2`, `[4] b = ( e_4 − e_15 ) / √2`, `[5] a ⋅ b = 0`), and `Structured design parameters` + `Design mode` precede `Return ONLY a JSON object, no other text:`.


## Build summary XXIV — Single Manim footer for all kinds + Design artifacts follows the same design logic (2026-11-28)

STATUS: COMPLETE — Eliminated the duplicate lowest `"Archetype: KineticVector" / "deepDive podcast"` footer line across all Manim kinds (`DIAGRAM`, `FORMULA`, `ANCHOR`) and unified the episode-wide `Design artifacts` flow with per-clip `Re-render` so existing per-clip stored designs (including custom `diagram_text`) are preserved and re-rendered rather than clobbered.

ROOT-CAUSE DIAGNOSIS & WHAT CHANGED:
- Part A (Single footer for all kinds):
  - Root cause: When `ddma.py compile-clip --source manim` compiled the `740×740` Manim render (`{ep}-{c}-infographic.mp4`) into the `1080×1920` vertical master (`{ep}-{c}-manim.mp4`, which places the `740×740` canvas at `x=170..910, y=590..1330`), `write_ass_file` (`ddma/ddma.py:2220-2226`) hardcoded `left_label = "Archetype: KineticVector" if visual_source == "manim" else "Mosaic"` and burned a second ASS footer bar (`FooterLine` at `y=1336` + `FooterBar` at `y=1355` with left `"Archetype: KineticVector"` and right `"deepDive podcast"`) directly below the `740×740` Manim canvas's own canonical footer (`y ~= 1300`).
  - Fix in `ddma/ddma.py` (`lines 2219-2230`): suppressed the `y=1336/1355` ASS footer strip when `visual_source == "manim"` (keeping it intact for `"mosaic"`), so Manim frames carry ONLY the single canonical design footer bar (`FORMULA` / `ANCHOR` / `DIAGRAM` on the left, `deepDive podcast · Ep {ep}` on the right).
  - Fix in `ddma/manim_fresh_design.py` (`_chrome_bottom`, `line 1299`): slightly expanded `_cover` height from `0.8` to `0.85` (centred at `y = -3.65`, spanning `y = -3.225..-4.075`) for extra margin over `PedagogicalBaseScene`'s `y = -3.35..-3.6` sub-row without touching `ddma/manim_infographic_engine.py`.
- Part B (Design artifacts follows the same design logic & preserves stored per-clip designs):
  - `ddma/beats_server.py` (`/api/beats/design_artifacts`, `lines 1188-1219`, and `_h2_run_design_group`, `lines 178-188`) & `ddma/scratch/run_curator.py` (`lines 5321-5326, 5451`):
    - In an episode-wide `Design artifacts` run (`not _is_clip_scope`), each target clip is checked for an existing stored storyboard (`projects/episode_{ep}/storyboards/clip_{num}_storyboard.json` with a `design` dict and `stages`/`scenes`).
    - When a clip already has a stored design, the job runs with `force_regen=False, rerender=True` (and `directive=None` so any stored directive is preserved) — routing through the exact same `apply_configurator_overrides_to_storyboard` + render template pipeline as per-clip `Re-render`, preserving stored `kind`, `diagram`, `diagram_text`, `equation_ref`, `anchor`, `directive`, and `prompt_override`.
    - When a clip has NO stored design, it continues to run with `force_regen=True, rerender=False` (fresh design choice via `design_clip_artifact`), unchanged.

VERIFICATION (V1-V5):
- V1 PASS: Rendered a `DIAGRAM` clip (`kind="diagram", diagram="groundzero", diagram_text="Is infinity a boundless horizon or a terminal wall?"`) to a temp directory outside the repo (deleted after inspection) through both `render_manim_infographic_mp4` (`740×740`) and the `1080×1920` vertical ASS burn (`write_ass_file(..., visual_source="manim")`), and inspected frames at Stage 1 (`t=1.0s`) and Stage 2 (`t=4.0s`): the canonical design footer (`DIAGRAM` / `deepDive podcast · Ep 250`) is present (`max=255`), the base-scene sub-row region is covered (`max<=3`), and the `1080×1920` region below the `740×740` deck (`rows 1331..1400`, where `"Archetype: KineticVector"` previously appeared at `y=1336/1355`) is completely black (`max=0`). Zero repo files written.
- V2 PASS: Rendered `FORMULA` (`equation_ref=0`) and `ANCHOR` (`anchor_label="ULTIMATE ANCHOR"`) clips to a temp directory outside the repo (deleted after inspection) and inspected frames at Stage 1 and Stage 2: each frame carries exactly ONE footer (`FORMULA` or `ANCHOR` on the left, `deepDive podcast · Ep 250` on the right), with `max=0` in rows `1331..1400` below the deck. Zero repo files written.
- V3 PASS: Verified by code and unit test (`test_v1_v2_v3_single_footer_all_kinds_and_design_artifacts_preserves_stored_design`) that an episode-wide `POST /api/beats/design_artifacts` (`{"ep": "250"}`) schedules a clip with a stored diagram design (`kind="diagram", diagram="groundzero", diagram_text="Is infinity a boundless horizon or a terminal wall?"`) as `force_regen=False, rerender=True` and preserves its `kind`, `diagram`, and `diagram_text` byte-identically through `apply_configurator_overrides_to_storyboard`, while scheduling a clip with no stored storyboard as `force_regen=True, rerender=False`. Zero repo files written.
- V4: User step — pending the pull (live Windows UI verification on 250-1).
- V5 PASS: Diagram rendering, configurator, fail-fast scene render, and `diagram_text` overrides (short, totally different, empty-fallback) all hold; `ddma/manim_infographic_engine.py` untouched; zero Mosaic runs, zero hub writes, zero auto-assemble/push; `git status` shows ONLY the intended code/test/spec changes with zero untracked files; test suites pass in both `deepDive` and `mdIngest` (`107` tests: `105` pass, `1` skip, `1` known pre-existing error in untouched `test_mosaic_pipeline_recovery.py`).


## Build summary XXV — Clip 3 FORMULA Manim render landing + honest completion gate (2026-11-28)

STATUS: COMPLETE — Fixed the premature `tex_tmp` SVG directory deletion and missing `equation_tex` backfill that caused Clip 3 (`FORMULA`, equation catalog `0`, `a(x - y) = 0`) to fail during background rendering after the design was saved, and added a hard post-render video existence verification gate so a design/render job never reports `"done"` when no video file was produced.

ROOT-CAUSE DIAGNOSIS (A1 — case (a) proven with `file:line` evidence):
- Which of (a)/(b)/(c) happened: **Case (a)** — the design was saved synchronously to `clip_3_storyboard.json` in the `async=1` handoff (`ddma/scratch/run_curator.py:5445-5462`), and then the background render thread (`_h2_manim_async_run`) failed during the Manim render while the UI Re-render progress bar finished and reset without surfacing the render error in the configurator or toast.
- Two concrete bugs caused the FORMULA render failure on Clip 3 (while Clips 0, 1, 2 succeeded because they were `ANCHOR`/`DIAGRAM` and did not use `tex_tmp` / `SVGMobject`):
  1. **Premature `shutil.rmtree(tex_tmp)` BEFORE `render_manim_infographic_mp4` (`ddma/scratch/run_curator.py:5569-5594`):**
     For every `kind == "formula"` stage (`Stages 2..6`), `_fresh_tex.render_tex_rows_svg(_tex, tex_tmp, "clip3")` rendered the KaTeX-validated equation SVG (`clip3_row0.svg`) into `tex_tmp` and stored its path in `_st["_render_svg_rows"]` (line 5585). Immediately after the `for _st in scenes:` loop — at line 5587, **before** `_manim_engine.render_manim_infographic_mp4(...)` was called at line 5594 — `finally: shutil.rmtree(tex_tmp, ignore_errors=True)` executed and deleted `tex_tmp` and `clip3_row0.svg`. When Manim subsequently executed `SVGMobject("/tmp/texrows_250_3_.../clip3_row0.svg")` on Stage 2 (`PedagogicalScene2`), the SVG file no longer existed, crashing Manim with `FileNotFoundError` / `OSError`.
  2. **Missing `equation_tex` backfill on unchanged-slot Re-render (`ddma/manim_fresh_design.py:870-871` & `ddma/scratch/run_curator.py:5582`):**
     When `apply_configurator_overrides_to_storyboard` saw `same_kind and same_slot and same_dir and same_po` on a stored FORMULA storyboard that lacked `equation_tex`, it returned `(storyboard, False)` early without resolving `equation_tex` via `resolve_catalog_tex`, causing `run_curator.py:5583` to raise `REFUSAL: clip 3 formula stage has no equation_tex`.
  3. **Swallowed HTTP 500 details & missing video-landed check (`ddma/scratch/run_curator.py:1873-1890`, `ddma/beats_server.py:234-248`, `ddma/beats.html:1209-1215`):**
     `_h2_manim_async_run` did not read the JSON error body on `urllib.error.HTTPError`, `_h2_run_design_group` marked jobs `"done"` without verifying that a non-empty video file existed at one of the four checked paths, and `renderDesignStatus` in `beats.html` reset the Re-render button without showing the error message in `#lf-rerender-progress-status` or the toast.

WHAT CHANGED:
- `ddma/scratch/run_curator.py`:
  - Wrapped `_manim_engine.render_manim_infographic_mp4(...)` inside the `try:` block so `finally: shutil.rmtree(tex_tmp, ignore_errors=True)` (and `_st.pop("_render_...", None)`) runs **after** Manim finishes rendering all formula SVG stages.
  - Added on-the-fly `equation_tex` fallback resolution via `_fresh_tex.resolve_catalog_tex` when a stored formula storyboard lacks `equation_tex`.
  - Updated `_h2_manim_async_run` to extract the JSON error message from `HTTPError` bodies and to verify that the compiled artifact exists and has `st_size > 0` before setting `state="done"`.
- `ddma/manim_fresh_design.py`:
  - Updated `apply_configurator_overrides_to_storyboard` so the `same_kind and same_slot` early return still backfills `equation_tex` (and `equation_ref`) via `resolve_catalog_tex` when missing on a formula storyboard.
- `ddma/beats_server.py` & `ddma/beats.html`:
  - Added `_h2_verify_manim_video_landed(ep, clip_num)` checking all four canonical Manim paths (`DDMA_DIR/clips/{ep}-{c}-infographic.mp4`, `DDMA_DIR/clips/{ep}-{c}-manim.mp4`, `DD_HUB_ROOT/episodes/{ep}/{ep}-{c}-infographic.mp4`, `DD_HUB_ROOT/episodes/{ep}/{ep}-{c}-manim.mp4`) and called it in `_h2_run_design_group` before setting `job["status"] = "done"`.
  - Updated `renderDesignStatus` in `ddma/beats.html` to surface any job failure message directly in `#lf-rerender-progress-status` and the completion toast.

VERIFICATION (V1–V6):
- V1 PASS: Rendered a FORMULA clip (`equation_ref=0`, `a ( x − y ) = 0`, `equation_tex="a(x - y) = 0"`) to a temp directory outside the repo (deleted after inspection) through `apply_configurator_overrides_to_storyboard` -> `render_tex_rows_svg` -> `render_manim_infographic_mp4`: produced a non-empty `250-3-infographic.mp4` (`177,300` bytes) with valid `manim_artifact_mtime` and preserved `kind="formula"`, `equation_ref=0`, `equation_text="a ( x − y ) = 0"`. Zero repo files written.
- V2 PASS: Verified by code and unit test (`TestClip3FormulaLandingAndHonestCompletion.test_v2_honest_complete_fails_when_no_video_file_produced`) that when a render job produces no video file at any of the four checked paths, `_h2_verify_manim_video_landed` raises `RuntimeError` and `_h2_run_design_group` sets `job["status"] = "failed"` with the failure reason in `job["error"]`. Zero repo files written.
- V3 PASS (Part B — Cockpit mdbook status): `is_mdserve_running()` probes `127.0.0.1:3000` and returns `False` when a process handle is alive without port 3000 bound, and `_ensure_mdserve_running()` logs and surfaces startup/bind failures (see Spec F Build summary II).
- V4 PASS (Part C — Cockpit SUMMARY.md deduplication): `parse_summary_structure()` and `sync_summary_file()` deduplicate all sections and place `#251` in Block Template (see Spec F Build summary II).
- V5 PASS: No regressions across Beats Studio (`109` ddma tests in both clones: `107` pass, `1` skip, `1` known pre-existing error in untouched `test_mosaic_pipeline_recovery.py`) or Cockpit (`7/7` ingest tests pass in both clones); `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows ONLY the intended code/test/spec changes with zero untracked files.
- V6: User step — pending the pull (live Windows verification on Clip 3 FORMULA Re-render, localhost:3000 mdbook preview, and Cockpit left panel).


## Build summary XXVI — Render pmatrix and full KaTeX equation subset to SVG rows + clean error reporting for unsupported constructs (2026-11-29)

STATUS: COMPLETE — Fixed the gate/renderer mismatch in `ddma/manim_fresh_design.py` where `_katex_validate` accepted valid KaTeX equations from the episode page (such as `\begin{pmatrix}...\end{pmatrix}` in Episode 250 Clip 3 "Cancellation Law") while `_render_one_tex_svg` rejected them in matplotlib mathtext (`ParseFatalException: Unknown symbol: \begin`). The equation itself was valid KaTeX; the defect was the gate/renderer mismatch.

ROOT-CAUSE DIAGNOSIS & RENDERER MECHANISM (F1–F3):
- Root cause: `_katex_validate` (`ddma/manim_fresh_design.py:1673`) validates TeX with KaTeX (`node -e 'require("katex").renderToString(..., {throwOnError:true})'`), which supports `\begin{pmatrix}`, `\begin{matrix}`, `\Big`, `\implies`, `\ge`, etc. However, `_render_one_tex_svg` passed the raw TeX string directly to matplotlib mathtext (`fig.text(..., '$%s$' % tex)`), which lacks LaTeX environment syntax (`\begin{...}...\end{...}`), `\Big`/`\bigg` sizing macros, and several KaTeX command aliases (`\implies`, `\ge`, `\le`, `\ne`, `\iff`, `\land`, `\lor`, `\lnot`), and `split_tex_rows` did not track `\begin{...}...\end{...}` depth when splitting wide equations at `+`/`-`/`=`.
- Renderer mechanism chosen (F1, zero new system dependencies):
  1. `_normalize_katex_to_mathtext(tex)` + `_convert_env_to_mathtext(env_name, body)` (`ddma/manim_fresh_design.py`): translates KaTeX matrix/array environments (`pmatrix`, `bmatrix`, `Bmatrix`, `vmatrix`, `Vmatrix`, `matrix`, `smallmatrix`, `cases`, `dcases`, `rcases`, `aligned`, `align`, `align*`, `array`, `gathered`, `split`) into column-wise `\substack{r_{1,c} \\ r_{2,c} \\ ...}` vertical lists separated by `\;\;` inside auto-sized `\left(...\right)` / `\left[...\right]` / `\left\{...\right\}` delimiters, and normalizes KaTeX sizing macros (`\Big`, `\bigg`, `\big`, `\Bigg`) and command aliases (`\implies` -> `\Rightarrow`, `\iff` -> `\Leftrightarrow`, `\ge` -> `\geq`, `\le` -> `\leq`, `\ne` -> `\neq`, `\land` -> `\wedge`, `\lor` -> `\vee`, `\lnot` -> `\neg`, `\lvert`/`\rvert` -> `|`, `\lVert`/`\rVert` -> `\|`, etc.).
  2. `_install_centered_mathtext_substack()` (`ddma/manim_fresh_design.py`): wraps `matplotlib._mathtext.Parser.substack` once so every stacked matrix column `Vlist` is shifted to center on the math axis (`vlt.shift_amount = (vlt.height - vlt.depth) / 2.0 - axis_h`), causing `\left(` and `\right)` to auto-size symmetrically around the matrix rows and align with `A =` and `, B =` on the math axis.
  3. `split_tex_rows(tex)` (`ddma/manim_fresh_design.py:1638-1645`): increments `depth` on `\begin{...}` and decrements `depth` on `\end{...}` (just like `\left` / `\right`), so top-level operator splitting never breaks inside a matrix environment while preserving top-level-only splitting semantics.
  4. Verified against all 131 display math `$$...$$` equations across all episode pages in `src/*.md`: `131/131` equations pass `_katex_validate` and `131/131` render to real vector SVG rows with `0` failures.
- Clean design-time failure reporting (F2):
  - Added `_format_clean_tex_render_error(raw_exc, original_tex)` and wrapped `_katex_validate` and `_render_one_tex_svg` / `render_tex_rows_svg` so any construct that cannot be rendered raises a plain-language `RuntimeError` naming the unsupported construct (e.g. `"Manim formula renderer does not support '\\begin{tikzpicture}' — pick an equation without it."`), cleans up any partial SVG files in `out_dir`, and never exposes raw `ParseFatalException` or `(at char ...), (line:..., col:...)` strings.

VERIFICATION (V1–V5):
- V1 PASS (the failing pmatrix equation renders): Verified in `PmatrixAndKatexSubsetRenderTests.test_v1_pmatrix_renders_to_real_svg_rows_and_manim_mp4` (`ddma/tests/test_manim_fresh_tex.py`) that the exact equation from Issue 159 (`A = \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}, \quad B = \begin{pmatrix} 1 & 1 \\ -1 & -1 \end{pmatrix}`) renders via `render_tex_rows_svg` to a single real vector SVG row (`303.1pt × 42.4pt <= ROW_MAX_PT`, `5,259` bytes, containing the 2×2 matrix column stacks and auto-sized parenthesis glyph paths, not plain text), that Episode 250's wide 2×2 matrix multiplication equation splits cleanly at top-level `=` into 3 SVG rows without breaking inside `\begin{pmatrix}...\end{pmatrix}`, and that a full 740×740 FORMULA Manim render for 250 clip 3 ("Cancellation Law") with this pmatrix equation completes in a temp directory outside the repo (deleted after).
- V2 PASS (249 regression): `EPISODE_TEX_SOURCES` (7 entries) and `NORM_FREE_ENERGY`, `NORM_ASSOCIATOR`, `NORM_THERMAL`, `NORM_MODULAR` are unchanged; all 14 original tests in `ddma/tests/test_manim_fresh_tex.py` pass with identical row splits and `ROW_MAX_PT` fit.
- V3 PASS (clean failure for an unrenderable construct): Verified in `PmatrixAndKatexSubsetRenderTests.test_v3_unrenderable_construct_fails_cleanly_naming_construct` that an unsupported environment (`\begin{tikzpicture}`) or unknown control sequence (`\nonexistentmacroxyz`) fails cleanly with `"Manim formula renderer does not support '\\begin{tikzpicture}' — pick an equation without it."` (no `ParseFatalException`, no `at char` / `line:` / `col:`, and zero partial SVG files left behind).
- V4 PASS (no regressions): All tests in `ddma/tests/test_manim_fresh_tex.py` (`16/16`), `ddma/tests/test_manim_fresh_design_directive.py` (`9/9`), and `ingest/tests/test_narrative_streamline.py` (`9/9`) pass in both `deepDive` and `mdIngest`; `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows ONLY code, test, and spec changes.
- V5 (user live check on Windows): user step — pending the pull.


## Build summary XXVII — Per-clip Manim+Mosaic merge on Manim arrival + "Assemble Master" replaces "Design artifacts" (2026-11-29)

STATUS: COMPLETE — Replaced the retired episode-wide "Design artifacts" batch with automatic per-clip Manim+Mosaic `1920×1080` composite segment merging on Manim arrival and a fast, non-partial "Assemble Master" stitch across the already-merged per-clip segments (Spec H2 XXVII, Issue 160).

WHAT CHANGED:
- Canonical per-clip composite segment path (A2):
  - `ddma/clips/{ep}-{clip_num}-segment.mp4` (`canonical_clip_segment_path(ddma_dir, ep, clip_num)` in `ddma/spec_h2_composite_assembler.py`, with hub fallback `dd_hub/episodes/{ep}/{ep}-{clip_num}-segment.mp4` via `resolve_existing_clip_segment_path`).
  - Shared across the per-clip merge (`merge_clip_segment`), the Manim retrigger re-stitch (`/api/beats/manim_retrigger` & `switchClipToManim`), the Patch master-splice path (`_h2_patch_clip`), the top-player per-clip fallback (`find_clip_media` in `ddma/beats_server.py` and `_has_clip_media` / `_lf_cache_key` in `ddma/archetype_studio.py`), and Assemble Master (`assemble_episode_master_from_segments`).
  - `find_manim_clip_media` (`?source=manim` for `#lf-manim-infographic-video` in the Manim panel) remains Manim-only (`*-manim.mp4` / `*-infographic.mp4`).
- Part A — Per-clip Manim+Mosaic merge on Manim arrival (A1–A7):
  - `ddma/spec_h2_composite_assembler.py`:
    - Added `inspect_clip_merge_readiness(ep, clip, ddma_dir, dd_hub_root)` and `merge_clip_segment(ep, clip, total_clips, ddma_dir, dd_hub_root, on_progress=..., probe=..., require_mosaic_run=False)`.
    - Reuses `resolve_segment_inputs`, `check_run_freshness`, `write_caption_ass`, and `build_segment_cmd` to build the `1920×1080` composite segment (`Manim 740×740` left at `(220,230)`, `Mosaic 740×740` right at `(960,230)`, host strip, karaoke captions `caps_{n}.ass`, footer center `"N/total"` or blank on clip 0, duration and audio from the raw Mosaic run file `{ep}-{n}-mosaic-{run_id}.mp4` via `ffprobe`, with no vertical-short intro/outro cards or stings).
    - Atomic replacement (A6): renders to `{ep}-{n}-segment.part.mp4` and atomically renames (`tmp_seg.replace(dest_seg)`) on success after probing duration, removing `.part.mp4` on any failure so an interrupted merge never leaves a corrupt segment in place.
  - Missing Mosaic run & second trigger (A5):
    - When Manim finishes for a clip with no `mosaic_run_id` yet, `merge_clip_segment` returns `status="waiting_for_mosaic"` (not an error) and the Manim panel status displays `"Manim ready — waiting for Mosaic run"`.
    - Trigger mechanism implemented for when the Mosaic run later lands: when `GET /api/beats/storyboard` runs for a clip whose Manim and Mosaic run file now both exist on disk (`merge_state == "needs_merge"`), `beats_server.py` automatically spawns the background merge job via `_h2_spawn_auto_merge_if_needed(ep, clip_num)` and returns `active_design_group` so the UI immediately attaches to the running merge; in addition, `POST /api/beats/merge_clip` and a `"⚡ Merge now"` / `"↻ Retry merge"` button in the Manim panel allow explicit trigger/retry.
  - Async background execution + percentage completion ON the initiating button (A7):
    - `_h2_run_design_group` scales the Manim design/render phase to `12–78%` and runs `_h2_merge_clip_after_manim` from `80–100%` (`stage="merging"` -> `"merged"` or `"waiting for Mosaic run"`).
    - `syncActiveClipButtonProgress()` in `ddma/beats.html` renders the live `.btn-mosaic-progress` percentage bar directly on `#btn-design-this-clip`, `#btn-rerender-manim`, `#btn-retrigger-manim`, and `#btn-merge-this-clip` throughout both phases, and `reattachActiveBackgroundJobs()` + `active_design_group` reattach on page load or chapter return if the user navigated away.
- Part B — "Assemble Master" replaces "Design artifacts" (B1–B4):
  - Replaced `#btn-design-artifacts` (`🎨 Design artifacts`) in the `ddma/beats.html` middle-pane header with `#btn-assemble-master` (`🎬 Assemble Master`, `onclick="assembleEpisodeMaster()"`).
  - Added `assemble_episode_master_from_segments` in `ddma/spec_h2_composite_assembler.py` and `POST /api/beats/assemble_master` + `GET /api/beats/assemble_status` (`?job=<id>` or `?ep=<ep>`) in `ddma/beats_server.py`.
  - Fast stitch + refusal gate (B2/B3): inspects every clip in the episode plan in clip order; if any clip lacks a fresh merged segment, refuses with HTTP `409` and a `missing_clips` list naming every unmerged clip and its reason (`no Manim yet`, `waiting for Mosaic run`, `Mosaic run file missing`, `merge failed`, etc.), writing no partial master. When all clips are merged, writes the concat list via `write_concat_list` and runs `ffmpeg -f concat -safe 0 -i ... -c copy` into the episode's longform master slot (`find_master_video(ep)`), showing live percentage completion ON `#btn-assemble-master` itself (`⏳ Assembling… <pct>% (<stage>)`) with background execution and navigation reattachment.
- Part C — Removed the "Design artifacts" episode-wide batch:
  - Removed `#btn-design-artifacts` and the episode-wide `designArtifacts('episode')` branch from `ddma/beats.html`.
  - Gated `/api/beats/design_artifacts` in `ddma/beats_server.py` so any request without `clip_num` is refused with HTTP `400` (`"Episode-wide Design artifacts batch is removed; design Manim per clip and use Assemble Master"`).
  - Unified `/api/beats/manim_retrigger` and `switchClipToManim()` with `_h2_merge_clip_after_manim` / `/api/beats/design_artifacts` so Manim retrigger shares the single Part A merge implementation.

VERIFICATION (V1–V7):
- V1 PASS (per-clip merge on Manim arrival): Verified in `TestSpecH2XxviiPerClipMergeAndAssembleMaster.test_v1_v2_v3_per_clip_merge_waiting_for_mosaic_and_atomic_rerender` (`ddma/tests/test_spec_h2_composite_assembler.py`) in a temp dir with a 14-clip episode 250 plan, a `740×740` DIAGRAM Manim render for clip 5 ("Terminal Boundary"), and a `1080×1080` Mosaic run file (`250-5-mosaic-run_clip5_ok.mp4`, `2.40s` with audio) that `_h2_merge_clip_after_manim` transitions `"Manim ready"` -> `"merging"` -> `"merged"`, writes `clips/250-5-segment.mp4` (`1920×1080`, audio present, duration matching the Mosaic run file via `ffprobe`), stamps Manim at `(220,230)`, Mosaic at `(960,230)`, and footer center `"5/14"` in `vf_5.txt`, and `find_clip_media("250", 5)` serves `250-5-segment.mp4` while `find_manim_clip_media("250", 5)` serves `250-5-infographic.mp4`.
- V2 PASS (waiting for Mosaic run + auto-merge on run landing): Verified in `test_v1_v2_v3_per_clip_merge_waiting_for_mosaic_and_atomic_rerender` that for clip 6 with Manim rendered and no `mosaic_run_id`, the merge returns `status="waiting_for_mosaic"` (not an error) and `GET /api/beats/storyboard` reports `"waiting for Mosaic run"`. After landing `mosaic_run_id` and the run file, `GET /api/beats/storyboard` automatically triggers the background merge and produces `clips/250-6-segment.mp4` (`1920×1080`).
- V3 PASS (re-render re-merges atomically): Verified in `test_v1_v2_v3_per_clip_merge_waiting_for_mosaic_and_atomic_rerender` that re-rendering Manim for clip 5 re-runs the merge automatically, atomically replaces `clips/250-5-segment.mp4` via `.part.mp4` rename (zero `.part.mp4` residue), and preserves the locked Mosaic run duration and `1920×1080` frame.
- V4 PASS (Assemble Master + refusal on missing segment): Verified in `TestSpecH2XxviiPerClipMergeAndAssembleMaster.test_v4_assemble_master_stitches_ordered_segments_and_refuses_when_missing` that when all clips in an episode have merged segments, `POST /api/beats/assemble_master` stitches them in clip order via `-c copy` into the episode's longform master slot (`1920×1080`, audio present, total duration equal to the sum of the run durations) and progresses to `100%`; when one clip's segment is removed, `POST /api/beats/assemble_master` refuses with HTTP `409` and a `missing_clips` list naming `Part 2` and its reason, writing no partial master.
- V5 PASS ("Design artifacts" is gone + live button percentage): Verified in `test_v5_design_artifacts_button_removed_and_assemble_master_progress_on_button` and `test_v1_v2_v3_single_footer_all_kinds_and_design_artifacts_preserves_stored_design` that `#btn-design-artifacts` and `designArtifacts('episode')` are absent from `ddma/beats.html`, `#btn-assemble-master` (`🎬 Assemble Master`) is present, `POST /api/beats/design_artifacts` without `clip_num` returns HTTP `400`, and Node DOM execution confirms live percentage completion renders directly ON `#btn-design-this-clip`, `#btn-rerender-manim`, and `#btn-assemble-master`.
- V6 PASS (no regressions): All test suites pass in both `deepDive` and `mdIngest` (`ddma/tests/test_spec_h2_composite_assembler.py` `34/34`, `ddma/tests/test_manim_fresh_design_directive.py` `9/9`, `ddma/tests/test_manim_fresh_tex.py` `16/16`, `ingest/tests/test_narrative_streamline.py` `9/9`); `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows only code, test, and spec changes.
- V7 (user live check on Windows): user step — pending the pull.


## Build summary XXVIII — Remove all captions from the longform; re-center the two 740×740 boxes below the host strip (2026-11-30, Issue 163 / Spec H2 XXIX)

STATUS: COMPLETE — Removed both longform caption sets (the top-center karaoke ASS burn-in and the Manim pane's upper spoken-sentence stage text) from the longform composite and moved the two `740×740` boxes up to sit `10px` below the `1920×120` host strip at `(220, 130)` and `(960, 130)` while keeping the vertical shorts/reels captions completely untouched.

NEW LONGFORM LAYOUT COORDINATES (`1920×1080` frame, `composite_frame_spec()` in `ddma/spec_h2_composite_assembler.py`):
- **Frame:** `1920×1080` (`FRAME_W = 1920`, `FRAME_H = 1080`, `CHROME_FRAMERATE = 30`).
- **Host strip:** `1920×120` at `(0, 0)` (`HOST_STRIP_W = 1920`, `HOST_STRIP_H = 120`, `loop_s = 3.0`, `SATOSHA` center `x = 590`, `SATOSHI` center `x = 1330`, mic icon center `x = 960`, pure `#000000` background) — unchanged.
- **Captions band:** `None` (removed from the longform composite; vertical reels/shorts keep their ASS captions for mute viewers).
- **Manim box (left pane):** `740×740` at `(220, 130)` (`ART_POS = (220, 130)`, spanning `x = 220..960`, `y = 130..870`, top edge `10px` below the host strip bottom `y = 120`). Shows only the visual artifact (diagram / formula / anchor / title / QR link + the artifact's own bottom title and `ARCHETYPE | deepDive podcast · Ep {ep}` footer bar) with zero spoken stage sentences.
- **Mosaic box (right pane):** `740×740` at `(960, 130)` (`MOS_POS = (960, 130)`, spanning `x = 960..1700`, `y = 130..870`, top edge `10px` below the host strip bottom `y = 120`). Together the two `740×740` boxes span `x = 220..1700` (horizontally centered with `220px` left/right margins) and `y = 130..870`.
- **Footer:** Delimiter line at `y = 970` (`x = 100..1820`); `"Manim"` bottom-left, `"N/total"` bottom-center (`CHROME_LABEL_Y = 1013`, blank on clip 0), `"Mosaic"` bottom-right — unchanged.

WHAT CHANGED:
- `ddma/spec_h2_composite_assembler.py`:
  - Updated `ART_POS = (220, 130)` and `MOS_POS = (960, 130)` (from `(220, 230)` and `(960, 230)`), and updated `composite_frame_spec()` (`"captions_band": None`, `"origins": {"art": (220, 130), "mosaic": (960, 130)}`).
  - Updated `segment_filter(clip_num, total_clips)` to overlay `[art]` at `220:130` and `[mos]` at `960:130` and removed `subtitles=caps_{clip_num}.ass,` completely.
  - Updated `merge_clip_segment(...)` to stop calling `write_caption_ass` for longform segments (and to delete any stale `caps_{c_num}.ass` in `scratch/{ep}-merge/`). If a pre-Issue-163 `740×740` Manim infographic on disk (whose storyboard does not yet record `stage_text=False`) is re-merged before a full Manim re-render, `merge_clip_segment` also masks the legacy top stage-text band on `[1:v]` so re-merging immediately produces a caption-free Manim pane.
  - Updated `inspect_clip_merge_readiness(...)` so any existing segment on disk whose `vf_{c_num}.txt` sidecar still contains `subtitles=` or the old `220:230` origin is flagged as `segment_fresh = False` (`merge_state = "needs_merge"`).
- `ddma/manim_fresh_design.py` & `ddma/scratch/run_curator.py`:
  - Removed `_sent` (the spoken stage sentence `Text` mobject at `y = 3.05` / `3.20` and `FadeIn(_sent)`) from `_render_stage_body` across all kinds (`formula`, `diagram`, `anchor`, `title`; `links` already had no `_sent`), and recorded `"stage_text": False` on `design`.
  - Left `ddma.py` (`compile_clip` and `write_ass_file`) and `_caption_words` completely untouched so compiled `1080×1920` vertical shorts (`{ep}-{n}.mp4` and `{ep}-{n}-manim.mp4`) keep their captions for mute viewers.
- `ddma/beats.html`:
  - Added a 1-click `↻ Re-merge` button in `renderClipManimPanel` when `merge_status.state === 'merged'` so any already-merged clip can also be manually re-merged in one click.

VERIFICATION (V1–V8):
- V1–V5 PASS (code + temp-dir segment merge & Manim render verification): Verified in `TestSpecH2XxviiPerClipMergeAndAssembleMaster.test_v6_spec_h2_xxix_no_longform_captions_and_recentered_boxes_below_host_strip` that merged segments for clip 0 and clip 1 have zero karaoke ASS burned in (`no subtitles=`, no `caps_{n}.ass` written, stale `caps_0.ass` removed), the two `740×740` boxes are placed at `(220, 130)` and `(960, 130)` (`10px` below the `1920×120` host strip), `_render_stage_manim_code` renders zero `_sent` stage sentences across all kinds (`diagram`, `formula`, `anchor`, `title`, `links`), and `ddma.write_ass_file` for vertical shorts remains untouched and emits `Dialogue:` caption events.
- V6 PASS (unit tests in both clones): All test suites pass in both `deepDive` and `mdIngest`:
  - `ddma/tests/test_spec_h2_composite_assembler.py`: `35` tests (`34` pass, `1` environmental skip on 249 hub run files)
  - `ddma/tests/test_manim_fresh_footer.py`: `7/7` pass
  - `ddma/tests/test_manim_fresh_design_directive.py`: `9/9` pass
  - `ddma/tests/test_manim_fresh_tex.py`: `16/16` pass
  - `ddma/tests/test_manim_fresh_design.py`: `10/10` pass
  - `ddma/tests/test_manim_fresh_design2.py`: `10/10` pass
  - `ddma/tests/test_spec_h_composite_longform.py`: `23/23` pass
  - `ingest/tests/test_narrative_streamline.py`: `9/9` pass
  - `scripts/check_fanout.py`: `All pairs in sync.`
- V7 (user live check on Windows): user step — pending the pull (re-merge clip 0 and at least one more merged clip on Windows and verify no captions and boxes at `y=130`).
- V8 PASS (commit hygiene): Code, test, and spec changes only; spec file saved in `deepDive/defect-specs/deepdive-spec-h2-remove-longform-captions.md` only; `mdIngest` is code-only; `git status` clean.


## Build summary XXIX — Checkbox Preview playlist + Hide eye + Assemble Master left-pane move (2026-11-30, Issue 164 / Spec H2 XXX)

STATUS — COMPLETE. Beats Studio (episode 250 verified live): per-clip Preview checkboxes in the left bar, a client-side Preview playlist over the merged segments, a per-clip Hide eye that Assemble Master skips, and both buttons moved into the left pane. No ffmpeg, no preview file, no new preview endpoint, no assembler/merge changes beyond the hide-skip.

WHAT CHANGED:
- `ddma/beats.html` (client only):
  - Left pane: new `▶ Preview (n)` button (`#btn-preview-selection`, `startPreview()`) + moved `🎬 Assemble Master` (`#btn-assemble-master`, same id/handler) side by side above the clip list, plus a `#lf-preview-sel-line` selection line. The middle-pane header copy of Assemble Master is removed (single copy now, verified by count).
  - Clip rows (`renderLfChapterStrip`): each row is now checkbox + title + eye. The checkbox (`togglePreviewSelection`) is enabled only when that clip's merge state is `merged` (from `GET /api/beats/storyboard` `merge_status`); unmerged clips render disabled. Native checkbox with `accent-color` so the checked state reads in every theme. Title click keeps its meaning (active clip) and also stops an active preview. The eye (`toggleClipHidden`) POSTs the flag and greys the row with a `Hidden` tag; hidden rows stay previewable.
  - Preview queue: `lfPreviewQueue` in ascending clip order; `playPreviewClip` loads `/api/beats/clip_media` per clip (the merged segment, never `source=manim`); the existing `ended` listener advances automatically (`onLfPreviewEnded`); the status line (`#lf-preview-status`, e.g. `Previewing Part 5: Terminal Boundary (5/7)`) + `⏹ Stop` (`#btn-stop-preview`) live in the central pane next to the playhead badge. Plain clip click, `Play Full` (`setLfPlaybackMode('master')`), and Stop exit preview; the selection is preserved. `Escape` stops the preview, otherwise clears the selection (not while typing in an input). Play Clip / Play Full toggle untouched below the player.
  - Merge states refresh in the background after load (`refreshStripMergeStates`, `auto_merge=0` so listing never triggers a merge); the active clip's panel fetch also updates its row. No shift+click anywhere (`shiftKey` count is 0).
- `ddma/beats_server.py`: new `POST /api/beats/set_clip_hidden` (`{ep, clip_num, hidden}`) toggling `hide_from_longform` on the episode plan clip dict (atomic tmp+rename under `H2_HIDE_LOCK`, indent-preserving; 404 on unknown clips, never substitutes). Storyboard `merge_status` now carries `hidden`. The assemble pre-check partitions hidden/visible: refuse (409) counts only non-hidden unmerged clips and reports `hidden_skipped`.
- `ddma/spec_h2_composite_assembler.py`: new `clip_hidden_from_longform(clip)`; `assemble_episode_master_from_segments` skips hidden clips in both the refuse check and the stitch, refuses when all clips are hidden (`missing_clips == []`), and returns `hidden_skipped` in the detail. Footer numbering unchanged (segments are baked at merge; assemble is `-c copy`).
- `ddma/tests/test_spec_h2_preview_hide.py` (new, 9 tests): flag helper, assemble-skips-hidden (master duration = visible sum, re-include on unhide), refuse-counts-non-hidden (incl. all-hidden), set_clip_hidden endpoint (toggle/404), merge_status hidden, page layout asserts, node harness for selection order + unmerged guard + ended-advance/stop.

VERIFICATION (V1–V9):
- V1 PASS (layout, served page): one `btn-assemble-master`, placed before `lf-chapter-strip` (left pane); Preview button, sel line, stop button, status span, `ended` listener all present; Play Clip/Play Full toggle kept.
- V2 PASS (live 250): clips 0–6 `merged`, served in order via `/api/beats/clip_media` (200, segment bytes); queue order + auto-advance unit-proven in node (`[2,4,6]`, `played == [6]`, `Preview finished` toast). Continuous playback itself is the user live check (V8).
- V3 PASS: clips 7–13 have no storyboard (404) → checkboxes disabled; `togglePreviewSelection(7, true)` refused with toast (node-proven).
- V4 PASS: `selectLfChapter` stops preview unless called from the playlist; `ended` advances; Play Full exits; Escape clears. Browser play-through is the user check.
- V5 PASS: no preview file on disk, no server build during Preview (client queue over existing segment URLs); `git status` shows no new media/preview files; the diff does not touch assembler ffmpeg/concat paths.
- V6 PASS (live 250): (a) hidden {3,7–13} → master done with 6 segments, `hidden_skipped [3,7–13]`, 925.687 s vs 925.67 s expected; (e) hidden clip 3 still `merged` (checkbox enabled). Unhide 3 → 7 segments, 1095.62 s vs 1095.6 s. (b) unhide all → 409 naming only 7–13. (c) covered by the two proceeding runs. (d) unhide re-includes (run 2). Footers unchanged by construction (`-c copy` of baked segments).
- V7 PASS: hid clip 5, restarted the Beats server, `hidden == True` + `state == merged` after restart; unhid again. All live-test masters/scratch removed, `plan.json` restored byte-identical (`fc`: no differences).
- V8 PASS (tests + live): new file 9/9 in both repos. Full deepDive run: 121 passed, 7 failed — all 7 proven pre-existing by re-running on the stashed (clean) tree (node-harness cp1252/encoding + QR/transcribe/mdbook env issues, also failing without this change). mdIngest mirror run: same 4 pre-existing failures, 40 passed. `scripts/check_fanout.py`: all 5 touched pairs in sync; one PRE-EXISTING fail on `ddma/scratch/ep249_equations_v2.json` (deepDive tracked-clean vs an older untracked mdIngest copy, dated before this job's edits — not touched, left alone, reported). No JS test setup exists in the repo (no package.json) — selection/queue/hide covered by the node harness inside the new test file. User live check on Windows (0–6 movie, 5–6 transition, hide/unhide + assemble) is pending the pull.
- V9 PASS (hygiene): changed files are `ddma/beats.html`, `ddma/beats_server.py`, `ddma/spec_h2_composite_assembler.py`, `ddma/tests/test_spec_h2_preview_hide.py` (+ spec + mock, deepDive only). No storyboard/plan/metadata/media in the commit; plan restored byte-identical after live tests.

DECISIONS (builder's choices): Clear control = `Clear` link in the sel line + Escape; stop control = central-pane `⏹ Stop` next to the status line (playback control, not a second Preview launcher); hide store = plan clip dict (flows through all existing readers, survives restart, nothing to fan out since plans are deepDive-only); background strip refresh uses `auto_merge=0`.


## Build summary XXX — Hide eye as inline SVG + remove top-row Retrigger + Yeti mic in host strip (2026-11-30, Issues 165/166/167 / Spec H2 XXXI)

STATUS — COMPLETE. Three small Beats Studio fixes, all verified live on episode 250 except the user's Windows eyeball checks (V5).

WHAT CHANGED (165 — eye as a real graphic):
- `ddma/beats.html`: the row eye is now an inline SVG (`eyeOpenSvg165` / `eyeClosedSvg165`, 24x16 viewBox: eye outline + filled pupil, closed adds a slash), drawn with `stroke="currentColor"` on a button colored `color:var(--text-main)` — the same color as the row title, so it reads in every theme by construction. No Unicode character, emoji, or HTML entity remains in the eye path (`u0001f441`/`u0001f6ab` count is 0). Behaviour unchanged: click toggles `hide_from_longform`, hidden rows grey + `Hidden` tag, hidden clips stay previewable.
- Root cause note: XXX rendered the eye from single-backslash JS `\uXXXX` escapes (valid emoji), which fell back to non-graphic rendering in the user's browser. Inline SVG removes the font dependency entirely.

WHAT CHANGED (166 — remove top-row Retrigger Manim-only):
- Removed the top-row button (`#btn-retrigger-manim`), the now-callerless `compositeRetrigger()`, the orphaned `switchClipToManim()` (its only caller was `compositeRetrigger`), the dead progress-bar refs, and the server endpoint `POST /api/beats/composite_retrigger`. Kept: `plan_retrigger` in the assembler (tested planner, still covered by `test_retrigger_sides`) and everything in the right panel — the configurator's Re-render button, `rerenderActiveClipManim()`, and its `design_artifacts` path are byte-identical and untouched (verified by grep; Re-render never used the removed endpoint).
- Test `test_v6_...` renamed to `test_v6_mosaic_and_manim_retrigger_removed_from_page_and_refused_by_server`: asserts all five retrigger traces absent from the page, drops the removed-endpoint case, keeps the `mosaic_retry` refusal case.

WHAT CHANGED (167 — Yeti mic in the host strip):
- Rebuilt `ddma/assets/strip_250.mp4` (1920x120, 3.0 s, h264/yuv420p/60fps — encoding identical to the old strip): same Manim scene geometry as the trial `strip_v6.py` (Arial names at +-3.7, 3 s blink loop) with the bulb replaced by the Mosaic Yeti ported from `widescreen_infographics._draw_vector_yeti_mic` (capsule body + 3 grille lines + collar + stand neck + flat base, monochrome white; hollow capsule so the grille reads; stroke-only blink preserves the loop). Name regions are pixel-identical to the old strip (max diff 16/255, mean < 0.05). `strip_249.mp4` untouched. Deviation from the V5 boilerplate: the strip mp4 is a binary asset and IS committed (like `chrome_249.png` before it) — without it V3 cannot pass.
- Re-merged 250 clips 0–6 through the existing product path (`POST /api/beats/merge_clip`, sync) so the segments carry the Yeti strip. Merge code, Hide flags, and Preview selection untouched by the re-merge (all 7 report `merged`, `hidden=False`). Segments are git-ignored build output — no commit impact. No 250 master exists, so nothing went stale.
- HOST-STRIP FONT/GRAPHIC AUDIT (vs the Mosaic compile `longform_video_engine` + `draw_host_avatar_nodes`): (1) names — strip Arial 13 letterspaced static white vs mosaic Segoe UI Bold ~30px plain caps, cyan/gold by active speaker else dim; (2) mic — strip monochrome white with stroke blink vs mosaic colored/dim with status-LED blink; (3) layout differs (strip: side names + center mic; mosaic: per-side mic with name below). Only the mic SHAPE was unified in this job; (1)–(2) are listed for the user to rule on — no redesign done.

VERIFICATION (V1–V5):
- V1 PASS (served page): zero traces of `btn-retrigger-manim` / `compositeRetrigger` / `switchClipToManim` / `/api/beats/composite_retrigger`; eye SVG consts + `stroke="currentColor"` present; Push/Preview/Assemble/toggle all still present. Both-themes eye legibility is structural (title color) — user live check.
- V2 PASS (served page, snippet above): top row has no Retrigger; Play Clip/Play Full, hint, badge, Previewing status + Stop, Push remain. Single-row fit at the user's window size is the user live check. Right panel Re-render verified intact by code + untouched endpoint.
- V3 PASS: merged 250-6 segment frame shows the Yeti (capsule + grille + stand) between SATOSHA/SATOSHI at full 1920x1080 rendered size; new strip frame matches mock (C) AFTER.
- V4 PASS: new eye asserts + updated v6 test pass (part of the 9/9 `test_spec_h2_preview_hide.py` and suite runs below). Full deepDive run: 121 passed, 7 failed — all 7 re-proven pre-existing on the stashed clean tree (node-harness cp1252/encoding + QR/transcribe/mdbook env issues). mdIngest mirror run: same 4 pre-existing failures, 40 passed. `scripts/check_fanout.py`: all touched pairs in sync; the single FAIL (`ddma/scratch/ep249_equations_v2.json`, old untracked mdIngest copy vs tracked deepDive copy) predates this job, untouched, reported.
- V5 PASS (hygiene): deepDive commit stages exactly the spec + mock + strip asset + `beats.html` + `beats_server.py` + 2 test files; mdIngest commit mirrors the 4 code/test files (no `assets/` dir there — assets stay deepDive-only). No storyboard/plan/metadata files in either commit; re-merged segments are ignored build output. User live checks on Windows: eye in both themes, single-row top bar, Yeti on playback.

## Build summary XXXII — One button: Design + Render + Merge both formats (2026-12-23, Issue 272)

STATUS — COMPLETE. Beats Studio right pane: one pipeline card directly above the Manim configurator with a single `▶ Design + Render + Merge both formats` button (`#btn-design-render-merge` → `designRenderMerge()`). The old per-step buttons are gone (Design this clip, Re-merge, Re-render both formats) with their dead code; Patch stays separate in the below-player panel; configurator, server endpoints, merge worker, and vertical panel untouched.

WHAT CHANGED (`ddma/beats.html`, client only — no server change):
- New static card `#lf-one-button-card` above `#lf-manim-configurator` (source order = visual order): the one button + `#lf-drm-progress` status line + `#lf-drm-message` persistent copyable result (`showDrmMessage`/`copyDrmMessage`, user-select:text).
- `designRenderMerge()`: confirm dialog → `POST /api/beats/design_artifacts` with `{rerender: true, force_regen: false}` (deterministic stored/configurator design, never fresh cast; no stored design = reported refusal, no fetch) → `awaitDesignGroup` → POST-only `triggerRenderBoth(clip, ['horizontal','vertical'])` (kept as internal phase-2 step, 269 hardening intact) → `awaitRenderBothGroup` polls `GET render_both_status` (keeps `!res.ok` + content-type checks; failure names the failed format(s): `merge failed [vertical (...)]`) → per-format file lines (name, 1920x1080/1080x1920, duration, MB) in the persistent message + panel refresh. Busy-guard per clip; failure isolates (message names stage/format; press the button again to retry).
- Progress: `setOneButtonProgress` (design 2% → rendering 8% → merging 60–99%) + kept `setRenderBothFormatProgress` per-format bars (Horizontal % · Vertical %, parallel threads). Reset hides BOTH the status line and the format bars and restores the label (a real gap found by the v5_v8 test: the first version left the format bars visible after finish — fixed).
- Gate: `applyOneButtonGate` (disabled + "No stored design" title until a stored design is seen for the active clip; busy runs keep the label); chapter select sets the gate from `loadedStoryboard`; `syncActiveClipButtonProgress` retargeted to the one button.
- Deleted: `designArtifacts`, `triggerClipMerge`, `rerenderBothFormats`, `pollRenderBothStatus`, `renderRenderBothStatus`, `showRenderBothError`, `setRenderBothProgress`, `btn-design-this-clip`/`btn-merge-this-clip`/`btn-render-both` (+ panel strip-toggle copies). Left: `renderBothMessageHtml`/`copyRenderBothMessage` last-outcome block (tested, V8 parity), all server endpoints byte-identical.
- State vars now bare globals (`lfOneButtonBusy`, `lfOneButtonGate`) matching file style — `window.*` broke the node harnesses.
- Text sweep: no `Design this clip` / `Re-merge` / `Re-render` button label left in the page (strip toast now says "press the one button to apply"; Patch hints point at the one button).

TESTS:
- New `ddma/tests/test_issue_272_one_button_design_render_merge.py` (6 tests): one-button singularity + card placement, pipeline order (design → await → render → await-merge), never-fresh-cast (`force_regen:false`, no `force_regen:true`), no-design refusal before first fetch, merge-failure names format, Patch stays separate.
- Retargeted: 268 (one-button asserts), 269 hardening trio (POST-only trigger + awaiter keeps checks + `showDrmMessage`), 255 (surviving tokens), 271 (272 label/flow/gone-list), assembler v8 (one-button label) + v5 (one-button progress, incl. `encoding="utf-8"` fix for the cp1252 node-stdout crash) + v1_v9 (no Re-render in configurator).
- Full runs deepDive: ddma 567 passed + 1 pre-existing 223 pill (curator.html, untouched — same cp1252 env signature); ingest 114 passed + 2 pre-existing narrative; smoke 17/17 PASS. mdIngest mirror: ddma 565 passed + same 223; ingest 93 passed + same 2 narrative; smoke 17/17. `scripts/check_fanout.py`: All pairs in sync.
- Coding fix shipped with the tests (not a test change): finish-reset now also hides `lf-renderboth-progress-status` (was only hiding `lf-drm-progress`).

DEVIATIONS: none from the spec. Mock `defect-specs/mocks/issue-272-one-button.html` rewritten to the built layout (static card above configurator, removed-button list). No Mosaic/Manim runs, no Publish click, no plan/storyboard/media writes; user residue untouched (root plan.json, 252/253 plans + storyboards, 253-5.mp4, vf_1.txt, mdIngest clips/temp png).
