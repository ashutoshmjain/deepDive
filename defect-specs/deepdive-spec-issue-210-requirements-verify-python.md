# Spec — Issue 210 — Fix requirements + verify Python (agy WSL, before Issue 209)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; `mdIngest` is code-only (no spec/mock files).
2. Append build summary to this spec BEFORE any commit or push.
3. Fix in `deepDive`, mirror code/tests/requirements to `mdIngest`, verify with `scripts/verify_post_push.py`.

## Evidence
- WSL synced `deepDive=9c48f415` / `mdIngest=b97e017`.
- `verify_post_push.py` Checks 1–4 PASS, Check 5 false FAIL because bare `/usr/bin/python3` lacked `typer`/`PIL`/`numpy`/`matplotlib`/`pytest`, and `deepDive/.venv` lacked `matplotlib` and `pytest`.
- Root `requirements.txt` listed `faster-whisper`, `av`, `openai-whisper`, `numpy`, `requests`, `typer`, `pillow`, `google-generativeai`, `pyyaml`, `manim`, with no direct `matplotlib` or `pytest`.

## Fix Requirements
1. Audit imports/tests/runtime across `deepDive` + `mdIngest`; add every direct third-party dependency to root `requirements.txt`, including `matplotlib` and `pytest` (clearly grouped; one-list app comment preserved). Mirror `requirements.txt` to `mdIngest` and ensure `scripts/check_fanout.py` covers it.
2. Install `requirements.txt` into `deepDive/.venv` on WSL; prove imports.
3. `scripts/verify_post_push.py` must resolve project venv Python (shared `resolve_python` logic) for test subprocesses, never bare `python3` when a capable venv exists, and report the resolved interpreter path clearly in output. Also handle pytest-style test files cleanly.
4. Rerun `verify_post_push.py`: Checks 1–4 PASS; Check 5 PASS (only named pre-existing failures, zero env-dep failures).
5. Reproducibility check (`pip install --dry-run` / `pip list` + import verification without destroying existing `.venv`).
6. Proceed to Issue 209 only after Issue 210 is landed/pushed/pulled on both repos.

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads & Residue (WSL)
- **`deepDive`**: `9c48f415` (synced via Issue 188 backup-and-pull; backup at `/home/amj/rclone-backups/issue-188/20261211-0905-src-ddma-docs-episodes-250-plan.json`). Untouched residue: 5 `plan*.json`, `clip_12_storyboard.json`, `rclone/bisync-filters.txt.md5`.
- **`mdIngest`**: `b97e017`, clean before our mirrored code/requirements changes (no specs/mocks).

### 1. Import Audit Across `deepDive` + `mdIngest`
AST scan of all `.py` files under `ddma/`, `ingest/`, `scripts/`:
- **Already in `requirements.txt`**: `faster-whisper==1.2.1`, `av==19.0.2`, `openai-whisper`, `numpy`, `requests`, `typer`, `pillow`, `google-generativeai`, `pyyaml`, `manim==0.22.0`.
- **Missing direct runtime deps added**: `matplotlib` (`ddma/manim_fresh_design.py`, Issue 199 formula renderer), `segno` (`ddma/manim_fresh_design.py`, pure-Python QR matrix generator).
- **Missing direct test deps added** (clearly grouped under `# Test runner / verification dependencies`): `pytest` (`ddma/tests/test_issue_204_toc_keyword_map.py`).
- Added `requirements.txt` to `scripts/check_fanout.py` `PAIRS` (and seeded `requirements.txt` in `ingest/tests/test_verify_post_push.py`).

### 2. Fixes Applied (Mirrored byte-identical `deepDive` → `mdIngest`)
1. **`requirements.txt`**: Added `matplotlib`, `segno`, and `# Test runner / verification dependencies` → `pytest` while preserving the top one-list comment. Mirrored to `mdIngest/requirements.txt`.
2. **`scripts/verify_post_push.py`**:
   - Added `_resolve_test_python(deepdive)` using shared `ddma/venv_python.py::resolve_python(("manim", "typer"))` → `("typer",)` → `<repo>/.venv` → `sys.executable`.
   - Check 5 executes tests with `test_py` instead of bare `/usr/bin/python3` and handles pytest-style modules (`unittest` exit code 5 → automatic `test_py -m pytest -q`).
   - Prints `Test Python   : <resolved path>` right in the verification report header (visible on both PASS and FAIL).
   - Mirrored to `mdIngest/scripts/verify_post_push.py`.
3. **`scripts/check_fanout.py`** (`deepDive` workbench gate) + **`ingest/tests/test_verify_post_push.py`** (mirrored to `mdIngest`): enforce `requirements.txt` fan-out parity.

### 3. Verification & Reproducibility
- **`deepDive/.venv` install & import proof**: `pip install -r requirements.txt` succeeded; all 13 direct imports verified OK (`faster_whisper 1.2.1`, `av 19.0.2`, `whisper 20250625`, `numpy 2.5.4`, `requests 2.34.2`, `typer 0.29.3`, `PIL 13.0.0`, `google.generativeai`, `yaml 6.0.4`, `manim 0.22.0`, `matplotlib 3.11.2`, `segno 1.6.6`, `pytest 9.2.0`).
- **Reproducibility check**: `/home/amj/github/deepDive/.venv/bin/pip install --dry-run -r requirements.txt` exited 0 with all requirements satisfied.
- **`scripts/verify_post_push.py` (invoked with bare `python3`)**: **5/5 PASS** (`Test Python: /home/amj/github/deepDive/.venv/bin/python`, 152/152 fan-out pairs byte-identical, 36/39 suites green / 428 tests, only 6 named pre-existing failures, zero env-dep failures).
- **Awaiting user go** to commit & push Issue 210 before starting Issue 209.
