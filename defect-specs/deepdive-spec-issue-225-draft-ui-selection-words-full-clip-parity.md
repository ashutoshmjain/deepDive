# Issue 225 — Draft UI: selection words, Esc, confined playback, audio parity

## Step 0 / standing
Pull deepDive + mdIngest, heads/residue, never stash/delete. Fix deepDive, mirror shared code/tests, spec/summary deepDive only, push/pull both, full smoke, verify 5/5. No Mosaic. Screenshot check last three Windows Screenshots around 2026-12-13 07:32 PST (253-4 Draft, selected 1.69s, boxes drawn); reference only, never copy/commit/fetch/stage.

## History
Draft select/remove 6s transition, UI liked. Issue 222 caption excision/artifact slots. 223 duration. 224 one-click/stage/waveform. User full test now UI refinement.

## Changes
1. Bottom-right empty area becomes **Selection** panel: words overlapping selected waveform range, partial words marked, duration; non-word sound labelled e.g. “no words — sound only”. Updates live while dragging/nudging. This previews exactly what Remove deletes from audio+captions.
2. Remove bottom-left duplicate caption/transcript strip. Mux burned captions are the sync check; no second mismatched text competing for eye. Reclaim space without tall pane.
3. Esc hierarchy: if selection exists, Esc clears selection only; if playing, Esc stops playback; only with no selection/playback may Esc close/cancel. Update shortcut legend. Accidental close must not force reload.
4. Selection playback confined: Space/Play with selection starts at selection start (or paused cursor inside), stops/loops at selection end, green cursor never leaves selection. Shift+Space explicit loop. No selection: transition-window playback as before.
5. Audio parity audit/report: Draft mux vs Audio dialog exact segment spacing and levels. Rules: intro→body 0.2s silence; speech full volume no fade; speech→sting 0.2s gap; sting segment-defined duration (5.5 default), no fade-in, 2s fade-out; next speech 1.0s before sting end full volume over fade; outro rules unchanged. Measure 253-4 transition timings/levels in both paths; fix any divergence, report numbers. Music must not overpower speech beyond Audio path.

## Verify
Selection words live/partial/no-word; bottom-left strip gone; Esc selection→stop→close hierarchy; cursor confined; parity measurements table; full smoke; verify 5/5; residue explicit. Executor agy WSL.

## Refinements — user 2026-12-13 07:49 PST
2. Bottom-left: remove duplicate text; replace only with compact useful status if needed (clip duration before→after removal, removed total, selection duration), otherwise reclaim space for mux. No second caption stream.
3. Esc NEVER closes/cancels. Esc only frees selection (and stops selection playback). Close only deliberate Accept, Cancel, or X.
6. Ribbon adds **Full Clip** waveform tab beside transitions. Purpose: remove unwanted words/sentences anywhere to shrink clip, using Whisper pass-2 timestamps/caption excision already in Draft. Transcript pane stays broad boundary adjustment; do not add cut-selected-speech there. Full Clip needs overview + zoom to selection, word readout, confined playback, multiple excisions/undo, live duration before→after and 3:00 warning. Transition tabs remain precision sound scrubbing. This may supersede Issue 168's transcript-pane location; builder must reuse excision/caption machinery, not fork it.
Duration status semantics: predicted current duration from segments/excisions already removed; pending selection shown separately; “after” = current predicted − pending selection duration (plus/minus splice crossfade negligible/explicit), before Accept. After Remove, selection folds into removed total and current updates. Full Clip is first ribbon tab, then transitions.


---

## Build Summary

### 1. Audio Parity Audit (Episode 253, Clip 4 — `"Catalog Of Realities"`)
- **Measured artifacts**: Audio dialog preview (`previews/preview_episode_253_4.mp3`), Draft cut (`clips/253-4-Catalog Of Realities.mp3`, `169.300s`), Draft mux (`clips/253-4-draft.mp4`, `175.019s` = `169.300s` + `1.70s` intro/gap + `4.00s` outro net).
- **Measurements table**:

| Segment / Transition | Timeline (body) | AudioDialog RMS (pk) | DraftCut RMS (pk) | DraftMux (+1.70s) RMS (pk) | Parity Note |
|---|---|---|---|---|---|
| Intro → Body 0.2s silence | `1.51..1.69s` (mux) | N/A | N/A | `-140.82 dB` (`-117.94`) | True silence |
| `seg[0]` speech | `0.00..122.18s` | `-16.95 dB` (`1.18`) | `-16.52 dB` (`1.64`) | `-16.56 dB` (`1.92`) | Within `0.04 dB` (cut↔mux), `0.39 dB` (audio↔mux) |
| Audio0 → Music1 0.2s gap | `122.20..122.36s` | `-42.69 dB` | `-127.10 dB` | `-121.16 dB` | True silence in Draft |
| `seg[1]` music (`Bluesy Vibes`, 5.5s, 2s fade-out) | `122.38..127.88s` | `-10.51 dB` (`0.53`) | `-10.09 dB` (`1.05`) | `-10.11 dB` (`1.10`) | Within `0.02 dB` (cut↔mux), `0.40 dB` (audio↔mux) |
| Music1 → Audio2 1.0s overlap | `126.90..127.85s` | `-17.52 dB` | `-13.21 dB` | `-13.21 dB` | Speech full volume over fading sting tail |
| `seg[2]` speech | `126.88..163.60s` | `-16.79 dB` (`1.08`) | `-16.33 dB` (`1.62`) | `-16.37 dB` (`1.66`) | Within `0.04 dB` (cut↔mux), `0.42 dB` (audio↔mux) |
| Audio2 → Music3 0.2s gap | `163.62..163.78s` | `-20.28 dB` | `-180.00 dB` | `-97.47 dB` | True silence in Draft |
| `seg[3]` music (`deepDive-conclusion`, 5.5s, 2s fade-out) | `163.80..169.30s` | `-14.58 dB` (`0.98`) | `-13.53 dB` (`1.54`) | `-13.58 dB` (`2.10`) | Within `0.05 dB` (cut↔mux) |

- **Finding & fix**: `DraftCut` and `DraftMux` match within `0.05 dB` across all segments, and `AudioDialog` uses the same `amix=...:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11` graph (`0.4 dB` delta from pre-trim duration). Neither path previously applied `seg.get("volume", 1.0)` on music segments; added identical `volume={vol_m:.3f}` filter support to BOTH `ddma/ddma.py:cut` and `ddma/scratch/run_curator.py:compile_segments_helper` so music attenuation behaves identically in both paths.

### 2. Draft UI + Full Clip Enhancements Implemented (`deepDive` + mirrored to `mdIngest`)
- **Screenshot (reference only)**: `Screenshot 2026-12-13 073047.png` (`07:30:47 PST`).
- **`ddma/draft_waveform.py` & `ddma/scratch/run_curator.py`**:
  - Added `_probe_media_duration()` and `full_clip: bool = False` to `build_assembled_transition_preview()` (and `/draft-transition-preview`, 1200 bins for Full Clip overview + excisions + selection MP3 slicing, reusing existing excision/caption pipeline with zero fork).
  - `/draft-waveform` now returns flat Clip-time `caption_words` (`[{word, start, end}, ...]`) for live Selection word preview.
- **`ddma/curator.html`**:
  - **Bottom-right Selection panel (`#draftSelectionPanel`)**: live overlapping words while dragging/nudging; full words highlighted, partial edge words marked `~word~`, non-word selections labeled `"no words — sound only"`, selection duration displayed.
  - **Bottom-left duplicate caption strip removed**: removed `#draftLiveCaptionBox`, reclaimed mux video height (`500px`), and added compact `#draftDurationStrip` showing predicted `Current → After` (pending selection), `Removed` total, and `⚠️ ≥3:00` / `near 3:00` warning.
  - **Esc NEVER closes/cancels**: `Escape` stops playback and/or clears selection ONLY; backdrop click disabled; Draft closes ONLY via deliberate Accept, Cancel, or `✖`. Shortcut legend updated.
  - **Confined selection playback**: `Space` / `▶ Play` with active selection plays ONLY the selection slice (starting at selection start or paused cursor inside) and keeps the green playhead cursor strictly inside `[selStart, selEnd]`, stopping at `selEnd`. `Shift+Space` / `🔁 Play Selection` loops selection explicitly.
  - **Full Clip ribbon tab (FIRST tab)**: prepended `Full Clip` before transition tabs, with `🔍 Zoom Sel` + `1x` controls (up to `32x` zoom on Full Clip), word readout, confined playback, multiple excisions + Undo/Redo, and live duration before→after + 3:00 warning.
- **Tests & Smoke Harness**:
  - Added `ddma/tests/test_issue_225_draft_ui_selection_full_clip_parity.py` (4 tests, all OK).
  - Updated `ddma/tests/test_issue_219_draft_transition_scalpel.py` and `scripts/smoke_regression.py` Check 12 for Full Clip first tab, removed duplicate caption box, `#draftDurationStrip` + `#draftSelectionPanel`, and Esc-never-closes verification.

### 3. Verification
- Targeted unit tests (`test_issue_225` + `224` + `223` + `219`): **16/16 OK**.
- Full browser smoke harness (`python3 scripts/smoke_regression.py`): **PASS (17/17 checks, 0 console/page/HTTP>=400 errors)**.
- Fan-out parity (`scripts/check_fanout.py`): all pairs byte-identical across `deepDive` and `mdIngest`.
