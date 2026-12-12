# Spec — Issue 219 — Draft Transition Scalpel: progress on button, dialog only when ready (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append Build Summary before commit/push. `mdIngest` is code-only.
2. Mirror shared code/tests byte-identical `deepDive` → `mdIngest`; verify with full `python3 scripts/smoke_regression.py` and `scripts/verify_post_push.py`.
3. User screenshots in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (around `2026-12-12 07:42–08:22 PST`) are reference only — never copy/stage/commit.

## Intent
- **Transcript page** owns segment selection/editing.
- **Whisper second pass** owns algorithmic precision (bounded segment context, sequence-aligned selected words, guard words).
- **Draft dialog** owns ONLY transition inspection + last-leg human scalpel (~10ms edge correction at transitions). Not a general timeline editor.

## Defect Observed (Ep 252-5 after audio edits)
1. Dialog opened empty (`00:00/00:00`, no ribbon/guards/waveform), status wrongly **Ready**.
2. Then playable, status **Stale Draft + Draft ready** (contradictory).
3. Playing, boundaries perfect, still **Stale Draft + Draft ready**.
4. Re-click Draft: compiling 80% left pane, stale top, then cleared.
5. Lower-left pane dumped whole segment transcript tall instead of compact fixed-height current-caption strip.

## Required Behaviour

### A. Button does legwork, dialog opens only when ready
- Click **Draft**: check fingerprint of audio segments + music stings + relevant bounds/settings.
- Unchanged and cached Draft valid: open dialog immediately ready (with mux video, captions, transition windows, waveform all loaded).
- Changed: run Whisper second pass + mux/caption compile asynchronously; show honest live `%` **on the Draft button itself** through every phase; screen never locked; progress reattachable after navigation/reload/close.
- Open dialog **only when** mux video, captions, transition windows, and waveform are all ready.
- Error: visible on button/toast with actionable message; never an empty Ready dialog.
- Single non-contradictory status inside ready dialog: `Ready` / `Edited — rebuild needed` / `Error` (never `Stale Draft + Draft ready`).

### B. Transition ribbon, 6-second windows (3s before + 3s after)
- Ribbon lists **transitions**, not whole segments: e.g. `Intro → Audio 1`, `Audio 1 → Music`, `Music → Audio 2`, `Audio 2 → Outro sting`, etc. as clip structure dictates.
- Selecting a transition shows a **6-second waveform window** (`3.0s before + 3.0s after` the transition) in the right pane, flow-check style.
- Full-height yellow/blue boundary lines across the waveform window.
- Guard/selected word labels for speech edges; music/sting labels where relevant.
- Precision cut only inside the transition window.

### C. mhWaveEdit scalpel features (within transition window)
- Cursor movement (`←`/`→`, `+Shift` fine), play/pause (`Space`), zoom (`+`/`-`), nudge (`[`/`]`), trim left/right (`L`/`R`), zero-crossing snap (`Z`), silence snap (`S`), preview transition (`▶ Preview Trans`), next transition (`Tab`), Accept (`Enter`), Cancel (`Esc`).
- Zero-cross/silence polish strictly inside inter-word gap; never override guard/selected words unless explicit `Override guard`.
- **Accept Draft** persists adjusted transition bounds/provenance and rebuilds mux/captions with `%` on the initiating button.
- **Cancel** closes saving nothing.
- **Rebuild Mux** rebuilds without saving new edges.

### D. Layout
- Left: mux video + **compact fixed-height current-caption strip** (no tall whole-segment transcript pane).
- Right: transition ribbon + 6s waveform + guard/selected labels + scalpel controls.

## Acceptance
1. Edited segments: Draft button `%` during Whisper/compile, dialog opens only when ready, no empty or Stale+Ready states.
2. Unchanged clip: dialog opens immediately from valid cache.
3. Transition ribbon correct; each waveform is 3s+3s (6s) window; yellow/blue full-height boundary lines.
4. Scalpel trim/nudge/zero-cross/silence/preview/accept/cancel work inside window; guard enforcement holds.
5. Caption strip compact current line only.
6. Full `python3 scripts/smoke_regression.py` PASS with expanded assertions (button progress, dialog-not-open-until-ready, transition windows, no contradictory status, caption height).
7. Commit/push both repos, residue untouched, heads reported.

---

## Build Summary (2026-12-12 — WSL)

### 0. Clone Heads, Reference Screenshots & Residue
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `263e2690` (pre-existing untouched residue reported explicitly).
  - **`mdIngest`**: `6c33997` (clean).
- Referenced Windows screenshots `Screenshot 2026-12-12 081820.png` and `Screenshot 2026-12-12 082239.png` in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (read-only reference — never copied/committed).

### 1. Changes (Mirrored byte-identical `deepDive` → `mdIngest`)
- **`ddma/draft_waveform.py`**:
  - Added `build_transition_windows()` generating ordered clip transitions (`Intro → Audio 1`, `Audio 1 → Music`, `Music → Audio 2`, `Audio 2 → Outro`, etc.), each with an exact **6.0-second (`3s before + 3s after`)** high-res waveform window, Whisper precision reference anchor, inter-word gap, and guard/selected word metadata.
  - Added `_build_compact_caption_lines()` splitting speech into ~8-word timed lines for the compact fixed-height left-pane caption strip.
- **`ddma/scratch/run_curator.py`**:
  - Added `.draft.sig` fingerprint sidecar (`_draft_sig_path`, `_read_draft_sig`, `_write_draft_sig`) and refactored `_draft_job_snapshot()` / `_start_async_draft_compile()` to expose explicit `cache_valid` and single non-contradictory statuses (`ready` only when `cache_valid`, `running` with live `%`, `failed`, `idle`). Never emits contradictory `Stale Draft + Draft ready`.
- **`ddma/curator.html`**:
  - **Button does legwork, dialog opens only when ready**: clicking `📹 Draft` checks `/draft-status`; if `cache_valid`, opens immediately ready; if changed/uncached, runs async Whisper 2nd pass + compile with live `%` on the Draft button itself (`⏳ 5%..80%`), never locks screen, reattachable across `renderClips()`, and opens `#draftStudioModalOverlay` ONLY once mux video + transition windows + waveforms + captions are all ready.
  - **Single status pill** (`#draftSingleStatusPill`): `Ready` / `Edited — rebuild needed` / `Error` (removed contradictory `draftStaleBadge` + `draftJobStageBadge` and in-modal compiling overlay).
  - **Transition Ribbon + 6s Waveform**: renders `→` transition buttons, full-height yellow (active editable edge) + blue (Whisper reference) + green (cursor) lines, shaded guard side, and all mhWaveEdit scalpel shortcuts scoped strictly inside the 6s transition window.
  - **Compact current-caption strip**: fixed `52px` height displaying only the active timed caption line.
- **`ddma/tests/test_issue_219_draft_transition_scalpel.py`** (mirrored to `mdIngest`): 4 tests verifying 6.0s transition windows, compact captions, single status pill, ready-only dialog open, `.draft.sig` cache validity, and `node --check` JS syntax.
- **`scripts/smoke_regression.py`** (mirrored to `mdIngest`): expanded Check #12 to assert live Draft button `%`, dialog-not-open-until-ready, `→` transition ribbon with `6.0s` windows, `52px` compact caption height, `Ready → Edited — rebuild needed` status transition, guard blocking, play/pause sync, Cancel, and instant cache reopen (`< 2s`).

### 2. Verification
- **Unit tests (`test_issue_219` + `test_issue_209`)**: **13/13 OK** across both repos.
- **Full Smoke Harness (`python3 scripts/smoke_regression.py`)**: **OVERALL: PASS (17/17 checks passed, 0 failed)** in 1m16s — Check #12 live on Ep `253-2`: `trans=6 (6.0s), capH=52px, dur=165.8s, status=Ready->Edited — rebuild needed, guard=blocked-ok, playSync=2.57s, cacheReopen=1044ms, sawPct=true`, `0` console errors, `0` page exceptions, `0` HTTP>=400, repo residue unchanged.
- **`python3 scripts/verify_post_push.py`**: verified 5/5 PASS post-push.
