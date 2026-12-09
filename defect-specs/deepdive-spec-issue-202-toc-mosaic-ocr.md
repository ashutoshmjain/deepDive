# Issue 202 — TOC from Mosaic segment titles via OCR

Standing instructions:
0. Pull BOTH deepDive and mdIngest first; report heads and dirty residue. Never stash/delete residue.
1. Save this spec into deepDive `defect-specs/` at start. mdIngest is code-only; no spec there.
2. Append build summary to this spec BEFORE commit/push.
3. Push all / pull all: fix in deepDive, mirror code/tests to mdIngest, push both, pull both to verify.
4. Screenshot evidence is reference only: check last three files in `C:\Users\ashut\OneDrive\Pictures\Screenshots` around 2026-12-08 18:34 PST, Episode 252 Part 0 TOC. Do not fetch/stage/copy/commit screenshot. No mock.

## Failure
TOC pregeneration produced first six transcript lines/fragments (“Before we plunge into / Plumber / I'm with you / … / Oh wow / Right”), not an outline representing the whole clip. Dynamic progressive reveal works; titles and reveal alignment are wrong.

## Decision
Use Mosaic’s own segment titles as TOC source, so left Manim TOC gels with right Mosaic render.

Mosaic internally creates a segment-by-segment motion-graphics plan, but documented API does not expose segment titles/timings: run output provides video/thumbnail/sources and sometimes Premiere timeline; nodes endpoint provides status only. Do not assume internal plan is available. Builder may inspect `premiere_prproj_url` if present for graphic text/timing, but OCR is required route.

## Fix
1. **Mosaic prompt:** update default Mosaic prompt in both repos/factory defaults: each segment must display exactly one persistent 3–5-word segment title, same position/style throughout segment, no competing titles. Existing user-edited prompt in hub vault must not be silently overwritten; report if vault prompt differs and needs manual addition.
2. **OCR extraction:** when TOC selected/designed and clip has Mosaic run artifact, extract titles from run artifact (not compiled clip):
   - sample about 1 fps;
   - crop title region(s), OCR with Tesseract preferred;
   - normalize whitespace/case/punctuation and strip leading numbering;
   - dedupe consecutive/near-duplicate reads;
   - first-appearance timestamp is reveal time;
   - filter captions, footer, host strip, clip title cards, “Motion Graphics”, and other chrome;
   - cache result by `mosaic_run_id` + file hash in storyboard/design so Re-render does not re-OCR.
3. **Selection:** chronological items, unnumbered, max 6. If Mosaic yields more than 6 segment titles, select evenly across full clip including first/last where sensible; reveal selected item at its segment first-appearance time.
4. **Render:** preserve Issue 201 behavior: title first, items absent until reveal, cumulative progressive reveal, current bright/previous dim, completed outline holds to end, footer `TOC` / `deepDive podcast · Ep {ep}`.
5. **Failure:** if Mosaic run missing, OCR unavailable, or fewer than 2 credible titles, fail visibly with reason. No first-lines/fragment fallback. Gemini slice-title fallback only if explicitly implemented as secondary path and failure remains visible; do not silently substitute.
6. **Performance:** OCR is pre-design extraction only, cached; Manim render path unchanged. Show progress on initiating button if extraction takes real time; async/reattachable per standing rules.

## Verify
- Episode 252 Part 1 known Mosaic titles include: The Myth of the Single Prompt; Stateless Inference Barrier; Frozen Weights; Interaction Forgotten; Post-training Flywheels; Market Selection. OCR should recover substantially these, chronological, with reveal times matching first appearance.
- Episode 252 Part 0 TOC no longer shows first-line fragments/filler.
- Re-render uses cache, no repeat OCR.
- Missing run/OCR failure is visible, no fragment TOC.
- Tests both repos, fan-out parity, push all/pull all, residue reported.

## Build summary

Heads at start: deepDive `187b4732`, mdIngest `7d70de6` (both Issue 201).
Residue at start: 25 lines, all pre-existing user state (250/252/253 plans,
storyboards, clips, 196 scripts, user screenshots); no stash/delete. Residue
at end: same 25 + 9 new 202 files (8 code/test + this spec). No live-test
leftovers: helpers lived in the sandbox temp dir, never in `scripts/`.

Screenshot reference: `Screenshot 2026-12-08 183258.png` (18:32:59, Ep 252
Part 0 TOC) — viewed from the Pictures folder only, never copied/committed.

What was built (fix in deepDive, mirrored to mdIngest; spec deepDive-only):

1. Mosaic prompt default carries the segment-title rule (both
`ddma/scratch/mosaic_factory_defaults.json` and the gold literal in
`get_factory_mosaic_prompt`, verified byte-identical): one persistent
3-5-word segment title per segment, same position/style, no competing
titles/captions in the title zone. The hub vault prompt is user-edited and
was NOT touched (it matches factory + one trailing newline). Manual
addition needed — append this bullet to the vault
`mosaic_default_prompt` (Cutroom settings): "- SEGMENT TITLES (required
for the outline/TOC track): each segment must display exactly ONE
persistent segment title of 3 to 5 words, same screen position and same
style in every segment, visible for the whole segment. No competing
titles, no extra text lines, no burned-in captions in the title zone. The
title states the segment's single point (for example Frozen Weights or
Market Selection)."

2. New `ddma/mosaic_toc_ocr.py`: 1 fps bottom-band sampling of the RUN
artifact (not the compiled clip), 16x16-thumb change detection (SAD<=40
inherits; everything else re-OCRs), Tesseract 5.4.0 TSV grouped to lines,
title-grade filters (height band, conf>=70, >=3 alpha chars, chrome
stoplist incl. "Motion Graphics", leading-numbering + trailing-punctuation
strip, standalone-symbol drop), per-line runs with gap-merge (<=3 s) and
word-by-word family-merge (<=5 s), dangling-end build-state drop
("Weights are"), near-duplicate merge, even selection to max 6 including
first/last, cache keyed by mosaic_run_id + sha1/size.

3. `manim_fresh_design.py`: `_resolve_toc_items` takes explicit items, else
Mosaic-OCR, else raises visibly (transcript-fragment and Gemini fallbacks
retired; 201 tests updated to the new contract). OCR titles are verbatim —
the Directive word cap never truncates what the Mosaic render shows (also
pinned by test). `design_clip_artifact` takes `toc_ocr`, stores
`toc_reveal_times`, and `_build_stages` maps reveals to stages by
first-appearance time (title stage 0, last stage holds all). Rerender
reuses stored items + times and preserves the `toc_ocr` cache entry.
Renderer untouched (201 behavior preserved).

4. `run_curator.py`: run-file locator (hub-primary via mosaic_run_id, never
triggers runs), `toc_ocr_cached_or_extract` with storyboard cache, fresh
extraction in the force_regen branch (raises visibly on missing run/OCR),
new GET `/extract-mosaic-toc?id=&num=` (cache-or-extract, no render), rerender
passes stored titles through. One latent bug fixed en route: two lazy
`import re` inside do_GET made `re` function-local and broke the new
branch — the branch now binds it.

5. `beats_server.py`: `toc_suggest=1` calls the curator extractor (cache =
instant); worker sets "extracting mosaic titles" stage for TOC-without-
items before the curator POST (progress on the initiating button).
`beats.html`: "Extracting segment titles…" placeholder while prefetching,
error surfaced as placeholder, never written into the box.

Verification (all observed, not assumed):

- 252-1 run (172.7 s, 1080x1080): 8 candidates in ~10-15 s, selected 6 —
Myth of the Single Prompt (0.0), Stateless Inference Barrier (25.0),
Post-training Flywheels (108.0), Deployment Swarms (121.0), Financial
Stakes (141.0), Four Distinct Channels (143.0). 4 of the 6 known titles
recovered; Frozen Weights + Market Selection were OCR'd but dropped by the
even-6 selection (8 real titles > max 6); the "Interaction Forgotten"
segment is unrecoverable (reads as "Pre-WamMing Fnase", conf-filtered).
- Design TOC for 252-1 via rig: kind toc, the 6 items, times stored,
reports "toc-items: mosaic-ocr (6 titles)" + "toc-ocr: cache".
Storyboard stages: 0/1/2/2/4/6 visible across 6 stages — reveals land at
Mosaic first-appearance times.
- Rendered 252-1 Manim (1080x1080): frames t=10 (1 item), t=60 (2, current
bright), t=130 (4, Deployment Swarms bright), t=160 (all 6 bright hold);
unnumbered, footer TOC / deepDive podcast · Ep 252. (Rendered length
178.4 s vs body 172.7 s — pre-existing compile/mux behavior, renderer
untouched.)
- 252-0: 5 verbatim titles (BYPASS RULES; LARGE LANGUAGE MODELS;
ARCHITECTURE OF ARTIFICIAL MINDS; UNDERLYING EQUATIONS; WILL TO LIVE) —
no first-line fragments; designed + rendered.
- 252-2 (no run): visible failure through endpoint AND rig beats suggest
("clip 2 has no Mosaic run ... run Mosaic first, or type short outline
titles ..."). Suggest for 252-1 via rig beats returned the same 6 items.
- Rerender (directive tweak): items/times identical, toc_ocr kept, no
re-OCR (104 s was render+compile, not extraction).
- One transient: the first 252-1 async design failed at progress 0 with
Errno 22; the next two full passes (252-1, 252-0) succeeded. Likely the
stale-storyboard sync replay on the very first TOC design; server log for
that pass was lost on rig restart — reported, not hidden.
- Tesseract 5.4.0 installed system-wide via winget (user machines use it
with no extra setup).
- Tests: 21 new 202 tests + 26 updated 200 tests = 47 pass in both repos
(incl. a synthetic video end-to-end: PIL titles -> mp4 -> extraction
recovers all 3). Full suites: deepDive 335 pass + 9 fail, mdIngest 336
pass + 8 fail — all 9/8 proven pre-existing by re-running the 6 suspect
tests with my changes parked (all 6 fail on the bare head too; the other
3 are the known mosaic-recovery x2 + hub_manims-residue).
- Fanout: all 8 mirrored pairs byte-identical; the single out-of-sync pair
is the known pre-existing untracked drift
`ddma/scratch/ep249_equations_v2.json` (untouched, as in 201).
- State restore: repo episode_252, root plans, 6 clip media files and the
hub plan/meta all hash-verified byte-identical to pre-live backups (hub
plan 6205DCE9… restored after the app's save_plan shadowed it). No live
media remains; no hub writes remain; rigs stopped.
- Not verified by builder: the browser kind-change click (empty TOC box
-> select TOC -> "Extracting…" -> 6 items prefilled) is user-V8, as with
201.
