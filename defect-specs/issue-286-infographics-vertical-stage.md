# Issue 286 — Infographics vertical stage 253 onward

## Evidence
- Screenshot 2026-12-25 16:44 PT Infographics ep253 square old Mosaic+captions, chapters 0-4.
- deepDive page fixed 283-285 vertical-first 9/16.

## Requirements
1. Infographics >=253 consumes player.json: last published vertical first, Cutroom fallback, clip0.
2. 9:16 stage vertical, horizontal fallback layout switch, taller chapter index.
3. No old square/caption source when vertical published; rerender no pickup until Publish vertical.
4. Tests manifest/page parity, suites+smoke both, mirror, residue, Build Summary.
5. Manual Infographics 253-0..3 vertical, 4/6 fallback.

## Out of scope
- Pre-253, social, Export Master redesign.

## Build Summary (2026-12-25, deepDive 28f7c6c+ / mdIngest 7119fc9+)
- Surface identified from the evidence screenshot: the Infographics Slopcast
  app at ddma/docs/index.html (served from src/ddma/docs/). Its player.js
  resolved every clip to the old horizontal Mosaic comp
  (`<clipsDir>/<ep>-<n>.mp4`) and forced a square canvas — hence square old
  Mosaic+captions, chapters 0-4, no clip 6.
- Req 1 pickup: new loadPlayerManifest() fetches episodes/<ep>/player.json
  (same dir as the plan; no-op pre-253), resolveClipSrc() uses the manifest
  src verbatim (vertical-first, already resolved server-side; absolutized
  for the page base). playerManifestMap is the ONLY vertical source — no
  -vertical filename is ever constructed or HEAD-probed, so a re-render
  without Publish vertical never picks up (Req 3). Manifest clips skip the
  HEAD probe (website-present by construction); unlisted clips keep the
  legacy probe. Chapters now include clip 0 and clip 6 for 253.
- Req 2 stage: activeClipFormat() reads the manifest entry for the playing
  chapter; resizeViewport() renders vertical chapters 9:16 (wrapper class
  tall-916 + canvas backing store, capped to viewport height) and keeps the
  legacy square path byte-for-byte for horizontal. onTimelineItemChanged()
  re-runs resize so the stage switches per chapter. drawFrame needs no
  change (contain-fit video onto a matching canvas = no squish/pillarbox).
  Chapter index max-height 520px -> 860px beside the tall stage; mobile
  keeps the stacked layout with tall-916 at full width (no overflow).
- Files: ddma/docs/player.js + style.css edited; published copies
  src/ddma/docs/player.js + style.css synced byte-identical (dev vs pub
  differed only in blank lines before; node --check clean).
- Tests: new ddma/tests/test_issue_286 (10 tests: manifest 253 shape
  0-3 vertical + 4/6 fallback, manifest fetch, verbatim src + no vertical
  probe literal, unlisted fallback, per-clip switch, square legacy, CSS
  tall/index/mobile, node parse, dev==pub copies). deepDive 10/10;
  mdIngest 10 skips (no docs tree — code-only clone).
- Suites: deepDive ddma 688 pass + known 223; ingest 115 pass + 2 known
  narrative-streamline. mdIngest ddma 674 pass + known 223; ingest 95 pass
  + same 2. Smoke 17/17 both. Fanout in sync. No 253.md/252.md drift across
  any run. Residue untouched; no Publish/social.
- Manual check left to the user: Infographics 253-0..3 vertical 9:16,
  4/6 horizontal fallback, taller chapter list (needs site redeploy —
  the live page serves the src/ copies).
