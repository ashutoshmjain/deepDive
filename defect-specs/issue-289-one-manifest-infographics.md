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

## Build Summary (commit hashes in the job report below)
Req 1 one manifest: filterAvailableClips in ddma/docs/player.js now floors
the episodes.json availableClips fast path at ep >= 253 (parseInt
currentEpisodeId; oneManifest flag). >=253 resolves availability from
player.json only (manifest marks available, HEAD probes behind for the
rest); <253 keeps the fast path byte-for-byte in behavior. Single consumer
confirmed repo-wide (only player.js:252 reads availableClips). Mirrored to
src/ddma/docs/player.js (dev/pub copies byte-identical, node --check clean
on both). episodes.json untouched (253 entry stays stale [0-6] by design —
now unread at/above the floor).
Req 2 legacy protected: node harness on the real extracted functions proves
252 follows episodes.json availableClips exactly with zero probes (fast-path
early return preserved); no <253 page, manifest, or data file touched.
Req 3 parity guard: new ddma/tests/test_issue_289_one_manifest_infographics.py
(4 pass) — floor guard present + copies identical + syntax; 253 resolves
0-7 from the manifest with 0 probes while episodes.json still lists 0-6;
252 legacy behavior; manifest [0-7] within plan [0-15] with 7 in manifest
but not in episodes.json availableClips (the exact 253-7 gap, now harmless).
Req 4 repair verify: no data change needed — 253-7 enters Infographics via
the fixed gate (manifest 0-7 all vertical, srcs verbatim). Suites: deepDive
ddma 711 pass + 1 pre-existing fail (223, fails on clean HEAD too); ingest
115 pass + 2 pre-existing fails (narrative_streamline, fail on clean HEAD
too); smoke 17/17 PASS. mdIngest: new test 4 skipped (no web content,
correct), ddma 691 pass + same 223, ingest 95 pass + same 2, smoke 17/17
PASS. check_fanout.py: all pairs in sync. Residue untouched (20
pre-existing deepDive entries; mdIngest 4 untracked scratch files).
Req 5 next publish: left as a manual user check. Guardrails held: no
Mosaic/Publish/social; no episode-page edits; root plan files uncommitted.

## Root cause (Brownie code review 2026-12-28)
- Horizontal Publish in run_curator.py regenerates episodes.json availableClips + player.json/page.
- Publish vertical updates player.json/page only, never episodes.json.
- Infographics/Reels chapter gate reads episodes.json availableClips, hence 253-7 missing there while deepDive shows it.
- Fix either one-manifest player.json for >=253 (preferred) or vertical publish also regenerates episodes.json; guard parity either way.
- Older episodes <253 protected: unchanged episodes.json path, byte-identical pages, regression test.
