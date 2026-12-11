# Spec — Issue 213 — Episode 253 missing in Cutroom, visible in Beats (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append build summary before commit/push. `mdIngest` is code-only.
2. User screenshot is reference-only in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/` (around `2026-12-11 11:18 PST`); NEVER copy/stage/commit it; no mock.
3. Viewing must NOT heal/render/upload (read-only).

## Evidence
- User screenshot (~`2026-12-11 11:18 PST`, `localhost:8000` Cutroom): Episode 252 selected, sidebar lists projects 245–252 + bit projects, no Episode 253. Beats sees Episode 253.

## Requirements
1. Diagnose read-only first: compare Cutroom vs Beats project discovery sources, `dd_hub/episodes/253/` presence, registry/cache/filters, hub root.
2. Fix root cause so Cutroom lists and opens hub episodes consistently with Beats (hub-first, read-only; visible error if a hub episode plan is malformed/missing; never heal/render/upload on view).
3. Acceptance: WSL live Cutroom lists & opens 253, Beats unchanged, unit tests, fan-out to `mdIngest`, `scripts/verify_post_push.py` 5/5 PASS. No commit/push without user go.

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads, Screenshot Reference & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `40e4cf2e` (`Issue 212`). Pre-existing residue untouched (8 entries: 5 `plan*.json`, `clip_12_storyboard.json`, `rclone/bisync-filters.txt.md5`, `deepdive-spec-issue-211-fresh-clone-smoke-test.md`).
  - **`mdIngest`**: `3f54471` (`Issue 212`), clean before our mirrored Issue 213 code/test files.
- **Screenshot reference** (read-only, NOT copied/staged/committed; no mock): `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/Screenshot 2026-12-11 111754.png` (`localhost:8000/curator.html?project=episode_252`, projects 245–252 + bit projects, no Episode 253).

### 1. Root Cause (Read-Only Diagnosis)
- **Beats** (`ddma/archetype_studio.py::list_workspace_episodes`) discovers episodes hub-first from `dd_hub/episodes/<ep>/plan.json`, then local `ddma/projects/episode_<ep>/plan.json` — so Beats immediately saw `dd_hub/episodes/253/plan.json` (324 KB, 15 clips).
- **Cutroom** (`ddma/scratch/run_curator.py`) had three local-only gates that hid and blocked hub-only episodes like `253` (which had no local `ddma/projects/episode_253/` folder on WSL):
  1. `/list-projects` only scanned local `projects/<folder>/project_info.json`, ignoring `dd_hub/episodes/`.
  2. `/get-project` raised `Project directory not found.` whenever local `projects/episode_<ep>` didn't exist, and unconditionally called `shutil.copy2` / `heal_mosaic_project_state` / `get_mosaic_jobs_file` (`os.makedirs`) on view.
  3. `/get-project-audio` required local `projects/episode_<ep>/project_info.json` and tried to `shutil.copy2` hub audio into `projects/`.

### 2. Fix Applied (Mirrored byte-identical `deepDive` → `mdIngest`)
- **`ddma/scratch/run_curator.py`**:
  - Added pure read-only helpers `_resolve_hub_audio_readonly()`, `_hub_project_info_readonly()`, and `discover_projects()` (merges local `projects/*/project_info.json` with `dd_hub/episodes/*/plan.json`, sorted numeric ascending then non-numeric; skips dirs without `plan.json` like `998`/`999`; surfaces malformed hub `plan.json` visibly as `status='error'` with `error` message).
  - Updated `/list-projects` to use `discover_projects()`.
  - Updated `/get-project` to open hub-only episodes read-only directly from `dd_hub/episodes/<ep>/plan.json` + `transcription.json`, surfacing clear errors if `plan.json` is missing/malformed, and never writing/healing on hub-only view.
  - Updated `get_mosaic_jobs_file(project_id, create_dir=True)` so read-only `load_mosaic_jobs()` passes `create_dir=False` (never creates empty `projects/episode_<ep>/` on view).
  - Updated `/get-project-audio` to stream `dd_hub` canonical audio (preferring `.m4a`) directly with HTTP 206 Range support without copying or requiring local `project_info.json`.
- **`ddma/tests/test_issue_213_hub_project_discovery.py`** (mirrored to `mdIngest`): 3 unit tests covering hub-only Episode 253 discovery (read-only, zero local dir created, `998` excluded), malformed hub `plan.json` visible error, and canonical `.m4a` preference.

### 3. Verification
- **Unit tests**: 3/3 OK in both `deepDive` and `mdIngest`.
- **Live WSL read-only check (Cutroom HTTP + Beats parity)**:
  - Beats `list_workspace_episodes()` includes `253`; Cutroom `discover_projects()` & `GET /list-projects` include `episode_253` (`status='ready'`, `source='hub'`, `998`/`999` excluded).
  - `GET /get-project?id=episode_253`: HTTP 200 (`clips=15`, `has_trans=True`).
  - `GET /get-project-audio?id=episode_253` (`Range: bytes=0-1023`): HTTP 206 (`bytes 0-1023/33288184`, canonical `253.m4a`).
  - Read-only invariant verified: `/home/amj/github/deepDive/ddma/projects/episode_253` does NOT exist after all three requests.
- **Fan-out & `verify_post_push.py` (bare `python3`)**: 5/5 PASS (`Test Python: /home/amj/github/deepDive/.venv/bin/python`, 154/154 pairs byte-identical, 38/41 suites green, 434 tests, 6 pre-existing named).
- **No commit/push executed** — awaiting user go (restart WSL Cutroom `:8000` to see Episode 253 live in browser).
