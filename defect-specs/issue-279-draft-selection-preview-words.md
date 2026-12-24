# Issue 279 — Draft selection preview misses words / tail bleed

## Evidence
- Screenshots 2026-12-24 14:29-14:31 PT Cutroom Ep253 P3: transcript ends "realities." green, next words "Clip 4..." unselected. Draft Audio2->Music4 selection 0.72s waveform sounds "clip 4", preview "no words — sound only".
- User: fix bug first, no hurry clip, already published two.

## Requirements
1. Selection preview shows transcript words overlapping selection incl guard/next-segment words, with times; never "no words" when voiced words overlap.
2. Trace mapping clip timeline -> episode transcript, transition scrub offset, precision bounds.
3. Tail bleed: mux ending at segment end must not include next clip announcement; guard word handling explicit.
4. Tests P3-like fixture realities/clip4, suites+smoke both, mirror, residue, Build Summary.
5. Manual P3 Draft selection shows clip/4, cut, Accept, tail clean.

## Out of scope
- Mosaic/Beats/Publish/social.

## Build Summary (2026-12-24, deepDive + mdIngest code mirror)

STATUS — COMPLETE (code, tests, live probes all green; manual P3 Draft
selection/cut/Accept + tail-clean check remain the user's Req 5).

ROOT CAUSE (verified live against 253-3): the clip's `caption_chunks`
end at "realities." (clip 161.96) while the compiled tail audio holds the
next announcement — and the Draft preview word source was exactly those
chunks, so any tail selection reported "no words - sound only" (Req 1).
The cut walk (`polish_end_for_phoneme_tail`) with no Whisper guard could
extend +0.30s into the next word's onset, baking the bleed into the mux
(Req 3). Live probe of the unfixed tree showed `tail_context:
unavailable` with 410 chunk-only words.

1. **Preview shows guard/next-segment words with times (Req 1).**
`draft_waveform.build_tail_context_words` anchors on the last captioned
word in the episode transcript, takes the following words (cap 20 / +6s),
and maps them to clip coordinates linearly past the anchor
(`clip = anchor_clip_end + (ep - anchor_ep_end)`), flagged origin guard
(first word, when it matches the precision guard_after) / tail. The
`/draft-waveform` payload appends them to `caption_words` with a
`tail_context` trace block (Req 2: anchor word + ep/clip ends, seg span,
guard word, transcript source, count). The client overlap code consumes
them unchanged — no curator.html change. Missing transcript/anchor keeps
the pre-279 words exactly (never a substitution, never a raise).
2. **Tail bleed guard (Req 3).** `whisper_precision` gained an explicit
transcript guard: `polish_end_for_phoneme_tail(..., next_word_start,
next_word_text)` treats the transcript next word as the walk's hard bound
when no Whisper guard exists (and the tighter of the two when both do),
naming the winner in the note. `precision_bounds_for_segment` picks the
first transcript word after the fresh end (`select_next_transcript_word`,
pure) and reports it as `transcript_guard`; `apply_precision_to_segments`
threads `following_words` through. Wired at `cut`, `/draft-accept`, and
the mux builder. `CACHE_VERSION` v4 → v5 auto-invalidates stale precision
caches AND stale -draft.mp4 caches (the Draft sig keys on it).
3. **Tests (Req 4).** New `test_issue_279_draft_selection_preview_words`
(11 tests): P3-like realities/clip4 fixture for select/map/trace, the
0.72s tail selection hitting "Clip", unavailable-path silence, the picker,
the polish clamp on synthetic bleed audio (guarded ≤ next−20ms <
unguarded), and wiring pins (following_words in cut/accept, tail_context
in the payload). Runs — deepDive ddma: 628 passed + 1 pre-existing 223
cp1252 env failure; mdIngest ddma: 625 passed + same single failure
(10 pre-existing asset skips). Smoke 17/17 PASS in both clones.
`check_fanout.py`: All pairs in sync.
4. **Live (this tree).** `/draft-waveform?id=episode_253&num=3` (read-only):
410 → 421 caption words, `tail available: True`, anchor "realities."
808.52 → 161.96, 11 tail words with ep+clip times. The probe also caught
a real bug pre-commit: `draft_waveform.py` lacked `import json`, so the
transcript loader crashed — fixed, re-mirrored, re-probed green.

DEVIATIONS / REMAINING: no Mosaic runs, no Publish, no plan/storyboard/
media writes; residue untouched in both clones (pre-existing plan.jsons,
episodes.jsons, storyboards, 253-5.mp4, vf_1.txt files). Note: with
transcript words present, a tail cut now stops before the next word where
v4 would have included its onset — that IS the Req-3 fix; recompile the
clip and the tail is clean. User's Req 5 (manual P3 selection/cut/Accept)
is next, in the app.
