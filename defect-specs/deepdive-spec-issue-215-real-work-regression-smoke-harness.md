# Spec — Issue 215 — Full real-work regression smoke harness (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append build summary before push. `mdIngest` is code-only (no spec/mock/screenshot files there).
2. Fan shared code/tests out byte-identical to both repos; verify with `scripts/verify_post_push.py`.
3. No commit/push without explicit user go.

## Why
Issue 214 unit tests passed (string assertions + `node --check`), yet live Cutroom had:
- Audio click completely dead (`.export-modal-overlay` invisible without `.active` class)
- Bottom full-episode audio stuck at `0:00` (`HEAD /get-project-audio` returned 404 + `ensureFullEpisodeAudioSrc()` URL check missed `?project=...`)

Static string tests alone cannot prove real browser UI, media playback, or cross-service behavior.

## Requirements
Build a repeatable, one-command browser-level regression smoke harness (`scripts/smoke_regression.py` + CDP browser driver) + report:
1. **Suite startup (`.venv`)**: start/verify all 4 servers using project `.venv` Python (`8088` Workspace/Ingest/Cockpit, `8000` Cutroom, `8001` Beats, `3000` Docs/mdbook), and cleanly shut down any servers started by the harness.
2. **Workspace (`8088`)**: verify hub root / lease status (`GET /api/workspace` / UI loads cleanly).
3. **Cockpit (`8088`)**: load Cockpit episode view cleanly with zero console/page errors.
4. **Cutroom (`8000`)**:
   - Hub-only `episode_253` listed and opened cleanly (no heal/write on view).
   - Clip `Audio` modal: open visibly (`opacity: 1`, `pointer-events: auto`, `.active`), compile/play audible preview, pause & resume from exact position without recompiling, `+10s`/`-10s` seek, Stop (`00:00`), Close.
   - Bottom full-episode bar: `HEAD 200`, full audio metadata loaded, play/pause, `+10s`/`-10s` seek, Stop (`00:00`).
   - Strict mutual exclusion: assert zero double playback (`modal` pauses `bottom`, `bottom` pauses `modal`).
   - Draft preview (`Draft` dialog/modal opens cleanly without starting any paid/destructive action).
   - Captions dialog opens cleanly and displays captions/count.
5. **Beats (`8001`)**: load episode (`253`) / clip list, clip preview state, design state, merge state (read-only view, zero heal/render).
6. **Docs (`3000`)**: HTTP 200 and renders cleanly in browser.
7. **Safety & invariants**:
   - Capture browser console errors, uncaught page exceptions, failed HTTP requests, and server logs.
   - Assert **no heal/write on view** and **repo residue unchanged** (git status snapshot before vs after).
   - Write-path smoke (if any) MUST use disposable temp hub/clip only; **NO Mosaic, publish, or transcription** without explicit user approval.
   - **One command**, clear **PASS/FAIL table**, automatic screenshots + logs saved to temp artifact directory on failure (created artifacts only; never committed, user screenshots never copied/committed).

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `40e4cf2e` (plus uncommitted Issues 213 & 214 files + untouched pre-existing residue).
  - **`mdIngest`**: `3f54471` (plus uncommitted mirrored Issues 213 & 214 files).

### 1. Files Created / Updated (Mirrored byte-identical `deepDive` → `mdIngest`)
- **`scripts/smoke_regression.py`**: One-command real-work browser-level regression smoke harness (`python3 scripts/smoke_regression.py`):
  - Resolves project `.venv` Python via shared `ddma/venv_python.py`.
  - Starts (or reuses) all 4 servers (`8088` Workspace/Cockpit, `8000` Cutroom, `8001` Beats, `3000` Docs/mdbook) and cleanly terminates any servers it started.
  - Verifies HTTP APIs: Workspace hub root & lease (`/api/workspace/agreement`), Cutroom hub-only episode listing & `HEAD /get-project-audio` (`200`, `Accept-Ranges: bytes`), Beats episode index/preview/design/merge state (`/api/beats/index?ep=253`).
  - Drives real headless Chrome via CDP (auto-detects WSL Windows Chrome/Edge via `node.exe`, native Linux Chrome/Chromium, or native Windows Chrome) across Workspace, Cockpit, Cutroom (hub-only `episode_253` open, bottom full-episode play/+10s/-10s/stop, Clip `253-2` Audio modal open/audible playback/pause+resume with `compileCalls=1`/±10s/reverse mutex/stop/close, Captions modal, Draft preview control), Beats Studio (`?ep=253`), and Docs (`:3000`).
  - Captures browser console errors, page exceptions, HTTP >= 400 errors, server logs, and automatic failure PNG screenshots in `/tmp/dd_smoke_artifacts/<timestamp>/` (never committed).
  - Runs disposable temp-hub write-path smoke (`tempfile.TemporaryDirectory()`, real `dd_hub` untouched; zero Mosaic/publish/transcription calls) and asserts `git status --porcelain` residue unchanged before vs after.
- **`scripts/check_fanout.py`**: Added `scripts/smoke_regression.py` to `PAIRS` for permanent byte-identical parity enforcement.
- **`ddma/tests/test_issue_215_smoke_regression.py`**: 4 fast unit tests (`node --check` on embedded `CDP_HARNESS_JS`, disposable write-path smoke, venv resolution, no-Mosaic/publish/transcription safety guard) — 8/8 OK across both repos.

### 2. Live Verification Results
- **`python3 scripts/smoke_regression.py`**: **OVERALL: PASS (16/16 checks passed, 0 failed)** in 1m28s (`0` console errors, `0` page exceptions, `0` HTTP >= 400 errors, repo residue unchanged).
- **`python3 scripts/verify_post_push.py`**: 5/5 PASS across both repos.
- **No commit/push executed** — awaiting user go.
