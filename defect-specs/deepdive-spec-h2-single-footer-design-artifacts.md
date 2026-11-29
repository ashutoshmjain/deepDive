## Standing instructions — apply to every job from this prompt file

1. **Save the spec.** At the start of the job, copy this prompt file into the repo's `defect-specs/` folder (deepDive only — mdIngest is code-only, no spec files there), using the target filename in the first line below. The spec is tracked in the repo alongside the code.
2. **Update the summary before pushing.** After the work is done and verified, append the build summary to the relevant spec (here: Spec H2, as the next numbered summary — determine the number from the current Spec H2 file, do NOT hardcode it) BEFORE any commit or push — the summary travels in the same commit as the code, never after it, never separately.

# Prompt: Single Manim footer for all kinds + Design artifacts follows the same design logic

Copy this file into `defect-specs/` as `deepdive-spec-h2-single-footer-design-artifacts.md` (freshness check: read the current Spec H2 file first; if a newer Spec H2 summary exists, append this as the next build summary instead of overwriting). Then implement it exactly as written.

## Context (verified live 2026-11-28; code refs at deepDive 53c5d88a / mdIngest a5405dff — re-verify at the pulled head, paths and names may have moved)

Beats Studio, episode 250, clip P1 "Ultimate Anchor", kind DIAGRAM, diagram groundzero (the panel video shows the custom diagram text clear above the Ground zero rings, footer bar "DIAGRAM / deepDive podcast · Ep 250"). One defect remains in the frame, and one consistency gap in the episode-wide flow:

(1) Below the design footer bar there is a SECOND, lowest footer line: left "Archetype: KineticVector", right "deepDive podcast". That line is the base scene's label — the render engine's base scene draws its own duplicate rule + sub-row at y ~-3.35/-3.6, and the design's footer code paints a black cover strip over that region (width 8.0, height 0.8, centred y=-3.66) then draws the single canonical footer on top — but the "Archetype: KineticVector" line still shows through below the canonical footer. "KineticVector" is the base archetype class name, and the design never overrides it. It appears in both old and new Manim videos, it does not match the design kind (DIAGRAM vs KineticVector), and it duplicates "deepDive podcast" already in the bar above it. It is the same layer that caused the earlier footer confusion (the base scene's archetype/ep not being injected).

(2) The episode-wide "Design artifacts" button (which designs + renders Manim for EVERY clip) does not follow the same design logic as the per-clip Re-render. Both flows hit the same curator endpoint and the same render templates, so the template-level intelligence (overlap fix, footer, prompt integrity) is shared. BUT the design choice diverges: the per-clip Re-render applies the configurator's structured params to the STORED design and preserves stored values (kind, diagram, diagram_text, anchor label/hook, directive) when a param is not provided; the episode-wide run sends NO structured params and re-designs each clip from scratch with force_regen=True, OVERWRITING the stored design. So a clip the user customized (a Ground zero diagram with a custom diagram_text) would be re-designed from scratch (likely back to an anchor, since the deterministic choice never picks diagram) and the custom text lost. The intelligence built per-clip must be what Design artifacts produces for all clips, not a divergent path that discards it.

Verification note (important — read before verifying): the 250-1 diagram design (kind=DIAGRAM, diagram=groundzero, diagram_text="Is infinity a boundless horizon or a terminal wall?") lives ONLY in the user's local Windows clone — the storyboard + plan files are modified locally but NOT pushed (the user's decision, 2026-11-28). This clone does NOT have that diagram design; the repo still carries the earlier state for 250-1. So verification cannot run on 250-1's pushed diagram design. Instead, verify the mechanism by creating a diagram design in a temporary directory outside the repo (see Verify V1–V3), and the USER does the final live check on 250-1 after pulling — only the Windows clone has the real diagram design. Do NOT push any storyboard or plan file from this job.

Hub note: this clone is NOT connected to dd_hub, so the Beats Studio server/UI does not run against a live hub mount here. V1–V3 are therefore verified by driving the design/render code directly and inspecting the rendered video file — NOT by clicking in the Beats Studio UI or playing the panel player. The UI-level check is the user's V4 step on Windows.

## Where

The Manim video frame (all kinds) + the Design artifacts flow. Footer rendering in `ddma/manim_fresh_design.py` (`_chrome_bottom`, `_render_stage_body`); the render engine's base scene in `ddma/manim_infographic_engine.py`; the Design artifacts handler + group worker in `ddma/beats_server.py` (`/api/beats/design_artifacts`, `_h2_run_design_group`); the curator endpoint in `ddma/scratch/run_curator.py` (`/generate-manim-infographic`); the design functions in `ddma/manim_fresh_design.py` (`design_clip_artifact`, `apply_configurator_overrides_to_storyboard`).

## Finding

- The Manim frame carries TWO footers: the design footer bar (kind / deepDive podcast · Ep {ep}) and, below it, the base scene's sub-row ("Archetype: KineticVector" / "deepDive podcast"). The design's cover strip does not fully hide the base sub-row.
- The base sub-row's archetype name ("KineticVector") never matches the design kind (FORMULA / ANCHOR / DIAGRAM) and duplicates "deepDive podcast".
- The episode-wide Design artifacts run re-designs every clip from scratch (force_regen=True) with no structured params, overwriting stored per-clip designs and their diagram_text. The per-clip Re-render preserves stored values and only overrides what is explicitly provided. The two flows diverge on design choice even though they share the render templates.

## Fix

### PART A — Single footer for all kinds

A1. **One footer per frame, for every kind.** The Manim frame must carry exactly ONE footer — the design footer bar (below-left = the design kind: FORMULA / ANCHOR / DIAGRAM; below-right = exactly `deepDive podcast · Ep {ep}`). No second footer line below it, no "Archetype: KineticVector", no duplicated "deepDive podcast". This applies to ALL kinds (FORMULA, ANCHOR, DIAGRAM), not just DIAGRAM.
A2. **Find the cause, then fix it.** Investigate why the base scene's sub-row still shows through despite the cover strip (cover extent vs draw order vs the base sub-row's position), and fix the cause found — e.g. extend/reposition the cover so the base sub-row is fully hidden, or align the base scene's sub-row with the design footer. The render engine file is not to be touched unless the cover approach is proven impossible — if it is, report that and the smallest engine change needed before touching it. Do not fake the fix by shrinking the frame or moving the design footer.
A3. **Reporting.** The design outcome / panel continues to report the kind and the footer as before (footer bar left = kind, right = `deepDive podcast · Ep {ep}`). No new reporting is needed for this fix.

### PART B — Design artifacts follows the same design logic

B1. **Same template + same design logic.** The episode-wide Design artifacts run must produce Manims from the same template and design logic as a per-clip Re-render. The render templates are already shared (both flows hit the same curator endpoint); the design choice must now match too.
B2. **Do not clobber a stored per-clip design.** When a clip already has a stored design (kind, diagram, diagram_text, anchor label/hook, directive, prompt_override), the episode-wide run must NOT silently discard it. Either skip re-designing that clip (re-render from the stored design instead), or pass the stored design's params through as the starting point so the stored choices (including diagram_text) survive. Only clips with NO stored design get a fresh design choice. If a clip's stored design is re-rendered, the stored kind/diagram/diagram_text must come out unchanged.
B3. **No new behaviour for clips with no stored design.** For a clip with no stored design, the episode-wide run designs it fresh exactly as today (Gemini/deterministic choice, no overrides). Nothing changes there.

## Guardrails

- Pull all first (both deepDive and mdIngest clones), then implement. Commit + push all when done (push all / pull all; mdIngest is code-only, so a code change fans out to both).
- Scope: the fix is episode-agnostic; VERIFY on episode 250, clip 1 — by creating a diagram design in a temporary directory outside the repo. Spot-check the single footer on at least one other kind (FORMULA or ANCHOR). No other episode touched. No Mosaic runs anywhere in this job. No substitutions. No auto-assemble, no auto-push.
- Code-only job (user, 2026-11-28): fix ONLY code in this job (templates, configurator, server, design param, tests, specs). Do NOT create, modify, or write any storyboard, plan, metadata, or media file, and do NOT leave any new untracked file in the clone. Any render done for verification must write to a temp directory OUTSIDE the repo and be deleted after inspection, so `git status` after the job shows ONLY the intended code/test/spec changes.
- Do NOT touch the directive-precedence behavior, the fail-fast render, or `visual_source`. Do NOT touch the render engine file unless the cover approach is proven impossible (see A2) — and then report first.
- Root plan files (`ddma/plan.json`, `ddma/docs/plan.json`) stay uncommitted, as instructed. Do NOT commit or push ANY storyboard or plan file from this job.
- STOP rule: if the base scene's sub-row cannot be hidden by the cover (e.g. it is drawn after the chrome, on top), report that and the smallest change that fixes it before building a workaround — do not fake the fix by painting over the video after render.

## Verify (report PASS/FAIL per step, with the evidence)

- V1 — Single footer, DIAGRAM (code-level, NO repo files): render a diagram clip via the design/render code path (kind=DIAGRAM, diagram=groundzero) to a temp directory OUTSIDE the repo (deleted after inspection), and inspect the rendered video file frame-by-frame at each stage: the frame carries exactly ONE footer — the design bar (below-left DIAGRAM, below-right `deepDive podcast · Ep {ep}`) — with no "Archetype: KineticVector" line and no duplicated "deepDive podcast" below it. Identify by the footer bar in the frames. Do NOT write any storyboard, plan, or media file into the repo; do NOT leave any new untracked file.
- V2 — Single footer, other kinds (code-level, NO repo files): render at least one clip of each of the other kinds (FORMULA and ANCHOR) to a temp directory OUTSIDE the repo (deleted after inspection) and inspect the frames: each carries exactly ONE footer (below-left = its kind, below-right = `deepDive podcast · Ep {ep}`), with no base-scene sub-row below it. No repo files written.
- V3 — Design artifacts preserves stored designs (code-level): verify by code + unit test that an episode-wide Design artifacts run does NOT clobber a stored per-clip design — a clip with a stored diagram design (kind=DIAGRAM, diagram=groundzero, diagram_text set) comes out of the episode-wide run with the same kind/diagram/diagram_text (either skipped from re-design or re-rendered from the stored design), while a clip with NO stored design still gets a fresh design choice. Confirm the render templates and the design functions used are the same ones the per-clip Re-render uses (no divergent path). No repo files written; temp-dir renders only, cleaned up after inspection.
- V4 — User live check (the USER does this after pulling — this is the UI-level check): on Windows, after pull + restart, the user opens Beats Studio and plays the Manim panel video for 250-1 (his local diagram design) — confirming the frame has exactly ONE footer (DIAGRAM / deepDive podcast · Ep 250) with no "Archetype: KineticVector" line below it. The user reports back. Report V4 as "user step — pending the pull", not as PASS/FAIL.
- V5 — No regressions: the diagram still renders (rings + core dot, footer DIAGRAM); the configurator still works (Kind/Diagram/Text/Directive/Effective prompt/Re-render); the fail-fast render still holds (a crashed scene fails, never silently stitches a partial video); the diagram text override still works (short, totally different, and empty-fallback); no Mosaic runs; no hub writes; no auto-assemble and no auto-push; suites green (report the count; the 1 known pre-existing `test_mosaic_pipeline_recovery` error in an untouched file stays as-is). Confirm `git status` shows ONLY the intended code/test/spec changes — zero new untracked files.

## Deliver

- Commit + push all (deepDive + mdIngest, code-only mirror for mdIngest). Commit ONLY code, tests, and specs — no storyboard, plan, metadata, or media file. Confirm `git status` is clean of new untracked files before pushing.
- Append the build summary to Spec H2 as the next numbered summary (determine the number from the current Spec H2 file — do not hardcode it), with the V1–V5 results (V4 marked as the user step, pending the pull) and the commit hashes. The summary goes in BEFORE the commit/push.
- Reply with the summary only — one short message, no extra commentary.
