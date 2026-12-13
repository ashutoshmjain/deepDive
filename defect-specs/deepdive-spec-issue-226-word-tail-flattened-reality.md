# Issue 226 — Word tail flattened (“reality” → “reali”)

## Step 0 / standing
Pull deepDive + mdIngest, heads/residue, never stash/delete. Fix deepDive, mirror shared code/tests, spec/summary deepDive only, push/pull both, full smoke, verify 5/5. No Mosaic. Screenshot check last three Windows Screenshots around 2026-12-13 08:21 PST (253-4 Draft Audio2→Music4, selection reality 0.67s); reference only, never copy/commit/fetch/stage.

## Finding
Selection preview “reality.” Waveform selected speech then long flat tail; user hears “reali”, ty flattened/missing. Asks if acoustic resolver absence.

## Diagnose first, numbers
For 253-4 last speech word reality:
1. Source audio waveform/RMS/spectrogram around word; is ty present in source, at what timestamps/level?
2. Stored segment end, Whisper pass-2 word start/end, precision cut bound, Draft mux bound.
3. Any fade, loudnorm, crossfade, excision splice, sting overlap affecting tail.
4. Compare Audio dialog, Draft mux, source.
Do not resurrect acoustic resolver as word authority. Whisper decides word identity; acoustic energy may only polish/extend inside guard gap if evidence shows Whisper end cuts phoneme tail.

## Fix invariants
- Selected last word fully audible, including low-energy final phoneme, before 0.2s gap/sting.
- No prior/next guard word leakage.
- Speech no fade; music rules unchanged.
- Bound provenance visible/logged: stored, Whisper, final cut, reason.
- Regression fixture with low-energy final phoneme; waveform/RMS assertion, not captions alone.

## Verify
253-4 reality tail audible/measurable; adjacent transitions unaffected; full smoke; verify 5/5; residue explicit. Executor agy WSL.
User 2026-12-13: always-on within Whisper precision/Draft path (cheap local RMS/energy scan only at speech boundaries — milliseconds, not full resolver). Fast Audio remains fast.


---

## Build Summary

### 1. Hard-Number Diagnosis (Episode 253, Clip 4 — `"reality."` at end of `seg[2]`)
- **Screenshot (reference only)**: `Screenshot 2026-12-13 081744.png` (`2026-12-13 08:17:44 PST`).
- **Source audio (`/home/amj/gdrive/dd_hub/inputs/253/253.m4a`) 25ms RMS dB profile**:
  - `1011.140..1011.575s`: `"re-a-li-"` (`-24.4` to `-30.3 dB`)
  - `1011.575..1011.600s`: `/t/` oral stop closure dip (`-45.7 dB`)
  - `1011.600..1011.675s`: **`"-ty"` release burst + vowel** (`-33.0 dB` → `-33.9 dB` → `-42.6 dB` → `-47.3 dB`) — 100% present in source!
  - `1011.700..1012.225s`: `525ms` clean silence gap (`-45.2` to `-63.7 dB`)
  - `1012.225s`: guard word `"Now"` starts (`-24.4 dB` → `-14.0 dB`)
- **Stored vs Whisper vs DraftCut**:
  - `transcription.json` / stored `seg[2].end`: `1011.600s` (lands on the `/t/` stop-closure dip, *before* `"-ty"`).
  - `clips/253-4-Catalog Of Realities.mp3`: cut at `163.600s` (= stored `1011.600s`), dropping straight to `-71.9 dB` / `-180.0 dB` (`-ty` completely missing!).
- **Two root causes**:
  1. In `run_curator.py:_start_async_draft_compile`, passing `--skip-precision` to `ddma.py cut` when `.precision.sig` matched bypassed `whisper_precision.apply_precision_to_segments()` completely, reverting Draft cuts to raw stored bounds (`1011.600s`) instead of reusing cached precision bounds (`<50ms` disk cache hit).
  2. In `whisper_precision.py`, `polish_in_gap()` only snapped to a zero-crossing near the gap midpoint and did not explicitly scan post-word RMS energy across a plosive stop-closure + low-energy final phoneme tail (`-ty`, `-s`, `-t`, `-d`, `-k`) inside the guard gap.

### 2. Fixes Implemented (`deepDive` + mirrored to `mdIngest`)
- **`ddma/whisper_precision.py`**:
  - Added `polish_end_for_phoneme_tail(audio_path, whisper_end, guard_after_start, max_extend_s=0.30, guard_margin_s=0.020)`: always-on inside the Whisper precision/Draft path (Fast Audio untouched). Scans 10ms-hop RMS dB strictly inside `[whisper_end .. min(guard_after_start - 0.020, whisper_end + 0.30)]`, tolerates a `<=50ms` plosive stop-closure dip, extends past low-energy trailing phonemes above adaptive `tail_db`, adds `30ms` release breathing room + zero-crossing snap, and **never** crosses into `guard_after_start`.
  - Bumped `CACHE_VERSION = "v3-tail-rms-polish"` and included `end_note` provenance in precision report logs.
  - Verified on real `253.m4a`: `whisper_end=1011.600s -> cut_end=1011.705s (+0.105s, ref=-26.4dB, floor=-52.5dB, thr=-44.5dB)`, fully covering `"-ty"` (`1011.600..1011.675s`) and stopping `520ms` before guard `"Now"` (`1012.225s`).
- **`ddma/scratch/run_curator.py`**:
  - Removed `--skip-precision` from `ddma.py cut` in `_start_async_draft_compile` so `ddma.py cut` always applies cached `whisper_precision` bounds (`<50ms` cache hit, zero redundant Whisper run) instead of reverting to raw stored bounds.
- **`ddma/tests/test_issue_226_word_tail_rms_polish.py`**:
  - 3 tests including a synthetic low-energy final phoneme WAV fixture (`-22 dB` stem + 25ms stop closure + `-36 dB` `-ty` tail + `-18 dB` guard word) with waveform/RMS assertions, tight-guard non-leakage assertion, and Draft `ddma.py cut` guard.

### 3. Verification
- Targeted unit tests (`test_issue_226` + `208` + `224`): **19/19 OK** (1 pre-existing skip).
- Full browser smoke harness (`python3 scripts/smoke_regression.py`): **PASS (17/17 checks, 0 console/page/HTTP>=400 errors)**.
- Fan-out parity (`scripts/check_fanout.py`): all pairs byte-identical across `deepDive` and `mdIngest`.
