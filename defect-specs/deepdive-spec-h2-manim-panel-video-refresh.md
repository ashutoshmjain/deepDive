## Standing instructions — apply to every job from this prompt file

1. **Save the spec.** At the start of the job, copy this prompt file into the repo's `defect-specs/` folder (deepDive only — mdIngest is code-only, no spec files there), using the target filename in the first line below. The spec is tracked in the repo alongside the code.
2. **Update the summary before pushing.** After the work is done and verified, append the build summary to the relevant spec (here: Spec H2, as the next numbered summary — determine the number from the current Spec H2 file, do NOT hardcode it) BEFORE any commit or push — the summary travels in the same commit as the code, never after it, never separately.

# Prompt: Manim panel video must refresh to the newly rendered file after a Re-render

Copy this file into `defect-specs/` as `deepdive-spec-h2-manim-panel-video-refresh.md` (freshness check: read the current Spec H2 file first; if a newer Spec H2 summary exists, append this as the next build summary instead of overwriting). Then implement it exactly as written.

## Context (verified live 2026-11-28; code refs at deepDive 04beeb3a / mdIngest 7d2d8557 — re-verify at the pulled head, paths and names may have moved)

Beats Studio, episode 250, clip P1 "Ultimate Anchor". The user re-rendered clip 1 as a Ground zero diagram via the configurator (Kind=DIAGRAM, Diagram=Ground zero, Directive cleared first — the Directive had to be cleared first because a stored Directive that forces a kind overrides the configurator Kind; that precedence is known behavior and is NOT this issue). The design + stages LANDED: the center panel shows "Diagram: groundzero", "Manim ready - 6 stages, 134.65s - 250-1-manim.mp4", Stage 1 TITLE + Stages 2–6 DIAGRAM, "Last outcome: kind-forced: diagram; diagram-picked: groundzero", and the configurator holds DIAGRAM / Ground zero.

But the Manim panel VIDEO still shows the OLD anchor. Verified live at 0:29, 1:00, 1:31, 1:59 and in fullscreen, after a hard refresh: large centred "ULTIMATE ANCHOR", "ANCHOR / deepDive podcast" bar, "Archetype: KineticVector" — no diagram anywhere in that video. The main player is NOT the diagram either: its footer bar reads left "Mosaic", right "deepDive podcast" (clip 1's visual_source=mosaic, so clip_media correctly serves the Mosaic; the dot cluster there is the Mosaic's visual, not the diagram). So the diagram video reaches NEITHER player. A full server restart (all four servers stopped — ports 8088, 8000, 8001, 3000 confirmed closed — then restarted) produced NO CHANGE, so this is NOT a server-side cache.

Standing rule (user, 2026-11-28): ALWAYS identify a video by its FOOTER BAR, never by the visuals alone — the footer tells Manim vs Mosaic and which design it is. The earlier misread (calling the main player's dot cluster a diagram) came from judging by the picture instead of the footer.

Related: the Manim panel video uses a Manim-only lookup — `find_manim_clip_media` (beats_server.py:431), routed from the clip_media handler when `source=manim` (beats_server.py:602-603), requested by the Manim panel video (beats.html:520). This issue is the follow-on: the lookup now serves Manim, but it serves the STALE (old anchor) Manim file after a Re-render, not the newly rendered diagram.

## Where

Beats Studio, episode 250, clip P1 "Ultimate Anchor" — the Manim panel video (small player under "MANIM - PART 1", beats.html:520), served via `/api/beats/clip_media?ep=&clip_num=&source=manim` → `find_manim_clip_media` (beats_server.py:431).

## Finding

After a Re-render that lands a new design + stages, the Manim panel video does not refresh to the newly rendered file — it keeps playing the previous design's video. The root cause is NOT yet proven. Three hypotheses, in the order to check them:

(a) The Re-render never wrote the new video file to disk — the design + stages metadata updated, but no new `clips/250-1-manim.mp4` (1080×1920) / `clips/250-1-infographic.mp4` (740×740) was written. Check the files on disk: mtime, size, and content vs the old anchor.
(b) The new file WAS written, but to a different path than `find_manim_clip_media` resolves — so the lookup keeps finding the old file. Trace the lookup for ep=250, clip_num=1 and compare the resolved path against where the Re-render wrote.
(c) The lookup resolves to the right path, but the panel video URL has no cache-buster, so the browser serves a cached copy. Least likely — a hard refresh plus a full server restart already ruled out the obvious caches — but verify the URL the panel requests before and after a Re-render.

## Fix

1. **Investigate first.** Determine which of (a), (b), (c) is the cause, with file:line evidence, and record it in the build summary. Do not guess — check the files on disk and trace the lookup at the pulled head.
2. **Fix the cause.** If (a): make the Re-render (and "Design this clip") write the new video file(s) and record the write in the design outcome. If (b): make the lookup resolve to the path the render writes (or make the render write to the path the lookup resolves) — one canonical path, no second copy. If (c): add a cache-buster to the panel video URL (e.g. the design's mtime or a version query) so a Re-render always fetches the fresh file. Fix only the cause found; do not change the other two paths.
3. **The panel video must match the stored design.** After a Re-render (or "Design this clip"), the Manim panel video must play the file for the design the panel shows (kind + stages). A design change that the panel displays but the video does not play is the defect.
4. **Do NOT change the top player.** The top player (beats.html:229) keeps its current behavior — plain clip_media, following `visual_source`. It is not part of this fix.
5. **Do NOT change directive precedence.** A stored Directive that forces a kind still overrides the configurator Kind (clear the Directive first to change Kind). That is known behavior, not this issue.
6. **Do NOT trigger any Mosaic runs.** No substitutions. No auto-assemble, no auto-push.

## Guardrails

- Pull all first (both deepDive and mdIngest clones), restart all four servers from the pulled tree, then implement. Commit + push all when done (push all / pull all; mdIngest is code-only, so a code change fans out to both).
- Scope: the fix is episode-agnostic; VERIFY on episode 250, clip 1 (the clip under the user's eye). No other episode touched. No Mosaic runs anywhere in this job. No hub writes.
- Do NOT touch the Manim templates, the directive-precedence behavior, or `visual_source`.
- Root plan files (`ddma/plan.json`, `ddma/docs/plan.json`) stay uncommitted, as instructed.
- STOP rule: if the investigation shows the render path does not write the video file at all (hypothesis (a) with no write anywhere), report that and the smallest fix before building on it — do not paper over a missing file with a lookup change, and do not invent a second copy of the video.

## Verify (report PASS/FAIL per step, with the evidence)

- V1 — Reproduce + root cause: with the current code, confirm the defect (panel shows Diagram: groundzero in the design/stages but the panel video plays the old anchor — identify the video by its FOOTER BAR, not the visuals). Record which of (a), (b), (c) is the cause, with file:line evidence.
- V2 — After the fix, re-render 250-1 as a Ground zero diagram (Kind=DIAGRAM, Diagram=Ground zero, Directive empty): the Manim panel video must show the Ground zero diagram (diagram visuals; footer archetype DIAGRAM), NOT the old anchor. The design/stages must still show Diagram: groundzero. Identify the video by its footer bar.
- V3 — Reversibility: re-run "Design this clip" for 250-1 with the anchor rule (directive "anchor") → the panel video must show the anchor again (large "ULTIMATE ANCHOR", footer archetype ANCHOR). This proves the panel video now follows the stored design in both directions.
- V4 — Top player unchanged: the top player still serves per `visual_source` (Mosaic for 250-1, footer "Mosaic") and is not affected by the fix.
- V5 — No regressions: the Manim-only lookup still holds (the panel video never falls back to Mosaic/plain files — verify by grep + by playing the panel video for a clip with no Manim, which must show no video, not the Mosaic); the configurator Re-render still lands design + stages; no Mosaic runs; no hub writes; no auto-assemble and no auto-push; suites green (report the count; the 1 known pre-existing `test_mosaic_pipeline_recovery` error in an untouched file stays as-is — re-prove it pre-existing with the new code stashed if it is touched, otherwise leave it alone).

## Deliver

- Commit + push all (deepDive + mdIngest, code-only mirror for mdIngest).
- Append the build summary to Spec H2 as the next numbered summary (determine the number from the current Spec H2 file — do not hardcode it), with the root cause found, the V1–V5 results, and the commit hashes. The summary goes in BEFORE the commit/push.
- Reply with the summary only — one short message, no extra commentary.
