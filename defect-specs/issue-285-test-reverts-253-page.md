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

## Build Summary (2026-12-25, deepDive bc61ebc+ / mdIngest 1e9cb5c+)
- Root cause (probe): `test_regeneration_idempotent` ran derive+migrate
  against REPO_ROOT via the vertical-unaware legacy path, reverting
  src/253.md to horizontal [1,2,3,4,6] 1/1 on every ingest-suite run
  (committed as 284 2b24d593; live faithful). GOLDEN_253 encoded the same
  stale horizontal set, hiding the damage.
- R1 fixture-root: the writer test now builds a tmp ep-299 repo (plan +
  vertical/horizontal mp4 stubs + seeded legacy block) and asserts the sync
  upgrades it to verticals, then is idempotent. New tripwire
  `test_regeneration_never_writes_real_tree` hashes real src/252.md+253.md
  across the fixture run. New fence tests fail any future
  `migrate_episode_page(` call in the test tree that is not fixture-built
  (mkdtemp) and any return of the hardcoded real-253 migrate shape.
- R2 vertical-aware legacy: `derive_episode_clips` resolves the player
  manifest (lazy import, no cycle) and returns manifest set/srcs/formats
  whenever verticals exist; 252 and sub-floor episodes keep the legacy
  derivation byte-for-byte. `migrate_episode_page` + CLI thread formats.
  Node harness gains `player.style` (real DOM parity for the 284 aspect line).
- R3 guard: `_sync_player_page` fails (ok=False, no write) when the rebuilt
  block's src set drops a manifest src or ships a downgraded one; the
  single-clip publish extra-nums path stays allowed.
- Goldens updated to the 283/284 truth: 253 = [0,1,2,3,4,6], 0-3 vertical
  srcs, clip-0 title verbatim, FORMATS_253; 260/263/267 expectations updated
  (button counts, 9/16 stage, click indices, block equality with formats).
- R4 regen: src/253.md rebuilt — 0-3 vertical + 4/6 fallback, stage opens
  9/16, v:1 flags; 264 detector passes. Vertical-marker count 5 before AND
  after the full ingest suite: the revert is dead.
- Suites: deepDive ddma 678 pass + known 223; ingest 115 pass + 2 known
  narrative-streamline. mdIngest ddma 674 pass + known 223; ingest 95 pass
  + same 2 (rest skip code-only). Smoke 17/17 both. Fanout in sync.
- Residue untouched; no Publish/social. Manual browser + redeploy check left
  to the user (live still serves the reverted commit until redeployed).
