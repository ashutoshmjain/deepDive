# Spec — Issue 183 — P10 segment hub investigate (agy WSL, report only)

## Standing instructions
0. Pull both clones (`deepDive` and `mdIngest`); report heads/residue, never stash/delete.
1. Save spec in `deepDive/defect-specs/`; `mdIngest` no specs.
2. Append report to spec before any commit/push.
3. Screenshots originals `C:\Users\ashut\OneDrive\Pictures\Screenshots` (WSL `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`) 2026-12-05 ~08:20–08:39 PST; copies in `deepDive/defect-specs/mocks/`:
   - `issue-183-windows-p10-merged-perfect.png` (from `Screenshot 2026-12-05 081957.png`)
   - `issue-183-wsl-p10-grey-after-sync.png` (from `Screenshot 2026-12-05 082820.png`)
   - `issue-183-wsl-p10-grey-no-change.png` (from `Screenshot 2026-12-05 083942.png`)

## Problem Statement
- History: hub-first segments upload on merge (Issue 176); provenance/art_crop & P11 hub sidecar truth (Issues 179/180); two-way bisync (Issue 182).
- Finding: Windows P10 clear/perfect (`250-10-segment.mp4`, merged), WSL P10 checkbox still grey/stale after multiple bisyncs.
- Scope: **Investigate only, no fix/merge/re-render.** Inspect hub/local segment+sidecar paths, sizes, hashes, dates, `art_crop`, upload code path, lease/read-only skip, bisync logs/filters. Report root cause + fix options. No commit/push without user go.

## History lesson (last 5 days)
- 2026-12-01 Spec H2 XXXII config failures; hub selection authoritative.
- 2026-12-02 Issues 169–175; Beats Manim provenance, heal-on-view.
- 2026-12-03 Issue 176 hub-first: viewing read-only, segments+sidecars upload hub on merge, lease.
- 2026-12-04 Issues 179/180 provenance/art_crop, P11 hub sidecar truth, P10 stale; 181 verify; 182 two-way bisync.
- 2026-12-05 Windows pull `74dca334`/`fcc0d84`, P10 clear/perfect; WSL grey after bisyncs.

---

## Investigation Report (2026-12-05 — Read-Only, No Code/Hub Changes)

### 0. Clone Pull, Heads & Residue (WSL)
- Pulled both clones (`git pull --ff-only`; nothing stashed/deleted):
  - **`deepDive`**: `74dca334` (`Issue 182 follow-up: seed rclone/ files in test_verify_post_push fixture`, already up to date).
    - Pre-existing dirty-tree residue (untouched): `M ddma/docs/plan.json`, `M ddma/plan.json`, `M ddma/projects/episode_249/plan.json`, `M ddma/projects/episode_250/plan.json`, `?? rclone/bisync-filters.txt.md5`.
    - Added by this investigation (uncommitted, `deepDive` only): `defect-specs/deepdive-spec-issue-183-p10-segment-hub-investigate.md`, `defect-specs/mocks/issue-183-*.png`.
  - **`mdIngest`**: `fcc0d84` (`Issue 182 follow-up: seed rclone/ files in test_verify_post_push fixture`, clean, already up to date). Zero spec/mock files touched.
- Evidence copied to `deepDive/defect-specs/mocks/`:
  - `issue-183-windows-p10-merged-perfect.png` ← `Screenshot 2026-12-05 081957.png` (242,228 B; Windows Beats P10 selected, checkbox enabled, merged composite playing).
  - `issue-183-wsl-p10-grey-after-sync.png` ← `Screenshot 2026-12-05 082820.png` (211,707 B; WSL Beats P10 checkbox grey/disabled, P11 enabled).
  - `issue-183-wsl-p10-grey-no-change.png` ← `Screenshot 2026-12-05 083942.png` (211,728 B; WSL Beats P10 checkbox still grey/disabled after subsequent bisync).

---

### 1. Forensic Inventory: P10 Segment & Sidecar Across All Locations

| Location | File | Size (B) | mtime (PST) | MD5 | SHA256 (mp4) | Sidecar `manim_name` / `art_crop` |
|---|---|---:|---|---|---|---|
| **Windows local** (`C:\...\deepDive\ddma\clips\`) | `250-10-segment.mp4` | **9,059,299** | `2026-12-03 09:55:45.870` | `1514bed9be0f8a3282f39db262b1739c` | `9ca940f9d7eaa596...` | — |
| **Windows local** (`C:\...\deepDive\ddma\clips\`) | `250-10-segment.json` | **523** | `2026-12-03 09:55:46.013` | `4e7840379f03d6ea01befbbfd019dadf` | — | `250-10-infographic.mp4` (740x740; no `art_crop` needed) |
| **Google Drive** (`gdrive:dd_hub/episodes/250/`) | `250-10-segment.mp4` | **9,710,859** | `2026-12-03 18:19:17.182` | `4c5d41095e8a6020482e32fa6d37bf58` | `456d1137ebdf2144...` | — |
| **Google Drive** (`gdrive:dd_hub/episodes/250/`) | `250-10-segment.json` | **503** | `2026-12-03 18:19:17.598` | `20f69eec6a9a05c955b1ecd94c38379c` | — | `250-10.mp4` (1080x1920 vertical; **NO `art_crop`**) |
| **WSL `dd_hub`** (`/home/amj/gdrive/dd_hub/episodes/250/`) | `250-10-segment.mp4` | **9,710,859** | `2026-12-03 18:19:17.182` | `4c5d41095e8a6020482e32fa6d37bf58` | `456d1137ebdf2144...` | Identical to Drive |
| **WSL `dd_hub`** (`/home/amj/gdrive/dd_hub/episodes/250/`) | `250-10-segment.json` | **503** | `2026-12-03 18:19:17.598` | `20f69eec6a9a05c955b1ecd94c38379c` | — | Identical to Drive |
| **WSL local** (`/home/amj/github/deepDive/ddma/clips/`) | `250-10-segment.mp4` | **9,710,859** | `2026-12-03 18:19:17.182` | `4c5d41095e8a6020482e32fa6d37bf58` | `456d1137ebdf2144...` | Identical to Drive |
| **WSL local** (`/home/amj/github/deepDive/ddma/clips/`) | `250-10-segment.json` | **503** | `2026-12-03 18:19:17.598` | `20f69eec6a9a05c955b1ecd94c38379c` | — | Identical to Drive |

Contrast with **P11** (which works on both Windows and WSL):
- Windows local `250-11-segment.mp4` (12,265,407 B, `2026-12-04 12:06:27`) + `250-11-segment.json` (524 B, `manim_name: "250-11-infographic.mp4"`) are **byte-identical** on Google Drive and WSL `dd_hub`, and `dd_hub/episodes/250/beats_merge_outcomes.json` records P11's Windows merge (`updated_at: 1796414787.987` = Dec 4 12:06:27), whereas **`beats_merge_outcomes.json` has `P10: null`**.

Read-only readiness probe (`spec_h2_composite_assembler.inspect_clip_merge_readiness`):
- **WSL P10**: `merge_state="needs_merge"`, `provenance="stale_vertical_crop"`, `ready=False`, `reason="segment built from vertical Manim without 740x740 crop -- click Merge now to rebuild"`.
- **Windows-sim P10** (Windows `ddma/clips/` + Drive-identical `dd_hub`): `merge_state="merged"`, `provenance="verified_sidecar"`, `ready=True`, `segment_path=".../ddma/clips/250-10-segment.mp4"` (local!).

---

### 2. Root Cause (Exact Causal Chain)

1. **Windows' good P10 segment (`2026-12-03 09:55:45`, 9,059,299 B) lives ONLY in Windows local `ddma/clips/` and is NOT on `dd_hub` / Google Drive.**
   - Although hub-first Phases 0–3 (`cb561639`, adding hub upload inside `_write_segment_sidecar()`) was committed on Windows at `2026-12-03 08:39:50 PST`, P10's merge 76 minutes later (`09:55:45`) left **no hub merge outcome** (`beats_merge_outcomes.json["10"] == null`) and no hub segment on Drive — either because the running Windows `beats_server.py` had not been restarted onto `cb561639` yet, or because `_write_segment_sidecar()` silently swallowed a hub-write exception (`except Exception: pass` at `ddma/spec_h2_composite_assembler.py:940-941`).
2. **WSL's stale pre-crop P10 (`2026-12-03 18:19:17`, 9,710,859 B) was subsequently pushed to Google Drive by `bisync --resync`.**
   - On `2026-12-03 18:19:17 PST` (before Issue 179's `740x740` crop fix landed on Dec 4 06:05), WSL merged P10 from vertical `dd_hub/manims/250-10.mp4`, writing the 9,710,859 B segment + 503 B sidecar (`manim_name: "250-10.mp4"`, no `art_crop`) into WSL `/home/amj/gdrive/dd_hub/episodes/250/`.
   - On `2026-12-04 18:08 PST` (`2026-12-05T02:08:46Z`), Issue 182's `rclone bisync --resync` synced two-way and copied those exact 5 WSL files — including `episodes/250/250-10-segment.mp4` (9.261 MiB) and `250-10-segment.json` (503 B) — up to `gdrive:dd_hub/episodes/250/`.
3. **Viewing P10 on Windows on `2026-12-05 08:19:57 PST` was locally "clear/perfect" AND read-only, so it never repaired `dd_hub` and never warned of local-vs-hub divergence.**
   - In `ddma/spec_h2_composite_assembler.py:1136-1170`, `inspect_clip_merge_readiness()` sees `local_fresh_exact = True` against Windows' local `250-10-segment.{mp4,json}` and returns `merge_state="merged"` (`verified_sidecar`), completely ignoring that `hub_seg` (`dd_hub/episodes/250/250-10-segment.mp4`) is a different, stale file.
   - `ddma/beats_server.py:985-991` (`find_clip_media`) likewise serves `local_seg` because `local_infographic_sc=True` and `hub_infographic_sc=False`.
   - Upload to hub (`_write_segment_sidecar`, `spec_h2_composite_assembler.py:902-942`) runs **only** inside explicit `merge_clip_segment()` (lines 1367, 1457), never on view (by design, Issue 176 Phase 0). Because Windows showed `merged` (no "Merge now" button, no "Hub stale / out of sync" indicator), nothing ever triggered a hub upload.
4. **Bisync logs & filters are NOT at fault for P10 staying stale on `2026-12-05`.**
   - `rclone/bisync-filters.txt` only excludes `/vault/lease.json` and transient `*.tmp` / `.*.tmp` / `*.part.mp4` / `*.sync.tmp` — it does **not** exclude `*-segment.*`.
   - All 4 morning bisync runs on `2026-12-05` (`08:12:54`, `08:21:53`, `08:32:39`, `08:42:39` PST) completed cleanly with `copies=0 deletes=0 backups=0` because Drive and WSL `dd_hub` already held the identical `2026-12-03 18:19:17` stale pair.
5. **Lease / read-only skip did NOT block Windows — plus two secondary findings spotted in logs/code:**
   - **Secondary Finding A (Lease hostname collision)**: `ddma/hub_lease.py:47-51, 105-108` identifies lease holders solely by `socket.gethostname()`. Both Windows and WSL on this laptop report `"host": "amjLenovo"`, so `rclone-lease.log` shows both sides stamping `(amjLenovo/beats)` and `_is_us()` treats them as the same host (neither ever enters read-only mode against the other).
   - **Secondary Finding B (Drive 403 rate limit)**: `rclone-lease.log` and `rclone-bisync.log` show frequent `403 RATE_LIMIT_EXCEEDED` on `project_number:202264815644` (rclone's shared default OAuth client ID), causing alternating `:13` lease ticks and occasional bisync runs (`08:03:34`) to fail.
   - **Secondary Finding C (Silent hub-upload failure)**: `_write_segment_sidecar()` (`spec_h2_composite_assembler.py:940-941`) catches `except Exception: pass` with zero logging or return flag, so a failed hub upload during merge is completely invisible.

---

### 3. Fix Options (For User Decision — None Applied Yet)

#### Immediate Data Recovery for Ep 250 P10 (choose one)
- **Option D1 (Fastest, zero re-render — promote Windows' already-verified P10 to `dd_hub`)**:
  Copy Windows' verified local `250-10-segment.mp4` (9,059,299 B) + `250-10-segment.json` (523 B) into `dd_hub/episodes/250/` (either on Windows into `G:\My Drive\dd_hub\episodes\250\` or via `rclone copyto` to `gdrive:dd_hub/episodes/250/`), let bisync pull it to WSL `dd_hub` (or copy to WSL `dd_hub` and let bisync push). WSL Beats immediately turns P10 clear/merged (`verified_cold_clone`) with zero re-render.
- **Option D2 (Click "Merge now" on WSL Beats for P10)**:
  Rebuilds P10 on WSL using the post-Issue-179 `740x740+170+590` crop (`art_crop` stamped) and uploads to `dd_hub/episodes/250/`, which bisync pushes to Drive. Produces a valid cropped composite, though D1 is strictly better because Windows already has the native 740x740 `-infographic.mp4` composite.

#### Code / Architecture Fixes (Prevent Recurrence)
- **Option C1 (Recommended — Hub-Sync Honesty & Explicit "Push local segment to hub" action)**:
  1. In `inspect_clip_merge_readiness()`, also compute `hub_synced: bool` (whether `hub_seg` + `hub_sidecar` exist and match `local_seg` / are fresh on hub). Keep viewing 100% read-only.
  2. When `local_fresh_exact` is True but `hub_synced` is False (local-only or hub-stale, exactly Windows' P10 state), surface an explicit badge/notice (`Local merged — hub stale/missing`) and an explicit **"Upload to hub"** button (a user-triggered write action, respecting read-only viewing and `hub_lease.writes_allowed()`), without requiring a full re-merge.
  3. In `_write_segment_sidecar()`, log hub-upload errors (and return/surface `hub_uploaded: bool` + error reason) instead of silent `except Exception: pass`.
- **Option C2 (Harden Lease Identity — separate follow-up)**:
  Include OS/environment qualifier in `hub_lease.local_host()` (e.g., `amjLenovo-wsl` vs `amjLenovo-win`, or `platform.system()` + `/proc/version` WSL check) so Windows and WSL on the same machine do not collide as the same lease holder.
- **Option C3 (Drive API 403 Relief — separate follow-up)**:
  Configure a personal Google Cloud OAuth `client_id` / `client_secret` on the `gdrive:` rclone remote so `sync-lease.sh` (every 30s) and `sync-gdrive.sh` (every 10m) stop hitting rclone's shared default project (`202264815644`) rate limit.
