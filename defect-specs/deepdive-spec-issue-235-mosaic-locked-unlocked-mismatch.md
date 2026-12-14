# Issue 235 — Mosaic locked/unlocked mismatch

Pull both, heads/residue, fix deepDive mirror shared, spec deepDive only, push/pull both, full smoke, verify 5/5. Screenshot check last three 2026-12-14 09:59 PST reference only.
252-7 UI Locked, duration 02:51.6, Mosaic twice: Clip 7 is unlocked. Lock clip before exporting. Diagnose UI/server/hub lock fields after Draft excisions/Accept; single canonical hub lock state; Mosaic preflight reads same state UI shows; no paid call on mismatch. Verify lock/unlock/Mosaic dry-run, residue.
Executor agy WSL.


## Build Summary

### Root Cause
1. **Stale `_plan_rev_cache` after Draft compile subprocess**:
   - `/draft-accept` saved `plan.json` (bumping hub `plan_rev` to `316`, `_plan_rev_cache["252"] = 316`), then spawned `ddma.py compile-clip --num 7 --force-draft` in a child process.
   - The `ddma.py` child process updated `rendered_duration`, `caption_chunks`, and `_compiled_sig` on `dd_hub/episodes/252/plan.json` and bumped hub `plan_rev` to `317` (`last_writer: "ddma"`), while parent `run_curator.py`'s in-memory `_plan_rev_cache["252"]` remained stale at `316`.
2. **Silent HTTP 500 on Lock toggle**:
   - When the user clicked **Lock** on `252-7`, `toggleClipLock()` set `clips[clipIdx].locked = true` in browser state and posted `/save-project-plan`, which passed the stale `expected_rev=316` to `save_plan()` → **HTTP 500 `STALE plan write REFUSED (hub plan_rev is 317, you loaded 316)`**.
   - `savePlanToServer()` ignored `!res.ok` and printed `"Plan saved."` anyway — leaving the UI showing **`🔒 Locked`** while `dd_hub/episodes/252/plan.json` still had `locked: false`.
   - Clicking **Mosaic** then read canonical hub `plan.json` (`locked: false`) and rightly refused with 403 `Clip 7 is unlocked. Lock clip before exporting to Mosaic.` (no paid call made).

### Changes Implemented (mirrored to `mdIngest`, spec `deepDive`-only)
- `ddma/scratch/run_curator.py`:
  - Added canonical atomic hub-first `POST /clip-lock?id=<project_id>&num=<clip_num>` (`{"locked": bool}`) that loads the latest canonical hub plan, flips ONLY `target_clip["locked"]` (preserving all server-side excisions/captions/durations), and writes hub-first via `save_plan()`.
  - Updated `_start_async_draft_compile()` to refresh `_plan_rev_cache` via `load_plan(project_id, writer="curator")` after `ddma.py compile-clip` finishes.
- `ddma/curator.html`:
  - Updated `toggleClipLock()` to call `POST /clip-lock` and **revert UI state + alert visibly** if the hub write fails (UI can never show `🔒 Locked` when hub is unlocked).
  - Updated `savePlanToServer()` to surface real HTTP errors instead of falsely showing `"Plan saved."`.
- `ddma/tests/test_issue_235_mosaic_lock_sync.py`: Unit tests verifying `/clip-lock`, post-compile `load_plan` refresh, UI revert-on-failure, honest save errors, and `node --check`.

### Verification
- Unit tests (`test_issue_235_mosaic_lock_sync.py` + `test_issue_218_mosaic_hub_only_project_info.py`): **4/4 OK**.
- `check_fanout.py`: all pairs byte-identical.
- `python3 scripts/smoke_regression.py`: **PASS (17/17 checks in 33s, 0 console/page/HTTP≥400 errors)**.
