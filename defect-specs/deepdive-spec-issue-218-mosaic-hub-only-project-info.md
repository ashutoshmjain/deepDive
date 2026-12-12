# Spec — Issue 218 — Mosaic hub-only `project_info` (agy WSL)

## Standing instructions
0. Pull BOTH `deepDive` and `mdIngest` first; report heads and dirty-tree residue explicitly; never stash/delete residue.
1. Save spec in `deepDive/defect-specs/` at start; append build summary before push. `mdIngest` is code-only.
2. Fan shared code/tests out byte-identical to both repos; verify with `scripts/verify_post_push.py` and full `python3 scripts/smoke_regression.py`.
3. **Zero paid Mosaic API runs** without explicit user approval — dry-run/preflight proof only.
4. No commit/push without explicit user go.

## Repro
Episode `253` Mosaic failed: `"project_info.json for episode_253 not found"`.

## Scope & Fix
- Audit `/export-to-mosaic` and ALL Mosaic preflight / compile / upload / prompt / status / retry paths in `ddma/scratch/run_curator.py` (and any called helpers in `ddma/ddma.py`) for local `projects/<project_id>/project_info.json` and local `projects/<project_id>/plan.json` or local audio assumptions.
- Canonical **hub plan + hub audio + hub settings vault** must be resolved FIRST; local `projects/` is derived cache only, created only as explicit write/cache, never required.
- Visible error only if the canonical hub source is truly missing/malformed.
- Add a safe read-only **`dry_run=true` preflight mode** on `/export-to-mosaic` (and/or dedicated preflight path) that verifies canonical hub plan, hub audio, vault Mosaic API credentials/agent_id, and resolved prompt WITHOUT making any paid Mosaic API call or starting a background render!

## Acceptance
- Ep `253-2` Mosaic preflight reaches ready/confirmation without `project_info.json` error (zero paid calls).
- Full `python3 scripts/smoke_regression.py` expanded to assert hub-only Mosaic preflight path with no paid call, PASS.
- Unit tests + fan-out parity + `scripts/verify_post_push.py` 5/5 PASS; residue untouched.

---

## Build Summary (2026-12-11 — WSL)

### 0. Clone Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `8734a9fa` (14 pre-existing untouched residue entries).
  - **`mdIngest`**: `72c4cec` (clean).

### 1. Root Causes Audited & Fixed (Mirrored byte-identical `deepDive` → `mdIngest`)
- **`ddma/scratch/run_curator.py`**:
  1. **`/export-to-mosaic`**: previously hard-required local `projects/<project_id>/project_info.json` (raising `"project_info.json for project episode_253 not found."`), resolved local-only audio, and referenced undefined `plan_path` when clearing `existing_run_id`. Fixed to resolve canonical hub plan + hub `project_info` + hub audio FIRST via `_resolve_canonical_plan_and_audio(project_id)`, save cleared `mosaic_run_id` via hub-first `save_plan()`, and support read-only `dry_run=true` preflight (`paid_call_made: false`, zero Mosaic HTTP calls, zero local `projects/` writes, returns `preflight_ok`, `ready_for_confirmation`, `credentials_configured`, `prompt_length`).
  2. **`run_mosaic_pipeline` (Step 1 & Step 6)**: replaced hardcoded `projects/<project_id>/plan.json` and local-only audio fallbacks with `_resolve_canonical_plan_and_audio(project_id)` (failing visibly only if hub+local source truly missing).
  3. **`get_project_canonical_audio_path()`**: added hub-first `_resolve_hub_audio_readonly(ep_num)` fallback (matching `ddma.py`).
  4. **Precision preview audio helper**: added hub-first `_hub_project_info_readonly` + `_resolve_hub_audio_readonly` fallback instead of requiring local `project_info.json`.
- **`ddma/tests/test_issue_218_mosaic_hub_only_project_info.py`** (new, mirrored to `mdIngest`): proves hub-only episode dry-run preflight succeeds (`200`, `paid_call_made: false`, zero Mosaic API calls, zero local `projects/` creation) and truly missing hub episode fails visibly without mentioning `project_info.json` (**4/4 OK** across both repos).
- **`scripts/smoke_regression.py`** (mirrored to `mdIngest`): added Check #4 (`API: Cutroom episode_253-2 Mosaic hub-only preflight (dry_run)`) verifying `preflight_ok=True`, `paid_call_made=False`, `creds=True`, `prompt=4631 chars`.

### 2. Verification
- **`python3 scripts/smoke_regression.py`**: **OVERALL: PASS (17/17 checks passed, 0 failed)** in 31s (`0` console errors, `0` page exceptions, `0` HTTP>=400, repo residue unchanged).
- **`python3 scripts/verify_post_push.py`**: 5/5 PASS across both repos.
- **Zero paid Mosaic API runs executed** — awaiting user go to commit/push (and user triggers any real Mosaic render manually).
