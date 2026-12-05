# Spec — Issue 182 dd_hub cron sync (agy on WSL)

## Standing instructions
0. Pull BOTH clones first; report heads/residue, never stash/delete.
1. Save this spec into deepDive `defect-specs/` at start (mdIngest code-only).
2. Append build summary BEFORE commit/push.
3. No mock; screenshot evidence originals in `C:\Users\ashut\OneDrive\Pictures\Screenshots`, exact filename only if known.

## History lesson
- Hub-first lease: `vault/lease.json`, 20s heartbeat, 90s stale, Workspace takeover. Separate rcloned copies diverge unless lease propagates fast.
- Sync suspended 2026-12-02: manual one-way Drive→WSL only, WSL infections/changes must not propagate back to Windows.
- Old cron script `rclone/sync-gdrive.sh` failed: old rclone rejects `--conflict-resolve`/`--conflict-loser`, died before log, notification masked exit 0. Crontab commented out.
- Issues 179/180/181 closed 2026-12-04; `verify_post_push.py` PASS 5/5.

## Requirement (user 2026-12-04)
- Lease ("beat") sync every 30 seconds.
- Rest of `dd_hub` every 10 minutes.
- Modify existing script where sensible.

## Design constraints
- Full hub: TWO-WAY sync (user decision 2026-12-04, pre-final automated-sync test). Use `rclone bisync` safely: dry-run first, conflict handling compatible with installed rclone version, backups of overwritten/deleted files, no silent mass delete — abort/report on unexpected delete count.
- Lease: `vault/lease.json` fast path both ways every 30s, separate from full hub job.
- Cron minimum is 1 minute: 30s lease needs two offset entries or a loop/sleep inside script; prove actual cadence from log timestamps.
- `flock` per job, no overlap; propagate rclone exit codes; log file created even on failure; no success masking.
- Old rclone flags only; check `rclone version`.
- Install crontab entries, show `crontab -l`, keep a one-command disable path.
- Script in `deepDive` only (`rclone/`), not `mdIngest`.

## Acceptance
- Lease log shows ~30s cadence; full hub log shows 10min cadence, two-way.
- Kill/fail test: failure logged, non-zero, no false success.
- Windows lease change visible WSL within stale window; WSL lease takeover visible Drive/Windows if backflow enabled.
- Residue untouched; `verify_post_push.py` PASS after push on user go.

---

## Build Summary (2026-12-04)

### Clone Pull & Starting State (WSL)
- Pulled both WSL clones (`git pull --ff-only`) before edits:
  - `deepDive`: up to date at `9049ee7b` (`Issue 179 (P10/P11)`), 0 stashes. Pre-existing dirty-tree residue untouched: `M ddma/docs/plan.json`, `M ddma/plan.json`, `M ddma/projects/episode_249/plan.json`, `M ddma/projects/episode_250/plan.json`, `?? rclone/`.
  - `mdIngest`: up to date at `d506db3` (clean, 0 stashes). No `rclone/` or spec files added to `mdIngest` (code-only).
- Installed `rclone` version: **`rclone v1.60.1-DEV`** (Debian `forky/sid`, remote `gdrive:`), `/usr/bin/flock`, `cron.service` active (running).

### Scripts Built (`deepDive/rclone/` only — NOT in `mdIngest`)
1. **`rclone/bisync-filters.txt`**: excludes `/vault/lease.json` (owned exclusively by the 30s lease fast path so `bisync` never conflicts with it) and transient `*.tmp`, `.*.tmp`, `*.part.mp4`, `*.sync.tmp` files.
2. **`rclone/sync-lease.sh`** (30s two-way `vault/lease.json` fast path):
   - Non-blocking `flock -n /tmp/rclone_lease.lock` prevents overlap.
   - Uses `rclone v1.60.1`-compatible `cat` / `copyto` with fast timeout (`timeout 20` + `--contimeout 10s --timeout 15s --retries 1 --low-level-retries 2`) so a stalled Drive API call never wedges subsequent 30s ticks.
   - Compares local vs remote JSON numeric `"heartbeat"`: pulls remote via atomic `tmp` + `mv` if remote is newer; pushes local if local is newer; logs `OK NOOP` if equal.
   - Always writes `/home/amj/rclone-lease.log` (including failures) and propagates non-zero exit codes without masking.
3. **`rclone/sync-gdrive.sh`** (10m full `dd_hub` two-way `rclone bisync`, modified from existing script):
   - Removed unsupported `--conflict-resolve` / `--conflict-loser` flags and removed Windows balloon-tip notification that masked exit codes.
   - Non-blocking `flock -n /tmp/rclone_bisync.lock` prevents overlap.
   - Always writes `/home/amj/rclone-bisync.log` (even on failure) and propagates exact exit code.
   - Runs `--dry-run` pre-flight first; aborts with exit `2` if planned deletes exceed `MAX_DELETES` (default `10`, no silent mass deletes); backs up any local file about to be overwritten or deleted to `/home/amj/rclone-backups/dd_hub/<YYYYMMDD-HHMMSS>/` before running real two-way `rclone bisync` with `--max-delete "$MAX_DELETES"`.
   - Supports `--dry-run` and explicit operator-only `--resync`.
4. **`rclone/disable-sync.sh`** (one-command disable path): comments out all `sync-lease.sh` and `sync-gdrive.sh` entries in the user's crontab and prints `crontab -l`.

### Installed Crontab (`crontab -l`)
```cron
# Issue 182: dd_hub two-way sync (one-command disable: /home/amj/github/deepDive/rclone/disable-sync.sh)
# Lease ("beat") fast path every 30s (two offset entries; flock inside script prevents overlap)
* * * * * /home/amj/github/deepDive/rclone/sync-lease.sh
* * * * * sleep 30 && /home/amj/github/deepDive/rclone/sync-lease.sh
# Full dd_hub two-way rclone bisync every 10 minutes (excludes /vault/lease.json; flock inside script)
*/10 * * * * /home/amj/github/deepDive/rclone/sync-gdrive.sh
```

### Verification & Acceptance Results
- **Kill/fail & safety tests (isolated `/tmp` fixtures)**:
  - `sync-lease.sh` bogus remote: exit `1`, log created with `FAIL (exit 1)` (no false success).
  - `sync-gdrive.sh --dry-run` bogus remote: exit `1`, log created with `FAIL (exit 1)`.
  - Two-way overwrite + local backup: `RC_OVERWRITE=0`, local file backed up to `BACKUP_ROOT` before overwrite, `p1` updated from `p2`.
  - Mass-delete abort guard (`MAX_DELETES=1`, 3 deletes): aborted non-zero (`RC_ABORT=1`), local files preserved (`p1_del1_still_exists=YES`).
- **Live `dd_hub` baseline & incremental bisync**:
  - `sync-gdrive.sh --resync --dry-run`: exit `0`, `planned copies=5 deletes=0`.
  - `sync-gdrive.sh --resync`: exit `0`, backed up 5 local files to `/home/amj/rclone-backups/dd_hub/20261205-020846`, `copies=5 deletes=0 backups=5`, `Bisync successful`.
  - Normal incremental `sync-gdrive.sh` (no `--resync`): exit `0`, `copies=0 deletes=0 backups=0`, `Bisync successful`.
- **Live ~30s lease cadence proven in `/home/amj/rclone-lease.log`**:
  - `02:05:30Z` `OK PUSH (WSL->Drive)` (propagated WSL heartbeat to Drive)
  - `02:12:31Z`, `02:13:01Z`, `02:13:31Z` (exact 30s cadence; `SKIP: lock busy` proved `flock` non-overlap during Drive saturation)
  - `02:14:01Z` (`FAIL (exit 1)` logged cleanly on Drive 403 rate limit during concurrent bisync — no masking)
  - `02:14:33Z` (`OK NOOP: equal hb=1796434966.008(amjLenovo/beats)` — clean recovery on next 30s tick)
- **Fan-out & repo isolation**: `python3 scripts/check_fanout.py` → `All pairs in sync.` (exit 0); `mdIngest` remains completely clean (code-only).

### Fan-Out Addendum (user go 2026-12-04)
- Per user instruction ("Fan out all code; leave plan residue and untracked files alone"), mirrored the 4 `rclone/` code files (`bisync-filters.txt`, `disable-sync.sh`, `sync-gdrive.sh`, `sync-lease.sh`) to `mdIngest/rclone/` and extended `scripts/check_fanout.py` `PAIRS` to cover them. Left runtime-generated `rclone/bisync-filters.txt.md5` and the 4 `plan.json` residue files untouched.
