# Issue 282 — Beats merge cuts last word realities

## Evidence
- User 2026-12-25: Draft worked, Mosaic exact "realities", Beats processed/published 253-3 vertical commit 221035d, last word "realt" cut half.
- Issues 279/280 fixed Draft preview/guard/excision; Beats path regresses/truncates.

## Requirements
1. Root-cause trace durations: Cutroom Mosaic file, hub plan, Beats segment/vertical, audio stream end, TOC/stage duration, merge ffmpeg trim/pad.
2. Beats must preserve full Mosaic audio tail; no trim to Manim/TOC duration shorter than audio.
3. Regression test tail word/duration, suites+smoke both, mirror, residue, Build Summary.
4. Manual re-run 253-3 realities full both formats before publish.

## Out of scope
- Social repost decision, Patch/Publish click builder.

## Build Summary (282 implementation, 2026-12-25)
- Req 1 trace (253-3 "4D Bracket"): Mosaic run 167.2s = plan audio_duration
  167.2 = infographic 167.2 (full tail intact). Beats segment + vertical
  160.61s; vertical-toc 160.7s. Delta 6.59s = Issue 195 trailing-sting strip
  (status strip, sting_start 161.7, last speech 160.26, cut 160.61). Caption
  "realities." ends 161.96 clip = 160.26 run. No trim to Manim/TOC duration
  exists (single seg_target governs panes + audio in both formats — verified
  in merge_clip_segment/merge_clip_vertical; vertical TOC is rendered AT
  seg_target). The two plan excisions ([809.179,810.8] etc., persisted
  01:55Z pre-280) sit past the clip end and are NOT applied at Beats merge
  (merge uses the run directly) — not the cut mechanism, noted for cleanup.
- Root cause (empirical, run-audio RMS envelope): caption word end 160.26
  predates the acoustic word end by ~0.8s — strong frication still present
  at 160.6, decay audible to ~161.1, true valley ~161.6, sting from ~161.9.
  Cutting at caption end + 0.35s (160.61) landed mid-sibilant -> "realt".
  Whisper marks the last voiced frame; the 0.35s tail never covered the
  sibilant + decay on this clip.
- Req 2 fix: `detect_trailing_sting_trim` now probes the run audio
  (`_acoustic_speech_tail_end`: decode [cap-0.2, min(sting, cap+8)] mono
  16k, last above-floor 20ms RMS frame + 0.25s valley guard, stdlib only)
  and extends the longform end to the acoustic tail — only ever later,
  never past sting_start; probe failure keeps the caption fallback (merge
  never fails because of this). run_path threaded at both merge sites
  (segment + vertical); read/fingerprint paths already passed it. Detail
  string records the acoustic tail (traceability). On the evidence:
  longform_end 160.61 -> 161.29, trim 5.91s, sting fully removed.
  `_strip_fp_key` carries longform_end, so new ends auto-invalidate cached
  segments (no sidecar bump needed).
- Req 3 tests: new test_issue_282 (5/5 both clones, synthetic speech-decay-
  sting wavs, no hub): acoustic extends past sibilant but caps at sting
  start; caption fallback exact without run; extension only moves later;
  missing file falls back. Suites: deepDive ddma 657 pass + 1 pre-existing
  223 node/charmap failure; mdIngest ddma 653 pass + same 223; ingest same
  2 pre-existing narrative-streamline failures both clones (untouched
  files); smoke 17/17 both clones; fanout all pairs in sync.
- Req 4 manual re-run of 253-3 (both formats) stays with the user — the next
  app merge picks up longform_end 161.29 automatically via the fingerprint.
  Commits: deepDive (code+tests+spec) / mdIngest (code+tests mirror, spec
  stays deepDive-only). Residue untouched. No Mosaic runs, no Publish, no
  plan/storyboard/media writes.
