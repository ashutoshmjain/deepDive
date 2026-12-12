# Spec — Issue 209 — Rebuild Draft: hub compile + waveform fine-tuner (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; copy created mock `defect-specs/mocks/issue-209-draft-waveform-fine-tuner.png` (`deepDive` only). `mdIngest` is code-only.
2. Append build summary BEFORE any commit or push.
3. **Gate**: Run FULL `python3 scripts/smoke_regression.py` BEFORE and AFTER; expand harness for Draft compile/playback/waveform. Same command works on Windows & WSL.
4. Fan shared code/tests out byte-identical to both repos; verify with `scripts/verify_post_push.py`. No commit/push without explicit user go.

## Trigger
Retired Issue 216 — Draft Baseline Ep 253-2 failed: `"No audio file found in clips for clip 2"`.

## Part A — Draft Compile Repair
- Draft Baseline / mux compile must resolve canonical hub `plan.json` + episode audio for hub-only episodes (e.g., `episode_253`); local `clips/` and `projects/` are derived cache only, never required.
- No heal/write on view.
- Visible error only if hub source is truly missing/malformed.
- Acceptance: Ep `253-2` Draft compiles and plays cleanly.

## Part B — Waveform Fine-Tuner (One App: Windows / WSL / Docker; no mhWaveEdit dependency)
- Terminology: `Intro → audio → music → audio → music sting → Outro` (middle 4 = **mux**, all 6 = **Clip**).
- Clicking **Draft**:
  - Issue 208 `faster-whisper large-v3-turbo` precision alignment runs/is cached.
  - Two-pane modal: **mux + captions on the left**, **interactive waveform fine-tuner on the right** (matching `defect-specs/mocks/issue-209-draft-waveform-fine-tuner.png`).
  - Displays segments, boundaries, selected + guard words, playhead cursor, and source timestamps.
  - Pause/scrub syncs **mux timestamp ↔ waveform/source timestamp** bidirectionally.
- Keyboard shortcuts (when modal open):
  - `Space`: play/pause
  - `ArrowLeft` / `ArrowRight` (+ `Shift` for fine step): scrub
  - `[` / `]`: nudge active boundary
  - `L` / `R`: trim left / right boundary to cursor
  - `Z`: snap to zero-crossing (only inside inter-word gap; never decides words)
  - `S`: snap to closest silence (only inside inter-word gap; never decides words)
  - `+` / `-`: zoom in / out
  - `Tab`: next segment
  - `Enter`: accept bounds & rebuild mux/captions
  - `Escape`: cancel (no plan change)
- Safety & precision rules:
  - Trim only active speech bound; warn/block crossing selected words or including guard words unless explicit override.
  - Zero-crossing / silence snap never decides words.
  - Preview segment + mux; **Accept** persists bounds/provenance and rebuilds mux/captions; **Cancel** makes zero plan changes.
  - Async `%` progress on Draft/Rebuild button, reattachable, never locks screen.
  - Speech has no fades; music keeps segment-defined duration/fade-out/overlap unchanged.
  - Failures visible, no acoustic fallback, stale Draft marked.

## Acceptance
- Live Ep `253-2`: compile, play, pause sync, trim, zero/silence snap, guard check, accept/cancel.
- Full `python3 scripts/smoke_regression.py` PASS (BEFORE + AFTER, expanded for Draft compile/playback/waveform).
- Unit tests + fan-out parity + `scripts/verify_post_push.py` 5/5 PASS; residue untouched.

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads, Mock & BEFORE Gate
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `0c4843a1` (pre-existing untouched residue reported explicitly).
  - **`mdIngest`**: `135efc6` (clean).
- Copied created mock to `deepDive/defect-specs/mocks/issue-209-draft-waveform-fine-tuner.png` (`deepDive` only).
- **BEFORE Gate (`python3 scripts/smoke_regression.py`)**: **PASS (16/16 checks passed, 0 failed)** in 1m13s.

### 1. Part A — Hub-First Draft Baseline/Mux Compile Repair
- **Root causes**:
  1. `run_curator.py` (`/compile-clip`) fell back to stale root `plan.json` and local-only `audio_file` instead of canonical hub `episodes/<ep>/plan.json` + hub `inputs/<ep>/<ep>.m4a`, skipping `ddma.py cut` and failing with `"No audio file found in clips for clip 2"`.
  2. `ddma.py` (`mux_clip` and `compile_clip`) only parsed `ep_prefix` from `episode_<N>` paths (missing hub `/episodes/<N>/plan.json`), and `get_project_canonical_audio_path()` only checked local `projects/` instead of `dd_hub/inputs/<ep>/` and `dd_hub/episodes/<ep>/`.
  3. `whisper_precision.py` (`whisper_words`) passed WAV paths to `faster-whisper`, which hit PyAV 19+ `open() got an unexpected keyword argument 'metadata_errors'`.
- **Fixes (mirrored byte-identical `deepDive` → `mdIngest`)**:
  - `ddma/ddma.py`: hub-first `.m4a`/`.wav` resolution in `get_project_canonical_audio_path()`; `_episode_from_plan_path(plan_file)` in `mux_clip` & `compile_clip`; hub clips read-only fallback in `mux_clip`.
  - `ddma/scratch/run_curator.py`: `_resolve_canonical_plan_and_audio(project_id)` (hub-first, never falls back to root `plan.json`, visible error only if hub+local source truly missing/malformed); explicit `cut` error propagation.
  - `ddma/whisper_precision.py`: decode 16-bit PCM WAV to `numpy.float32` via stdlib `wave` so `faster-whisper large-v3-turbo` runs reliably across PyAV 12–19+ (Windows/WSL/Docker).

### 2. Part B — Draft Studio & Waveform Fine-Tuner (Zero mhWaveEdit Dependency)
- **`ddma/draft_waveform.py`** (new, mirrored to `mdIngest`):
  - `extract_waveform_peaks()` via `ffmpeg` PCM pipe + `numpy` (cross-platform Windows/WSL/Docker).
  - `snap_zero_crossing_in_gap()` and `snap_silence_in_gap()` strictly constrained inside inter-word gaps (never decides words).
  - `validate_bound_against_guards()` warns/blocks crossing selected words or including guard words unless explicit `override=True`.
  - `build_mux_timeline_and_waveforms()` maps middle-4 mux segments (`Audio → Music → Audio → Music sting`) with Issue 208 cached precision alignment, speech no-fades, and music fade-out/overlap preserved unchanged.
- **`ddma/scratch/run_curator.py`** (mirrored to `mdIngest`):
  - Async reattachable Draft compile job engine (`POST /draft-start`, `GET /draft-status` with `%` progress & `stale` detection), read-only `GET /draft-waveform`, `POST /draft-snap`, `POST /draft-accept` (HTTP 409 guard enforcement + provenance persistence + mux/caption rebuild), and `GET /draft-segment-audio`.
- **`ddma/curator.html`** (mirrored to `mdIngest`):
  - Two-pane `#draftStudioModalOverlay` matching `issue-209-draft-waveform-fine-tuner.png` (mux video + synced captions left; color-coded segment strip, guard/selected word indicators, interactive zoomable `<canvas>` waveform, readout, warning banner, `Accept Draft` / `Rebuild Mux` / `▶ Preview Seg` / `Cancel` right).
  - Bidirectional mux timestamp ↔ waveform/source timestamp sync on play/pause/scrub; full keyboard shortcuts (`Space`, `←`/`→` + `Shift`, `[`/`]`, `L`/`R`, `Z`, `S`, `+`/`-`, `Tab`, `Enter`, `Esc`); async `%` on both card `Draft` button and modal `Rebuild Mux` button (reattachable, never locks screen).

### 3. AFTER Gate & Verification
- **Expanded AFTER Gate (`python3 scripts/smoke_regression.py`)**: **OVERALL: PASS (16/16 checks passed, 0 failed)** in 51s — including live Ep `253-2` Draft compile (`dur=161.33s`), waveform fine-tuner (`segs=5`), Z/S snap (`OK`), guard block (`blocked-ok`), video play/pause cursor sync (`2.65s`), Cancel (`OK`), 0 console errors, 0 page exceptions, 0 HTTP>=400, repo residue unchanged.
- **Unit tests (`test_issue_209_draft_waveform_finetuner.py`)**: **10/10 OK** across both repos (including `node --check` on `curator.html`).
- **`python3 scripts/verify_post_push.py`**: 5/5 PASS across both repos.
- **No commit/push executed** — awaiting user go.
