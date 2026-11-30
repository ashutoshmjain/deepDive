# deepDive prompt — Spec H2 XXIX: remove all captions from the longform; re-center the two 740×740 boxes below the host strip (Issue 163)

**Standing instructions (do not skip):**
1. At the start of the job, save this spec file into deepDive `defect-specs/` (the repo copy is `defect-specs/deepdive-spec-h2-remove-longform-captions.md`). mdIngest is code-only — no spec files there.
2. Append the build summary to the relevant spec BEFORE any commit or push, so the summary travels in the same commit as the code. The summary number is determined from the REPO spec file — do NOT hardcode it. (Follow the prompt-file header rule in AGENTS.md.)

## Issue 163 — the user's decision

The user decided (2026-11-30) to remove **all captions from the longform**:

- "effectively we have two sets of captions .. we dont want two .. In fact we dont want any of the captions in long form"
- Reason: "the reason we had captions in mosaic only compilations for the reels ( or shorts ) was , people normally start reels in mute .. so captions serve as way to let them know what is the reel about .. first fifteen seconds are crucial .. but in long form - in front of a TV , the unmute is default state .. so captions just eat away the screen real estate and distract the user from visuals .. I guess we can simply remove captions in long forms"
- Scope confirmed (2026-11-30): option 2 — "remove both sets .. and accordingly center the 740 x 740 boxes from Manim and Mosaic right below the host strip . Host strip stays"

## What "remove both sets" means

There are two caption sets in the longform composite (1920×1080). Remove **both**:

1. **The top-center karaoke ASS captions** — the yellow-current-word captions below the host strip, centered on the 1920-wide frame (at x≈960, y≈180). These are burned into the composite by the merge from `_caption_words` (`build_caption_ass` / `write_caption_ass` in `ddma/spec_h2_composite_assembler.py`). **The merge must stop burning them in.** The segment must have no karaoke text at the top.
2. **The Manim pane's stage text** — the spoken sentences rendered inside the square 740×740 Manim pane (upper side of the Manim pane). The Manim artifact must show only the visual — the title / diagram / formula / hook — **without the spoken sentences**. The stage text is part of the Manim render (`manim_fresh_design.py` / `manim_infographic_engine.py`); it must not be rendered into the longform Manim artifact.

## What stays

- **The host strip stays** — 1920×120 at the top (SATOSHA / SATOSHI + mic), unchanged.
- **The footer stays** — at the bottom (delimiter above; Manim left / "N/total" center / Mosaic right), unchanged.
- **The two 740×740 boxes stay** — Manim left, Mosaic right — but they move up (see Layout below).
- **The reels/shorts KEEP their captions.** The compiled vertical clips (`{ep}-{n}.mp4`, 1080×1920) and their Manim (`{ep}-{n}-manim.mp4`) are for mute viewers — their captions (including the ASS captions burned into the compiled short) are unchanged. Only the **longform** (merged segments `{ep}-{n}-segment.mp4` + the master assembled from them) loses its captions. Do not touch the Cutroom compile path or the short's caption rendering.

## Mockup — the design authority (no guessing)

The mockup below is the **design authority** for the new longform layout. Build the segment to match it exactly.

![mock-longform-no-captions-163.png](mock-longform-no-captions-163.png)

**Exact coordinates (1920×1080 frame):**
- Host strip: 1920×120 at (0,0) — SATOSHA left, mic icon center, SATOSHI right. Unchanged.
- **Manim box: 740×740 at (220,130)** — top edge 10px below the host strip (host strip ends y=120; box starts y=130). The box shows the artifact only (diagram/formula/title/hook + the artifact's own footer bar) — **no spoken sentences / stage text**.
- **Mosaic box: 740×740 at (960,130)** — top edge 10px below the host strip, same y as the Manim box. The two boxes span x=220–1700 (horizontally centered, 220px margins on each side) and y=130–870.
- **No karaoke captions anywhere.** Nothing at the top-center below the host strip. The y≈120–230 band that used to hold the karaoke is gone — the boxes moved up to close it.
- Footer: delimiter line at y=970 (x=100–1820); "Manim" bottom-left, "N/total" bottom-center, "Mosaic" bottom-right. Unchanged.
- The Manim artifact's own footer bar (inside the Manim pane, near its bottom: divider + archetype type left / "deepDive podcast · Ep {ep}" right) stays — it is part of the artifact, not a caption.

The mockup file is `mock-longform-no-captions-163.png` (in `defect-specs/` next to this spec). Copy it to WSL `~/github/` with this spec so the builder can see it. The coordinates above are the source of truth if the image and the numbers ever disagree.

## Layout — re-center the boxes below the host strip

Current layout (Spec H2 §2, verified in `spec_h2_composite_assembler.py`):
- Frame 1920×1080.
- Host strip 1920×120 at (0,0).
- Karaoke captions at y≈180 (below the host strip, centered at x=960).
- Manim 740×740 at (220,230). Mosaic 740×740 at (960,230). (Horizontally centered: 220px margins on each side; the two boxes span x=220–1700.)
- Footer at the bottom (delimiter + "Manim" / "N/total" / "Mosaic").

New layout (this spec):
- Host strip 1920×120 at (0,0) — unchanged.
- **No karaoke captions.** The vertical gap that held them (y≈120–230, ~110px between the host strip and the boxes) is **closed**.
- **The two 740×740 boxes move up to sit right below the host strip.** Their top edge sits just below the host strip (approximately y=120–140, not y=230). They remain **horizontally centered** (the same x positions — Manim at x=220, Mosaic at x=960, spanning x=220–1700 — unless the builder finds a reason to change them, in which case report it).
- Footer at the bottom — unchanged.

The builder computes the exact new y for the boxes (choose a clean value just below the host strip) and **reports the new layout coordinates in the build summary** (frame, host strip, Manim box, Mosaic box, footer). The composite frame spec (`composite_frame_spec` in the assembler) is the place that carries these numbers — update it, do not hardcode a second copy elsewhere.

## Scope

- Code only: the merge path (`spec_h2_composite_assembler.py` — `merge_clip_segment`, `build_segment_cmd`, `composite_frame_spec`, and the ASS burn-in) and the Manim infographic render path (the 740×740 infographic used in the longform — suppress the spoken-sentence/stage text there).
- **The longform Manim infographic is the 740×740 render (`{ep}-{clip}-infographic.mp4`), NOT the 1080×1920 vertical short (`{ep}-{clip}-manim.mp4`).** If the infographic and the short's Manim share a render path, suppress the stage text **only for the infographic (longform)** — do not change the short's Manim. If they are separate renders, change only the infographic render.
- **NO** change to the Cutroom compile path, the compiled vertical shorts, or the short's captions (those keep captions for mute viewers).
- **NO** change to the Mosaic run, the Mosaic visuals, or the Mosaic audio.
- **NO** change to the merge/assemble behaviour in Issue 160 (the per-clip merge and Assemble Master stay as they are — only the segment's content/layout changes).
- **NO** change to the caption data (`_caption_words`) — it is still needed for the reels/shorts. Only the longform stops using it. Do not delete the caption data from the plan.
- **NO** content file, **NO** episode plan hand-edit, **NO** change to the Manim design/choice (Kind, equation, diagram, anchor label/hook) — only the stage text rendering in the longform infographic is removed.

## Verification

- **V1 (the karaoke is gone):** Re-merge clip 0 of episode 250 (the merge must re-run after the fix). Play the merged segment on the user's Windows machine and confirm there is **no karaoke caption text** at the top-center (below the host strip) at any point in the clip — start, middle and end. The frame below the host strip shows only the two 740×740 boxes and the footer.
- **V2 (the Manim stage text is gone):** In the same re-merged clip 0 segment, confirm the Manim pane shows the artifact (title / diagram / formula / hook) **without the spoken sentences** in its upper area. The Manim pane is the visual only.
- **V3 (the boxes moved up):** Confirm the two 740×740 boxes sit right below the host strip (their top edge just below the host strip, not ~110px below it), remain horizontally centered, and the host strip and footer are unchanged. Report the new layout coordinates (frame, host strip, Manim box, Mosaic box, footer) in the build summary.
- **V4 (the shorts are untouched):** Confirm the compiled vertical short for the same clip (e.g. 250-0) still has its captions (the short is for mute viewers). Do not re-compile the short — verify by playing/inspecting the existing compiled short, or by confirming the compile path and the short's Manim were not modified (the diff must not touch the compile path or the short's Manim render).
- **V5 (other merged clips):** Re-merge at least one more merged clip (e.g. clip 1 or clip 2) and confirm the same: no karaoke, no Manim stage text, boxes right below the host strip. If any other merged clip still shows captions, the fix is incomplete.
- **V6 (tests):** Add/extend a unit test in `ddma/tests/test_spec_h2_composite_assembler.py` that builds a segment and asserts (a) no karaoke ASS is burned into the segment (the segment build does not apply a subtitles filter / does not write a caps ASS for the longform), and (b) the frame spec places the two 740×740 boxes just below the host strip (top edge ≈ host-strip bottom, not 110px below it). The test must fail on the old code and pass on the new code. Run the assembler test suite (and the directive/tex/narrative suites) in **both** repos; report the counts. Run `scripts/check_fanout.py` — "All pairs in sync."
- **V7 (live check):** The user plays the re-merged clip 0 (and at least one more re-merged clip) on Windows and confirms: no captions anywhere in the longform, the two boxes sit right below the host strip, the host strip and footer are unchanged. This is his step.
- **V8 (commit hygiene):** One commit per repo, code/test/spec only (the spec file lives in deepDive `defect-specs/` only — mdIngest is code-only). Mirror the code + tests to mdIngest. `git status` clean except the intended files. No storyboard/plan/metadata/media files written, no new untracked files (code-only job rule).

## Notes for the builder

- The clip's `segments` are ground zero (Spec H2 §2). This spec changes the segment's **content** (no captions) and **layout** (boxes moved up) — it does not change the segments, the durations, or the audio.
- The segment duration still comes from the Mosaic run file via ffprobe. The karaoke ASS is no longer built or burned in for the longform — do not leave a stale `caps_{n}.ass` being applied by the segment filter. If the ASS writer is shared with the short's compile path, keep it for the short and skip it only for the longform segment.
- The Manim infographic (740×740) is the longform's left pane. The short's Manim (1080×1920) is a separate file for the vertical short. Make sure the stage-text suppression applies to the infographic only.
- The user watches the merged segment in the Beats Studio main player (`/api/beats/clip_media` serves the segment). The fix is in the segment build (and the infographic render), not in the player — do not add a player-side caption toggle.
- After this lands, the existing merged segments on disk (clips 0–5, built with captions) are stale — they must be **re-merged** (the merge re-runs for the affected clips) so the segments on disk match the new layout. The spec's V1/V5 cover the re-merge. Do not hand-edit a segment file.
