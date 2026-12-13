# Issue 227 — Draft click opens no dialog after Issue 226

## Step 0 / standing
Pull deepDive + mdIngest, heads/residue, never stash/delete. Fix deepDive, mirror shared code/tests, spec/summary deepDive only, push/pull both, full smoke, verify 5/5. No Mosaic.

## Live failure
User restarted ingest server 2026-12-13 08:45 PST; DD_HUB_ROOT warning harmless saved hub wins. 08:48: Draft click opens no box at all, multiple tries. Likely 253-4 after 226.

## Diagnose
Reproduce exact clip/state. Check browser console, network /draft-status/start, server logs, cache sig v3, openingInFlight latch, stale job state, JS exception. One click must show stage progress then dialog, or visible error with Retry. Silent no-op forbidden. Click during running reattaches. Hard-refresh/cache-bust curator.html if stale JS.

## Verify
Cold, warm, edited, error paths; dialog opens once; full smoke; verify 5/5; residue explicit. Executor agy WSL.


---

## Build Summary

### Root Cause Reproduced Live (Episode 253, Clip 4 — `"Catalog Of Realities"`)
1. After Issue 226 bumped `whisper_precision.CACHE_VERSION = "v3-tail-rms-polish"`, `_draft_clip_sig()` did **not** include `CACHE_VERSION`, so the pre-Issue-226 `clips/253-4-draft.mp4` still reported `status: "ready", cache_valid: true` on `/draft-status`.
2. Clicking `📹 Draft` therefore bypassed async `/draft-start` (zero progress shown on button) and called `_draftOpenReadyDialog()` → `fetch('/draft-waveform?id=episode_253&num=4')`, which defaulted to `precision=true` on the server!
3. Because `v3-tail-rms-polish` had a cold cache miss on Clip 253-4's 159s of speech, `/draft-waveform` blocked synchronously running full Whisper `large-v3-turbo` (~60–90s) on the HTTP click thread while `draftStudioState.openingInFlight[4] = true` silently swallowed every subsequent click with zero visible feedback!
4. Measured live on `253-4` with `precision=false`: `/draft-waveform` returns HTTP 200 in `1.25s` (`transitions=4, caption_words=450`) and `/draft-transition-preview (full_clip=True)` in `0.95s` (`dur=175.015s, peaks=1200`).

### Fixes Implemented (`deepDive` + mirrored to `mdIngest`)
- **`ddma/scratch/run_curator.py`**:
  - Added `_precision_cache_version()` and included `precision_version` in both `_draft_clip_sig()` and `_precision_input_sig()` so any `whisper_precision.CACHE_VERSION` upgrade automatically invalidates stale pre-upgrade `.draft.sig` / `.precision.sig` caches and triggers a clean async Draft compile with live stage progress.
  - Changed `/draft-waveform` default from `precision=true` to `precision=false` (read-only viewing never synchronously runs Whisper on the HTTP request thread).
- **`ddma/curator.html`**:
  - `openDraftStudioModal()` shows immediate `⏳ Checking...` feedback on first click (silent no-op forbidden).
  - `_draftOpenReadyDialog()` explicitly passes `&precision=false`, shows `⏳ Opening...` on the button, notifies the state bar if clicked again while opening, wraps the fetch in a 25s `AbortController` timeout so `openingInFlight` can never latch permanently, and surfaces `⚠ Draft Err` + state-bar error on failure/timeout.
- **`ddma/tests/test_issue_227_draft_click_no_silent_noop.py`**:
  - Verifies `_draft_clip_sig` and `_precision_input_sig` invalidate on `CACHE_VERSION` bump, `/draft-waveform` defaults read-only (`precision=false`), and `curator.html` has immediate click feedback, `AbortController` timeout, and valid JS syntax.

### Verification
- Targeted unit tests (`test_issue_227` + `226` + `225` + `224`): **13/13 OK**.
- Full browser smoke harness (`python3 scripts/smoke_regression.py`): **PASS (17/17 checks, 0 console/page/HTTP>=400 errors)**.
- Fan-out parity (`scripts/check_fanout.py`): all pairs byte-identical across `deepDive` and `mdIngest`.
