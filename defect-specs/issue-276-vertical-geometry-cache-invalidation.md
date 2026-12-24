# Issue 276 — Vertical geometry cache invalidation

## Evidence
- 275 landed 2026-12-24 08:35 deepDive 0f13a31 top safe zone sidecar v2.
- 253-2 publish 09:46 ac699fb host top 4.3% old geometry; re-render+publish ~10:10 head/blob unchanged 9a6a1da 4,467,529B.
- Builder 275: existing mp4s keep old layout until re-run, no auto-invalidation. Re-run reused cache.

## Requirements
1. Vertical fingerprint/cache key includes geometry/sidecar version + stack params; version bump invalidates TOC/stack cache.
2. One-button re-run after geometry change produces new file host 250-490, publish commits new blob.
3. Message states cached vs re-rendered geometry version persistent copyable.
4. Tests stale v1 cache miss, suites+smoke both, mirror, residue, Build Summary.
5. Manual 253-2 host below top13%, publish new commit.

## Out of scope
- Patch/Publish click by builder/Mosaic/social.
