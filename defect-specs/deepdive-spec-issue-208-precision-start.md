# Issue 208 — Acoustic segment start must not include prior words

Standing: pull both/report residue; spec deepDive only; summary before push; push/pull all; no screenshot/mock.
Repro: 252-4 selected/caption start “When we train models using live user feedback”; rendered audio starts “It is when…” (~1.7s after intro). Deterministic selection/captions correct; old timestamps/acoustic logic included prior words.
Verify before editing: audit current Draft/mux bounds, Whisper integration, stored vs rendered start; reproduce 252-4 timestamps.
Fix: Whisper precision alignment at locked-clip Draft/mux preparation determines exact selected-word bounds; mhWaveEdit C→Python closest-silence/zero-crossing only polishes cut inside inter-word gap. Acoustic resolver retired. Shared bounds preview/Draft/Mosaic/captions; preserve speech/music flow, not Issue 205 acoustic word-end authority.
Verify: 252-4 starts cleanly “When…”, no “It is”; onset not clipped; regression adjacent/first segments; tests/fan-out/push/pull/residue.
Evidence screenshot 2026-12-11 ~07:29 PST: transcript shows separate sentence “It is.” immediately before highlighted selected “When…”; Hook Audio Segment text starts “When…”. Screenshot reference only—check last three Windows Screenshots, do not copy/commit.

## Precision-clipping principle (user 2026-12-11)
Cutroom aspires to precision clipping. Selected transcript words are authority: rendered speech must contain exactly selected words—no prior/next words, no clipped selected phonemes. User approved/published 252-4 despite defect; fix is for future clips, do not rerun/republish 252-4.
Diagnosis: compare stored segment start, old transcript timestamp, fresh Whisper aligned timestamp; log deltas and guard words.

## Revised direction — Whisper re-alignment at Draft/Mosaic mux (user 2026-12-11)
Acoustic resolver approach is backwards. Whisper may drift over long episode audio, but at clip lock / Draft button work—the mux that goes to Mosaic when Mosaic triggered—rerun powerful Whisper only on mux video to obtain precise word timestamps. Compare/sequence-align new transcript against selected captions (authority), then adjust audio-track segment timestamps/boundaries to exact selected first/last words. Do not rerun full episode; do not change selected words/captions silently. If alignment ambiguous/mismatch, warn visibly and preserve deterministic selection. Acoustic silence/zero-crossing may only polish cut inside Whisper-derived inter-word gap, never override word identity/boundary. Verify 252-4-style case would exclude “It is” and start “When” without clipping onset; future clips only.

## Terminology (user 2026-12-11)
- **Mux video**: audio segment + music segment (typically Bluesy or Howling sting) + audio segment + music sting (typically Deep Dive Conclusions sting).
- **Clip**: mux video + intro card + outro card.
Use these exact terms in code/UI/logs/spec; do not call mux video “short segment context.” Whisper rerun scope is speech audio segments within mux video preparation.
Exact order: Intro card → audio segment → music segment (Bluesy/Howling) → audio segment → music sting (Deep Dive Conclusions) → Outro card. Mux video is middle four; Clip is all six.

## Terminology and order — authoritative for Muse Code
1. Intro card
2. Audio segment
3. Music segment (typically Bluesy or Howling sting)
4. Audio segment
5. Music sting (typically Deep Dive Conclusions)
6. Outro card
Items 2–5 = **mux video**. Items 1–6 = **Clip**. Never interchange mux video and Clip.

## Whisper precision alignment
At locked-clip Draft preparation / mux-video creation for Mosaic:
- For each speech audio segment in mux video, extract source-audio context with bounded padding around stored bounds; exclude music/intro/outro from transcription.
- Rerun local Whisper word timestamps on that short source context.
- Sequence-align fresh words to selected caption/transcript words, which remain authority for word identity/order.
- Derive exact source start/end from aligned first/last selected words; adjust audio segment bounds before muxing.
- Rebuild mux timeline/gaps/sting overlaps from adjusted bounds; captions use aligned timings.
- Cache by source segment bounds/audio hash + model/settings; async progress percentage on Draft/Mosaic initiating button; visible mismatch/failure, no silent fallback.
- Log old stored bounds, Whisper-aligned bounds, delta, alignment confidence/mismatches.

## Acoustic resolver decision
Retire acoustic resolver as word-boundary authority. Whisper alignment decides which words are included and their timestamps. Keep only a narrowly scoped boundary polisher: RMS silence valley + zero-crossing snap strictly inside gap between adjacent Whisper-aligned words. It must never cross a word, add/remove words, or override Whisper bounds. Phase safely: first log Whisper vs acoustic decisions on real clips; once Whisper path verified, remove/disable acoustic word-start/word-end decision paths and rename remaining helper to reflect polishing only.
Decision confirmed 2026-12-11: retire acoustic resolver; use mhWaveEdit-style nearest zero-crossing only to polish Whisper-derived timestamps, constrained to inter-word silence gap so it cannot add/remove/clip words.

## Precision-cut comparison algorithm
For each mux speech segment: old transcript selection gives authoritative word sequence and approximate source bounds. Extract padded source context, rerun Whisper, normalize tokens, sequence-align fresh words to selected words. Fresh aligned first selected word start and last selected word end replace approximate bounds; delta = fresh bound - old mapped bound. Previous/next unselected fresh words are hard guards. Snap start/end to nearest zero crossing inside silence gap between guard word and selected word. Rebuild mux timeline and caption timings from adjusted bounds. Example 252-4 mux-relative: old start maps 00:00.20 where fresh Whisper hears unselected “It is”; fresh selected “When” starts 00:00.82, delta +0.62s; cut in 00:00.60–00:00.82 silence at nearest zero crossing, excluding “It is” without clipping “When.” Ambiguous alignment/missing first/last word = visible failure, no silent acoustic fallback.

## Worked example — 252-4 mux video only
Timestamps relative to mux start; boundaries marked ~ are inferred from rendered clip/screenshot and must be verified in code/data:
1. 00:00.00–00:00.20 silence
2. 00:00.20–~01:34.00 Audio segment 1: 00:00.20 “It is.” (unselected), 00:00.82 “When we train models…” (selected start)
3. ~01:34.20–~01:39.20 Mid music sting
4. ~01:38.20–02:14.52 Audio segment 2 (starts 1s before sting ends)
5. 02:14.72–~02:20.20 Deep Dive Conclusions sting
Mux duration ~02:20.20. Intro/outro cards are outside mux; all six parts form Clip.

Precision comparison: old transcript selection authoritative words/approximate bounds. Extract padded source audio for each mux speech segment, rerun Whisper, normalize and sequence-align fresh words to selected words. Fresh guard words before/after selection and aligned first/last selected words determine precision bounds. Example old mapped start 00:00.20 actually hears “It”; fresh selected “When” starts 00:00.82, correction +0.62s. Same at segment end. Rebuild mux/captions from corrected bounds; ambiguous alignment fails visibly.

**mhWaveEdit logic, converted from C to Python:** after Whisper precision bounds are determined, find closest silence / nearest zero-crossing inside inter-word silence gap (example ~00:00.60–00:00.82 between “is” and “When”) and cut there. This Python mhWaveEdit-style step only polishes cut; it must never decide words, cross guard/selected words, add/remove words, or override Whisper bounds. Acoustic resolver retired.

## Build summary

### Audit (before any edit) — mechanism reproduced, then fixed
- 252-4 hook stored start: 861.18 = old-Whisper "When" onset = "is." end
  (projects/episode_252/transcription.json: `It` 860.66-860.94,
  `is.` 860.94-861.18, `When` 861.18-861.52 — back-to-back, zero gap).
  Segment text starts "When…" (selected words correct), clip locked,
  transcript highlighting correct — deterministic layer all correct.
- `cut` applied Issue 87 back-off via `resolve_acoustic_word_start`
  (walk back through active speech, no word identity): stored 861.18 →
  cut 860.83, inside "It" (860.66-860.94). Rendered Mosaic audio starts
  "It is when…". Reproduced in-process with the real 252.m4a.
- Draft/preview were already correct (ends-only resolution; preview
  polls from stored start): Draft=D preview=preview, Mosaic diverged —
  the exact Draft-vs-Mosaic-source split the issue names.
- Whisper integration: `ddma.py transcribe` = faster-whisper
  (default large-v3-turbo); `projects/<id>/transcription.json` feeds the
  remix quote-snapper. large-v3-turbo is cached locally — production
  model available with no download. Tiny-model smoke test on a 10s 252
  slice: loads 3.1s, transcribes 0.8s, aligns past guard words.
- Terminology: code never said "short segment context"; new code/logs
  use mux video (items 2-5) vs Clip (items 1-6) exactly as specified.
  `mux-clip` probes cut-audio duration, so precision bounds flow to video
  automatically; cut/Draft timelines derive fully from s_start/s_end.

### Fix (new file ddma/whisper_precision.py + render-path wiring)
- Precision engine: bounded source-context extract (3s pre/2s post pads,
  speech-only) → local faster-whisper word timestamps (large-v3-turbo
  default, lazy cached) → normalize (same convention as
  snap_quote_to_words) → sequence align (exact contiguous first; DP
  fallback with >=0.85 identity + first/last-matched gate) → guards are
  adjacent fresh words → cut = nearest zero-cross strictly inside the
  inter-word gap (preferred bound kept when nothing moves). Ambiguous =
  LookupError (visible failure, stored bounds kept, loud warning).
  Disk cache in tempdir keyed by audio mtime/size + bounds + model +
  text hash + CACHE_VERSION; in-memory model cache; per-stage progress
  registry.
- `cut` (mux-video speech for Mosaic): precision on every audio segment
  with text; deterministic clamp to next source start; no-text segments
  keep stored + warn; overlap branch reduced to deterministic clamp
  (acoustic valley call removed); plain-cut path drops back-off (stored
  + log). Removed the Issue-87 block, the 205-extension block, and the
  dead prev_clip_end anchor. Overlap safety retained without acoustic.
- Draft (`compile_segments_helper`, +`texts` param; endpoint builds the
  text map from the plan clip and reports a precision note in the
  response): same authority; timeline/gaps/crossfades rebuild from
  adjusted bounds by construction.
- Preview endpoint (+GET): precision with cache; returns precision_start
  + precision_end (+legacy resolved_end) + delta/confidence; page plays
  from precision_start to precision_end (cached per range).
- Mosaic pipeline: "precision-aligning word bounds" job state before cut
  + precision lines echoed from cut stdout on success (existing channel).
- Retirement: render paths (cut/Draft/preview) no longer call any
  acoustic decision function; acoustic_bounds keeps them SOLELY for
  ingest-time plan building (documented in module docstring + summary;
  205 tests untouched and green). Ingest-time callers out of scope.
- Found and fixed during verify: copy loop died on music segments
  (`start=None`), leaving later segments un-adjusted — now None-safe.

### Verify (real clips, large-v3-turbo unless noted)
- 252-4 hook: stored 861.18 → whisper 861.300 → cut 861.300 (gap to
  guard "is." too tight for pre-roll; onset intact per render proof).
  Guard "is." before, "Think" after, conf 1.0 exact. Body: stored
  955.38 → whisper 955.320, guard "interesting.", conf 0.991 DP. ~123s
  for both (explicit action + progress + cache; repeat = instant).
- Render proof: precision-cut hook slice transcribes (large) "When we
  train models using live user feedback…" from 0.00 — no "It is".
  Draft end-to-end (local preview mp3 only, no hub write, no 252-4
  rerun): hook starts "When" at 0.00 (large transcription; tiny garbles
  mixed audio — documented), cross-correlation Draft-0s = source 861.24.
- Regression 252-2 end ("flaws"): fresh whisper 470.460 = stored end;
  guard "A" touches (zero gap) → kept Whisper end + visible warning.
  RMS tiebreak: speech ends ~470.5, silence 470.6-470.8, next word 470.9
  — fresh boundary correct, full "machine?" kept, no 205 tail by design.
- Endpoint live (throwaway rig): 252-4 → precision 861.3/955.099 +
  delta/confidence; 252-2 → 392.37/470.46 + guard warning; no-clip
  range-match + bad-clip refusal shapes preserved. Cache: repeat call
  0.0s tagged cached; CACHE_VERSION invalidates pre-sharpen entries.
- Tests: new test_issue_208 (13 passed:normalize/align/guards/failure
  modes/polish constraints/cache/tiny integration). Full deepDive: 370
  passed / 9 failed = the exact 205-207 baseline set (7 pre-existing +
  2 proven environmental). mdIngest: 371 passed / 8 failed (same minus
  the disk-state manims one). No new failures. Fanout: all 208 pairs in
  sync; only the pre-existing ignored-scratch FAIL remains.
- 252-4 itself NOT rerun/republished (user instruction); fix is for
  future clips. No Mosaic runs (read-only probes + local Draft only).
  Residue untouched (dirty plans/storyboards, 252 binaries, untracked
  helpers, episodes 252/253 dirs).
- Timing: large-v3-turbo ~50-125s per clip-side on this CPU for ~80-95s
  speech + pads; acceptable for explicit Draft/Mosaic actions with the
  progress channel + cache; noted, not optimized in this job.
