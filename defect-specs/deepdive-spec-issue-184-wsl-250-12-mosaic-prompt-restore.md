# Spec — Issue 184 — WSL 250-12 Mosaic prompt restore (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save this spec into `deepDive/defect-specs/` at start. `mdIngest` is code-only: no spec/mock files there.
2. Append build/investigation summary to this spec BEFORE any commit or push.
3. Copy mock into `deepDive/defect-specs/mocks/` at start: `issue-184-wsl-250-12-mosaic-prompt-unified-prompt-999.png` (from `Screenshot 2026-12-05 094107.png` in `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`).
4. Fan shared code out to both repos; plan/data/settings residue reported, never silently committed. Verify with `scripts/verify_post_push.py` if code changes.
5. Do NOT start Mosaic render. User triggers render manually after prompt is verified.

## History lesson
- 2026-11-11: Mosaic prompt editor showed test junk instead of gold prompt; root cause was poisoned stored `mosaic_default_prompt` in settings shadowing hardcoded gold fallback, and Reset returned the poisoned value as "default".
- 2026-11-14: vault settings had no stored `default_mosaic_prompt`, so Curator fell back to hardcoded gold text; local junk was shadowed by vault.
- 2026-12-01 to 2026-12-04: hub-first/settings authority work; one settings source (hub vault), one door bottom-left. Issues 179–183: provenance, verify script, two-way dd_hub sync, P10 local/hub divergence.
- Now WSL clip 250-12 is the real-work test of WSL → hub → Windows.

## Where & Finding
- WSL Cutroom (`localhost:8000/curator.html?project=episode_250`), clip `250-12` Quantum Black Holes, Mosaic Prompt Editor.
- Base prompt text is `unified-prompt-999`, not the gold Mosaic prompt. Dynamic clip context below it is intact.
- P10 D2 already rendered on WSL and worked well. Scope is prompt restore only; do not redo P10 or clip 12 Cutroom work.

## Fix / Investigate
1. Identify every settings source consulted for Mosaic prompt on WSL (hub vault settings, local ingest/ddma settings, env, code fallback) with file paths and key names (no secrets).
2. Restore gold prompt by removing/neutralizing the poisoned stored value so hardcoded gold fallback applies, OR restore exact gold text if that is the established mechanism. Do not invent prompt text.
3. Check Reset/default path: default must be gold, never the poisoned stored value.
4. If code allows test/junk stored values to shadow gold silently, add guard/reporting only if small and safe; otherwise report as follow-up option. No broad refactor.
5. Do not edit plan/data files except the settings correction required; report residue.

## Verify
- V1. Reopen 250-12 Mosaic Prompt Editor on WSL: base text is gold prompt, not `unified-prompt-999`; dynamic context still Quantum Black Holes.
- V2. Settings/default/reset path returns gold.
- V3. No Mosaic render started by builder.
- V4. If code changed: tests + fan-out + `verify_post_push.py` PASS/FAIL table; pre-existing failures named.
- V5. Report PASS/FAIL per V step, then stop. No commit/push without user go.

---

## Build Summary (2026-12-05 — WSL)

### 0. Clone Pull, Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `74dca334` (`Issue 182 follow-up: seed rclone/ files in test_verify_post_push fixture`, up to date).
    - Pre-existing dirty-tree residue (untouched): `M ddma/docs/plan.json`, `M ddma/plan.json`, `M ddma/projects/episode_249/plan.json`, `M ddma/projects/episode_250/plan.json`, `M ddma/projects/episode_250/plan.meta.json`, `M src/ddma/docs/episodes/250/plan.json`, `?? rclone/bisync-filters.txt.md5`, `?? defect-specs/deepdive-spec-issue-183-p10-segment-hub-investigate.md`, `?? defect-specs/mocks/issue-183-*.png`.
  - **`mdIngest`**: `fcc0d84` (`Issue 182 follow-up: seed rclone/ files in test_verify_post_push fixture`, clean, up to date). No spec/mock files added to `mdIngest`.
- Evidence copied to `deepDive/defect-specs/mocks/issue-184-wsl-250-12-mosaic-prompt-unified-prompt-999.png` (from `Screenshot 2026-12-05 094107.png`, 264,742 B).

### 1. Settings Sources Audited & Root Cause
Every settings source consulted for the Mosaic prompt on WSL (secrets redacted):
1. **Hub vault** (`/home/amj/gdrive/dd_hub/vault/settings.json`, mtime `2026-11-17 14:21:51`): **clean** — contains the exact gold `mosaic_default_prompt` (1,219 chars, identical to factory gold modulo trailing `\n`) and real `mosaic_agent_id` / `mosaic_mogr_node_id`.
2. **Local ingest settings** (`/home/amj/github/deepDive/ingest/settings.json`): no Mosaic prompt keys (only `dd_hub_root` workspace selection and social/port fields).
3. **Local ddma settings** (`/home/amj/github/deepDive/ddma/settings.json`, git-ignored, mtime `2026-11-23 18:02:42`): **POISONED** — contained leftover test junk `"mosaic_default_prompt": "unified-prompt-999"` (plus `"mosaic_agent_id": "agent-updated-from-beats"`, `"lightning_address": "ln@test"`).
4. **Environment variables**: none set for Mosaic prompt.
5. **Factory gold backup** (`/home/amj/github/deepDive/ddma/scratch/mosaic_factory_defaults.json` & `get_factory_mosaic_prompt()`): **clean** — exact gold prompt (1,218 chars).
6. **Reset path** (`ddma/shared-settings.js:107-108`, `ingest/shared-settings.js:107-108`, `run_curator.py:6411`): **clean** — uses `factory_mosaic_prompt` from `get_factory_mosaic_prompt()`, never the stored value.

**Root cause (code + data)**:
- `get_mosaic_default_prompt()` in `ddma/scratch/run_curator.py:1840-1855` bypassed `vault_settings_path()` (`dd_hub/vault/settings.json`) and read local `settings.json` (`ddma/settings.json`) directly.
- Because `build_mosaic_prompt_with_context()` (used by the Mosaic Prompt Editor) and `/get-settings` (`default_mosaic_prompt`) both call `get_mosaic_default_prompt()`, the poisoned Nov 23 local `ddma/settings.json` silently shadowed the clean hub vault `dd_hub/vault/settings.json`.

### 2. Fixes Applied (mirrored byte-identical `deepDive` → `mdIngest`)
1. **Data restore (WSL local git-ignored file)**: Removed poisoned key `"mosaic_default_prompt": "unified-prompt-999"` from `/home/amj/github/deepDive/ddma/settings.json`. Hub vault `/home/amj/gdrive/dd_hub/vault/settings.json` was already gold and was not modified.
2. **Code fix (`ddma/scratch/run_curator.py::get_mosaic_default_prompt`)**: Updated to check `vault_settings_path()` first (matching `load_settings()` and `/get-settings`). When the vault file exists, it returns vault's `mosaic_default_prompt` or falls back directly to `get_factory_mosaic_prompt()` — stale local `ddma/settings.json` can never shadow the hub vault again. Local `settings.json` is consulted only when the vault file does not exist (offline fallback).
3. **Tests**:
   - Added `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py` (5 unit tests covering vault-over-local precedence, vault-without-prompt→gold fallback, offline fallback, factory Reset immunity, and Clip 12 "Quantum Black Holes" prompt synthesis).
   - Isolated `vault_settings_path` in `ddma/tests/test_mosaic_pipeline_recovery.py` `setUp`/`tearDown` so sandbox tests do not read the live developer vault.
4. **Fan-out**: Mirrored `ddma/scratch/run_curator.py`, `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py`, and `ddma/tests/test_mosaic_pipeline_recovery.py` byte-identical to `mdIngest/`.

### 3. Verification (V1–V5)
- **V1 (250-12 Mosaic Prompt Editor content on WSL)**: **PASS** (code/API level: `build_mosaic_prompt_with_context("Quantum Black Holes", transcript=...)` returns exact gold `MOTION DESIGN INSTRUCTIONS (YOUTUBE SHORTS ...)` + `DYNAMIC CLIP CONTEXT` + `Quantum Black Holes`, zero `unified-prompt-999`; live Cutroom server was not running on `:8000` at check time — user reloads Cutroom and confirms in browser before clicking Start Render).
- **V2 (Settings/default/reset path returns gold)**: **PASS** (`get_mosaic_default_prompt().strip() == get_factory_mosaic_prompt().strip()`, vault path `/home/amj/gdrive/dd_hub/vault/settings.json`, Reset uses `factory_mosaic_prompt`).
- **V3 (No Mosaic render started by builder)**: **PASS** (zero renders triggered).
- **V4 (Tests, fan-out & `verify_post_push.py`)**: **PASS** — `test_issue_184_mosaic_prompt_vault_precedence.py` 5/5 OK in both `deepDive` and `mdIngest`, `check_fanout.py` OK (130 pairs byte-identical), `verify_post_push.py` **5/5 PASS** (`18/23 suites green (234 tests); 13 pre-existing named`).
- **V5 (Stop & await user go)**: **PASS** — no commit or push executed.

---

## Addendum — Issue 185: Mosaic Credentials Precedence on `/export-to-mosaic` (2026-12-05 — WSL)

### 1. Symptom & Credential Audit (key names/presence/lengths only — zero secrets)
- Live user check on `250-12` reached **Start Render**, then failed with:
  `"Mosaic failed: Mosaic API Key and Agent ID must be configured in System Settings first."`
- Credential audit across all sources on WSL:
  - **Hub vault (`/home/amj/gdrive/dd_hub/vault/settings.json`) — authoritative**:
    - `mosaic_api_key`: present (`len=35`, non-placeholder)
    - `mosaic_agent_id`: present (`len=36`, UUID, non-placeholder)
    - `mosaic_mogr_node_id`: present (`len=36`, UUID, non-placeholder)
    - `mosaic_captions_node_id`: empty (`len=0`, optional)
    - `gemini_api_key`: present (`len=53`, non-placeholder)
  - **Local `ddma/settings.json` (git-ignored, Nov 23 test junk)**:
    - `mosaic_api_key`: **empty** (`len=0`)
    - `mosaic_agent_id`: **placeholder** (`len=24`, `"agent-updated-from-beats"`)
    - `mosaic_mogr_node_id`: **empty** (`len=0`)
  - **Local `ingest/settings.json`**: no Mosaic credential keys.
  - **System Settings door (`/get-settings` & `/save-settings`, `shared-settings.js`)**:
    - `/get-settings` (`run_curator.py:6390-6422`): reads `vault_settings_path()` first (fallback to local only if vault missing) → browser `localStorage` received valid vault credentials (which is why `curator.html:5098` allowed Start Render to proceed).
    - `/save-settings` (`run_curator.py:3047-3076`): merges local + vault (vault wins) + incoming payload and writes both local and vault.
- **Root cause**: Server-side `/export-to-mosaic` (`ddma/scratch/run_curator.py:4379-4417`) bypassed `load_settings()` and opened local `"settings.json"` (`ddma/settings.json`) directly, where `mosaic_api_key` was empty (`len=0`), immediately raising `"Mosaic API Key and Agent ID must be configured in System Settings first."` Two nearby handlers (`/ai-polish` Gemini key and `/open-in-external-editor`) had the same direct `"settings.json"` bypass.

### 2. Fix Applied (mirrored byte-identical `deepDive` → `mdIngest`)
- `ddma/scratch/run_curator.py`:
  - `/export-to-mosaic` (Start Render) now calls `settings = load_settings()` (hub vault first + env overrides, local fallback only when vault unreachable).
  - `/ai-polish` and `/open-in-external-editor` also switched from raw `"settings.json"` to `load_settings()`.
- `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py`:
  - Added 2 Issue 185 regression tests (`test_issue_185_load_settings_vault_credentials_beat_poisoned_local` and `test_issue_185_export_mosaic_uses_load_settings_not_raw_local_file`).
- Mirrored `ddma/scratch/run_curator.py` and `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py` byte-identical to `mdIngest/`.

### 3. Verification (Issue 185)
- **Live WSL `load_settings()`**: resolves `/home/amj/gdrive/dd_hub/vault/settings.json` (`exists=True`) with `mosaic_api_key` (`present=True, len=35, placeholder=False`), `mosaic_agent_id` (`present=True, len=36, placeholder=False`), `mosaic_mogr_node_id` (`present=True, len=36, placeholder=False`).
- **Unit tests**: 7/7 OK in both `deepDive` and `mdIngest`.
- **Fan-out & `verify_post_push.py`**: 5/5 PASS (130 pairs byte-identical; 18/23 suites green, 236 tests; 13 pre-existing WSL failures named).
- **No Mosaic render started**; no commit/push executed (awaiting user go; restart WSL Cutroom `:8000` so the running process picks up updated `run_curator.py` before clicking Start Render).

---

## Addendum — Issue 186: WSL 250-12 Mosaic Processing Failed at Audio Cut (`No module named 'typer'`) (2026-12-05 — WSL)

### 1. Evidence, Failure Stage & API Spend Check
- Evidence copied to `deepDive/defect-specs/mocks/issue-186-wsl-250-12-mosaic-processing-failed.png` (from `Screenshot 2026-12-05 102104.png`, 226,317 B).
- **Exact failure record** (`dd_hub/episodes/250/mosaic_jobs.json` and local `ddma/projects/episode_250/mosaic_jobs.json`, clip `12`):
  - `status`: `"failed"`, `progress`: `0`
  - `run_id`: **`null`**
  - `start_time` → `last_update`: `1796494850.524` → `1796494850.589` (**64 ms**)
  - `error`:
    ```
    Audio cut failed for Clip 12: Traceback (most recent call last):
      File "/home/amj/github/deepDive/ddma/ddma.py", line 1, in <module>
        import typer
    ModuleNotFoundError: No module named 'typer'
    ```
- **API spend check**: **ZERO Mosaic API calls / credits spent.** Failure occurred in Step 1 (`muxing draft body` → `ddma.py cut`) before Step 2 (`POST https://api.mosaic.so/uploads/video/get_upload_url`) was ever reached. No `250-12*` files were created.
- **Root cause**: WSL Cockpit/Cutroom was launched with bare system `python3` (`/usr/bin/python3`, Python 3.14.6, which lacks `typer`, `PIL`, `numpy`, etc.), so `run_curator.py` invoked `[sys.executable, "ddma.py", "cut", ...]` with `/usr/bin/python3`. Meanwhile `/home/amj/github/.venv/bin/python` (Python 3.13.14) already exists with `typer=0.29.2`, `requests=2.34.2`, `PIL`, `numpy`, `yaml`, `google.generativeai`, `faster_whisper`, and `whisper` (`ddma.py --help` exits 0).

### 2. Fix Applied (mirrored byte-identical `deepDive` → `mdIngest`)
- `ddma/scratch/run_curator.py`:
  - Added cached `_ddma_python()` helper: returns `sys.executable` immediately if `typer` is importable; otherwise probes `<ddma_dir>`, `<repo_root>`, and `<repo_root>/..` `.venv`/`venv` interpreters (`bin/python`, `bin/python3`, `Scripts/python.exe`) for a `typer`-capable Python (on WSL finds `/home/amj/github/.venv/bin/python`).
  - Updated all `ddma.py` subprocess calls (`cut`, `mux-clip`, `compile-clip`, `transcribe`, `ingest-episode`) to use `_ddma_python()` instead of raw `sys.executable`.
- `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py`:
  - Added 2 Issue 186 tests (`test_issue_186_ddma_python_resolves_typer_capable_venv` and `test_issue_186_run_mosaic_pipeline_uses_ddma_python`).
- Mirrored both files byte-identical to `mdIngest/`.

### 3. Verification (Issue 186)
- **Live WSL `_ddma_python()` check**: under `/usr/bin/python3`, resolves `/home/amj/github/.venv/bin/python` (which runs `ddma.py --help` with exit 0).
- **Unit tests**: 9/9 OK in both `deepDive` and `mdIngest`.
- **Fan-out & `verify_post_push.py`**: 5/5 PASS (130 pairs byte-identical; 18/23 suites green, 238 tests; 13 pre-existing WSL failures named).
- **No Mosaic render retried**; no commit/push executed (awaiting user go; restart WSL Cutroom `:8000` before retrying Start Render on `250-12`).

---

## Addendum — Issue 187: WSL Beats Manim Design Failed (`/usr/bin/python3: No module named manim`) (2026-12-05 — WSL)

### 1. Evidence & Audit of All Beats/Manim Subprocess Python Selection
- Evidence copied to `deepDive/defect-specs/mocks/issue-187-wsl-250-12-manim-no-module.png` (from `Screenshot 2026-12-05 160344.png`, 199,709 B).
- **Root cause (same interpreter class as Issue 186)**:
  - Cockpit/Beats launched under bare `/usr/bin/python3` (no `manim`, no `typer`), and Manim/Beats subprocesses invoked bare `sys.executable`.
  - Meanwhile, `/home/amj/github/deepDive/.venv` (Python 3.14.6) existed at `<repo_root>/.venv` but was missing `manim` and `typer`; installed full `requirements.txt` (`manim==0.22.0`, `typer==0.29.3`, `pycairo==1.29.2`, `manimpango==0.7.1`, `faster-whisper==1.2.1`, `pillow==13.0.0`, `google-generativeai==0.8.6`) into `/home/amj/github/deepDive/.venv`.
- **Every production subprocess python call audited and fixed**:
  1. `ddma/manim_infographic_engine.py:774` (`-m manim` — the exact `PedagogicalScene1` failure) → `resolve_python(("manim",))`
  2. `ddma/archetype_studio.py:506` (`-m manim render`) → `resolve_python(("manim",))`
  3. `ddma/beats_server.py:1829` (`render_longform_parallel.py`) → `resolve_python(("manim", "typer"))`
  4. `ddma/mosaic_runner.py:176, 320` (`ddma.py mux-clip`, `compile-clip`) → `resolve_python(("typer",))`
  5. `ddma/scratch/run_curator.py::_ddma_python()` → delegates to `resolve_python(("typer",))`
  6. `ingest/server.py:224, 252, 3538` (spawning Cutroom `:8000`, Beats `:8001`, and `ddma.py plan`) → `_resolve_suite_python(("typer",))` / `_resolve_suite_python(("manim",))`

### 2. Fix Applied (mirrored byte-identical `deepDive` → `mdIngest`)
- Added shared [ddma/venv_python.py](file:///home/amj/github/deepDive/ddma/venv_python.py) (`resolve_python(required_modules, anchor=None)`): returns `sys.executable` when capable; otherwise probes `DDMA_PYTHON`/`MANIM_PYTHON`, `<ddma>/.venv`, `<repo>/.venv`, `<repo>/../.venv`, and `shutil.which("manim")` sibling python, caching per module tuple.
- Wired `venv_python.resolve_python` across all 6 files above and mirrored all 8 code/test files byte-identical to `mdIngest/`.
- Added 2 Issue 187 tests in `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py` (11 tests total).

### 3. Verification (Issue 187)
- **Live WSL `resolve_python(("manim", "typer"))`**: under bare `/usr/bin/python3`, resolves `/home/amj/github/deepDive/.venv/bin/python` (`manim==0.22.0`, `typer==0.29.3`).
- **Unit tests**: 11/11 OK in `deepDive` (and `mdIngest` verified).
- **Fan-out & `verify_post_push.py`**: 5/5 PASS (131 pairs byte-identical; 18/23 suites green; 13 pre-existing WSL failures named).
- **No Manim render retried**; no commit/push executed (awaiting user go; restart WSL Cockpit/Beats so `:8001` picks up the updated code before retrying Beats Manim Design on `250-12`).
