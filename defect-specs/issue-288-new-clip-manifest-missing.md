# Issue 288 — New published clip missing manifest/pages

## Evidence
- 253-7-vertical published commit a8edc17, distributed all six 2026-12-28.
- Live player.json 0-6 only, deepDive 253 page 0-6, Infographics no 7. Checked 2026-12-28 16:32 PT.
- 287 fixed tracked-vertical downgrade 253-6, not new-clip insertion.

## Requirements
1. Root-cause trace Publish vertical 253-7: flag/file/commit vs player.json/page generation, why new num excluded.
2. Publish atomically adds new clip vertical to player.json + episode page; Infographics consumes same.
3. Guard refuse publish if manifest lacks published clip or page srcs != manifest.
4. Repair 253-7 manifest/page, redeploy check both.
5. Tests new-clip publish, suites+smoke both, mirror, residue, Build Summary.
6. Manual next clip publish appears both pages.

## Out of scope
- Social, pre-253, redesign pickup.
