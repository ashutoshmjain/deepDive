# Spec — Issue 179 follow-up: WSL Beats provenance adoption (grey checkboxes)

Executor: agy on WSL. Windows clones stay frozen — do NOT pull this work to
Windows until the user tests it well on WSL and says so.

## Standing instructions (apply before anything else)

1. At the start of the job, save this spec file into the deepDive repo at
   `defect-specs/deepdive-spec-wsl-beats-provenance-adoption.md`
   (mdIngest is code-only — no spec files there).
2. Append the build summary to that spec file BEFORE any commit or push, so
   the summary travels in the same commit as the code.
3. Copy the evidence screenshot into deepDive `defect-specs/mocks/` at the
   start of the job (deepDive only — no mocks in mdIngest). Named copy:
   `issue-179-wsl-beats-grey-checkbox-provenance.png` (staging `~/github/`
   if present, else Brownie's copy in `defect-specs/`). Original retained in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots` (WSL
   `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`), taken
   2026-12-04 ~07:07 PST, showing Beats Episode 250 Part 1 with greyed
   checkboxes on most clips; exact original filename unknown — find by
   date/time + content, never invent a filename.

Repos: fix in deepDive (WSL working clone), mirror code to mdIngest, push
both, pull both to verify, `check_fanout.py` clean. Plan/data files only in
deepDive. Pull both before starting; report any residue explicitly, never
silently leave a dirty tree.

Hub discipline: the WSL dd_hub (`/home/amj/gdrive/dd_hub`) is a sandbox copy.
Sync-back is suspended — NEVER sync/copy WSL hub state back to Drive or
Windows. Windows/Drive remains source of truth. One server suite at a time.

## History (read before touching code)

1. Hub-first build landed 2026-12-03 (deepDive `cb561639`, mdIngest
   `baa76665`): viewing read-only (`auto_merge=0`), size+sha content
   freshness with sidecars, segments+sidecars upload to hub
   `episodes/<ep>/` on merge, jobs hub-shadow completed-wins, Workspace
   agreement panel, soft writer lease. Windows bread-and-butter PASS.
2. WSL leg found Issues 179 (Beats Manim displaced 250-0/1, missing 250-2)
   and 180 (Workspace/Cockpit links `127.0.0.1:8088` refused). Spec:
   `defect-specs/deepdive-spec-wsl-beats-manim-workspace-links.md` (with
   full history lesson — read it).
3. agy landed 179+180 on WSL: deepDive `769e5be`, mdIngest `36e7cae`;
   Brownie verified remotes + 11 shared files byte-identical, spec + 5
   mocks deepDive only.
4. User live WSL test 2026-12-04: **Issue 180 PASS** — top-right links work.
   Cutroom, Cockpit, Workspace look fine (shallow check). **Issue 179
   PARTIAL** — see finding below. User explicitly does not want Windows
   pulled until WSL is tested well.

Settled principles: hub first, cache derived, state visible, viewing
read-only; transcription never automatic; settings one source/one door;
identify a video by its footer bar; progress on initiating button for
real-time work; Dock Bottom removed; Cutroom Manim is Beats-provenance only.

## Finding — grey checkboxes, Mosaic only (Issue 179 partial)

User report (2026-12-04 ~07:07 PST, screenshot above): in Beats left pane,
clips with clear checkboxes render good; clips with greyed-out checkboxes
have no Manim rendered — only Mosaic plays in the center.

Observed pattern: clear/enabled checkboxes on **P0, P4, P8, P10**; greyed on
the other published clips. Panel text for P1: "Manim ready — Mosaic run
available (merge pending) (6 stages, 134.65s) — local segment present but
no content fingerprint -- merge once to adopt (no re-render when duration
matches)".

Plain-language diagnosis to verify: the inputs needed (Mosaic, Manim,
storyboard/design, plan) are on dd_hub, but the WSL app is not picking them
up for most clips because existing merged segments lack a content
fingerprint sidecar proving which inputs built them ("provenance" =
origin/history of the file). The code distrusts those legacy segments,
greys the checkbox, and falls back to Mosaic-only playback.

**Re-rendering the greyed clips is NOT the fix** — it would mask the
provenance bug, burn renders, and write sandbox state. The fix is
adopt/verify: prove legacy hub segments match their hub inputs and adopt
them, or serve the hub Manim/segment read-only when inputs prove out.

## Investigate before fixing (record evidence in spec summary)

1. Per published clip 250-0..250-10, inventory on the WSL hub copy:
   hub segment `episodes/250/250-{n}-segment.mp4`, its sidecar (present?
   size+sha? inputs fingerprint?), hub Manim (`episodes/250/` and/or
   `manims/250-{n}.mp4`), Mosaic master, storyboard/design, plan entry
   (duration, mosaic_run_id, stages). Same for local cache segment.
2. Explain the split exactly: why P0/P4/P8/P10 are clear and the rest grey.
   Which predicate greys the checkbox (`ddma/beats.html` + `beats_server.py`
   readiness/merge-pending logic)? Is it fingerprint absence alone, or also
   duration mismatch, missing sidecar fields, storyboard sha drift, or
   plan-copy divergence between hub and local?
3. For grey clips, can the existing segment be proven correct from hub
   inputs alone (duration, geometry via ffprobe/frame, footer bar, input
   sizes/shas)? Identify any clip where the segment is genuinely stale or
   wrong — name it, do not silently overwrite hub primaries.
4. Audit read paths: viewing/selecting a clip must write nothing (no merge,
   render, sidecar stamp, plan rewrite) unless adoption is an explicit,
   visible action. A GET is not side-effect-free in this codebase — prove
   the view path clean.

## Fix requirements

- Published clips whose hub inputs + segment prove out show clear checkbox
  and correct composite (Manim pane in place) on WSL, without re-render.
- Legacy adoption rule is content-based (size+sha/duration/geometry as
  evidence allows), deterministic, and visible: state shown to user
  distinguishes adopted-verified vs merge-pending vs genuinely stale.
- Adoption, if it stamps a sidecar/fingerprint, is either (a) computed
  read-only on the fly with zero writes on view, or (b) an explicit user
  action with progress on the initiating button — never a silent write on
  view, never a hub overwrite of primaries. State which, and why, in the
  summary.
- Genuinely stale/missing clips stay honestly grey with a precise reason;
  explicit merge path remains available. No duration-only blind adoption
  that could resurrect displaced geometry (the original Issue 179 symptom).
- No Mosaic/Manim casting, transcription, or publishing as part of this
  fix or its verification. Disposable-clip write-path test is the user's
  later call, not this spec.
- Regression tests: cold-cache fixture (hub inputs+legacy segment, no
  fingerprint, empty local cache) → adopted/served correctly, zero writes
  on view; stale-segment fixture → stays grey with reason; clear-clip
  behavior unchanged.

## Verification

- V1: Root cause + P0/P4/P8/P10-vs-grey split explained with per-clip
  inventory evidence in spec summary — not guessed.
- V2: Adoption predicate proven by tests (legacy-good adopted, stale
  rejected, zero writes on view).
- V3: Adjacent suites pass (beats, hub-first phases 0–3, 169/170/171,
  179/180 tests); pre-existing failures proven via stash rerun.
- V4: Fan-out clean; both repos pushed and pull-verified on WSL; residue
  reported explicitly. Windows NOT pulled.
- V5: No hub sync-back performed; sandbox hub writes, if any, listed.
- V6 (user, live WSL): Beats 250 published clips show clear checkboxes and
  Manim composite; top-right links still work; Cutroom/Cockpit/Workspace
  smoke check.

## Out of scope

- Issue 177 (Diagram text), Issue 168 (deferred), lease-sync cadence,
  rclone bisync re-enable, Windows pull, new clip casting.

---

## Build Summary (2026-12-04)

### Evidence Mock Captured (`defect-specs/mocks/`, deepDive only)
- Copied `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/Screenshot 2026-12-04 070219.png` (`C:\Users\ashut\OneDrive\Pictures\Screenshots\Screenshot 2026-12-04 070219.png`) -> `defect-specs/mocks/issue-179-wsl-beats-grey-checkbox-provenance.png`.

### V1 — Root Cause & Per-Clip Episode 250 Inventory (Hub + Local + Frame/Geometry Probes)

#### Checkbox predicate & exact clear-vs-grey split
- **UI predicate**: `ddma/beats.html` enables a clip's preview checkbox iff `lfMergeState[ch.clip_num].merged === true`, populated from `GET /api/beats/storyboard?ep=250&clip_num=<n>&auto_merge=0` (`merge_status.state === 'merged'`, computed by `inspect_clip_merge_readiness()` in `ddma/spec_h2_composite_assembler.py`).
- **Observed split in the screenshot**: 6 published clips had clear/enabled checkboxes (**P0, P4, P7, P8, P9, P10** — the exact 6 clips with a `dd_hub/episodes/250/250-{n}-segment.mp4` + `.json` sidecar) and 5 published clips had greyed checkboxes (**P1, P2, P3, P5, P6** — the exact 5 clips with **no hub composite segment**).
- **Center playback on grey clips**: For P1/P2/P3/P5/P6, `find_clip_media()` served read-only `dd_hub/manims/250-{n}.mp4` (the 1080x1920 vertical Manim reel, visible in the P1 screenshot with footer `DIAGRAM | deepDive podcast · Ep 250`), not a 16:9 side-by-side composite, while the top-left badge still read `MOSAIC MASTER` (the clip's Cutroom `visual_source`).

#### Per-clip inventory (Episode 250, clips 0..10 on WSL `/home/amj/gdrive/dd_hub` + `deepDive/ddma/clips/`)

| Clip | Hub `250-{n}-segment.mp4` | Hub Sidecar | Local `250-{n}-segment.mp4` | Hub `manims/250-{n}.mp4` | Hub Mosaic Run | Frame Truth (t=10s) & Footer/Gutter Probe | After Fix (`merge_state` / `provenance` / served) |
|---|---|---|---|---|---|---|---|
| **P0** | 12.8 MB, 1920x1080, 151.00s | YES (`250-0-infographic.mp4`) | 12.0 MB (displaced) | 8.3 MB, 1080x1920 | 20.0 MB | **CLEAN** (`footer=137.0`, `gutter=0.0`) | `merged` / `verified_cold_clone` / hub segment |
| **P1** | **NONE** | NO | 8.1 MB, 1920x1080, 134.67s (no sidecar) | 4.7 MB, 1080x1920 | 26.6 MB | **LOCAL DISPLACED** (`footer=7.4`, `gutter=10.2`) | `needs_merge` / `unverified_local` / hub manim |
| **P2** | **NONE** | NO | **NONE** | 5.8 MB, 1080x1920 | 28.2 MB | No segment anywhere | `needs_merge` / `missing` / hub manim |
| **P3** | **NONE** | NO | **NONE** | 6.7 MB, 1080x1920 | 18.2 MB | No segment anywhere | `needs_merge` / `missing` / hub manim |
| **P4** | 5.9 MB, 1920x1080, 154.63s | YES (`250-4-infographic.mp4`) | NONE | 4.7 MB, 1080x1920 | 22.2 MB | **CLEAN** (`footer=137.0`, `gutter=0.0`) | `merged` / `verified_cold_clone` / hub segment |
| **P5** | **NONE** | NO | **NONE** | 5.1 MB, 1080x1920 | 38.9 MB | No segment anywhere | `needs_merge` / `missing` / hub manim |
| **P6** | **NONE** | NO | 9.9 MB, 1920x1080, 159.37s (no sidecar) | 4.8 MB, 1080x1920 | 27.3 MB | **LOCAL DISPLACED** (`footer=0.0`, `gutter=0.0`) | `needs_merge` / `unverified_local` / hub manim |
| **P7** | 6.9 MB, 1920x1080, 166.67s | YES (`250-7-infographic.mp4`) | 7.5 MB (displaced) | 5.6 MB, 1080x1920 | 21.4 MB | **CLEAN** (`footer=137.0`, `gutter=0.0`) | `merged` / `verified_cold_clone` / hub segment |
| **P8** | 12.0 MB, 1920x1080, 164.67s | YES (`250-8-infographic.mp4`) | 12.9 MB (no sidecar) | 5.0 MB, 1080x1920 | 33.8 MB | **CLEAN** (`footer=137.0`, `gutter=0.0`) | `merged` / `verified_cold_clone` / hub segment |
| **P9** | 8.6 MB, 1920x1080, 172.27s | YES (`250-9-infographic.mp4`) | 9.5 MB (displaced) | 5.2 MB, 1080x1920 | 33.2 MB | **CLEAN** (`footer=137.0`, `gutter=0.0`) | `merged` / `verified_cold_clone` / hub segment |
| **P10** | 9.7 MB, 1920x1080, 166.23s | YES (`250-10.mp4`, **no `art_crop`**) | 9.7 MB (identical) | 5.6 MB, 1080x1920 | 34.5 MB | **HUB+LOCAL DISPLACED** (`footer=4.2`, `gutter=5.9`) | `needs_merge` / `stale_vertical_crop` / hub manim |

#### Key diagnostic findings
1. **No valid legacy segments were being wrongly rejected on Ep 250**: P0, P4, P7, P8, P9 are clean hub composites and are recognized as `merged` (`verified_cold_clone`). P2, P3, P5 have no composite segment anywhere yet. P1 and P6 have only unverified local cache segments that are **proven displaced** (uncropped 1080x1920 vertical overlay baked in, erasing the horizontal footer rule at `y=994`) — adopting them would have resurrected Issue 179.
2. **False-positive `merged` bug found on P10**: `250-10-segment.mp4` on WSL's hub copy was overwritten on Dec 3 18:19 *before* the Issue 179 vertical-crop fix (`crop=740:740:170:590`). Because `_segment_inputs_fingerprint` did not include `art_crop`, P10 passed `_segment_fresh_by_content` and showed a clear checkbox while playing a displaced segment.
3. **Misleading P1/P6 reason string**: The old reason `"local segment present but no content fingerprint -- merge once to adopt (no re-render when duration matches)"` implied a valid local segment existed to adopt, when in fact `loc_1`/`loc_6` are displaced and have no hub segment.
4. **Read-path audit**: `GET /api/beats/index`, `GET /api/beats/video`, `GET /api/beats/clip_media`, and `GET /api/beats/storyboard?auto_merge=0` (used by both strip poll and clip click in `beats.html`) perform **zero writes**.

### Fixes Landed (Approach (a): Read-Only On-the-Fly Verification, Zero Writes on View)

We chose **option (a) — read-only on-the-fly provenance verification with zero writes on view** — because it preserves the Phase 0 read-only view invariant, works safely under a foreign writer lease or read-only/sandboxed hub, and never mutates hub primaries on browse. Explicit **Merge now** / **Re-merge** remains available to build or stamp segments.

- `ddma/spec_h2_composite_assembler.py`:
  - Added `VERTICAL_ART_CROP_TAG = "740x740+170+590"` to `_segment_inputs_fingerprint` whenever `is_vertical_manim_video(manim_p)` is True, and `_is_stale_vertical_sidecar()` to reject pre-crop-fix vertical segments (catches P10 immediately; `-infographic.mp4` sidecars unchanged).
  - Added read-only `_verify_composite_segment_geometry(seg_path, seg_dur)` (in-process cached by `(path, size, mtime_ns)`): verifies exact `1920x1080` dimensions + unbroken horizontal footer divider rule at `y=985..1009, x=260..920` (`row_mean >= 40.0`) + clean black lower gutter at `y=935..985, x=220..960` (`mean <= 2.0`). Clean composites measure `footer=137.0 / gutter=0.0`; displaced 1080x1920 overlays measure `footer<=7.4`.
  - Added read-only `_hub_segment_adoptable_legacy()` for legacy sidecar-less hub segments: adopts read-only (`merge_state="merged"`, `provenance="adopted_legacy_hub"`, zero writes) iff hub segment + both inputs exist, duration matches expected duration within `1.5s`, and `_verify_composite_segment_geometry` passes. Stale/displaced legacy hub segments stay `needs_merge` (`provenance="stale_legacy_hub"`) with the exact failure reason.
  - Added explicit `provenance` field (`verified_cold_clone`, `verified_sidecar`, `adopted_legacy_hub`, `stale_vertical_crop`, `stale_legacy_hub`, `unverified_local`, `inputs_changed`, `missing`) and accurate, non-misleading `reason` strings.
- `ddma/beats_server.py`:
  - `find_clip_media()` now rejects stale vertical-without-crop sidecars (P10) and geometry-checks sidecar-less hub segments before serving, falling back to read-only `dd_hub/manims/{ep}-{c}.mp4` for displaced segments.
  - `GET /api/beats/storyboard` includes `provenance` in `merge_status`.
- `ddma/beats.html`:
  - Propagates `provenance` and `reason` into `lfMergeState` (both strip poll and clip click), distinguishes `adopted legacy hub segment (verified read-only)` from `merged` in the status line, and surfaces the exact reason in disabled checkbox tooltips.
- `ddma/tests/test_issues_179_180_wsl_beats_links.py`:
  - Added `TestIssue179ProvenanceAdoption` (5 new tests): cold-cache legacy hub adoption with zero writes, occluded-footer legacy rejection, duration-mismatch legacy rejection, P10 stale vertical-without-crop rejection + post-crop acceptance, and `beats.html` provenance wiring.

### Verification Results
- **V2 + V3 (all suites pass, 0 failures)**:
  - `ddma/tests/test_issues_179_180_wsl_beats_links.py`: **16/16 OK** (both `deepDive` and `mdIngest`)
  - `ddma/tests/test_hub_first_phase0.py`: **8/8 OK**
  - `ddma/tests/test_hub_first_phase1.py`: **5/5 OK**
  - `ingest/tests/test_hub_first_phase2.py`: **7/7 OK**
  - `ddma/tests/test_hub_first_phase3.py`: **10/10 OK**
  - `ddma/tests/test_cutroom_published_heal_status.py`: **6/6 OK**
  - `ddma/tests/test_cutroom_issues_169_170_171.py`: **15/15 OK**
  - `ddma/tests/test_hub_manims_resolution.py`: **7/7 OK**
  - `ddma/tests/test_spec_h2_preview_hide.py`: **9/9 OK**
  - `ddma/tests/test_spec_h2_composite_assembler.py::TestSegmentBuild`: **7/7 OK**
- **V4 (fan-out & parity)**: `python3 scripts/check_fanout.py` -> `All pairs in sync.` (exit 0). Only the 4 shared code files mirrored to `mdIngest` (no specs, no mocks, no media). Windows clones NOT pulled.
- **V5 (hub discipline)**: Zero hub sync-back performed. Zero writes to `/home/amj/gdrive/dd_hub` during investigation, fix, or verification.
- **Pre-existing dirty-tree residue in `deepDive` (untouched, not committed)**:
  - `M ddma/docs/plan.json`
  - `M ddma/plan.json`
  - `M ddma/projects/episode_249/plan.json`
  - `M ddma/projects/episode_250/plan.json`
  - `?? rclone/` (`rclone/sync-gdrive.sh`)
- **V6**: Pending user's live WSL check (P0/P4/P7/P8/P9 clear with clean composites; P1/P2/P3/P5/P6/P10 honestly grey with precise reason and **Merge now** available to build clean composites from hub inputs without Manim re-render).
