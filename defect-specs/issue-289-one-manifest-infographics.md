# Issue 289 — One manifest: Infographics from player.json

## Evidence
- deepDive 253-7 vertical live, Infographics chapters 0-6.
- Root cause reviewed 2026-12-28: Infographics availableClips from episodes.json [0-6], deepDive from player.json [0-7]. Publish updates player/page not episodes.json.
- User: shutri should pick up where deepDive does.

## Requirements
1. Infographics >=253 chapters/video from player.json only, no episodes.json availableClips gate.
2. Legacy <253 unchanged fallback.
3. Guard/test player vs Infographics chapter parity, new clip appears both.
4. Repair verify 253-7 Infographics, suites+smoke both, mirror, residue, Build Summary.
5. Manual next publish both pages.

## Out of scope
- Social, storyboard redesign.

## Root cause (Brownie code review 2026-12-28)
- Horizontal Publish in run_curator.py regenerates episodes.json availableClips + player.json/page.
- Publish vertical updates player.json/page only, never episodes.json.
- Infographics/Reels chapter gate reads episodes.json availableClips, hence 253-7 missing there while deepDive shows it.
- Fix either one-manifest player.json for >=253 (preferred) or vertical publish also regenerates episodes.json; guard parity either way.
- Older episodes <253 protected: unchanged episodes.json path, byte-identical pages, regression test.
