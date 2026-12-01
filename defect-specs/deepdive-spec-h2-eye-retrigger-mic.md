# deepDive prompt — Spec H2 XXXI: Hide eye as a real graphic + remove Retrigger Manim-only + Yeti microphone in the host strip (Issues 165, 166, 167)

**Standing instructions (do not skip):**
1. At the start of the job, save this spec file into deepDive `defect-specs/` (the repo copy is `defect-specs/deepdive-spec-h2-eye-retrigger-mic.md`). mdIngest is code-only — no spec files there.
2. At the start of the job, copy the mock (see "Mockup" below) into deepDive `defect-specs/mocks/` (the repo copy is `defect-specs/mocks/mock-eye-retrigger-mic-165-166-167.png`). Mocks live in the repo, in their own folder, just like specs — they are part of the record, not throwaway staging files. mdIngest is code-only — no mock files there. Commit the mock with the build (deepDive only).
3. Append the build summary to the relevant spec BEFORE any commit or push, so the summary travels in the same commit as the code. The summary number is determined from the REPO spec file — do NOT hardcode it. (Follow the prompt-file header rule in AGENTS.md.)

## History lesson — read this first (context for Muse Code)

This is one job with three small fixes, all in Beats Studio, all found in the user's live check of Issue 164 (2026-11-30). Read the Issue 164 spec + its build summary first (`defect-specs/deepdive-spec-h2-preview-playlist.md`, Spec H2 XXX) — these three issues are its follow-ups.

- **Issue 164 (Spec H2 XXX)** built the Preview playlist (checkbox per clip, Preview button, client-side queue over the merged segments), the Hide eye (a per-clip flag, `hide_from_longform`, that Assemble Master skips), and moved Preview + Assemble Master into the left pane. The build summary is in `defect-specs/deepdive-spec-h2-composite-assembler.md` ("STATUS — COMPLETE"). The live check passed (Preview played clips 0–6 through, on clip 6, 7th of 7). **Do not change the Preview queue, the Hide flag, the assemble-skip, or the left-pane layout.**
- **The Yeti microphone:** the Mosaic compile has the correct microphone graphic — a true Yeti microphone, painstakingly designed from multiple pictures the user supplied. The Beats Studio video must use the same asset and the same rigor in fonts and graphics as the Mosaic compile. The user said (2026-11-30): "We need same rigor in fonts and graphics in video produced from beats studio."
- **The mock convention:** mocks live in `defect-specs/mocks/`, committed with the build (deepDive only). The Issue 164 mock is `defect-specs/mocks/mock-full-screen-164.png`.

### Guardrails

- **This job is Beats Studio UI + the host-strip graphic only.** It does **not** touch the Preview queue, the Hide flag or the assemble-skip, the merge, the assembler, Assemble Master, the Manim render/design, the configurator, Mosaic, Cutroom, the Cockpit, the Research tab, mdbook, transcription, or publishing.
- **If a file is not in the scope below, do not open it for editing.** Reading for context is fine; editing is not.
- **Code-only job (except the spec + mock):** no storyboard/plan/metadata/media files written, no new untracked files. One commit per repo (deepDive + mdIngest), code/test/spec/mock only. The spec + mock live in deepDive `defect-specs/` only.
- **Never trust a report — verify.** Run the suites, run `scripts/check_fanout.py`, and check the behaviour live (the user's live check is V5). Do not claim a pass you did not run.

## Issue 165 — Hide eye icon as a real graphic

**Report (user, 2026-11-30 ~17:28, live screenshot):** "The hide button is written in some code ,, not the intended graphic you put out there."

**What is wrong:** on the right side of each clip row in the left pane, where the Hide eye should be, the browser shows a short code/text string — not an eye. The Issue 164 mock (`defect-specs/mocks/mock-full-screen-164.png`) shows a proper eye graphic: an open eye (the clip is included in the master) and a closed eye with a slash (the clip is hidden). The builder implemented the eye with a character/code that the browser renders as text, so it does not read as an eye.

**Requirement:**
- Render the eye as a **proper graphic — an inline SVG** (or a CSS-drawn eye). Do NOT use a Unicode character, an emoji, or an HTML entity for the eye — any of those can fall back to text in the user's browser, which is exactly what happened.
- **Open eye** = the clip is included in the master. **Closed eye** (eye with a slash through it) = the clip is hidden. The two states must be distinguishable at a glance.
- The eye must read clearly as an eye in **both the light and the dark theme** (the left pane is used in both). Verify the eye is visible in both themes, not only one.
- The eye keeps its current behaviour exactly: clicking it toggles the clip's Hide flag (`hide_from_longform`, via `POST /api/beats/set_clip_hidden`); a hidden row is greyed out with a "Hidden" tag; a hidden clip's Preview checkbox stays enabled. **Do not change the Hide behaviour — only how the eye is drawn.**

## Issue 166 — Remove the "Retrigger Manim-only" button from the top row

**Report (user, 2026-11-30 ~17:28, live screenshot):** the "Retrigger Manim-only" button is wrapping to a second row because the top control row is now crowded (Issue 164 added the "Previewing…" status + Stop button). The user asked "Do we need retrigger manim button on the top now that we can rerender from left pane" and, after the difference was explained, decided (2026-11-30 ~17:37): "Yes ..let's just remove it."

**Background (so the builder does not re-litigate it):** the "Retrigger Manim-only" button re-renders ONLY the Manim pane for the active clip from its existing stored design — no re-design, no configurator overrides. The "Re-render" button in the Manim configurator (right panel) applies the configurator's current field values as overrides and renders. They are different controls, but the user has decided the top-row Retrigger is not needed — Re-render in the configurator covers re-rendering, and the Retrigger's utility was already low (user, 2026-11-28: "lets leave it there though its utility in new design is low").

**CAUTION (user, 2026-11-30): do NOT remove the retrigger button from the right panel.** The removal in this issue is ONLY the "Retrigger Manim-only" button in the TOP control row. Nothing in the right panel (the Manim configurator) is removed or changed — its "Re-render" button stays exactly as it is, and the retrigger/re-render mechanism it uses stays working. Do not remove the endpoint/handler if the configurator's Re-render (or any right-panel control) still uses it.

**Requirement:**
- **Remove the "Retrigger Manim-only" button from the top control row** in `ddma/beats.html` (the button, its top-row placement, and any top-row layout that existed only for it). **Only the top-row button. Nothing in the right panel.**
- The top control row must then fit on **one row** again: Play Clip / Play Full, "No longform master yet", the time, the Previewing status + Stop, and "Push movie to dd_hub". Verify the row does not wrap to a second row at the user's window size.
- The endpoint/handler behind the Retrigger button (`/api/beats/composite_retrigger`, `compositeRetrigger('manim')`): remove it ONLY if nothing else calls it — and the configurator's Re-render (right panel) counts as a caller if it uses it. If anything else still needs it, leave the endpoint and remove only the top-row button. **Do not break the Manim re-render path the configurator's Re-render button uses** — Re-render must keep working exactly as today.
- **Do not move the button elsewhere** (not into the Manim panel, not into the left pane). The user said remove it.

## Issue 167 — Yeti microphone in the host strip (not a light bulb)

**Report (user, 2026-11-30 ~17:37, phone screenshot of 250.6 "Computers don't get infinity!" on @shutoshabot):** "in the video ..the microphone looks more like a light bulb placed between hosts. ..check how it looks in mosaic compile ..a true yeti microphone .. remember how painstakingly we designed it when I supplied you multiple pics. We need same rigor in fonts and graphics in video produced from beats studio."

**What is wrong:** at the top center of the video, between "SATOSHA" (left) and "SATOSHI" (right), the microphone icon reads as a small light bulb — a round bulb on a stem — not a microphone. The Mosaic compile has the correct graphic: a true Yeti microphone, painstakingly designed from multiple pictures the user supplied. The Beats Studio video (the merged segment's host strip) uses a different/wrong mic graphic.

**Requirement:**
- **Find the microphone asset the Mosaic compile uses** (the Yeti microphone — the one designed from the user's pictures) and **use that same asset in the Beats Studio composite's host strip**, replacing the light-bulb-like mic. Do not draw a new microphone and do not invent one — reuse the Mosaic compile's asset, so the two videos match.
- The mic must read as a **Yeti microphone at the rendered size** (a capsule body with a grille, on its stand — not a round bulb on a stem). Verify it at the actual host-strip size, not only zoomed in: at the size it appears in the video, it must read as a microphone, not a light bulb.
- **Audit the host strip's fonts and graphics against the Mosaic compile** while you are there (the user's standing point: the Beats Studio video needs the same rigor in fonts and graphics as the Mosaic compile). Report any other host-strip font/graphic that does not match the Mosaic compile; fix the mic (this issue) and list the rest in the build summary for the user to rule on — do not silently redesign the host strip.
- **Scope:** the host strip only (the mic graphic + the font/graphic audit). Do not change the Manim pane, the Mosaic pane, the footer, the captions (there are none in the longform), or the segment layout.

## Mockup — the design authority (no guessing)

**Mockup:** `mock-eye-retrigger-mic-165-166-167.png` (in `defect-specs/` next to this spec; the repo copy is `defect-specs/mocks/mock-eye-retrigger-mic-165-166-167.png`). It shows the three changed areas: (A) the left-pane clip rows with the eye drawn as a proper eye graphic (open eye for an included clip, closed eye with a slash for a hidden clip); (B) the top control row as a single row with no Retrigger button; (C) a close-up of the host strip with the Yeti microphone (capsule body with a grille, on its stand) between SATOSHA and SATOSHI. **Where it is:** the user stages it at `C:\Users\ashut\OneDrive\Desktop\github\mock-eye-retrigger-mic-165-166-167.png` (WSL: `~/github/mock-eye-retrigger-mic-165-166-167.png`) — that is the file you copy from. **Where it goes in the repo:** `defect-specs/mocks/mock-eye-retrigger-mic-165-166-167.png` (deepDive only — see standing instruction 2). The mock is the source of truth for how the eye, the top row, and the mic should look if the text and the image ever disagree.

## Verification

- **V1 (eye icon — Issue 165):** In episode 250, look at the clip rows in the left pane. Each row shows a proper eye graphic (not text/code) on the right side. The eye reads as an eye in both the light and the dark theme. Click the eye on clip 3: it becomes a closed eye, the row greys out with a "Hidden" tag, and clip 3 is hidden from the master; click it again: it becomes an open eye and clip 3 is included again. A hidden clip's Preview checkbox stays enabled. The Hide behaviour is otherwise unchanged.
- **V2 (no Retrigger — Issue 166):** The top control row has no "Retrigger Manim-only" button and fits on one row (Play Clip / Play Full, "No longform master yet", time, Previewing status + Stop, "Push movie to dd_hub") at the user's window size. **The right panel is untouched** — the configurator's Re-render button is still there and still works (applies the configurator's values and renders). No dead button or dead handler is left behind (if the endpoint is removed, nothing references it).
- **V3 (Yeti mic — Issue 167):** Play a merged segment (e.g. clip 6). The host strip between SATOSHA and SATOSHI shows the Yeti microphone (capsule body with a grille, on its stand) — it reads as a microphone at the rendered size, not a light bulb. The mic matches the Mosaic compile's mic asset (same asset, verified by the builder). The host-strip font/graphic audit is in the build summary, with any further mismatches listed for the user.
- **V4 (tests + live check):** Run the Python test suites in **both** repos — they must pass (report any new/updated tests; the eye is a client-side graphic and the Retrigger removal is a UI change, so add/adjust tests only where the repo has them — if it has none for these, report that and the live check below covers it). Run `scripts/check_fanout.py` — "All pairs in sync." **Live check:** the user checks the eye on Windows (both themes), confirms the top row is a single row with no Retrigger, and plays a merged segment to confirm the Yeti mic.
- **V5 (commit hygiene):** One commit per repo, code/test/spec/mock only (the spec + mock live in deepDive `defect-specs/` only — mdIngest is code-only). Mirror the code + tests to mdIngest. `git status` clean except the intended files. No storyboard/plan/metadata/media files written, no new untracked files (code-only job rule).
