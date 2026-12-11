# Spec — Issue 214 — Cutroom audio controls & double playback (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly (including uncommitted Issue 213); never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append build summary before push. `mdIngest` is code-only.
2. User screenshot is reference-only in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (around `2026-12-11 11:54 PST`); NEVER copy/stage/commit it; no mock.

## Defects Observed (Ep 253-2 Instant Audio Preview)
1. Clip `Audio` button changes to `Pause`, but clicking `Pause` restarts/recompiles from start instead of pausing/resuming.
2. Bottom player stop square is dead.
3. Bottom `-10s` / `+10s` seek buttons are dead.
4. Bottom `||` does not pause preview; starts full episode audio while preview continues → two simultaneous tracks.

## User Design (2026-12-11)
- **Clip `Audio` button opens its own modal dialog** (like Draft / Mosaic modals) with a dedicated clip audio player:
  - Play / Pause (resumes from current position; no recompile unless clip segments changed)
  - Stop (halts & resets to `00:00`)
  - `-10s` / `+10s` seek
  - Interactive scrub bar + current time / total duration
  - Segment markers / labels along the clip timeline
  - Keyboard shortcuts when open: `Space` (play/pause), `ArrowLeft`/`ArrowRight` (±10s), `Escape` (close & stop)
  - Visible status/loading/error state
- **Bottom bar remains full episode audio only**:
  - Play/Pause, Stop, `-10s`, `+10s`, scrub bar all independently work for full episode audio.
- **Single-playback mutual exclusion (zero double tracks)**:
  - Opening or playing the Clip Audio modal pauses the bottom full-episode player.
  - Starting playback in the bottom full-episode player pauses the Clip Audio modal.
  - Closing the Clip Audio modal stops and resets its audio.

## Acceptance
- Live Ep 253-2: all Clip Audio modal controls work, all bottom full-episode controls work, zero double playback, no unnecessary recompile on pause/resume.
- Automated tests (including Node JS syntax + DOM/state checks), fan-out to `mdIngest`, `scripts/verify_post_push.py` 5/5 PASS. No commit/push without user go.

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads, Screenshot Reference & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `40e4cf2e` (`Issue 212`). Untouched residue: 5 `plan*.json`, `clip_12_storyboard.json`, `rclone/bisync-filters.txt.md5`, `deepdive-spec-issue-211-fresh-clone-smoke-test.md`, plus uncommitted Issue 213 files (`ddma/scratch/run_curator.py`, `ddma/tests/test_issue_213_hub_project_discovery.py`, `deepdive-spec-issue-213-ep253-missing-cutroom.md`).
  - **`mdIngest`**: `3f54471` (`Issue 212`), plus uncommitted Issue 213 mirrored files.
- **Screenshot reference**: checked last 3 files in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (latest synced file was `Screenshot 2026-12-11 111754.png`; 11:54 PST screenshot not yet synced to WSL OneDrive folder — not invented, not copied; no mock).

### 1. Root Cause
- `/compile-project-preview` in `ddma/scratch/run_curator.py` failed for hub-only episodes like `253` (missing local `projects/episode_253/project_info.json`), causing `playFFmpegPreview()` to fall back to `playBrowserClipAudio()` on a disconnected `AudioContext` (`activeWebAudioContext`).
- Because bottom-bar controls (`playBtn`, `stopBtn`, `rwBtn`, `ffBtn`, `playerSlider`) only controlled HTML5 `audioElement`, stop/±10s were dead during preview, `Pause` restarted/recompiled, and clicking bottom `||` started full episode audio simultaneously with `activeWebAudioContext`.

### 2. Fixes Applied (Mirrored byte-identical `deepDive` → `mdIngest`)
- **`ddma/curator.html`**:
  - Added dedicated **Clip Audio Preview Modal** (`#clipAudioModalOverlay` + separate `#clipPreviewAudioEl`): Play/Pause (resumes from exact position; caches compiled preview per `(projectId, clipIdx, segmentsFp)` so pause/resume/reopen never recompiles unless segments changed), Stop (`00:00`), `-10s`/`+10s`, scrub bar + time display, clickable segment markers/labels with live active highlight, `↻ Rebuild` button, MP3 download link, visible status & error banner, and modal-scoped keyboard shortcuts (`Space`, `ArrowLeft`/`ArrowRight` ±10s, `Escape`).
  - Kept the **bottom bar strictly for full episode audio** (`ensureFullEpisodeAudioSrc()` guarantees it never stays pointed at `preview_*.mp3`), with working Play/Pause, Stop, `-10s`, `+10s`, and scrub bar.
  - Enforced **mutual exclusion (zero double playback)**: opening/playing the Clip Audio modal calls `pauseFullEpisodeAudio()`; clicking bottom `playBtn` calls `pauseClipAudioModal()` and `stopWebAudioPreview()`; closing the modal calls `stopClipAudioModal()`.
- **`ddma/scratch/run_curator.py`** (`/compile-project-preview`): added read-only hub fallback (`_hub_project_info_readonly` + `_resolve_hub_audio_readonly`) so hub-only episodes like `253` compile clip previews cleanly on WSL.
- **`ddma/tests/test_issue_214_cutroom_audio_modal.py`** (mirrored to `mdIngest`): 5 tests including `node --check` JS syntax verification of `curator.html`, modal control presence, mutual exclusion & fingerprint reuse, keyboard routing, and `/compile-project-preview` hub fallback.

### 3. Verification
- **Live Follow-up Diagnosis & Fix (2026-12-11 — real Chrome E2E on `episode_253` Clip 2)**:
  - Found 3 concrete bugs behind "Audio click dead" + "bottom full audio stuck 0:00":
    1. `.export-modal-overlay` CSS sets `opacity: 0; pointer-events: none` unless `.active` is present; `openClipAudioModal()` set `style.display = 'flex'` without `classList.add('active')`, leaving the modal invisible/unclickable. Fixed in `openClipAudioModal()`, `closeClipAudioModal()`, and keyboard handler.
    2. `RangeHTTPRequestHandler` in `ddma/scratch/run_curator.py` had no `do_HEAD()` handler, so `selectProject()`'s `HEAD /get-project-audio?id=episode_253` returned `404` and stripped `audioElement.src`. Added `do_HEAD()` + `_resolve_project_audio_path()` returning `200`, `Content-type`, `Accept-Ranges: bytes`, and `Content-Length`.
    3. `ensureFullEpisodeAudioSrc()` checked `src.endsWith('curator.html')`, which missed `.../curator.html?project=episode_253` when `src` was empty. Fixed to check `!src.includes(expected)` and call `audioElement.load()`.
  - **Live Real-Chrome E2E Proof (`curator.html?project=episode_253`, headless Chrome CDP)**:
    - `HEAD /get-project-audio?id=episode_253` → `200` (`33288184` bytes, `Accept-Ranges: bytes`, `audio/mp4`).
    - Ep 253 full audio loaded (`duration=2731.48s` / `45:31`, `readyState=4`), bottom Play → playing (`⏸`), `+10s → 10.23s`, `-10s → 0.49s`, Stop → `0.00s`.
    - Clicking Clip 2 `Audio` while bottom played: modal opened immediately (`active=true`, `opacity=1`, `pointerEvents=auto`), bottom paused (`bottomPaused=true`), compiled & played (`duration=293.16s`, `currentTime=0.77s`, `status=Playing`, `compileCalls=1`).
    - Modal pause/resume: `0.77s` → `1.58s` with `compileCalls=1` (zero recompile); `+10s → 11.79s`, `-10s → 2.00s`; clicking bottom Play paused modal (`bottomPaused=false, modalPaused=true`); Stop & Close reset both cleanly (`active=false, display=none`).
    - **Console errors: 0**, **Page exceptions: 0**.
- **Unit tests**: 6/6 OK in both `deepDive` and `mdIngest` (12/12 total, including `node --check` JS syntax verification).
- **Fan-out & `verify_post_push.py` (bare `python3`)**: 5/5 PASS (`Test Python: /home/amj/github/deepDive/.venv/bin/python`, 155/155 pairs byte-identical, 39/42 suites green, 440 tests, 6 pre-existing named).
- **No commit/push executed** — awaiting user go.
