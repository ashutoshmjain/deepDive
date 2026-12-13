# Spec — Issue 220 — Select a sound on waveform, remove it (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append Build Summary before commit/push. `mdIngest` is code-only.
2. Mirror shared code/tests byte-identical `deepDive` → `mdIngest`; verify with full `python3 scripts/smoke_regression.py` and `scripts/verify_post_push.py`.
3. User screenshots in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (around `2026-12-12 14:02–14:19 PST`) are reference only — never copy/commit.
4. No commit/push without explicit user go.

## Intent
> "I don't want to know where whisper cut is or where original cut was... all I want is I select a sound bite on the waveform remove it... show me transitions and let me choose a scrub space."

## Core Architecture (Hub-First + Audio-Fast 90% Flow)
1. **Audio dialog — default Fast compile**:
   - Default `Audio` preview runs **Fast** (no acoustic resolver, no Whisper second pass) so the 90% Audio-first workflow stays instant.
   - Explicit **`✨ Recompile with Whisper`** option inside the Audio dialog runs Whisper second-pass precision alignment with visible state/progress.
2. **Draft entry — Whisper precision + 6s transition scrub space**:
   - Draft button checks fingerprint cache validity; if changed/uncached, runs Whisper 2nd pass + compile asynchronously with live `%` on the Draft button, opening the dialog ONLY when ready.
   - Transition ribbon (`Intro → Audio 1`, `Audio 1 → Music`, `Music → Audio 2`, `Audio 2 → Outro`, etc.) chooses a **6-second transition scrub space** (`3s before + 3s after`).
3. **Select a sound → Remove → Preview → Undo/Redo → Accept**:
   - Drag mouse on waveform to highlight any unwanted sound (start, interior, or end of the 6s transition scrub space, even across a segment boundary). Drag selection edges or use `←`/`→` (`+Shift` fine) to adjust.
   - `Shift+Space` / `Play Selection`: loops ONLY the highlighted selection so the user hears the exact sound about to disappear.
   - `Ctrl+X` / `Delete` / `Backspace` / `Remove Selection`: non-destructively excises the highlighted sound; waveform immediately closes the gap (re-rendered without the removed sound), plain status shows e.g. `Removed 0.32s — previewing repaired transition`, and `Space` / `Play` plays the repaired transition with automatic zero-crossing / <=5ms anti-click join polish.
   - `Ctrl+Z` / `Undo` and `Ctrl+Shift+Z` / `Ctrl+Y` / `Redo` compose multiple removals cleanly before Accept.
   - `Home` / `End` jump scrub bounds; `+` / `-` zoom around cursor/selection; `Esc` stops playback, then clears selection, then closes cleanly on Cancel (discarding unsaved removals).
   - `Accept` (`Enter`): persists non-destructive `excisions` + provenance to canonical hub `plan.json` and rebuilds mux + captions (shifting downstream timings) WITHOUT silently re-running Whisper!
   - Zero yellow/blue edge jargon, zero guard/override checkbox jargon, zero raw source timestamps in primary UI. Plain warning only if a removal would wipe out an entire speech segment (`"This removes selected speech. Remove anyway?"`).
   - Hub-first: `excisions`, compile mode, and provenance live on canonical hub `plan.json`; viewing is 100% read-only; fresh clone + existing hub renders the exact same repaired state without local cache.

---

## Build Summary (2026-12-12 — WSL)

### 0. Clone Heads, Reference Screenshots & Residue
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `08ee3791` (pre-existing untouched residue reported explicitly).
  - **`mdIngest`**: `eec888c` (clean).
- Referenced Windows screenshots `Screenshot 2026-12-12 140012.png` and `Screenshot 2026-12-12 141854.png` in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (read-only reference — never copied/committed).

### 1. Changes (Mirrored byte-identical `deepDive` → `mdIngest`)
- **Fast vs Whisper-Precision Audio Dialog** (`ddma/scratch/run_curator.py`, `ddma/curator.html`):
  - Default `/compile-project-preview` uses `use_precision=False` (**Fast preview** — no acoustic resolver, no Whisper 2nd pass) so the 90% Audio-first workflow stays fast.
  - Added explicit **`✨ Whisper Precision`** button (`#clipAudioWhisperBtn`) inside `#clipAudioModalOverlay` for on-demand Whisper 2nd-pass alignment (`?precision=true`).
- **Hub-First Excision & Anti-Click Splice Engine** (`ddma/draft_waveform.py`, `ddma/ddma.py`, `ddma/scratch/run_curator.py`):
  - Added `subtract_excisions_from_interval()`, `splice_pcm_excisions()` (nearest zero-crossing snap ±5ms + **5ms anti-click linear crossfade ONLY across internal splice joins** — zero onset/tail fade, full speech volume), `build_assembled_transition_preview()`, and `map_clip_excision_to_segments()` (handles start trim, interior excision, end trim, and cross-boundary selections).
  - Updated `ddma.py cut` to apply hub `clip["excisions"]` (joining interior pieces with 5ms `acrossfade=d=0.005:c1=tri:c2=tri`) and added `--skip-precision` so Draft `Accept` rebuilds mux + captions fast WITHOUT silently re-running Whisper.
  - Added read-only `POST /draft-transition-preview` (returns gap-closed repaired waveform JSON or repaired transition / looped-selection MP3) and updated `POST /draft-accept` to persist non-destructive `excisions` + `_precision_provenance` to canonical hub `plan.json` via `save_plan()`.
- **Select-a-Sound & Remove Draft UI** (`ddma/curator.html`):
  - Removed yellow/blue reference edge lines, guard/override checkbox & jargon, and raw source timestamps from primary UI.
  - Drag mouse on the 6s assembled transition waveform to highlight any unwanted sound (drag edges to fine-tune); `Shift+Space` / `🔁 Play Selection` loops highlighted sound; `Ctrl+X` / `Delete` / `Backspace` / `✂ Remove Selection` closes the gap immediately with plain status (`Removed 0.45s — previewing repaired transition`); `Space` / `▶ Play` plays repaired transition from cursor; `Ctrl+Z` / `Ctrl+Shift+Z` / `Ctrl+Y` Undo/Redo; `←`/`→` (`+Shift` fine), `Home`/`End`, `+`/`-` zoom, `Tab` next transition, `Enter` Accept, `Esc` stop/clear/cancel.
  - Plain confirmation banner (`"This removes almost the entire transition speech. Remove anyway?"`) only if a selection would wipe >85% of the transition.
- **Tests & Smoke Harness**:
  - Added `ddma/tests/test_issue_220_select_sound_waveform_remove.py` (mirrored to `mdIngest`) and updated `test_issue_209` / `test_issue_219` UI assertions (**21/21 OK** across both repos).
  - Expanded `scripts/smoke_regression.py` Check #12 for live drag-select, `Play Selection` loop, `Remove Selection` gap-close, repaired transition playback, `Undo`, and `Cancel`.

### 2. Verification
- **Full Smoke Harness (`python3 scripts/smoke_regression.py`)**: **OVERALL: PASS (17/17 checks passed, 0 failed)** in 45s — Check #12 live on Ep `253-2`: `trans=6, capH=52px, win=6s->5.545s->undo:6s, loop=OK, repairedPlay=OK, cancel=OK`, `0` console errors, `0` page exceptions, `0` HTTP>=400, repo residue unchanged.
- **`python3 scripts/verify_post_push.py`**: 5/5 PASS across both repos.
- **No commit/push executed** — awaiting user go.
