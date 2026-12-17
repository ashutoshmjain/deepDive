# Issue 253 Windows Antigravity test hardening
2026-12-17 Windows mdIngest ef74a43: ingest 71 pass/1 fail/6 skip; ddma 406/16/6 +2 collection; smoke14/17.
Root causes: ddma.py Tuple NameError breaks11; Windows node -e command length3; settings.json fixture leak2; POSIX venv path1; cv2 missing1; narrative starting/running1; Draft ready timeout; mdbook font404s; smoke residue ddma/projects.
deepDive Windows pull blocked stale residue 26, 4 conflicts; do not stash/delete without user decision/backup.
Fix code/test Windows portability, mirror both, full smoke Windows+WSL. History lesson missing remote—push separately if approved.


## Build Summary
- **Date**: 2026-12-17 (Windows, agy)
- **Root Causes**:
  1. `ddma/ddma.py:1788` used `-> Tuple[bool, str]` while line 8 only imported `Optional, Union`, raising `NameError: name 'Tuple' is not defined` on Python 3.12 (breaking 11 tests/collections across both repos, including Issue 241/242 `resolve_clip_caption_words` which swallowed the error).
  2. `ingest/tests/test_narrative_streamline.py` used `listener.listen(1)` without `accept()`, overflowing Windows Winsock backlog=1 on sequential `connect_ex` probes (`'starting' != 'running'`).
  3. `ddma/tests/test_spec_h2_composite_assembler.py` passed large inline `js_harness` strings via `node -e`, hitting Windows `CreateProcess` `[WinError 206]` command-line length limit (3 tests), and `test_panel_lands_completed_250_1_design_in_node_harness` read live `projects/episode_250/storyboards/clip_1_storyboard.json` (which was later re-designed to `diagram`/`groundzero`) instead of its deterministic inline `anchor` fixture.
  4. `ddma/tests/test_mosaic_pipeline_recovery.py` did not isolate `vault_settings_path` / `_read_hub_mosaic_jobs` / `_hub_mosaic_jobs_path` in `setUp()`, leaking live `dd_hub` vault settings and `episode_999` shadow state; `test_safe_load_json_resilience_to_missing_and_corrupt_files` also asserted `None` instead of the current fail-loud `RuntimeError` contract on corrupt JSON.
  5. `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py` wrote a POSIX `#!/bin/sh` script at `.venv/bin/python` which Windows `CreateProcess` cannot execute.
  6. `ddma/tests/test_manim_fresh_design_directive.py` imported optional `cv2` without a `skipTest` guard.
  7. `ddma/tests/test_hub_manims_resolution.py` patched `GITHUB_ROOT` and `SETTINGS_PATH` but omitted `SCRIPT_DIR`, letting real `deepDive/ddma/clips/250-9-*.mp4` leak into the isolated assertion.
  8. `mdbook v0.5.4` on Windows emits hashed `.woff2` filenames while `theme/fonts/fonts.css` `{{ resource }}` emits unhashed URLs, causing HTTP 404s on 4 `.woff2` fonts in Cockpit/Docs.
  9. `scripts/smoke_regression.py` waited 90s for Draft compile (cold CPU `faster-whisper` `large-v3-turbo` on Windows took ~178s) and did not remove newly materialized hub-only `ddma/projects/episode_<ep>` cache directories created during the smoke run.
  10. `scripts/check_fanout.py` (`deepDive`-only) walked untracked/gitignored runtime caches in `mdIngest` (`ddma/clips/*.mp3`, `ddma/previews/*.mp3`, `ddma/scratch/ep*_equations*.json`), reporting false-positive drift.
- **Changes** (implemented in `deepDive`, mirrored identically to `mdIngest` except `scripts/check_fanout.py` and this spec):
  - `ddma/ddma.py`: added `Tuple` to `from typing import Optional, Tuple, Union`.
  - `ingest/server.py` & `scripts/smoke_regression.py`: set `MDBOOK_OUTPUT__HTML__HASH_FILES=false` on Windows (`os.name == "nt"` / `platform.system() == "Windows"`) when spawning `mdbook serve`.
  - `scripts/smoke_regression.py`: bumped Draft poll loop to 420 iterations (210s) and CDP subprocess timeout to 420s with `encoding="utf-8", errors="replace"`; added cleanup in `finally:` for `ddma/projects/episode_<ep>` (and empty `ddma/projects`) strictly when they did not exist before the smoke run (never touching pre-existing directories).
  - `ingest/tests/test_narrative_streamline.py`: changed `listener.listen(1)` -> `listener.listen(5)` and added `**kwargs` to `_failing_popen`.
  - `ddma/tests/test_spec_h2_composite_assembler.py`: switched `[node, "-e", js_harness]` to `[node, "-"]` with `input=js_harness, encoding="utf-8"`; removed live `episode_250` storyboard coupling in `test_panel_lands_completed_250_1_design_in_node_harness`.
  - `ddma/tests/test_mosaic_pipeline_recovery.py`: isolated `vault_settings_path`, `_read_hub_mosaic_jobs`, and `_hub_mosaic_jobs_path` in `setUp()` via `addCleanup`; updated corrupt-JSON assertion to `assertRaises(RuntimeError)`.
  - `ddma/tests/test_issue_184_mosaic_prompt_vault_precedence.py`: on `win32`, create `.venv/Scripts/python.exe` and stub `_probe_python` for the synthetic placeholder (keeping POSIX `#!/bin/sh` probe unchanged).
  - `ddma/tests/test_manim_fresh_design_directive.py`: guarded `import cv2` with `self.skipTest(...)` when absent.
  - `ddma/tests/test_hub_manims_resolution.py`: patched `A.SCRIPT_DIR` to `str(fx["ddma_dir"])`.
  - `scripts/check_fanout.py` (`deepDive`-only): prefer `git -C mdIngest ls-files -z -- <sub>` (falling back to `os.walk`) so gitignored runtime caches do not trigger false drift.
- **Verification (pre-push, Windows `deepDive`)**:
  - `pytest ingest/tests`: **72 passed, 0 failed, 6 skipped** (POSIX-only).
  - `pytest ddma/tests`: **446 passed, 0 failed, 1 skipped** (`cv2`), **0 collection errors**.
  - `scripts/smoke_regression.py`: **16/17 passed, 1 failed** — Check #12 Draft (`PASS`, 178.02s), Check #15 HTTP>=400 (`PASS`, 0 errors), `ddma/projects/episode_253/` auto-cleaned; Check #17 failed solely on ` M ddma/plan.json` (known Issue 188 active-project mirror churn, left unstaged/uncommitted).
