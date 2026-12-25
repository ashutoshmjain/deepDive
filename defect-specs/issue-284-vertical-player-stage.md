# Issue 284 — Vertical player stage 253 onward

## Evidence
- Screenshot 2026-12-25 08:28 PT deepdive 253: square stage squishes vertical video, black side bars, short left index.
- User: vertical default, longer left index.

## Requirements
1. >=253 vertical clips: 9:16 stage, no squish/pillarbox.
2. Left index taller/full clip list beside vertical stage.
3. Horizontal fallback clips keep 16:9/square stage sensibly, layout switches per clip format.
4. Mobile stacks index above/below, no overflow.
5. Tests layout/format, suites+smoke both, mirror, residue, Build Summary.
6. Manual 253-3 vertical full height, 253-4 fallback sane.

## Out of scope
- Pre-253, social.

## Build Summary (2026-12-25, deepDive 36b4d0e+ / mdIngest 224fae9+)
- Code: `ingest/clips_player.py` — `render_player_block()` takes optional
  `formats={num: vertical|horizontal}` (from the Issue-283 manifest). Any
  vertical entry switches to the per-clip stage: initial aspect 9/16 (first
  clip vertical) else 16/9, `object-fit: contain`, OPH_CLIPS entries carry
  `v: 1` for vertical clips, `select()` sets
  `player.style.aspectRatio = clips[n].v ? '9 / 16' : '16 / 9'` and re-runs
  `oph_clip_fit()` so the taller left index follows the stage height.
  No formats / all-horizontal reproduces the legacy 1/1 output byte-for-byte
  (proven: identical SHA-256 old vs new) — 252 and all contract fixtures
  unchanged. Mobile `column-reverse` stack kept; video gains
  `max-width: 100%; height: auto` (no overflow).
- Wiring: `ddma/carousel_sync.py` `_sync_player_page` threads
  `{num: format}` from `player_manifest()` into the generator.
- Page: `src/253.md` rebuilt — stage opens 9/16 (clip 0 vertical), clips
  0–3 carry `v: 1`, clips 4/6 have no flag (16/9 fallback). `src/252.md`
  verified byte-identical (not in git status).
- Tests: new `ddma/tests/test_issue_284_vertical_player_stage.py`, 8/8 pass
  (legacy byte-identity incl. empty/all-horizontal formats, 9/16 vs 16/9
  initial stage, v-flag placement, aspect switch + refit, mobile stack).
- Suites: deepDive ddma 674 pass + 1 pre-existing 223 node/charmap failure
  (imports stdlib only, shells to node — unrelated to this change; same as
  283 baseline); ingest 114 pass + 2 pre-existing narrative-streamline
  failures (one earlier ingest run showed 9 failures, non-reproducing —
  environmental flake, same as 283 session). mdIngest mirrors: ddma 670
  pass + same 223; ingest 93 pass + same 2. Smoke 17/17 both clones.
  `check_fanout.py`: all pairs in sync.
- Residue untouched (all pre-existing M/?? entries left as-is); no Publish,
  no Mosaic, no social changes. Manual browser check (253-3 full height,
  253-4 fallback) left to the user.
