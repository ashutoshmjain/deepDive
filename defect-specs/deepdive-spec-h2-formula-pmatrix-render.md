# Build prompt — Re-render of 250 clip 3 with a pmatrix equation fails: KaTeX gate accepts it, matplotlib SVG renderer rejects it (Issue 159, Spec H2 XXVI)

## Standing instructions (do these first, before any code change)

1. **Save this spec file into deepDive `defect-specs/` at the start of the job** (as `deepdive-spec-h2-formula-pmatrix-render.md`). mdIngest is code-only — no spec files there.
2. **Append the build summary to Spec H2** (`defect-specs/deepdive-spec-h2-composite-assembler.md`, next after XXV = XXVI, determined from the REPO file, never hardcoded) **BEFORE any commit or push**, so the summary travels in the same commit as the code.

## Context

- Repos: deepDive + mdIngest. Pull BOTH first, fix in deepDive, mirror the code across, push BOTH. Never fix in mdIngest directly on Windows. Plan/data files live only in deepDive; mdIngest is code-only.
- Code refs are at deepDive `a4c9ed3a` / mdIngest `5124cb7b` (the Issue 158 landing). Re-verify at the pulled head; the line numbers below are from that head.
- This is a CODE-ONLY job. No storyboard/plan/metadata/media/content file is written. No Mosaic/Manim full-clip run except the single verification render below (temp dir outside the repo, deleted after). No auto-transcription, no assemble, no push of content. Do not leave new untracked files in either repo.
- The user reviews this spec in chat before it goes to agy. The spec is the authority; if the code and the spec disagree, the spec wins.

## The problem (Issue 159)

The user changed 250 clip 3 "Cancellation Law" to a different equation (from the configurator's Equation picker) and ran Re-render. It failed with:

`Design failed (1): Part 3: A = \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}, \quad B = \begin{pmatrix} 1 & 1 \\ -1 & -1 \end{pmatrix} ^ ParseFatalException: Unknown symbol: \begin, found '\' (at char 4), (line:1, col:5)`

The previous equation (catalog 1, B = [[1,-1],[1,-1]]) rendered fine — "Manim ready - 6 stages, 169.94s - 250-3-manim.mp4", last outcome "kind-forced: formula; equation-picked: catalog 1". The new equation is valid KaTeX (it comes from the episode page, which renders it with KaTeX on the web). The equation is not bad — the renderer cannot handle it.

## Root cause (verified by reproduction)

The formula SVG rows are rendered by `_render_one_tex_svg` (`ddma/manim_fresh_design.py`, called via `render_tex_rows_svg`), which uses matplotlib `fig.text` + `savefig` (matplotlib mathtext). **Matplotlib mathtext does not support `\begin{pmatrix}` (or `\quad`).** Brownie reproduced it exactly with the failing equation and the same code path (matplotlib 3.6.3): `ValueError: ... Expected token, found '\' (at char 4), (line:1, col:5)` — same location (char 4 = the `\` of the first `\begin`), same pyparsing format (the message text differs slightly by matplotlib version: "Unknown symbol: \begin" on the user's machine vs "Expected token" here).

But the design gate `_katex_validate` (`manim_fresh_design.py:1665`) validates the equation with KaTeX (Node + the `katex` npm package, `throwOnError:true`) — and **KaTeX DOES support `\begin{pmatrix}` and `\quad`**. So the equation PASSES the KaTeX gate and then CRASHES the matplotlib SVG renderer.

**The gate and the renderer disagree on what is valid.** The gate is more permissive than the renderer. That is the defect — a gate/renderer mismatch, not a bad equation. The 249 equations never exposed it because they happen to be matplotlib-compatible (no matrix environments). Episode 250's equations use `\begin{pmatrix}`, which exposes it.

## The fix

### F1. The renderer must support the same TeX subset the gate validates

- Replace the matplotlib-mathtext SVG row rendering (`_render_one_tex_svg` in `ddma/manim_fresh_design.py`, used by `render_tex_rows_svg`) with a renderer that supports the full subset `_katex_validate` accepts — including `\begin{pmatrix}`, `\begin{matrix}`, `\quad`, and the other KaTeX-supported constructs the episode pages use. The gate and the renderer must agree by construction (both KaTeX, or the renderer at least as permissive as the gate).
- Concrete mechanism is the builder's to determine and verify, but it must produce real SVG row files (same contract as today: `render_tex_rows_svg` returns row SVG paths, single row when the whole equation fits `ROW_MAX_PT`, otherwise split at top-level operators only via `split_tex_rows`). Candidate mechanisms: a KaTeX-based SVG render via Node (KaTeX is already a dependency via npm global and already used by `_katex_validate`), or a MathJax TeX→SVG path. Whichever is chosen, it must be a dependency already present or installable the same way KaTeX is (npm global) — do not introduce a LaTeX installation (Manim here is Text-only, no LaTeX) and do not add a new system dependency without naming it in the summary.
- The failing equation MUST render: `A = \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}, \quad B = \begin{pmatrix} 1 & 1 \\ -1 & -1 \end{pmatrix}` produces real SVG rows (the matrices render as matrices, not as plain text).

### F2. A construct that still cannot be rendered fails cleanly, not cryptically

- If, after F1, some construct still cannot be rendered to SVG, the failure must surface at design time as a CLEAR error naming the unsupported construct (e.g. "Manim formula renderer does not support `\begin{...}` — pick an equation without it"), not as a raw `ParseFatalException` / `ValueError` with a char/line/col. The design must refuse cleanly (the configurator reports the clear message; no partial render is left behind).
- The raw parser exception must never reach the user as the error message. Wrap the render call so a render failure is reported in plain language with the construct named.

### F3. Regression — the 249 equations still render exactly as before

- The four 249 norms in `ddma/tests/test_manim_fresh_tex.py` (`NORM_FREE_ENERGY`, `NORM_ASSOCIATOR`, `NORM_THERMAL`, `NORM_MODULAR`) and the `EPISODE_TEX_SOURCES` table must still render to SVG rows with the same row splits (`split_tex_rows` behaviour unchanged: top-level-only splitting) and the same layout. If the new renderer changes row widths, re-verify the fit (`ROW_MAX_PT`) and the Manim-side scaling — the fit must still be guaranteed.
- `_katex_validate` stays as the validation gate (it is the single source of truth for "valid TeX"). Do not weaken it. Do not change the equation catalog, the configurator Equation picker, or `resolve_catalog_tex` — the equation itself is valid and comes from the episode page.

## Scope

- Code only: `ddma/manim_fresh_design.py` (the SVG render + gate path) and its tests (`ddma/tests/test_manim_fresh_tex.py` + any new test for the pmatrix render). Mirror across deepDive and mdIngest.
- NO content file, NO episode plan, NO storyboard, NO change to the configurator dropdown or the equation catalog, NO change to the KaTeX gate's acceptance (it stays strict KaTeX), NO LaTeX installation, NO change to the Research tab / Dissemination panel / LINKS kind.
- The verification render below is the ONLY Manim run in this job, in a temp dir outside the repo, deleted after.

## Verify

- **V1 (the failing equation renders):** the exact equation from the toast (`A = \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}, \quad B = \begin{pmatrix} 1 & 1 \\ -1 & -1 \end{pmatrix}`) renders to real SVG rows via `render_tex_rows_svg` with no exception, and the rows contain the matrix layout (not plain text). A single 740×740 FORMULA render for 250 clip 3 with this equation completes in a temp dir (deleted after).
- **V2 (249 regression):** the four 249 norms render to SVG rows with the same row splits as before (`test_manim_fresh_tex.py` passes, including the row-split tests), and the `EPISODE_TEX_SOURCES` table is unchanged.
- **V3 (clean failure for a truly unrenderable construct):** an equation with a construct the renderer cannot handle is refused at design time with a clear message naming the construct (no raw `ParseFatalException` / `ValueError` with char/line/col reaches the user).
- **V4 (no regressions):** the existing test suites pass in both clones (`ddma/tests` and `ingest/tests`); `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows ONLY code/test/spec changes (no content, no storyboard/plan/media, no new untracked files).
- **V5 (user live check on Windows):** the user re-renders 250 clip 3 with the new (pmatrix) equation in Beats Studio and confirms the matrix renders correctly in the Manim panel. Agy reports V5 as "user step — pending the pull".

## Deliver

- Commit + push all (both repos), code/tests/specs only.
- Append the ONE build summary to Spec H2 (next = XXVI) BEFORE the commit/push, in that file's existing format, determining the next summary number from the REPO Spec H2 file (do not hardcode it). The summary carries the renderer mechanism chosen, the V1–V5 results (V5 marked as the user step, pending the pull), and the commit hashes, and it states explicitly that the equation itself was valid KaTeX (the defect was the gate/renderer mismatch, not a bad equation).
- Report the renderer mechanism, the V1–V4 results, and the exact failing equation now rendering. Do not claim the pmatrix renders until V1 proves it with real SVG rows.

## Guardrails

- Pull all first (both deepDive and mdIngest). Work in deepDive; mirror the code to mdIngest; push both. Never fix in mdIngest directly.
- Do not "fix" this by rejecting pmatrix equations at the gate — the user wants to USE his pmatrix equations, and they are valid KaTeX from his episode page. The renderer must support them; rejection is only for constructs that truly cannot be rendered, and then with a clear message.
- Do not introduce a LaTeX installation or a new system dependency without naming it in the summary. Do not change `split_tex_rows` splitting semantics (top-level-only). Do not change the `EPISODE_TEX_SOURCES` table or the 249 equations.
- Do not weaken `_katex_validate`. Do not let a raw parser exception reach the user. Do not leave a partial render behind on failure.
- STOP rule: if no KaTeX-subset SVG renderer can be made to work in this codebase (i.e. the pmatrix equation cannot be rendered to real SVG rows), do not ship a text-only fallback as the "fix" and call it done — report that the renderer cannot support pmatrix, state what was tried, and stop. A plain-text matrix is not a rendered matrix.
