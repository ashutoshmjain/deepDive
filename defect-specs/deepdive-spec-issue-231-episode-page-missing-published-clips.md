# Issue 231 — Episode page missing published clips

## Standing
Pull both, heads/residue, fix deepDive mirror shared, spec deepDive only, push/pull both, full smoke, verify 5/5.

## Evidence
User 2026-12-13: https://deepdive.shutri.com/252.html no clips published. Brownie live check: no 252-6. Remote src/252.md only LISTEN_BUTTONS markers, no 252-0..6 clip entries despite clips published.

## Diagnose/fix
Episode clips sync into src/<ep>.md missing/manual-only like Issue221. Published clips from hub plan/GitHub clip mp4/platform URLs must render clips section on research page. Publish/push sync before commit; badge/status if unsynced; read-only view no heal. Backfill 252, audit 249-254. Verify live page clips links/footer identity.


## Build Summary

### Root Cause
1. **No carousel bootstrap in `ddma/carousel_sync.py`**: `sync_carousel_card()` refused with `not added (no video-carousel-container in src/<ep>.md)` whenever an episode page published via Cockpit did not yet contain a `<!-- VIDEO_STRIP_START -->` block (affecting Episodes 252 and 253).
2. **Hardcoded CRLF (`\r\n`)**: `carousel_sync.py` required `\r\n` and asserted `text.count('\n') == text.count('\r\n')`, so every WSL/Linux LF episode file (`src/249.md`–`src/254.md`) failed to match even when a carousel already existed (leaving `250-4, 7, 8, 9, 12` missing from `src/250.md`).
3. **Local-only plan lookup**: `_plan_clip()` only consulted `ddma/projects/episode_<ep>/plan.json`, ignoring the canonical hub plan (`dd_hub/episodes/<ep>/plan.json`) and published plan (`src/ddma/docs/episodes/<ep>/plan.json`).
4. **No unsynced visibility in Cockpit**: Viewing an episode gave no badge when published clips existed in `src/ddma/docs/episodes/<ep>/clips/` but were missing from `src/<ep>.md`.

### Changes Implemented (mirrored to `mdIngest`, spec `deepDive`-only)
- `ddma/carousel_sync.py`:
  - Preserves file line endings (`\r\n` or `\n`) automatically.
  - Hub-first plan lookup (`dd_hub/episodes/<ep>/plan.json` → `src/ddma/docs/episodes/<ep>/plan.json` → `ddma/projects/episode_<ep>/plan.json`).
  - Bootstraps the canonical `<!-- VIDEO_STRIP_START --> ... <!-- VIDEO_STRIP_END -->` carousel (with exact TikTok `@shutoshabot`, Instagram `shutoshabot`, YouTube playlist `PLIX4sFsmu37q8rU8HKTLhdLPZQadcvx-K`, and `oph_play_toggle` script) when missing from `src/<ep>.md`.
  - Added read-only `check_carousel_sync_status()` (never writes/heals) and idempotent `sync_episode_carousel()` backfill helper.
- `ingest/server.py`:
  - Updated `sync_episode_clips_and_markdown()` to read plan titles hub-first.
  - Added read-only `clips_sync` status to `GET /api/episode/podcast_urls` and explicit write endpoint `POST /api/episode/sync_clips`.
- `ingest/cockpit.html`:
  - Added `🎬 Episode Page Clips` card with `#clips-sync-badge` (`⚠ N clips unsynced` / `✓ N synced`) and explicit `#btn-sync-episode-clips` button (`triggerSyncEpisodeClips()`). Read-only on view; never auto-heals.
- `ddma/tests/test_issue_231_episode_clips_sync.py`: 3 unit tests covering LF bootstrap + hub-only plan, read-only status + idempotent backfill, and Cockpit DOM + `node --check`.

### Episode Audit (249–254) & Backfill
- **249**: 21/21 clips already in sync.
- **250**: 9 → **14/14** clips in sync (backfilled `250-4, 7, 8, 9, 12`).
- **251**: 0/0 clips (none published).
- **252**: 0 → **7/7** clips in sync (backfilled `252-0..6`).
- **253**: 0 → **3/3** clips in sync (backfilled `253-2, 3, 4`).
- **254**: 0/0 clips (none published).

### Verification
- `test_carousel_sync.py` + `test_issue_231_episode_clips_sync.py` + `test_issue_221_listen_buttons.py`: **13/13 OK**.
- `mdbook build`: clean build (`book/250.html`: 14 clips, `book/252.html`: 7 clips, `book/253.html`: 3 clips).
- `check_fanout.py`: all pairs byte-identical.
- `python3 scripts/smoke_regression.py`: **PASS (17/17 checks in 31s, 0 console/page/HTTP≥400 errors)**.
