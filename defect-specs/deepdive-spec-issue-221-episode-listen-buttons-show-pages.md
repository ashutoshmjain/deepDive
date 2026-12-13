# Spec — Issue 221 — Episode page Listen buttons point to show pages (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append Build Summary before commit/push. `mdIngest` is code-only.
2. Mirror shared code/tests byte-identical `deepDive` → `mdIngest` if shared code changes; verify with full `python3 scripts/smoke_regression.py` and `scripts/verify_post_push.py`.
3. Hub-first: `dd_hub/episodes/<ep>/podcast_urls.json` is authority; page source (`src/<ep>.md`) is derived; viewing is read-only (no heal-on-view).
4. Do NOT rename episode page title unless user explicitly requests it. No commit/push without explicit user go.

## Evidence (2026-12-12)
- Live `https://deepdive.shutri.com/253.html` Listen buttons point to show-level Spotify/Apple/Fountain pages.
- Hub `dd_hub/episodes/253/podcast_urls.json` has episode-level URLs (Spotify, Apple, Fountain; no YouTube Music).
- `src/253.md` and `src/252.md` have no `LISTEN_BUTTONS` markers and still carry show-level Spotify URLs.

## Diagnose First
1. Confirm hub `episodes/253/podcast_urls.json` exists & inspect shape/keys.
2. Inspect `ingest/update_listen_buttons.py` hub path resolution (saved workspace selection vs `DD_HUB_ROOT`).
3. Check Cockpit trigger `POST /api/episode/update_listen_buttons` wiring and whether any automatic watcher/poll exists.
4. Check `src/249.md`..`src/253.md` markers/URLs and hub `podcast_urls.json` presence across episodes.
5. Identify exact root cause before changing code.

## Fix & Acceptance
1. `src/253.md` marker block contains exact 3 episode URLs (Spotify, Apple, Fountain; no YouTube Music).
2. Hub-first updater resolves saved workspace selection (never shadowed by stale `DD_HUB_ROOT`); add smallest reliable Cockpit action/state visibility so `podcast_urls.json` cannot silently sit unused (no heal-on-view).
3. Missing JSON / per-platform fallback tested (never guesses/constructs URLs).
4. Rebuilt `253.html` verified with episode-level buttons; full `python3 scripts/smoke_regression.py` PASS; `verify_post_push.py` 5/5 PASS; residue untouched.

---

## Build Summary (2026-12-12 — WSL)

### 0. Clone Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `246ce0fa` (pre-existing untouched residue reported explicitly).
  - **`mdIngest`**: `a60c2d7` (clean).

### 1. Diagnosis (5-Point Audit)
1. **Hub `podcast_urls.json` exists & valid** for all 5 episodes `249`..`253` at `/home/amj/gdrive/dd_hub/episodes/<ep>/podcast_urls.json` (`keys: ['canonical_url', 'episode', 'fallback_show_urls', 'platforms', 'title', 'usage', 'verified']`; `platforms: ['apple_podcasts', 'fountain', 'spotify', 'youtube_music']`).
2. **Pattern across 249..253**: `src/249.md` and `src/250.md` have `<!-- LISTEN_BUTTONS_START/END -->` and episode-level URLs; `src/251.md`, `src/252.md`, and `src/253.md` have **0 markers** and show-level `open.spotify.com/show` links despite hub `podcast_urls.json` existing.
3. **Updater hub path resolution**: `ingest/update_listen_buttons.py::resolve_hub_root()` already prioritizes saved workspace selection (`ingest/settings.json` → `/home/amj/gdrive/dd_hub`) over stale `DD_HUB_ROOT`.
4. **Root cause**: **Manual-only trigger with zero visibility and no publish-time sync**. There is no automatic watcher/poll; `POST /api/episode/update_listen_buttons` only ran when manually clicked in Cockpit, Cockpit gave zero indication when hub `podcast_urls.json` had episode URLs sitting unused, and `POST /api/git/push` ran `sync_episode_clips_and_markdown()` without calling `update_episode_listen_buttons()`.

### 2. Fixes Applied (Shared `ingest/` code/tests mirrored byte-identical `deepDive` → `mdIngest`)
- **`ingest/update_listen_buttons.py`**: extracted read-only `_resolve_episode_listen_urls()` and added read-only `check_listen_buttons_status()` (compares hub `podcast_urls.json` vs `src/<ep>.md` without writing; supports `src_dir`/`hub_root` injection for isolated testing).
- **`ingest/server.py`**:
  - `GET /api/episode/podcast_urls` (read-only): returns `listen_buttons: check_listen_buttons_status(clean_id)` so Cockpit surfaces out-of-sync hub episode URLs immediately on view (zero heal-on-view).
  - `POST /api/git/push` (explicit user publish): calls `update_episode_listen_buttons(ep_num)` alongside `sync_episode_clips_and_markdown(ep_num)` before commit/push.
- **`ingest/cockpit.html`**: added `#listen-buttons-sync-badge` (`⚠ Hub URLs ready` / `✓ Synced`) on the Episode Listen Buttons card so next-day `podcast_urls.json` cannot silently sit unused.
- **`deepDive/src/251.md`, `src/252.md`, `src/253.md`** (`deepDive` only, titles untouched): updated via `update_listen_buttons.py` (`251`, `252`, `253`) with exact 3 episode-level URLs inside `<!-- LISTEN_BUTTONS_START/END -->` (Spotify, Apple Podcasts, Fountain.fm; zero YouTube Music). Rebuilt `book/251.html`, `book/252.html`, `book/253.html` via `mdbook build` and verified all 9 episode-level `href`s.
- **`ingest/tests/test_issue_221_listen_buttons.py`** (mirrored to `mdIngest`): tests exact 3-button output (no YouTube Music), missing JSON fallback, partial per-platform fallback, read-only status check, server wiring, and `cockpit.html` JS syntax (**6/6 OK** across both repos).

### 3. Verification
- **Full Smoke Harness (`python3 scripts/smoke_regression.py`)**: **PASS (17/17)** in 50s (`0` console errors, `0` page exceptions, `0` HTTP>=400, residue unchanged).
- **`python3 scripts/verify_post_push.py`**: 5/5 PASS across both repos.
- **No commit/push executed** — awaiting user go (and pushing `deepDive` will deploy `253.html` live with the 3 episode-level Listen buttons).
