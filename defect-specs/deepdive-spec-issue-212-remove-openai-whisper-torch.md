# Spec — Issue 212 — Remove `openai-whisper`/Torch/CUDA plumbing (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append build summary before commit/push. `mdIngest` is code-only.
2. Fix in `deepDive`, mirror code/tests/requirements/README to `mdIngest`, verify with `scripts/verify_post_push.py`.

## Finding (from Issue 211)
- Fresh `/tmp` install hit `ENOSPC`: WSL `/tmp` is a 3.7G `tmpfs`, and `openai-whisper` in `requirements.txt` pulled `torch` + NVIDIA CUDA 13 wheels, bloating `.venv` to **6.5 GB** unpacked.
- Primary transcription engine is `faster-whisper` (`large-v3-turbo`, CPU `int8`). `openai-whisper` (`small.en`) was only a legacy fallback.

## Decision & Requirements
1. Audit all code, imports, settings, UI, tests, README, and `requirements.txt` across `deepDive` + `mdIngest` for `openai-whisper`, `import whisper`, `small.en` fallback, and `torch`/CUDA assumptions.
2. Remove `openai-whisper` fat dependency: replace legacy `openai-whisper` fallback with `faster-whisper` (or visible explicit failure; no silent degraded transcription).
3. Remove `openai-whisper` from root `requirements.txt` in both repos.
4. Update `README.md` (disk/install notes as appropriate).
5. Prove fresh `.venv` install under `/tmp` (size & time before vs after), direct imports, transcription smoke, all 4 servers (`8088`, `3000`, `8000`, `8001`), and `scripts/verify_post_push.py` (bare `python3` resolving `.venv`).
6. Report before/after install size, heads, residue, server checks, and verify table. No commit/push without user go.

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `b4539ae8` (`Issue 210`). Untouched residue: 5 `plan*.json`, `clip_12_storyboard.json`, `rclone/bisync-filters.txt.md5` (plus untracked `deepdive-spec-issue-211-fresh-clone-smoke-test.md`).
  - **`mdIngest`**: `8772cf6` (`Issue 210`), clean before our mirrored Issue 212 edits.

### 1. Audit & Code Changes (Mirrored byte-identical `deepDive` → `mdIngest`)
- **Audit**: Only `requirements.txt`, `ingest/server.py`, and `ddma/ddma.py` referenced `openai-whisper` / `import whisper` (plus untracked/local-only `ddma/scratch/transcribe_gold.py`). UI `<option value="small.en">` dropdown entries in `shared-settings.js` and `cockpit.html` are valid `faster-whisper` model names and were preserved.
- **`requirements.txt`** (both repos): removed `openai-whisper`.
- **`ingest/server.py::run_faster_whisper_transcription`**: removed dead `import whisper.audio` (`faster-whisper` decodes audio natively via `av`) and removed silent `openai-whisper` (`small.en`) fallback; failures now log `[TRANSCRIPTION] ERROR` and raise `RuntimeError` loudly (no silent degraded transcription).
- **`ddma/ddma.py`**: removed dead `try: import whisper` and `import whisper.audio` block; passes audio path directly to `faster-whisper` `model.transcribe()`.
- **`mdIngest/README.md`**: updated Disk/GPU notes (`~1 GB` Python packages without PyTorch/CUDA, `faster-whisper` CPU `int8`, warn against small RAM-backed `/tmp` `tmpfs`).
- **`ingest/tests/test_issue_212_no_openai_whisper.py`** (both repos): 3 regression tests (no `openai-whisper`/`torch`/`triton` in `requirements.txt`, no `import whisper` in `ingest/server.py` or `ddma/ddma.py`, `run_faster_whisper_transcription` raises loudly on error).

### 2. Before vs After Fresh `.venv` Install & Smoke Verification
| Metric | Before (Issue 211, with `openai-whisper`) | After (Issue 212, without `openai-whisper`) |
|---|---|---|
| Fresh `.venv` unpacked size | **6.5 GB** (`ENOSPC` on `/tmp` 3.7G `tmpfs`) | **966 MB** (**-85% / 6.7× smaller**) |
| Fresh `.venv` install time | ~156s (on `/var/tmp`) | **20s** (fits cleanly in `/tmp/issue-212-venv`) |
| `torch` / `whisper` installed | Yes (`torch-2.15.0` + NVIDIA CUDA 13) | **ABSENT (OK)** |
| All 12 direct imports | OK | **OK** (`faster_whisper 1.2.1`, `av 19.0.2`, `numpy 2.5.5`, `requests 2.34.2`, `typer 0.29.3`, `PIL 13.0.0`, `google.generativeai`, `yaml 6.0.4`, `manim 0.22.0`, `matplotlib 3.11.2`, `segno 1.6.6`, `pytest 9.2.0`) |

- **Transcription smoke test** (`/tmp/issue-212-venv/bin/python`, zero `torch`/`whisper`): `run_faster_whisper_transcription(wav, model_name="tiny.en")` → **`OK (keys=['language', 'segments', 'text'], lang='en', segs=1)`**.
- **All 4 servers HTTP smoke test** (running under `/tmp/issue-212-venv`):
  - `8088` (`http://localhost:8088/`): **HTTP 200**
  - `3000` (`http://localhost:3000/`): **HTTP 200**
  - `8000` (`http://localhost:8000/curator.html`): **HTTP 200**
  - `8001` (`http://localhost:8001/beats.html`): **HTTP 200**
- **Unit tests & `verify_post_push.py` (bare `python3`)**: 3/3 new tests OK in both repos; `verify_post_push.py` **5/5 PASS** (`Test Python: /home/amj/github/deepDive/.venv/bin/python`, 153/153 pairs byte-identical, 37/40 suites green, 431 tests, 6 pre-existing named).
- **No commit/push executed** — awaiting user go.
