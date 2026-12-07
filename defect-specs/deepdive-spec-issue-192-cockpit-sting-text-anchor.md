# Issue 192 — Cockpit sting insertion by text anchor, not manual timestamp
Standing: pull both first, report residue; save spec deepDive defect-specs, summary before push; copy mock issue-192-cockpit-sting-timestamp-prompt.png to defect-specs/mocks. Screenshot original: check last three in C:\Users\ashut\OneDrive\Pictures\Screenshots (~2026-12-06 19:11 PST, Ep253 prompt 30.0, highlighted Clip).
History: read Issues 176,179-191 specs/summaries. Hub-first, vault settings, footer rule, progress %, no auto Mosaic/transcription/publish.
Finding: Add Sting at highlighted text forces user to invent exact seconds.
Fix:
1. Selection/caret = anchor. Resolve timestamp from existing word-level transcript/alignment for episode; snap to start of selected word / preceding pause. Never ask user for seconds when alignment exists.
2. Inline popover (not browser prompt): sting picker, resolved time, waveform mini-view, Play preview from -3s, nudge -0.5/-0.1/+0.1/+0.5, drag marker.
3. Store anchor {episode, text offset/context, word, resolved_seconds, offset} so edits/re-render re-resolve; rendered sting uses resolved time.
4. No alignment: estimate by transcript proportion, label estimate, allow waveform drag; do NOT auto-transcribe (manual Transcribe only).
Verify: Ep253 select Clip -> sting resolves near spoken Clip, preview correct, insert marker at text, render places sting there; nudge works; old stings unchanged; fanout/push all.

## Build summary

## Build summary (2026-12-06, Issue 192 landed)

What was built:
- `ingest/cockpit.html`: Add Sting no longer calls browser `prompt()` for
  seconds. New inline popover (`#sting-popover`) with sting picker, resolved
  time, word-boundary tick strip (`#sting-pop-ticks`), marker drag,
  nudge buttons (-0.5/-0.1/+0.1/+0.5), Play preview from -3s
  (`preview_flow?...&pre=3.5&post=8`), Add/Cancel. Pure anchor math in a
  marked `STING_ANCHOR_PURE` block: `stingAnchorFromWord` (snap to preceding
  pause when gap >= 0.6s, else word start), `stingAnchorEstimate` (transcript
  proportion, labelled estimate), `reresolveStingAnchor` (word/index match,
  keeps nudge offset). Anchored stings store
  `{episode,text,context,word,word_index,word_start,base,resolved,offset,
  snapped,estimated}`; legacy anchor-less stings are skipped untouched.
  `maybeReresolveStings()` runs on data load, rewrites only on shift > 0.5s
  with an in-flight guard against save loops. Estimate path uses audio
  metadata duration, never triggers transcription.
- `ingest/server.py`: `preview_flow` accepts optional `pre`/`post` (clamped
  1-30s, defaults 15/15 preserve old behavior); preview cache filename now
  includes the window (`_p{pre}q{post}`) so a 3.5/8 popover preview can never
  reuse a stale 15/15 render.
- `ingest/tests/test_sting_anchor_resolve.py` (new): node pure-math tests
  (snap/no-snap/first-word/estimate/re-resolve/offset-keeping/missing-word)
  plus structural guards (no `prompt(` in sting path, popover ids present,
  no transcription trigger in sting flow).
- mdIngest: byte-identical mirror of all three files (fanout gate requires
  byte-identity; committed HEADs were identical, so the mirror preserves it).
  The mdIngest proportionate-mirror experiment was discarded in favor of the
  exact mirror. Spec + mock live in deepDive only (mdIngest is code-only).

Verification:
- New tests: 10/10 pass deepDive, 10/10 pass mdIngest (same file).
- Suites: 41 passed + 2 failed in BOTH clones; both failures are in
  `test_narrative_streamline.py` (transcribe-trigger harness, mdbook
  timeout) and fail identically on the unmodified HEAD (stash-proven
  pre-existing, unrelated to this change). 4 skipped each.
- Fanout: `scripts/check_fanout.py` -> "All pairs in sync."
- Live (cockpit server from this tree, Ep253): `/api/podcast/data` returns
  7349 words with start/end; "Clip" resolves to spoken times (0.0, 175.92,
  341.1, 626.76, 809.1, 1018.92, ...) — e.g. Clip 5 at 1018.92, never 30.0.
  `preview_flow?...&at=1018.92&pre=3.5&post=8` -> 16.2s mp3
  (3.5+0.2+5.5-1.0 crossfade+8, exact); same call without pre/post -> 34.7s
  (15/15 defaults preserved exactly). 16 legacy stings present (e.g. at
  1018.76 next to Clip 5 at 1018.92), all anchor-less -> re-resolve skips
  them. `cockpit.html` serves 200. No Mosaic/transcription/publish touched;
  preview mp3s landed in gitignored cache dirs only.
- Not exercised live (no browser in this environment): actual highlight-click
  selection, marker drag pixels, nudge button clicks, popover clamping on
  small windows. The DOM paths are covered by structural tests only.
- Re-resolve math note: existing stings at 175.74/341.1/624.06/808.82 vs
  spoken 175.92/341.1/626.76/809.1 differ by <0.5s except 624.06 vs 626.76
  (2.7s) — that sting has no anchor, so it stays put (legacy rule).

Deviations: none from the spec. One extra: cache-key window suffix (prevents
stale-window preview reuse) — required for correctness of the 3.5/8 preview.

Residue (pre-existing, untouched, not mine): M ddma/plan.json,
ddma/docs/plan.json, episode_250 plan.json/plan.meta.json + clip_0
storyboard; untracked clip_8/9/10/11/13 storyboards, episode_253/,
src/ddma/docs/episodes/253/, scripts/prog.txt (locked, undeletable).
Pre-existing stash `session residue 2026-11-21` left alone.

