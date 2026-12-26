# Issue 285 — Test suite reverts 253 page

## Evidence
- Probe 2026-12-25: test_issue_267 test_regeneration_idempotent real repo, vertical-unaware derive/migrate, overwrites src/253.md horizontal 1,2,3,4,6 aspect1/1. Committed in 284 2b24d59. Live faithful.
- player.json correct 0-3 vertical.

## Requirements
1. Fixture-root test, no real-repo writes in any test; fence real-tree writes.
2. Legacy derive/migrate vertical-aware via player_manifest+formats >=253.
3. Guard generated page srcs == player.json srcs, fail downgrade/drop.
4. Regenerate 253.md 0-3 vertical 4/6 fallback 9/16, detector test passes.
5. Suites+smoke both, mirror, residue, Build Summary.
6. Manual live 253 vertical stage.

## Out of scope
- Social, pre-253 redesign.
