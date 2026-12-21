# Issue 265 — Precision cut must not enter wordless audio; Draft excision must not silently partially apply; guard warnings visible

## Evidence (2026-12-21, clip 252-13 Reality check)
- Audio preview clean. Draft mux + finished Mosaic: stray "ina" between intro and "the forensic reality check". Mosaic does not edit audio; mux/compile introduced it.
- Screenshot original: Windows Screenshots 2026-12-21 ~09:10 PT, Draft Intro->Audio 1, selection 0.52s preview word "the", Removed -0.07s saved, Pending -0.52s. Reference only; never commit screenshot.
- Windows probe (Muse, 2026-12-21 09:32 PT, heads deepDive 0cd12aba / mdIngest 4198047, nothing pushed, no Mosaic triggered):
  - "ina" = source [2198.02,2198.38], 0.36s between transcript "14," ends 2198.02 and "the" starts 2198.38. Episode Whisper left it wordless; RMS 0.1449 vs surrounding 0.1277/0.1162 — untranscribed speech, tail of "fourteen" into "the".
  - Audio dialog Fast path use_precision=False (run_curator.py:4328), stored bound 2198.38, clean.
  - Draft/Mosaic precision path: cached seg0 precision fresh_start 2198.02, guard_before " 14" ends 2198.02, "no pre-gap: kept Whisper onset", cut_start 2198.02, delta_start -0.36, warning "selected onset touches guard word ' 14'". Fresh pass stretched "the" onset over wordless "ina"; polisher kept it.
  - Persisted excision [2198.38,2198.447] downstream of artifact; subtract yields [(2198.02,2198.38),(2198.447,...)] — "ina" survives, only "the" onset clipped. Draft built after excision proves it.
  - Side flag separate: plan mosaic_run_id None although 252-13 mosaic mp4 exists. Report only unless trivially same write path; do not scope-creep.
- Committed-code trace (Brownie, deepDive 0cd12ab): Draft timeline build_mux_timeline_and_waveforms defaults intro_duration_s=2.0; no production caller (/draft-waveform, /draft-accept, compile sig) passes it; packaging body starts 1.7s (intro 1.5 + 0.2 gap). map_clip_excision_to_segments maps only overlap with audio segments; selection clip ~[1.55,2.07] persists only 0.07s past assumed Audio 1 start 2.0 — exact screenshot arithmetic. Accept succeeds silently. Later transitions drift via silence_before/crossfade and precision-vs-stored bounds. Tests pass intro 1.7 explicitly, masking production.

## Root causes
1. Precision guard: fresh alignment may move cut_start into stretch episode pass left wordless when onset touches guard word.
2. Draft timeline offset: assumed intro 2.0 vs real 1.7; excision mapping drops unmapped portion silently.
3. Visibility: guard warning + delta_start only in logs/cache JSON, not Cutroom.

## Fix requirements
1. Precision: in precision_bounds_for_segment, when fresh onset touches guard word (no pre-gap) and episode pass left that stretch wordless, pin cut_start to stored bound; never move cut into episode-wordless audio. Symmetric end-bound rule if same mechanism exists; prove by test or state not applicable.
2. Draft timeline: pass real intro_offset (clip value, default 1.7) into every build_mux_timeline_and_waveforms production call; remove/require 2.0 default so omission fails loudly. Reconcile mux_cursor with compile timeline (silence_before, crossfade) and precision vs stored bounds, or map in one canonical timeline — builder states chosen mechanism in Build Summary.
3. No silent partial: map_clip_excision_to_segments reports unmapped/dropped portion; Draft Accept warns persistent+copyable (standing rule) or refuses when selection partially/wholly maps to nothing. Success message states selected vs persisted duration.
4. Visibility: surface precision guard warning + delta_start/delta_end persistently in Cutroom before compile, copyable, naming segment and seconds moved.
5. Repair path for 252-13: after fix, replacing excision with [2198.02,2198.38] or precision pin must yield Draft mux without "ina"; verify waveform/transcript around transition before any Mosaic rerun. Mosaic only on user command.
6. Regression tests through production caller path (no explicit intro arg): Intro->Audio1 boundary selection persists full selected duration; wordless-guard precision case pins stored bound; partial-map warning/refusal; warning visibility payload. Full smoke both repos, fanout mirror, residue report.
7. Build Summary appended to this spec before commit/push; spec/mocks deepDive only; mdIngest code-only mirror.

## Acceptance
- 252-13 Draft mux: intro -> "the forensic reality check", no "ina", verified by listening + transcript/waveform evidence.
- Selection 0.52s at Intro->Audio1 persists 0.52s or explicit persistent warning/refusal — never 0.07s silent success.
- Guard-touch precision case: cut_start = stored bound, warning visible in Cutroom with delta.
- Tests/smoke/mirror/residue reported; manual user verification next real clip.

## Out of scope
- Mosaic rerun (user command only), mosaic_run_id side flag (report only), intro track changes, transcript pane changes.

## His-call options
- A (recommended): all three fixes together — root + mapping + visibility.
- B: precision pin only — "ina" gone, silent partial excision remains.
- C: immediate excision replacement only, no code — clip fixed, next clip repeats.

## Amendment 2026-12-21 (before builder start): precision cache invalidation
- ddma/whisper_precision.py CACHE_VERSION "v3-tail-rms-polish"; precision_bounds_for_segment returns disk-cache hit early. 252-13 seg0 cached cut_start 2198.02 already on disk.
- Builder must bump CACHE_VERSION v3->v4 both repos OR apply pin to cache hits too; test seeding stale cached entry; Build Summary states which. Otherwise manual rerun hits stale cache and "ina" survives despite correct fresh-path code.

## Build Summary (Option A — all three fixes, 2026-12-21, one builder)

Root cause (proved on real audio, canonical source ddma/projects/episode_252/252.m4a — NOT the hub podcast_252.mp3, which is a different edit, xcorr 0.15): precision's fresh alignment put seg-cut at 2198.02, inside episode-left-wordless audio left by stretching from fresh onset 2197.58; stored bound 2198.38 is the transcript cut (Fast path, user-confirmed clean). RMS/spectral evidence on the source: speech energy 0.5–0.9s into the selection region, then the "ina" tail.

1. Precision pin (ddma/whisper_precision.py): when fresh onset touches the guard word (no pre-gap) AND fresh cut_start < stored bound AND the episode-left-wordless gap carries speech (wordless_gap_has_speech, RMS >= 0.03), pin cut_start to the stored bound and attach an explicit guard warning with delta_start (moved seconds). End-bound: symmetric pin not applicable — end branch keeps f_end exactly with extension only inside the guard, so no end pin exists (stated as comment + test). Cache: bumped CACHE_VERSION v3->v4 (both repos), AND a regression test seeds a stale v3 cached entry to prove the bump invalidates it.
2. Real intro offset (ddma/draft_waveform.py): PACKAGING_BODY_OFFSET_S=1.7 (packaging intro 1.5 + gap 0.2) replaces the assumed 2.0. _resolve_intro_duration_s(clip value else 1.7); _require_intro_duration_s raises loudly on None — omission fails, never assumes. Every production build_mux_timeline_and_waveforms caller passes real intro_offset; map/transition/caption helpers take intro default None + require. Mux-cursor vs compile timeline (silence_before/crossfade) deliberately untouched — mapping operates in one canonical mux timeline with precision-vs-stored reconciliation named in comments; crossfade nuance does not affect the audio mapping (verified: mapped [2198.38,2198.82] sits on identical mux cursor in both old/new timelines).
3. No silent partial + visibility: apply_clip_excision/segment-map helpers report selected/mapped/unmapped/refused per excision; accept path (ddma/scratch/run_curator.py, run_precision=True so mapping matches mux bounds, disk-cache-backed) refuses wholly-unmapped selections and persists partial ones with `note` on the entry + per-excision warnings in the response (selected_s/persisted_s). Cutroom (ddma/curator.html): #draftPrecisionGuard block renders warnings persistently + copyably (selectable text, copy button), shown on dialog open and in the accept toast; dialog stays open on warnings; state-bar message states persisted vs selected seconds. Repair path (no Mosaic): replacing the excision with [2198.02,2198.38] pinned (or the pin firing) maps selection [1.55,2.07] -> [2198.38,2198.82] = 0.437/0.52s with explicit pre-intro warning, never silent 0.07s. Live pin proved on the real 252.m4a (cut 2198.38 + guard warning); repair path verified through the production accept functions.
4. Fixture backfill forced by live publishes during the build (user published 252-12 and 253-1/-6 mid-job): GOLDEN_252 += clip 12, GOLDEN_253 = [1,2,3,4,6]; 263 exclusion test now uses the untracked local 252-13.mp4 (never staged); 264 detector expects 0-12 / [1,2,3,4,6]. src/253.md gained the published clip-6 carousel card (Option A hygiene, no deploy run). Open question: 253-6 is tracked but plan-unpublished; Option A says tracked = website set — user to confirm.

Verification numbers: new ddma/tests/test_issue_265_precision_guard_wordless.py 15/15 deepDive (synthetic-wav pin/bounds, intro resolution incl. no-arg production path, coverage/refusal, cache v3/v4, live-audio pin, wiring). deepDive: ingest 107 passed + 2 narrative pre-existing (stash-proven); ddma full 489 passed + 223 + H2-v5 (both stash-proven pre-existing); smoke 17/17. mdIngest: ingest 89 passed + 2 narrative; ddma 487 passed + same 2 (stash-proven this session); smoke 17/17. scripts/check_fanout.py: All pairs in sync. src/*.md skipped in mdIngest by test design (deepDive-only site content). No Mosaic triggered, no Publish, no deploy. Residue untouched: ddma/plan.json, docs/plan.json, episodes.json, meta.json, episode_252 plan+meta, storyboards/, episode_253/, ddma/clips/*.mp4 incl. untracked 252-13.mp4, mdIngest ddma/clips/, temp_title_2.png.
