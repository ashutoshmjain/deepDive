## Standing instructions — apply to every job from this prompt file

1. **Save the spec.** At the start of the job, copy this prompt file into the repo's `defect-specs/` folder (deepDive only — mdIngest is code-only, no spec files there), using the target filename in the first line below. The spec is tracked in the repo alongside the code.
2. **Update the summary before pushing.** After the work is done and verified, append the build summary to the relevant spec (here: Spec H2, as the next numbered summary — determine the number from the current Spec H2 file, do NOT hardcode it) BEFORE any commit or push — the summary travels in the same commit as the code, never after it, never separately.

# Prompt: Editable text for Diagram kind + fix the diagram text overlap + Beats Studio squishiness

Copy this file into `defect-specs/` as `deepdive-spec-h2-diagram-text-squishiness.md` (freshness check: read the current Spec H2 file first; if a newer Spec H2 summary exists, append this as the next build summary instead of overwriting). Then implement it exactly as written.

## Context (verified live 2026-11-28; code refs at deepDive ab9148de / mdIngest 733c5f22 — re-verify at the pulled head, paths and names may have moved)

Beats Studio, episode 250, clip P1 "Ultimate Anchor", kind DIAGRAM, diagram groundzero (the panel video now shows the Ground zero diagram — concentric rings + central core dot, footer bar "DIAGRAM" / "deepDive podcast · Ep 250"). Two problems remain, both reported by the user live:

(1) The TEXT on the diagram overlaps the diagram. The stage/transcript sentences are rendered on the pane alongside the rings, and the text crowds/overlaps the rings instead of sitting clear of them. Standing rule: a diagram must fit fully within the 740×740 pane with no overflow/clipping — overlapping text is a layout violation.

(2) There is NO way to edit that text. The configurator's DIAGRAM slot has ONLY the Diagram dropdown (tunnel / numberline / groundzero, `DIAGRAM_KINDS`); there is no text field. The diagram's text comes from the transcript stage sentences and is not editable. Only ANCHOR kind has editable text (Label + Hook free-text fields). The user wants to make the text short — and to write totally different text of his own if he chooses.

Bundled into this job (user, 2026-11-28): the Beats Studio SQUISHINESS. The left clips pane is cramped (a narrow fixed-width column holding the episode header + 14 clip rows + System Settings in the viewport height, so rows are compact and titles truncate). The right configurator panel is cramped too, and the Effective prompt box is TOO SMALL to read anything — the effective prompt is long (full design instruction + clip transcript + 7-equation catalog + design rules + JSON return format) and the small textarea shows almost none of it.

Verification note (important — read before verifying): the 250-1 diagram design (kind=DIAGRAM, diagram=groundzero) lives ONLY in the user's local Windows clone — `ddma/projects/episode_250/storyboards/clip_1_storyboard.json` + the plan files are modified locally but NOT pushed (the user's decision, 2026-11-28). This clone does NOT have that diagram design; the repo still carries the earlier state for 250-1. So verification cannot run on 250-1's pushed diagram design. Instead, verify the mechanism by creating a diagram design in a temporary directory outside the repo (see Verify V1–V4), and the USER does the final live check on 250-1 after pulling — only the Windows clone has the real diagram design. Do NOT push any storyboard or plan file from this job.

Hub note: this clone is NOT connected to dd_hub, so the Beats Studio server/UI does not run against a live hub mount here. V1–V4 are therefore verified by driving the design/render code directly and inspecting the rendered video file — NOT by clicking in the Beats Studio UI or playing the panel player. The UI-level check (typing in the configurator field, clicking Re-render, watching the panel video) is the user's V7 step on Windows.

## Where

Beats Studio — the Manim panel video + the Manim configurator (right panel) + the left clips pane. Diagram rendering in `ddma/manim_fresh_design.py` (diagram templates); the configurator in `ddma/beats.html` + `ddma/beats_server.py`; the render path via `/api/beats/design_artifacts` → curator `/generate-manim-infographic`.

## Finding

- The diagram stage text (transcript sentences) is positioned so it overlaps the diagram visual (rings). The text and the diagram share the same pane area without a clean separation.
- The configurator exposes no text field for Diagram kind, so the user cannot shorten or replace the diagram text. The text is transcript-derived only.
- The left clips pane and the right configurator panel are too narrow/cramped for their content, and the Effective prompt textarea is too small for the long effective prompt.
- The Re-render button shows no progress while it runs: it flashes a "re-render started" toast that disappears, then after ~2 minutes flashes a "re-render complete" toast — nothing in between. The user cannot tell whether it is still working. (Standing rule: all fields that take real time should show progress.)
- The Effective prompt itself has integrity issues (found on review of clip 1's prompt, 2026-11-28): the Sentences list says 42 but lists only 12 (stops at "Absolutely foolproof." while the transcript continues — division algebra, highway, pothole), so the design may only see the first third of the clip; and the equation catalog carries broken entries — [0] `a ( x − y ) =` and [5] `a ⋅ b =` are missing their right-hand sides, [3] `a = 2 e 1 + e` and [4] `b = 2 e 4 − e` have mangled subscripts. A broken catalog entry must never be offered as a choice.
- Squishiness and prompt integrity are UNIVERSAL: they apply to every kind (FORMULA, ANCHOR, DIAGRAM), not just DIAGRAM. The Effective prompt is the same composition for every kind, and the box + the integrity fixes must work for each.

## Fix

### PART A — Diagram text: fix the overlap + add an editable text field

A1. **Fix the overlap.** Reposition/resize the diagram stage text and the diagram so they do not overlap at any stage. The diagram (rings/core) and the text must both fit cleanly inside the 740×740 pane with a clear separation — text must never cover or crowd the diagram visual. Verify the fix at every stage of a diagram clip, not just Stage 1. Do not shrink the diagram below legibility to make room; if the text is long, the text area (not the diagram) is what gives way — and Part A2 is how the user shortens it.
A2. **Add a TEXT field to the Diagram slot.** A free-text field in the configurator's Diagram slot (alongside the Diagram dropdown), labelled so the user knows it is the text shown on the diagram. Semantics:
- It is a FREE-TEXT OVERRIDE. The user can type any text — a shortened version of the transcript, or totally different text of his own. Whatever he types REPLACES the transcript stage text on the diagram.
- Prefill: when a stored design exists, prefill from the stored diagram text; otherwise prefill from the current transcript stage text (so the user sees what it would show and edits from there).
- Empty = fall back to the transcript stage text (today's behavior). Clearing the field returns to the transcript text.
- Stored per clip (in the storyboard design dict, e.g. `design.diagram_text`), shown on revisit, carried through the same three hops as the other structured params (page → `/api/beats/design_artifacts` → curator POST → `design_clip_artifact`, e.g. a `diagram_text` parameter). The render uses the override text for the diagram stages.
- A Re-render applies it (like the other configurator overrides — no Gemini/deterministic CHOICE runs; the user made the choice explicitly).
A3. **Reporting.** The stored design dict records the diagram text and how it was honored (e.g. "diagram-text: override" vs "diagram-text: transcript"). The panel shows the last honored outcome.

### PART B — Squishiness: left pane, right panel, Effective prompt box

B1. **Left clips pane.** Give it enough room that the clip rows are readable: rows not cramped, titles not truncated (or truncated only with a readable tooltip/expansion). Keep the episode header + clip rows + System Settings all reachable in the viewport height.
B2. **Right configurator panel.** Give it enough room that its fields (Kind, Diagram dropdown, Text field, Directive, Effective prompt, Re-render) are readable and not cramped.
B3. **Effective prompt box.** Make it readable for the long effective prompt: substantially more visible lines (tall enough to read a real stretch of the prompt), and resizable (a drag handle or an expand control) so the user can enlarge it. It must show the prompt text clearly — not a sliver of it.
B4. **Re-render shows progress.** The Re-render button must show progress while it runs, like the Mosaic and Manim buttons in Cutroom: a visible progress indicator (bar/status, updating as the render proceeds) for the whole ~2-minute run, not just a "started" toast and a "complete" toast. Standing rule: all fields that take real time should show progress — any control that starts work taking real time must show a live progress indicator while it runs, so the user can tell it is still working.
B5. **Keep the three-panel layout.** Beats Studio stays three panels, sides collapsible, same as Cutroom. Do not break the collapse behavior or the central status/landing area. The fix is about giving the side panels and the prompt box room, not about rearranging the app.

### PART C — Effective prompt integrity (universal across kinds)

Squishiness and prompt integrity are universal — they apply to every kind (FORMULA, ANCHOR, DIAGRAM), not just DIAGRAM. The Effective prompt is the same composition for every kind, and the box (B3) + the fixes below must work for each. Verify on DIAGRAM (clip 1) and spot-check on at least one other kind (FORMULA or ANCHOR).

C1. **Sentences list must match the transcript.** Clip 1's prompt says "Sentences (42)" but lists only 12 (stops at "Absolutely foolproof." while the transcript continues — division algebra, highway, pothole). Fix the composition so the Sentences list covers all sentences in the transcript (or the count matches what is listed). The design/stage logic must see the full clip, not just the first third.
C2. **Equation catalog must not carry broken entries.** Clip 1's catalog has [0] `a ( x − y ) =` and [5] `a ⋅ b =` missing their right-hand sides (both end with `=`), and [3] `a = 2 e 1 + e` and [4] `b = 2 e 4 − e` with mangled subscripts. Fix the episode-page parsing (KaTeX extraction) so equations are complete and subscripts render correctly. A broken catalog entry must never be offered as a choice — and if one is picked, it must not display incomplete or garbled.
C3. **Clarity: the JSON instruction and the structured params must not contradict.** The prompt says "Return ONLY a JSON object, no other text" and then the "Structured design parameters" line follows it (a non-JSON line after a return-only-JSON instruction). Reorder/relocate so the instruction and the params do not contradict. And make the prompt clear about when the choice is already made by the structured params (Re-render — the params override) vs when it is a fresh design choice, so it does not read like a fresh design instruction when the params have already decided.

## Guardrails

- Pull all first (both deepDive and mdIngest clones), then implement. Commit + push all when done (push all / pull all; mdIngest is code-only, so a code change fans out to both).
- Scope: the fix is episode-agnostic; VERIFY on episode 250, clip 1 — by creating a diagram design in a temporary directory outside the repo. No other episode touched. No Mosaic runs anywhere in this job. No substitutions. No auto-assemble, no auto-push.
- Code-only job (user, 2026-11-28): fix ONLY code in this job (templates, configurator, server, design param, tests, specs). Do NOT create, modify, or write any storyboard, plan, metadata, or media file, and do NOT leave any new untracked file in the clone. Any render done for verification must write to a temp directory OUTSIDE the repo and be deleted after inspection, so `git status` after the job shows ONLY the intended code/test/spec changes.
- Do NOT touch the Manim templates' diagram geometry (rings/core) except to fix the text/diagram separation; do NOT touch the directive-precedence behavior, the fail-fast render, or `visual_source`.
- Root plan files (`ddma/plan.json`, `ddma/docs/plan.json`) stay uncommitted, as instructed. Do NOT commit or push ANY storyboard or plan file from this job.
- STOP rule: if the diagram text is not a single overridable string (e.g. it is rendered per-sentence from the stage list with no single override point), report that and the smallest change that makes it overridable before building the field — do not fake the field by editing the transcript.

## Verify (report PASS/FAIL per step, with the evidence)

- V1 — Overlap fixed (code-level, NO repo files): verify by code + unit test and/or a render to a temp directory OUTSIDE the repo (deleted after inspection) — the generated diagram code positions the text clear of the rings at every stage (no overlap, no crowding), and the rendered frames (if a temp render is done) confirm it. Do NOT write any storyboard, plan, or media file into the repo; do NOT leave any new untracked file. Identify by the footer bar in the frames (DIAGRAM).
- V2 — Editable text, short (code-level, NO repo files): pass a short custom `diagram_text` through the code path (the parameter the configurator field feeds — see Fix A2) and verify by unit test and/or a temp-dir render (cleaned up after inspection) that the generated/rendered diagram shows exactly that short text, clear of the rings. The stored design records the override. No repo files written.
- V3 — Editable text, totally different (code-level, NO repo files): pass a totally different `diagram_text` (unrelated to the transcript) through the code path and verify by unit test and/or a temp-dir render (cleaned up after inspection) that it shows exactly that text. This proves the field is a free-text override, not a transcript shortener. No repo files written.
- V4 — Empty falls back (code-level, NO repo files): pass empty/no `diagram_text` and verify by unit test and/or a temp-dir render (cleaned up after inspection) that it shows the transcript stage text again (today's behavior). No repo files written.
- V5 — Squishiness + Re-render progress: the left clips pane rows are readable (titles not truncated); the right configurator panel fields are readable (no cramped controls); the Effective prompt box shows a real stretch of the long prompt and is resizable; the Re-render button shows a visible progress indicator while it runs (like the Cutroom Mosaic/Manim buttons), not just a "started" toast and a "complete" toast. The three-panel layout + collapse still work. (Verify by code + a DOM harness where the UI cannot run here; the user confirms live in V7.)
- V6 — No regressions: the diagram still renders (rings + core dot, footer DIAGRAM); the configurator still works (Kind/Diagram/Directive/Effective prompt/Re-render); the fail-fast render still holds (a crashed scene fails, never silently stitches a partial video); no Mosaic runs; no hub writes; no auto-assemble and no auto-push; suites green (report the count; the 1 known pre-existing `test_mosaic_pipeline_recovery` error in an untouched file stays as-is). Confirm `git status` shows ONLY the intended code/test/spec changes — zero new untracked files.
- V7 — User live check (the USER does this after pulling — this is the UI-level check): on Windows, after pull + restart, the user opens Beats Studio, types a custom text in the Diagram text field in the configurator, clicks Re-render for 250-1 (his local diagram design), and watches the Manim panel video — confirming the text is clear of the rings, the field accepts a custom (including totally different) text, the Re-render button shows progress while it runs, and the squishiness fixes read well. The user reports back. Report V7 as "user step — pending the pull", not as PASS/FAIL.
- V8 — Effective prompt integrity, universal across kinds (code-level): compose the Effective prompt for clip 1 and confirm the Sentences list covers all sentences (count matches what is listed — no more 42-claimed/12-listed); confirm the equation catalog has no broken entries ([0] and [5] have complete right-hand sides, [3] and [4] have correct subscripts); confirm the "Return ONLY a JSON object" instruction no longer contradicts the Structured design parameters line, and the prompt is clear about when the choice is already made by the params (Re-render) vs a fresh design choice. Spot-check the same on at least one other kind (FORMULA or ANCHOR) — the box + the integrity fixes are universal, not DIAGRAM-only. (Verify by code/unit test where the UI cannot run here; the user confirms live in V7.)

## Deliver

- Commit + push all (deepDive + mdIngest, code-only mirror for mdIngest). Commit ONLY code, tests, and specs — no storyboard, plan, metadata, or media file. Confirm `git status` is clean of new untracked files before pushing.
- Append the build summary to Spec H2 as the next numbered summary (determine the number from the current Spec H2 file — do not hardcode it), with the V1–V8 results (V7 marked as the user step, pending the pull) and the commit hashes. The summary goes in BEFORE the commit/push.
- Reply with the summary only — one short message, no extra commentary.
