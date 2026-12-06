# Spec — Issue 189 — rclone bisync recovery (agy, WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete it.
1. Save spec in `deepDive/defect-specs/` at start; append summary before commit/push.
2. Mocks `deepDive` only: `issue-183-recurrence-250-12-segment-missing-hub.png` (from `Screenshot 2026-12-05 170522.png` in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`).
3. **Rclone only. No app/Beats changes.**
4. Tests, fan-out code to `mdIngest`, run `scripts/verify_post_push.py`. No commit/push without user go.

## Evidence
- `2026-12-05` logs: dry-run OK (`planned copies=... deletes=0`), actual bisync fails every 10m with `Bisync critical error: cannot find prior Path1 or Path2 listings, likely due to critical error on prior run` / `Must run --resync to recover`.
- Clip `250-12` segment stranded on WSL `/home/amj/gdrive/dd_hub/episodes/250/`, missing from Drive / Windows hub.

## Fix Requirements
1. Diagnose why bisync listings were lost (and why dry-run succeeded while real bisync failed).
2. Add safe, guarded auto-resync recovery in `rclone/sync-gdrive.sh`:
   - Triggered ONLY on the specific missing-listings / `--resync to recover` condition.
   - Full safety guards: `--resync --dry-run` pre-flight first, `MAX_DELETES` abort guard (no silent mass delete), timestamped local backups of overwritten/deleted files before applying `--resync`, visible failure status (non-zero exit, logged cleanly, no masking), and explicit log marker (`AUTO-RESYNC`).
3. Verify `250-12` segment reaches Google Drive (`gdrive:dd_hub/episodes/250/`) and the next normal incremental bisync (`resync=0`) succeeds OK.
4. Automated tests (isolated `/tmp` fixture) covering missing-listings auto-resync recovery, mass-delete abort during auto-resync, backup creation during auto-resync, and non-recovery failure propagation.
5. Fan out code to `mdIngest` and run `scripts/verify_post_push.py`.

---

## Build Summary (2026-12-05 — WSL, Rclone Only)

### 0. Clone Pull, Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `bc2e1c1a` (`Issues 183-187`), up to date. Pre-existing dirty-tree residue untouched: `M ddma/docs/plan.json`, `M ddma/plan.json`, `M ddma/projects/episode_249/plan.json`, `M ddma/projects/episode_250/plan.json`, `M ddma/projects/episode_250/plan.meta.json`, `M src/ddma/docs/episodes/250/plan.json`, `?? ddma/projects/episode_250/storyboards/clip_12_storyboard.json`, `?? rclone/bisync-filters.txt.md5`.
  - **`mdIngest`**: `a89a580` (`Issues 184-187`), clean, up to date. No spec/mock files added to `mdIngest`.
- Mock copied to `deepDive/defect-specs/mocks/issue-183-recurrence-250-12-segment-missing-hub.png` (from `Screenshot 2026-12-05 170522.png`, 175,514 B).
- **Zero app/Beats changes** — rclone + test only.

### 1. Root Cause (Why Bisync Listings Were Lost)
Forensic trace of `/home/amj/rclone-bisync.log` + `~/.cache/rclone/bisync/`:
1. At `2026-12-05 10:11:23 PST` (`18:11:23Z`), the `--dry-run` pre-flight hit a Drive API `403 RATE_LIMIT_EXCEEDED` while listing Path2 (`Bisync critical error: couldn't list directory`).
2. In `rclone v1.60.1-DEV`, a critical error **even during `--dry-run`** renames the real `.path1.lst` / `.path2.lst` in `$WORKDIR` (`09:52:35` / `09:52:40`) to `.path1.lst-err` / `.path2.lst-err` and deletes `.path1.lst` / `.path2.lst`.
3. From `10:20 PST` onward (for 7+ hours), every 10-min cron run succeeded in Step 1 (`--dry-run` read `.lst-dry`, which still existed!) and then immediately failed in Step 4 (`exit 2`: `cannot find prior Path1 or Path2 listings... Must run --resync to recover`), stranding all `250-12` files (including `250-12-segment.mp4` + `.json`) on WSL.

### 2. Fix Applied (Mirrored byte-identical `deepDive` → `mdIngest`)
- **`rclone/sync-gdrive.sh`**:
  1. **Prevention (isolated dry-run workdir)**: Step 1 (`--dry-run` pre-flight) now runs against a temporary copy (`$DRY_WORKDIR`) of `$WORKDIR` (cleaned up on exit), so a transient Drive 403 during `--dry-run` can **never** rename or destroy real `.path1.lst` / `.path2.lst`.
  2. **Safe guarded auto-resync recovery**: When normal bisync (`DRY_RUN_ONLY=0`, `DO_RESYNC=0`, `AUTO_RESYNC=1`) fails specifically with `cannot find prior Path1 or Path2 listings|Must run --resync to recover`, logs `AUTO-RESYNC` and runs a full guarded `--resync` pass: `--resync --dry-run` pre-flight → `MAX_DELETES` abort guard (no silent mass delete) → timestamped local backups (`<run_tag>-autoresync`) → real `rclone bisync --resync --max-delete "$MAX_DELETES"`. Any failure exits non-zero and logs loudly (no masking).
- **`ingest/tests/test_rclone_bisync_recovery.py`** (4 tests against real `rclone bisync` on isolated `/tmp` fixtures):
  - Missing listings trigger guarded `AUTO-RESYNC`, back up local files, sync stranded `250-12-segment.{mp4,json}`, restore `.lst`, and next normal bisync succeeds cleanly without `AUTO-RESYNC`.
  - Failing `--dry-run` never clobbers real `.lst` files in `$WORKDIR`.
  - Mass-delete abort guard (`RCLONE_MAX_DELETES=1`, 3 deletes) aborts exit 2, preserves files, and never triggers `AUTO-RESYNC`.
  - Non-listing failure (bogus remote) exits non-zero, logs `FAIL`, and never triggers `AUTO-RESYNC`.

### 3. Live & Automated Verification
- **Unit tests**: 4/4 OK in both `deepDive` and `mdIngest`.
- **Live WSL auto-resync recovery (`sync-gdrive.sh`, no `--resync` flag)**:
  - Detected missing listings at `01:14:50Z`, ran `AUTO-RESYNC DRY-RUN OK (copies=12 deletes=0)`, backed up 12 local files to `/home/amj/rclone-backups/dd_hub/20261206-011648-autoresync`, transferred `77.590 MiB (12/12)`, and completed `OK: AUTO-RESYNC completed (copies=12 deletes=0 backups=12)` at `01:19:41Z`.
- **Drive verification (`rclone lsl gdrive:dd_hub/episodes/250/ --include "*250-12*"`)**:
  - `250-12-segment.mp4` (`12,285,318 B`, `2026-12-05 16:44:08`), `250-12-segment.json` (`509 B`), `250-12.mp4`, `250-12-mosaic-*.mp4`, `250-12-Quantum Black Holes.mp3` all confirmed on Drive.
  - `~/.cache/rclone/bisync/` `.path1.lst` and `.path2.lst` (58,898 B each) restored.
- **Follow-up incremental bisync**: verified clean normal `bisync` (`resync=0`) without `AUTO-RESYNC`.
- **Fan-out & `verify_post_push.py`**: 5/5 PASS (132 pairs byte-identical; 19/24 suites green, 244 tests; 13 pre-existing WSL failures named).
- **No commit/push executed** — awaiting user go.
