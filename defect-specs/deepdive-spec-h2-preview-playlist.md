# deepDive prompt — Spec H2 XXX: checkbox to select clips, Preview button plays them one after another (client-side playlist, no ffmpeg) (Issue 164)

**Standing instructions (do not skip):**
1. At the start of the job, save this spec file into deepDive `defect-specs/` (the repo copy is `defect-specs/deepdive-spec-h2-preview-playlist.md`). mdIngest is code-only — no spec files there.
2. At the start of the job, copy the mock (see "Mockup" below) into deepDive `defect-specs/mocks/` (the repo copy is `defect-specs/mocks/mock-full-screen-164.png`). Mocks live in the repo, in their own folder, just like specs — they are part of the record, not throwaway staging files. mdIngest is code-only — no mock files there. Commit the mock with the build (deepDive only).
3. Append the build summary to the relevant spec BEFORE any commit or push, so the summary travels in the same commit as the code. The summary number is determined from the REPO spec file — do NOT hardcode it. (Follow the prompt-file header rule in AGENTS.md.)

## History lesson — read this first (context for Muse Code)

This is a long-running codebase with a long defect history. The specs below are the record: each one is a defect (or a feature) that was filed, specced, built and landed, and each spec file in the repo carries its **build summary** (appended before the commit/push) — the summary is the solution record. **Read the spec + its appended summary for any area you touch, before you change it.** The specs live in deepDive `defect-specs/` (on GitHub master and in the local repo); the repo copies are named `defect-specs/deepdive-spec-*.md`. mdIngest is code-only — it mirrors the code + tests, never the specs.

### A. The longform / merge line — directly relevant to Preview (read these)

Preview plays the merged segments that this line built. Read these first.

- **Spec H2 — the composite assembler** (`defect-specs/deepdive-spec-h2-composite-assembler.md`): the foundation. The 1920×1080 longform composite — host strip top, Manim 740×740 left, Mosaic 740×740 right, footer bottom; `segments` is ground zero for content; run freshness is checked by segments hash. The repo copy carries summaries I–XXVII.
- **Issue 160 — per-clip Manim+Mosaic merge + "Assemble Master"** (`defect-specs/deepdive-spec-h2-per-clip-merge-assemble-master.md`, Spec H2 XXVII): when a clip's Manim design+render completes, the Manim artifact and the Mosaic run are merged into the clip's 1920×1080 composite segment (`clips/{ep}-{n}-segment.mp4`); "Assemble Master" stitches the merged segments into the master and **refuses with a list if any clip is unmerged** (never a silent partial master). Preview plays the segments Issue 160 builds. **Do not change the merge or Assemble Master.**
- **Issue 163 — remove all captions from the longform** (`defect-specs/deepdive-spec-h2-remove-longform-captions.md`, Spec H2 XXIX): the segments Preview plays are the Issue 163 segments — no karaoke captions, no Manim stage text, the two 740×740 boxes at (220,130) / (960,130) right below the host strip. The reels/shorts keep their captions. **Do not re-add captions to the longform.**
- **Issue 162 — captions lag (CLOSED by decision, superseded by 163):** the caption-sync drift/gap that led to the remove-captions decision. The spec (`deepdive-prompt-h2-caption-sync-lag-SUPERSEDED.md`) is **superseded — do NOT build it.**
- **Issue 161 — pre-merging flicker (CLOSED as transient):** the `renderDesignStatus` re-fire defect (repeat calls re-show the toast and force-reload the player). The segment was good; the flicker was transient while pre-merging ran. The re-fire guard is still an open hardening note — **do not "fix" it as part of this job** unless this spec tells you to (it does not).
- **Issue 159 — formula pmatrix render** (`defect-specs/deepdive-spec-h2-formula-pmatrix-render.md`, Spec H2 XXVI): KaTeX accepts `\begin{pmatrix}` but matplotlib mathtext did not — fixed by a KaTeX→mathtext normalizer. Context for the Manim pane's formula rendering. **Do not change the TeX path.**
- **Spec H — the composite longform** (`deepdive-spec-h-composite-longform.md`): the original longform design (left pane = the clip's ONE sustained Manim artifact; right pane = the Mosaic run artifact; no intro/outro cards; master never auto-assembled; master resolves hub-first). The architecture Preview sits on.

### B. The Manim / Beats Studio line — relevant context (read if you touch the panel or the player)

- **Issue 143 — Manim panel landing** (Spec H2 XIX): the panel initialized `hasManim` from `has_beats`, which was false because `h2_covered` required a `mosaic_run_id` for every clip. The panel is the status and landing space.
- **Issue 144 — panel video played Mosaic instead of Manim** (Spec H2 XX): fixed by `find_manim_clip_media` + `&source=manim`. The Manim panel plays the Manim artifact, the main player plays the Mosaic/segment.
- **Issue 147 — diagram text overlap + editable text + squishiness** (Spec H2 XXIII): the Diagram TEXT field is a **free-text override** (whatever the user types replaces the transcript stage text; empty = transcript). Re-render live progress; Effective-prompt integrity across all kinds.
- **Issue 148 — single footer + "Design artifacts" consistency** (Spec H2 XXIV): one footer for all kinds (type left / `deepDive podcast · Ep {ep}` right); episode-wide jobs with a stored design run `force_regen=False, rerender=True`.
- **Issue 150 — clip 3 Manim didn't land** (Spec H2 XXV): premature `shutil.rmtree(tex_tmp)` deleted the formula SVG before Manim ran it; fixed by a try-wrap, an `equation_tex` fallback, and `_h2_verify_manim_video_landed` before marking "done".
- **The Manim configurator** (Spec H2 XXI): the right side panel — Kind dropdown (FORMULA/ANCHOR/DIAGRAM/LINKS), Equation picker (catalog index, never free text), Diagram dropdown + free-text override, Anchor Label+Hook, LINKS dropdown, Directive (a stored Directive that forces a kind **overrides** the Kind field — clear the Directive first, then Re-render), Effective prompt textarea. "Design this clip" is scaffolding (retire it once the Kinds are settled). **Do not change the configurator.**
- **Issue 142 — design timeout / progress** (Spec H2 XVIII): the 45-minute-per-clip trap; progress display. The standing rules from this line: **percentage on the initiating button, async background, never lock the screen, completes even if the user navigates away.**

### C. The Cockpit / Research tab line — DO NOT TOUCH (context only)

These are the Cockpit (Workspace) side. Preview is a Beats Studio feature. **Do not change any of these.**

- **Issue 149 — Transcribe Audio button missing** (Spec F I): the Whisper card was deleted during a temporary auto-transcribe change. Transcription is **never automatic** — only from the deliberate Cockpit podcast-tab trigger.
- **Issues 151/152 — mdbook serve + mempool dedup** (Spec F II): `is_mdserve_running` is a pure port probe; `sync_summary_file` dedups by filename/slug. The Research tab **is** the mdbook served (one view — the sacred law).
- **Issues 157 — Research tab is the mdbook + Dissemination panel + Manim LINKS kind** (Spec F III): the tab embeds the mdbook in an iframe; the PREVIEW button was removed; the Dissemination panel shows the episode's web + listen links; LINKS is the fourth Manim Kind (one real QR code).
- **Issue 158 — mdbook serve 4s timeout** (Spec F IV): `wait_timeout` 4.0 → 60.0s; never kill a live process on timeout.

### D. The Cutroom / Mosaic / publishing line — DO NOT TOUCH (context only)

- **Cutroom owns clip publishing (Mosaic shorts); Beats Studio owns longform.** Mosaic runs/retriggers live **only** in Cutroom. The publish path (Cutroom → GitHub → shutri.com) and the carousel sync (`ddma/carousel_sync.py`) are **off limits** for this job.
- **The Manim workflow:** Cutroom Manim button = stitch library/design/synthesizer (baseline, ~1 min, no Gemini, no transcript sent) → Manim available in Beats Studio → Mosaic for publishing. **Do not change the Cutroom Manim button, the library stitch, or the Mosaic run.**
- **Distribution:** Nostr first (video to nostr.build NIP-96 first, URL on the note's first line, SHA-256 signed + logged), then Instagram/YouTube/TikTok; X = link post with the YouTube Short link; LinkedIn = link post with the Instagram reel link. **Do not change any distribution path.**

### Guardrails (the whole point of the history above)

- **This job is Beats Studio client-side only** (the left-bar selection + the Preview button + the player queue in `ddma/beats.html` and any small supporting client code). It does **not** touch the merge, the assembler, Assemble Master, the Manim render/design, the configurator, Mosaic, Cutroom, the Cockpit, the Research tab, mdbook, transcription, or publishing.
- **If a file is not in the scope below, do not open it for editing.** Reading for context is fine; editing is not.
- **Code-only job:** no storyboard/plan/metadata/media files written, no new untracked files. One commit per repo (deepDive + mdIngest), code/test/spec only. The spec lives in deepDive `defect-specs/` only.
- **Never trust a report — verify.** Run the suites, run `scripts/check_fanout.py`, and check the behaviour live (the user's live check is V7). Do not claim a pass you did not run.

## Issue 164 — the user's idea

The user wants a **Preview** for visual accuracy — to watch the merged clips as a movie (or check one transition) before cutting more clips of the episode. He said (2026-11-30):

- "I think 'Preview' is an important aspect for visual accuracy - must be an option available in UI"
- "Why don't we make it more UI friends .. I shift +click on a clip title in left bar to select any clips .. and the preview button on top plays them one after another - it is just a web thing to sequentially play the clips without having to build ffmpeg way .."
- **Selection mechanism decided (user, 2026-11-30): a tiny checkbox in front of each clip name — NOT shift+click.** The user first proposed shift+click, then chose one path only ("cant test both"), then decided on the checkbox even though it means clicking multiple times for a range. His reasons: (1) a checkbox is **visually persistent in all color schemes (themes)** — a checked box is unambiguous in light and dark themes, where a highlight can wash out; (2) a checkbox is a **persistent per-clip state** that later features can build on — e.g. "hide a clip" (in Beats only, for the master assemble) — such per-clip flags get tricky with a transient shift+click selection. **Do NOT implement shift+click selection.** The checkbox is the only selection mechanism.

**The preview is a client-side playlist, NOT a build.** Do NOT build a preview file via ffmpeg, do NOT add a server-side "assemble preview" endpoint, do NOT write a preview mp4 to disk. The player simply loads the selected clips' merged segments one after another and plays them back to back. This replaces the earlier "Assemble Preview" (ffmpeg concat) idea — that idea is **dropped**, do not build it.

Background: clips 0–6 of episode 250 are merged and "just wow"; clips 7–13 still need Mosaic runs and Manim designs. The user wants to watch 0–6 as a movie before cutting clips 7–13, and to check a single transition (e.g. 5→6) without re-watching from the start. The "Assemble Master" button refuses a partial master by design (Issue 160 — it never assembles a partial master), so Preview is the way to watch the movie so far.

## How it works

### 1. Selection — a tiny checkbox in front of each clip name in the left bar

- A **tiny checkbox** sits in front of each clip name in the left bar. **Clicking a checkbox toggles that clip's selection** (checked = selected for preview). Clicking the clip title itself (not the checkbox) keeps its existing meaning: it makes that clip the **active clip** (loads it in the player / shows its Manim panel) and does **NOT** change any checkbox state.
- **Only merged clips have an enabled checkbox.** A clip's checkbox is enabled iff it has a merged segment (`{ep}-{n}-segment.mp4`) available. Reuse the existing merge-outcome data (`H2_CLIP_MERGE_OUTCOMES`, reattached via `GET /api/beats/storyboard`) to decide — do not invent a new endpoint. An unmerged clip's checkbox is **disabled / greyed out** (it cannot be checked). This enforces "can't preview what isn't built" without extra logic.
- **The checkbox state is visually persistent in all color schemes (themes).** A checked box must read clearly in the light theme and the dark theme (and any other theme) — do not rely on a highlight colour alone to show the selection. The checkbox is the selection indicator; a highlight may accompany it, but the checkbox is the source of truth the user reads.
- The selection **persists across plain clicks** on clip titles (a plain click only changes the active clip). It is cleared by unchecking the boxes individually, or by a "Clear selection" control (and/or the Escape key) — the builder picks the exact clear control, but there must be one.
- The selection is a **set of clip numbers**; the preview plays them in **clip-number order (ascending)**, regardless of the order they were checked.
- **Do NOT implement shift+click selection.** The checkbox is the only selection mechanism. Do not add shift+click range selection, and do not add any other selection control.
- **Design note (future, NOT scope for this job):** the checkbox is a persistent per-clip state. Later features can build on the same pattern — e.g. a "hide a clip" flag (in Beats only, for the master assemble). **Do NOT build the hide feature now.** This note is here so the checkbox is built as a per-clip state that can be extended, not as a one-off.

### 2. Preview — the button on top plays the selection in order

- A **"Preview" button** sits at the top of the **left pane**, next to "Assemble Master" (both buttons live in the left pane — see Layout below). It is **enabled only when at least one clip is selected** (if nothing is selected, it is disabled — or shows a hint that a selection is needed; the builder picks the exact disabled state).
- Pressing Preview plays the selected clips **one after another in the main player**: it loads each selected clip's merged segment in turn (`/api/beats/clip_media` serves the segment, as today). When one segment ends, the **next starts automatically** — no user action between clips.
- While previewing, the player **shows which clip is playing** (e.g. the clip title and "Previewing 5/14", or equivalent) so the user always knows where they are in the selection.
- **Stopping:** a plain click on any clip title, or a stop control, stops the preview and returns to normal single-clip play (the player shows the clicked clip, as today). The selection is **preserved** after stopping, so the user can press Preview again without re-selecting.
- **No server work.** Preview is purely client-side (a player queue). No ffmpeg, no concat, no preview file, no new endpoint, no new server job. It must work even if the user navigates away and back (the selection is client state; if the page reloads, the selection may be lost — that is acceptable, the user re-selects).

### 3. Layout — both buttons live in the left pane; the central pane stays focused on the clip(s) being played

**Mockup — the design authority (no guessing):** `mock-full-screen-164.png`. It is ONE mock of the ENTIRE Beats Studio screen, drawn from the user's live screenshot of `beats.html` (episode 250, clip 0 active) with the Issue 164 changes applied — so the builder can see exactly where every control lives. **Where it is:** the user has staged it at `C:\Users\ashut\OneDrive\Desktop\github\mock-full-screen-164.png` (WSL: `~/github/mock-full-screen-164.png`) — that is the file you copy from. **Where it goes in the repo:** `defect-specs/mocks/mock-full-screen-164.png` (deepDive only — see standing instruction 2). The mock is the source of truth for the layout if the text and the image ever disagree. (It supersedes the two earlier mocks `mock-preview-hide-164.png` and `mock-central-pane-164.png`, which showed the panes separately — they are kept on disk for reference only; the full-screen mock is the authority.)

- **Left pane:** header "Episode 250 — Clips"; **Preview button + Assemble Master button at the top of the left pane**, side by side, above the clip list; then the clip rows (checkbox + title + eye); then the footer notes. **Assemble Master MOVES here from the top control row** — it is no longer in the top row. Rationale (user, 2026-11-30): both buttons pertain to **multiple clips**, so they belong with the clip list; the central pane should be focused on the clip(s) being played.
- **Central pane:** focused on the clip(s) being played — the main player (the merged segment, Issue 163 layout: host strip, two 740×740 boxes, footer, no captions), the **Play Clip / Play Full toggle** (see below), a status line showing which clip is playing during Preview (e.g. "Previewing — Part 5: Terminal Boundary (5/14)"), the progress bar, and a Stop control. Nothing about Preview or Assemble Master lives in the central pane — those buttons are in the left pane only.
- **Play Clip / Play Full toggle (existing control — stays in the central pane, below the player).** "Play Clip" plays the current clip; "Play Full" plays the full master (disabled with "No longform master yet" when there is no master). The toggle is useful because **when a clip is playing, the timeline expands to that clip's duration** (e.g. ~3 minutes), so the user can see where they are in the clip. During Preview, the toggle stays on "Play Clip" (Preview plays clips in sequence) and the timeline shows the **current clip's duration** — so the user sees where they are in the clip being previewed. Pressing "Play Full" during Preview exits Preview mode and plays the master (if one exists); if no master exists, "Play Full" is disabled as today. Do not remove, move, or redesign this toggle — it stays where it is, below the player.

### 4. Hide — the eye icon (folds into this job)

The user asked (2026-11-30) to build Hide together with Preview: "why don't we do hide also with preview !" — both are per-clip controls in the same left bar, so one job is cleaner than two.

- **An eye icon on each clip row** (right side of the row). Click it to hide/show that clip. Eye open = the clip is included in the master; eye closed = the clip is **hidden** (excluded from the master). A hidden clip's row is greyed out with a "Hidden" tag (see the mock).
- **Hide affects Assemble Master only.** A hidden clip is **skipped** when the master is assembled. Its segment, Manim and Mosaic run stay untouched, and it can be unhidden any time (eye open) to include it again. Hide does **not** delete, move, or re-render anything.
- **A hidden clip can still be previewed.** Hide is about the master, not about watching — so a hidden clip's Preview checkbox stays enabled, and checking it plays it in Preview. (Use this to watch a hidden clip before deciding to unhide it.)
- **The hide flag is persistent.** It is stored with the clip (the builder picks the exact store — the clip's storyboard/design or the plan — but it must survive a page reload and a server restart, and it must be mirrored/fanned out correctly between deepDive and mdIngest like any other clip state). A hidden clip stays hidden until the user unhides it.
- **The refuse rule now accounts for hidden clips.** Assemble Master still refuses a partial master — but only for **non-hidden** clips: it refuses (with the unmerged-clip list) if any **non-hidden** clip is unmerged. If **all** unmerged clips are hidden, Assemble Master proceeds with just the merged, non-hidden clips (the user explicitly chose to exclude the rest). So hiding clips 7–13 lets Assemble Master build a master of just 0–6.
- **The footer numbering does not change.** A clip's footer still reads its own clip number ("N/total", e.g. "5/14" for clip 5). The master simply omits the hidden clip's segment — no renumbering.

### 5. What does NOT change

- **Assemble Master's build is unchanged** (it still stitches the merged segments via ffmpeg), except for the two changes above: it **moves into the left pane** (Layout §3) and it **skips hidden clips** (Hide §4, including the refuse rule counting only non-hidden unmerged clips). Preview is for watching; Assemble Master is for building the movie.
- **The per-clip merge is unchanged.** Preview only plays segments that already exist; it never triggers a merge, a re-render, or a Mosaic run. Hide never triggers a merge, a re-render, or a Mosaic run either.
- **Normal single-clip play is unchanged.** Plain click → active clip → player shows that clip, as today. Preview is an additional mode, not a replacement.
- **No preview file, no new media file, no new endpoint for Preview.** The Preview diff must not touch the assembler (`spec_h2_composite_assembler.py`), the ffmpeg/concat paths, or the merge/assemble endpoints. (Hide needs a small persistent flag + the assemble-skip; the builder keeps that to the minimum — a flag read at assemble time, not a new build path.)
- **No change to Mosaic, Cutroom, the Cockpit, the Research tab, mdbook, transcription, or publishing.** (See the guardrails in the History lesson above.)

## Verification

- **V1 (layout — both panes):** Confirm the Preview button and the Assemble Master button sit **at the top of the left pane**, above the clip list (Assemble Master has moved out of the top control row). Confirm the central pane shows only the player (the clip(s) being played) — no Preview/Assemble Master buttons there. The layout matches `mock-preview-hide-164.png`.
- **V2 (full movie so far):** In episode 250, check the checkboxes for clips 0–6 (all merged). Press Preview. The main player plays 0, 1, 2, 3, 4, 5, 6 in order, each segment playing fully, advancing automatically to the next with no user action. The player shows which clip is playing at each step. The checked boxes remain visibly checked in the current theme.
- **V2 (single transition):** Check only clips 5 and 6. Press Preview. The player plays just 5, then 6 — the 5→6 transition is visible with no earlier clips.
- **V3 (unmerged clip not selectable):** A clip with no merged segment (e.g. clip 7, before it is merged) has its checkbox **disabled / greyed out**. It cannot be checked, and Preview never includes it.
- **V4 (stop):** While previewing, plain-click a clip title (or the stop control). The preview stops and the player returns to normal single-clip play showing the clicked clip. The selection is preserved (pressing Preview again replays the same selection).
- **V5 (no build, no file):** Confirm no preview file is created on disk and no server-side build runs during Preview (the diff must not touch the assembler/ffmpeg paths; `git status` shows no new media/preview files after a Preview).
- **V6 (Assemble Master + Hide):** (a) Hide clip 3 (eye closed, row greyed out, "Hidden" tag). Confirm Assemble Master, when run with all other clips merged, **skips clip 3** (the master has no clip-3 segment) and the footer numbering is unchanged (clip 5 still reads "5/14"). (b) With clips 7–13 unmerged and **not** hidden, confirm Assemble Master still **refuses** with the unmerged-clip list. (c) Hide clips 7–13, then confirm Assemble Master **proceeds** with just the merged, non-hidden clips (0–6, minus any hidden) — the refuse rule counts only non-hidden unmerged clips. (d) Unhide clip 3 and confirm it is included again. (e) Confirm a hidden clip's Preview checkbox stays enabled and checking it plays it in Preview.
- **V7 (hide persists):** Hide a clip, reload the page (and restart the server if practical), and confirm the clip is still hidden. The flag must survive a reload.
- **V8 (tests + live check):** Run the Python test suites in **both** repos (the assembler/directive/tex/narrative suites) — they must pass (the hide flag may add a small backend change for the assemble-skip; report any new/updated tests). Run `scripts/check_fanout.py` — "All pairs in sync." If the repo has a JS test setup, add a test for the selection / playback-queue logic (which clips, in what order) and for the hide flag (hidden clips skipped by assemble); if it has none, report that and the live check below covers it. **Live check:** the user checks 0–6 and presses Preview on Windows and confirms the movie plays through, checks 5–6 to check that transition, and hides/unhides a clip and confirms Assemble Master skips/includes it.
- **V9 (commit hygiene):** One commit per repo, code/test/spec only (the spec file lives in deepDive `defect-specs/` only — mdIngest is code-only). Mirror the code + tests to mdIngest. `git status` clean except the intended files. No storyboard/plan/metadata/media files written, no new untracked files (code-only job rule).
