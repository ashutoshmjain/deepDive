# Spec — Issue 179 corner cases P10/P11 (agy on WSL)

## Standing instructions
0. Pull BOTH clones first (deepDive and mdIngest on WSL); report heads and dirty-tree residue explicitly, never stash/delete it. Note Issue 181 work may be uncommitted in these clones — do not touch, commit, or sweep it into this job; report its presence.
1. Save this spec into deepDive `defect-specs/` at the start (mdIngest code-only, no spec files there).
2. Append build summary to this spec BEFORE any commit or push.
3. Copy evidence screenshots into deepDive `defect-specs/mocks/` at the start (deepDive only). Originals in `C:\Users\ashut\OneDrive\Pictures\Screenshots` (WSL `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`), 2026-12-04 ~17:05–17:08 PST, exact filenames not recorded — never invent one. Named copies staged in ~/github/: issue-179-wsl-beats-p10-p11-grey.png, issue-179-wsl-beats-p11-player-perfect-status-grey.png, issue-179-wsl-beats-p10-stale-segment.png.

## History lesson (last four to five days)
- Dec 1 disposition: GitHub iff fresh WSL setup needs it; dd_hub holds episode data/beats/clips/audio/vault/raw; regenerable/local untracked. mdIngest code-only; specs/summaries/mocks deepDive only.
- Hub-first Phases 0–3 landed: dd_hub is state authority, cache derived/disposable, viewing read-only (no heal/compile/merge/render/transcription/publish/plan rewrite on load), soft writer lease, Workspace takeover. Sync suspended: manual one-way Drive → WSL copy only; WSL changes never propagate back.
- Issues 174–176: stale jobs/heal-on-view masked published truth; Beats missed hub Manim slot, auto-merged/re-rendered on view. Never re-render/merge to mask a provenance bug; never run a diagnostic that triggers work on view.
- Issue 178 landed (deepDive ccc38120 / mdIngest adbbeae), V5 live pending; pre-existing failures named, not hidden.
- Issues 179/180: agy provenance adoption landed deepDive 420117ab / mdIngest 5e3846c; Issue 180 PASS live WSL. 179 closes only when merged state appears on WSL after one-way copy without re-merge.
- Issue 181 verification script built on WSL, uncommitted/unpushed pending user test-then-push; do not disturb it.

## Observed 2026-12-04 WSL test (after manual rclone copy 12:20 PST, 22 files)
- P0–P9 clear/merged. 
- P10 grey, status: "Manim ready — Mosaic run available (merge pending) — segment built from vertical Manim without 740x740 crop — click Merge now to rebuild"; player Mosaic only. This looks honest: only stale pre-crop segment exists. Verify it is truly honest and stays that way.
- P11 grey, status: "Manim ready — waiting for Mosaic run — 250-11-manim.mp4"; "Manim render on hub — design not available locally (no storyboard)". Yet hub segment+sidecar arrived in the copy (250-11-segment.mp4 born 12:20:30 WSL, sidecar present) and center player plays perfect composite (Manim+Mosaic). Status/checkbox derive from local storyboard/Mosaic-run record and ignore hub segment truth.

## Fix required
1. Hub segment+sidecar with valid fingerprint/geometry is merged truth: checkbox clear, status merged, regardless of local storyboard or local Mosaic run record. No re-merge, no writes on view.
2. P10 stale pre-crop segment remains honestly grey with precise reason and Merge now available; do not adopt it.
3. Audit status derivation for other local-record gates that can contradict hub truth; report any found.
4. Tests: P11-shaped fixture (hub segment+sidecar, no storyboard, no local run) = merged; P10-shaped (stale crop tag) = grey with reason; zero writes on view.
5. Fan-out code to mdIngest, push both only on user go; residue and Issue 181 files untouched/reported.

## Acceptance
- Builder tests pass, pre-existing failures named.
- User live WSL: P11 clear/merged without re-merge; P10 grey honest; P0–P9 unchanged. Then Issue 179 can close.

---

## Build Summary (2026-12-04)

### Clone Pull, Residue & Evidence Status (WSL)
- Pulled both WSL clones (`git pull --ff-only`) before edits:
  - `deepDive`: up to date at `1a2d670b` (`publish: clip 250-11 via ddma curator`), 0 stashes.
    - Pre-existing dirty-tree residue (untouched): `M ddma/docs/plan.json`, `M ddma/plan.json`, `M ddma/projects/episode_249/plan.json`, `M ddma/projects/episode_250/plan.json`, `?? rclone/`.
    - Uncommitted Issue 181 files present and **untouched**: `M scripts/check_fanout.py`, `?? scripts/verify_post_push.py`, `?? ingest/tests/test_verify_post_push.py`, `?? defect-specs/deepdive-spec-issue-181-post-push-verification.md`.
  - `mdIngest`: up to date at `5e3846c` (`Issue 179 follow-up: read-only legacy hub provenance adoption & vertical-crop fingerprint`), 0 stashes.
    - Uncommitted Issue 181 files present and **untouched**: `?? scripts/verify_post_push.py`, `?? ingest/tests/test_verify_post_push.py`.
- Evidence screenshots: the 3 named copies (`issue-179-wsl-beats-p10-p11-grey.png`, `issue-179-wsl-beats-p11-player-perfect-status-grey.png`, `issue-179-wsl-beats-p10-stale-segment.png`) were not found on WSL under `~/github/` or `/home/amj`; Originals live in `C:\Users\ashut\OneDrive\Pictures\Screenshots` (2026-12-04 ~17:05–17:08 PST, exact filenames not recorded — not invented).
- Windows clones untouched; zero writes to `/home/amj/gdrive/dd_hub`.

### Root Cause & Audit of Local-Record Gates
Read-only probe of WSL `/home/amj/gdrive/dd_hub/episodes/250/` and status-derivation code found:
1. **P10 verified truly honest**: `250-10-segment.json` (Dec 3 18:19) was built from vertical `250-10.mp4` without `art_crop` (`740x740+170+590`). Stays honestly grey (`needs_merge` / `stale_vertical_crop`) with Merge now available; never adopted.
2. **P11 root cause — two local-record gates masked hub truth**:
   - **Gate 1 (`ddma/beats_server.py::_h2_load_episode_plan_clips` & `_h2_patch_clip_into_master`)**: read ONLY stale local `ddma/projects/episode_250/plan.json` (where Clip 11 had `mosaic_run_id: None`), ignoring hub `dd_hub/episodes/250/plan.json` (which HAS `mosaic_run_id: "5cee49da-4122-48fa-ab90-4881d6bd0eab"`).
   - **Gate 2 (`ddma/spec_h2_composite_assembler.py::inspect_clip_merge_readiness`)**: checked `elif not has_run_id:` BEFORE `elif has_segment and segment_fresh:`, and required `has_run_file` from the local clip record even when a verified hub segment + sidecar (`250-11-segment.mp4` + `250-11-segment.json` with `250-11-infographic.mp4`, matching byte size, matching hub run size, and intact 1920x1080 footer/gutter geometry) was already present on `dd_hub`.
   - **Gate 3 (`ddma/beats.html` line 1070)**: gated the `statusLine` rendering on `if (hasManim)`, which would hide a `merged` status if a verified hub segment existed without a standalone local Manim file.
   - **Other local-record references audited (legitimate / not contradicting hub truth)**:
     - `beats.html` line 953 & 1482 (`canRerender = Boolean(lfConfigState && lfConfigState.has_storyboard)`): legitimate gate on the explicit "Re-render Manim" button (requires storyboard JSON).
     - `beats.html` line 1099 (`Manim render on hub — design not available locally (no storyboard)`): informational note only; does not gate checkbox or `merge_status.state`.
     - `beats_server.py` line 2072 (`/api/beats/set_clip_hidden`): explicit user write action for `hide_from_longform`, not a read/view path.

### Fixes Landed (mirrored byte-identical `deepDive` → `mdIngest`)
- `ddma/spec_h2_composite_assembler.py`:
  - Added read-only `_hub_segment_verified_from_sidecar()` verifying hub segment byte size, `ep`/`clip`, non-stale vertical crop (`not _is_stale_vertical_sidecar` — preserves P10 grey), no conflict with a newer `plan.mosaic_run_id`, hub run file size match when present, and `_verify_composite_segment_geometry()` (1920x1080 + intact footer divider + clean black lower gutter).
  - Updated `inspect_clip_merge_readiness()` so verified hub segment+sidecar truth (`provenance="verified_hub_sidecar"`) evaluates before `not has_manim` / `not has_run_id` / `not has_run_file`, returning `merge_state="merged"`, `ready=True` with zero writes on view.
- `ddma/beats_server.py`:
  - `_h2_load_episode_plan_clips(ep)` now reads `dd_hub/episodes/<ep>/plan.json` first (hub-first state authority, read-only), falling back to local `projects/episode_<ep>/plan.json`.
  - `_h2_patch_clip_into_master()` now calls `_h2_load_episode_plan_clips(ep)`.
- `ddma/beats.html`:
  - Allows `mState === 'merged'` to render its merged status line even without a local `hasManim` flag, and labels `verified_hub_sidecar` as `merged (hub verified read-only)`.
- `ddma/tests/test_issues_179_180_wsl_beats_links.py`:
  - Added P11-shaped test (hub segment+sidecar, no local storyboard, no local `mosaic_run_id` → `merged` / `verified_hub_sidecar`, zero writes), hub-first plan precedence test (zero writes), P10 stale vertical-crop rejection test (zero writes), and `beats.html` wiring check.

### Verification Results
- **Live WSL read-only probe (Episode 250, zero writes to `dd_hub`)**:
  - P0–P9: `merged` (`verified_cold_clone`, `ready=True`) — unchanged.
  - P10: `needs_merge` (`stale_vertical_crop`, `ready=False`) — honestly grey.
  - P11 (hub-first plan): `merged` (`verified_cold_clone`, `ready=True`).
  - P11 (forced `clip={"num": 11}`, no `mosaic_run_id`/storyboard): `merged` (`verified_hub_sidecar`, `ready=True`, `footer=137, gutter=0.0`).
- **Unit tests (0 unexpected failures)**:
  - `ddma/tests/test_issues_179_180_wsl_beats_links.py`: **19/19 OK** (both `deepDive` and `mdIngest`)
  - `ddma/tests/test_hub_first_phase0.py`: **8/8 OK**
  - `ddma/tests/test_hub_first_phase1.py`: **5/5 OK**
  - `ingest/tests/test_hub_first_phase2.py`: **7/7 OK**
  - `ddma/tests/test_hub_first_phase3.py`: **10/10 OK**
  - `ddma/tests/test_hub_manims_resolution.py`: **7/7 OK**
  - `ddma/tests/test_spec_h2_preview_hide.py`: **9/9 OK**
  - `ddma/tests/test_cutroom_published_heal_status.py`: **6/6 OK**
  - `ddma/tests/test_cutroom_issues_169_170_171.py`: **15/15 OK**
  - Pre-existing WSL failures (unchanged, named explicitly): `test_hub_selection_precedence.py` (missing `typer`), `test_manim_fresh_design_directive.py` (1 QR/render error), `test_manim_fresh_tex.py` (4 TeX/Manim errors), `test_mosaic_pipeline_recovery.py` (2 pre-existing failures), `test_spec_h2_composite_assembler.py` (5 node/render fixture errors).
- **Fan-out parity**: `python3 scripts/check_fanout.py` → `All pairs in sync.` (exit 0).
- **Pending user live WSL check**: reload Beats on WSL — confirm P11 clear/merged without re-merge, P10 honestly grey, P0–P9 unchanged.
