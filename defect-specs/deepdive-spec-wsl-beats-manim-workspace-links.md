# Spec — Issues 179+180: WSL Beats Manim displaced/missing; Workspace links 127.0.0.1 refused

## Standing instructions (apply before anything else)

1. At the start of the job, save this spec file into the deepDive repo at
   `defect-specs/deepdive-spec-wsl-beats-manim-workspace-links.md`
   (mdIngest is code-only — no spec files there).
2. Append the build summary to that spec file BEFORE any commit or push, so the
   summary travels in the same commit as the code.
3. Copy the evidence screenshots/mocks into deepDive `defect-specs/mocks/` at
   the start of the job (deepDive only — no mocks in mdIngest). Sources are in
   staging (`C:\Users\ashut\OneDrive\Desktop\github\` / WSL `~/github/`) if
   present there, else the originals retained in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots` (user never deletes
   screenshots; taken 2026-12-03 ~18:26 PST; exact original filenames not
   recorded — find by date/time + content, never invent a filename). Named
   copies: `issue-179-wsl-beats-250-0-manim-displaced.png`,
   `issue-179-wsl-beats-250-1-manim-displaced.png`,
   `issue-179-wsl-beats-250-2-no-manim.png`,
   `issue-180-wsl-workspace-127-refused.png`,
   `issue-180-wsl-workspace-localhost-ok.png`.

Repos: fix in deepDive (working clone), mirror code to mdIngest, push both,
pull both to verify, `check_fanout.py` clean. Plan/data files only in deepDive.
Pull both before starting; report any residue explicitly, never silently leave
a dirty tree. Do NOT start servers, re-render Manim/Mosaic, transcribe, or
publish as part of verification unless a step below explicitly requires a
local probe; the user's live WSL check is the final gate.

## Context

Hub-first build landed 2026-12-03 (deepDive `cb561639`, mdIngest `baa76665`);
Windows bread-and-butter PASS (clip 250-10 built flawlessly). User then did the
WSL leg: pulled both, `rclone copy gdrive:dd_hub /home/amj/gdrive/dd_hub`
(one-way; sync-back suspended), started servers. Workspace panel correct:
effective hub `/home/amj/gdrive/dd_hub` (Workspace selection), stale
`DD_HUB_ROOT=/mnt/gdrive/workspace` ignored, sources agree, lease writer
`amjLenovo/beats` live. Two defects found (Bug Tracker Issues 179, 180).

## Issue 179 — WSL Beats Manim displaced (250-0, 250-1), missing (250-2)

Report (user screenshots, 2026-12-03 ~18:26 PST): Beats Studio Episode 250 on
WSL — clip 250-0 Manim present but displaced downward in the composite player;
250-1 likewise displaced; 250-2 no Manim/formula visible at all. Clips 0–10
show Published; Manim design panel/stages load. This is the Issue 176 family
(WSL Beats view doing work / wrong segment geometry) after the hub-first fix —
viewing must show published truth, zero writes on view.

Investigate before fixing (record findings in the spec summary):

1. Segment provenance per clip 0/1/2: which file the player actually served —
   hub `episodes/250/250-{n}-segment.mp4` (+ sidecar) vs local cache segment
   vs freshly merged on view. Check sidecar size+sha content rule actually
   matched; a stale/legacy local segment adopted by duration-only (±1s) is a
   prime suspect for displaced geometry.
2. Geometry: ffprobe served segment + Manim + Mosaic inputs (dimensions,
   SAR/DAR); extract one frame each (ffmpeg, local probe only) and compare
   Manim pane position against the settled layout (740×740 boxes at
   (220,130)/(960,130), host strip top). Determine whether displacement is
   baked into the segment file or a player/CSS scaling artifact in
   `ddma/beats.html`.
3. Clip 2: why no Manim — missing hub manim/segment, storyboard present but
   render absent, content-rule rejection, or merge-pending state shown as
   blank instead of the hub render. Beats must show the hub Manim read-only
   when it exists (Issue 175), never a blank/black hole.
4. Relevant code: `ddma/beats_server.py` (storyboard/segment serving,
   auto_merge gating, hub segment reuse), `ddma/longform_video_engine.py`
   (composite geometry/overlay), `ddma/beats.html` (player layout).

Fix requirements:

- Viewing a published clip on WSL shows the correct composite: Manim pane in
  place, not displaced; clip 2 shows its Manim/formula.
- No render/merge/rewrite triggered by viewing (Phase 0 invariant holds);
  any needed rebuild is explicit/background per existing rules, with progress
  on the initiating button.
- If a bad segment is baked in the hub, say so in the summary with evidence
  (hash/frame) and regenerate only via the explicit merge path — do not
  silently overwrite hub primaries, do not delete existing Manim/library
  files.
- Regression test: cold-cache fixture (hub segment+sidecar present, local
  cache empty/stale) serves hub geometry unchanged, zero writes on view;
  missing-Manim state is explicit, not blank.

## Issue 180 — Workspace/Cockpit links 127.0.0.1:8088 refused on WSL

Report: from Beats/Cutroom top-right, Workspace and Cockpit land on
`127.0.0.1:8088` → ERR_CONNECTION_REFUSED; Cutroom/Docs load fine; Workspace
itself runs fine at `localhost:8088`.

Verified in code at deepDive master: `ddma/workspace-link.js` (mirrored
byte-identical in `ingest/workspace-link.js`) derives links from
`window.location.hostname` — Beats opened via `127.0.0.1:8001` produces
`http://127.0.0.1:8088/`, which WSL2 port forwarding refuses while
`localhost:8088` works. Also audit the Curator Workspace button path
(`ddma/curator.html` → POST `/api/cockpit/launch` → `cockpit_url`) and any
server-side URL construction for the same 127.0.0.1 leak.

Fix requirements:

- Normalize loopback hostnames (`127.0.0.1`, `::1`) to `localhost` when
  building cross-app links in both `workspace-link.js` copies (keep them
  byte-identical), and in any server-returned `cockpit_url`.
- Non-loopback hostnames (LAN/Docker/cloud) must keep working unchanged —
  do not hardcode localhost for remote hosts.
- Audit all four apps' top-right links (Workspace/Cockpit/Cutroom/Beats/Docs)
  for the same pattern; one shared definition, no per-app hardcoding.
- Test: link builder unit/probe for hostnames `127.0.0.1`, `localhost`,
  `::1`, and a LAN hostname.

## Verification

- V1: Issue 180 link normalization proven by test/probe (all hostname cases).
- V2: Issue 179 root cause identified with evidence (provenance + ffprobe +
  frame), recorded in spec summary — not guessed.
- V3: cold-cache view fixture: correct geometry served, zero writes on view.
- V4: existing adjacent suites pass (beats/hub-first phase0–3, heal,
  169/170/171); pre-existing failures proven pre-existing via stash rerun.
- V5: fan-out clean; both repos pushed and pull-verified; residue reported.
- V6 (user, live WSL): Beats 250-0/1/2 Manim in place and visible;
  Workspace/Cockpit top-right links open from Beats and Cutroom.

## Out of scope

- Issue 177 (Diagram text not rendered), Issue 168 (deferred Cutroom cut),
  lease sync cadence, rclone bisync re-enable. Do not touch plan/content/
  media/settings beyond what the fix requires.

## History lesson for agy (last 4–5 days — read before touching code)

You are picking up a fast-moving sequence. Do not re-litigate settled decisions,
do not reintroduce removed behavior, and do not treat a symptom fix as done
until the live WSL check passes. Tracker: `~/workspace/deepdive/BUG-TRACKER.md`
(Brownie's copy); specs live in deepDive `defect-specs/`.

### How we got here

1. **WSL re-clone disposition (2026-12-01)** — three destinations settled:
   dd_hub = episode data/audio/beats/clips/vault; GitHub = code/research/
   specs/mocks/published clip mp4s; repo-local untracked = regenerable cache.
   Rule: GitHub iff a fresh setup needs it. Report:
   `defect-specs/deepdive-report-wsl-reclone-disposition.md`.
2. **Spec H2 XXXII — first WSL config test FAILED (2026-12-01)**
   (`deepdive-spec-h2-wsl-config-test-failures.md`, Summary I): Cutroom
   Manim-green/Mosaic-violet semantics, Cockpit 251 master "Not Rendered",
   Beats "no clip data" (ddma resolvers never read `ingest/settings.json`).
   Fix landed; blue = available, green+✓ = active only. Note: the Issue 1
   mock on GitHub is the wrong (Ep 249) screenshot — known, fix pending,
   don't use it as evidence.
3. **Issue 168 (2026-12-02, DEFERRED)** — Cutroom "cut selected speech" at
   clip level; concrete pain was 250-8 manual segment split (192.91s segment,
   200.86s clip → 02:49). Mock required before fixing; not now.
4. **Issues 169+170+171 trio (landed deepDive `edddbaaf`, mdIngest
   `276adcbc`)** — 169: System Notice modal trapped user (dead settings DOM
   threw in init before alert setup; init now fault-isolated). 170: Dock
   Bottom REMOVED by user decision — side-by-side transcript only, never
   resurrect it. 171: Cutroom Manim is Beats-provenance only — "Manim
   available" previews the Beats render read-only, otherwise greyed out;
   library stitch black hole closed (`/render-local-infographic` 410).
   The library concept is ruled broken; do not rebuild Manim in Cutroom.
5. **Issues 172+173 (landed `44e6dfbe`/`6422b3d7`)** — stale
   `DD_HUB_ROOT=/mnt/gdrive/workspace` in `~/.bashrc` overrode Workspace
   selection. Fix: selection-first resolution everywhere, env is seed/fallback
   only, conflict visible. The stale bashrc line is deliberately left
   untouched as the reproduction case — your fix must work with it present;
   never edit the user's shell rc files.
6. **Issue 175 (landed `340c7075`/`fe8ce1f5`)** — Beats missed hub
   `manims/{ep}-{n}.mp4` slot entirely ("No Manim yet" on WSL). Hub manims
   are now a candidate; design-missing state is explicit.
7. **Issue 174 (landed `c39bfb59`/`c6ce6afe`)** — published clips showed
   Mosaic Failed/95% on WSL; project-load heal compiled because local master
   was missing. Fix: hub/published ground truth wins, no heal-compile on
   view for hub-backed clips, stale jobs don't mask truth. Lesson: a GET is
   not side-effect-free in this codebase — audit read paths for writes.
8. **Issue 176 (2026-12-03)** — WSL Beats auto-merged/re-rendered on view
   (missing local merged-segment cache), Manim halfway down screen with own
   host strip. This was the hub-first trigger: stop bucket-fixing.
9. **Hub-first assessment (deepDive `68421d58`, spec only)** —
   `deepdive-spec-hub-first-impact-assessment.md`: Beats was the only app
   whose view path renders; mtime freshness breaks under copy/mount/Docker;
   `mosaics/`+`manims/` aliases originated as mobile-review folders, became
   second truth. Phases 0–3 defined; no Phase 4.
10. **Hub-first build (landed `cb561639`/`baa76665`, one commit per repo)**
    — Phase 0 viewing read-only (`auto_merge=0`, size+sha content freshness
    with sidecars, no copy-on-read); Phase 1 segments+sidecars upload to hub
    `episodes/<ep>/`, jobs hub-shadow completed-wins, `mosaics/` export-only;
    Phase 2 Workspace agreement/presence panel (read-only); Phase 3
    `vault/lease.json` writer lease (20s heartbeat, 90s stale, explicit
    takeover via Workspace UI only, read-only default for non-owner).
    Windows bread-and-butter PASS (250-10 flawless). Issues 179/180 are the
    WSL-leg findings — your job.
11. **Issue 177 (OPEN, out of scope)** — Diagram text not rendered in Manim
    (250-10). **Issue 178 (landed `ccc38120`/`adbbeae`)** — mempool long-slug
    icons off-card, CSS ellipsis fix; user's live delete check pending.

### Settled principles you must not break

- **Hub first, cache derived, state visible, viewing read-only.** dd_hub is
  truth; local cache disposable; viewing never heals/renders/transcribes/
  publishes/rewrites plan.
- **Lease/agreement:** agreement panel shows effective hub + provenance;
  lease is soft (warn + read-only + explicit takeover, never hard lock).
  With separate rcloned hub copies the lease only acts on the copy it sees;
  it protects a shared/synced hub. Don't "fix" lease semantics in this job.
- **WSL copy discipline:** sync is SUSPENDED (cron commented out; old rclone
  rejects `--conflict-resolve` flags and the script masked failure with
  exit 0). Manual one-way `rclone copy gdrive:dd_hub /home/amj/gdrive/dd_hub`
  only — WSL changes must never propagate back to Drive/Windows. One server
  suite at a time; full episode start-to-end on one server; soft lease, no
  hard-coded single-episode lock.
- **Transcription never automatic** — deliberate Cockpit trigger only; one
  transcription at podcast stage, clips reuse it.
- **Settings:** one source (hub vault), one door (left-pane bottom), never
  top-right header. **Research tab IS the mdbook served** — one view.
- **Identify a video by its footer bar**, never visuals alone. Manim footer:
  left archetype, right `deepDive podcast · Ep {ep}`; 740×740 panes.
- **Progress rule:** real-time work shows live progress/% on the initiating
  button, async, never locks screen.

### Clone / push-pull / evidence rules

- Pull BOTH deepDive and mdIngest before starting; fix in deepDive, mirror
  code to mdIngest, push both, pull both to verify, `check_fanout.py` clean.
  mdIngest is code-only: no specs, mocks, plan/data files there.
- One clone at a time; commit+push when done; report residue (modified plan
  files, untracked storyboards, `rclone/` script) explicitly — never stash,
  delete, or silently commit residue to make the tree look clean.
- Standing header above applies: save spec into deepDive `defect-specs/` at
  start, append build summary BEFORE commit/push, copy mocks into
  `defect-specs/mocks/` (deepDive only).
- **Screenshot convention:** originals stay forever in
  `C:\Users\ashut\OneDrive\Pictures\Screenshots` (WSL
  `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`). Reference exact
  filename when known, else date/time + content description. Never invent a
  filename, never ask the user to re-download what he already keeps.
- Never trust your own report: Brownie verifies heads, file lists, fan-out
  parity, spec+mocks at the remote. State pre-existing test failures only
  with stash-rerun proof.

---

## Build Summary (2026-12-04)

### Evidence Mocks Captured (`defect-specs/mocks/`, deepDive only)
Copied from `C:\Users\ashut\OneDrive\Pictures\Screenshots\` (`/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`):
- `Screenshot 2026-12-03 181944.png` -> `defect-specs/mocks/issue-179-wsl-beats-250-0-manim-displaced.png`
- `Screenshot 2026-12-03 182024.png` -> `defect-specs/mocks/issue-179-wsl-beats-250-1-manim-displaced.png`
- `Screenshot 2026-12-03 182051.png` -> `defect-specs/mocks/issue-179-wsl-beats-250-2-no-manim.png`
- `Screenshot 2026-12-03 182115.png` -> `defect-specs/mocks/issue-180-wsl-workspace-127-refused.png`
- `Screenshot 2026-12-03 182547.png` -> `defect-specs/mocks/issue-180-wsl-workspace-localhost-ok.png`

### Issue 179 — Root Cause Investigation (Provenance + ffprobe + Frames)

1. **Clip 0 (`250-0`) — Displaced Manim**:
   - **Hub primary is clean**: `/home/amj/gdrive/dd_hub/episodes/250/250-0-segment.mp4` (12,845,444 bytes, Dec 3 09:52, `sha256: e347dd3182f67ff9c925aac87b79404a447de9745481a5f56e9b1a0c07089298`, 1920x1080, 151.0s) + sidecar `250-0-segment.json` authored on Windows from `250-0-infographic.mp4` (8,937,528 bytes) + `250-0-mosaic-54b3ea3a-7532-425d-b083-899a314d4d6c.mp4` (20,014,805 bytes, 1080x1080). Extracted frame at t=8s confirms settled layout: single top host strip (`SATOSHA / SATOSHI`), 740x740 Manim cleanly at `(220, 130)`, 740x740 Mosaic at `(960, 130)`, footer `ANCHOR | deepDive podcast · Ep 250`.
   - **Why WSL served a displaced segment**: On WSL, `250-0-infographic.mp4` is absent locally, so `resolve_manim_infographic_for_merge` fell back to `/home/amj/gdrive/dd_hub/manims/250-0.mp4` (8,265,018 bytes, **1080x1920 DAR 9:16 portrait compiled reel**). `_segment_inputs_fingerprint` hashed `manim_name="250-0.mp4"` (plus WSL's local storyboard `design_sha`), causing `_segment_fresh_by_content` to reject the clean hub segment (`merge_state="needs_merge"`). Then `GET /api/beats/storyboard` ignored explicit `auto_merge=0` because of `or _h2_should_auto_merge(_last_outcome, readiness)` and spawned a background merge on view at Dec 3 18:19, writing `/home/amj/github/deepDive/ddma/clips/250-0-segment.mp4` (11,994,681 bytes, `sha256: 49c01e7c044982df56c8148504b0ed0c753309facc0b8530a26ab099f9c63781`).
   - **Geometry bug baked into segment file (not CSS)**: `segment_filter` passed `[1:v]setsar=1[art]` with no crop/scale into `overlay=220:130`. Feeding a 1080x1920 vertical compiled reel (`ddma.py` pads the 740x740 square at `(170, 590)` below its own host strip and captions) placed the reel's own `SATOSHA / SATOSHI` strip at y~480 (clipped to `SATOSH` at x=960 by the Mosaic overlay) and pushed the Manim graphic off the bottom of the 1080p frame. `find_clip_media` then picked the newer-mtime broken local segment over the clean hub segment.

2. **Clip 1 (`250-1`) — Displaced Manim**:
   - No hub `250-1-segment.mp4` exists. Local cache `/home/amj/github/deepDive/ddma/clips/250-1-segment.mp4` (8,078,938 bytes, Dec 3 05:47, 1920x1080, 134.67s, **no sidecar**) had the same displaced 1080x1920 geometry baked in (verified by extracted frame at t=6s). `find_clip_media` served that unverified local file; additionally, `merge_clip_segment`'s duration-only (±1s) adopt path would have adopted and uploaded it if merged.

3. **Clip 2 (`250-2`) — No Manim Visible**:
   - Neither hub nor local has `250-2-segment.mp4`. Hub DOES have `/home/amj/gdrive/dd_hub/manims/250-2.mp4` (5,833,839 bytes, 1080x1920, verified frame at t=6s shows `LOGIC BOMB` + `FORMULA | deepDive podcast · Ep 250`).
   - `find_clip_media` never checked `dd_hub/manims/{ep}-{c}.mp4`, falling through to `dd_hub/episodes/250/250-2.mp4` (the Mosaic-only short, 7,393,261 bytes) for the top player.

4. **Hub-side note on Clip 10 (`250-10`)**:
   - During the Dec 3 18:19 WSL view, the same auto-merge-on-view bug also overwrote WSL's local hub copy `/home/amj/gdrive/dd_hub/episodes/250/250-10-segment.mp4` (9,710,859 bytes, `sha256: 456d1137ebdf21448e5e0044fea91ffa2d7a240cdb01c0054c5c354eabcc558a`, `manim_name: "250-10.mp4"`) with the displaced 1080x1920 layout (verified by extracted frame at t=8s). Because WSL rclone sync-back is suspended, Google Drive / Windows is unaffected; re-copying from Drive (`rclone copy gdrive:dd_hub /home/amj/gdrive/dd_hub`) or clicking **Re-merge** after this fix will restore clean geometry. We did not touch `/home/amj/gdrive/dd_hub/`.

### Issue 179 — Fixes Landed
- `ddma/spec_h2_composite_assembler.py`:
  - Added `probe_video_dimensions`, `is_vertical_manim_video`, and `art_is_vertical` support in `segment_filter` / `build_segment_cmd`: when merging from a 1080x1920 vertical Manim reel, crops the exact 740x740 pane (`crop=740:740:170:590,setsar=1`) matching `ddma.py`'s vertical pad geometry (verified with ffmpeg probe frame on `hub/manims/250-1.mp4`); default square path unchanged.
  - Skipped duration-only legacy adopt in `merge_clip_segment` when `art_is_vertical` is True so displaced legacy local segments are rebuilt cleanly on explicit merge.
  - Added `_hub_segment_fresh_for_cold_clone` and sidecar-per-file evaluation in `inspect_clip_merge_readiness`: a hub segment+sidecar authored from `-infographic.mp4` whose `ep`/`clip`/`run_name`/`run_size`/`expected_duration`/`segment_size` match is recognized as `merged` on a cold clone (even when a stale/vertical-fallback local cache segment exists), with zero writes on view.
- `ddma/beats_server.py`:
  - `find_clip_media` now evaluates segment sidecars (preferring a valid `-infographic.mp4`-authored hub segment over stale/fallback local cache, never picking by mtime alone), refuses unverified sidecar-less local segments on cold clones when hub `manims/{ep}-{c}.mp4` exists, and includes `dd_hub/manims/{ep}-{c}.mp4` before Mosaic-only shorts when no composite segment exists.
  - `GET /api/beats/storyboard` now strictly honors explicit `auto_merge=0` (never spawns background merges on view).
- `ddma/beats.html`:
  - Clip-click storyboard fetch now passes `&auto_merge=0` (matching the chapter-strip poll) so viewing is strictly read-only.

### Issue 180 — Root Cause & Fixes Landed
- Root cause: `ingest/landing.html:108`, `ingest/server.py:313`, and `ingest/server.py:6166` launched Beats Studio at `http://127.0.0.1:8001/beats.html`, and `workspace-link.js` (`ddma/` + `ingest/`) derived cross-app links directly from `window.location.hostname` without loopback normalization — producing `http://127.0.0.1:8088/`, which WSL2 port forwarding refuses while `localhost:8088` works. `ddma/scratch/run_curator.py` (`POST /api/cockpit/launch`) had the same `127.0.0.1` fallback and naive `.split(':')[0]` host parsing.
- Fixes:
  - `ddma/workspace-link.js` & `ingest/workspace-link.js` (byte-identical): added `normalizeLoopbackHost` (`""`, `127.0.0.1`, `::1`, `[::1]`, `localhost` -> `localhost`; non-loopback LAN/Docker/cloud hostnames unchanged) across `workspaceBaseUrl`, `cutroomBaseUrl`, and `beatsBaseUrl`, with Node/browser exports for unit testing.
  - `ddma/shared-settings.js` & `ingest/shared-settings.js` (byte-identical): applied the same loopback normalization in `cutroomBaseUrl()`.
  - `ddma/scratch/run_curator.py`: added `_normalize_loopback_host(host_header)` (handles IPv4, bracketed/unbracketed IPv6, empty, and LAN hosts) for `POST /api/cockpit/launch` -> `cockpit_url`.
  - `ingest/landing.html` & `ingest/server.py`: replaced hardcoded `http://127.0.0.1:8001/beats.html` URLs with `http://localhost:8001/beats.html`.

### Verification Results
- **V1 + V3** (`ddma/tests/test_issues_179_180_wsl_beats_links.py`): 11/11 PASS in both `deepDive` and `mdIngest` (hostname normalization via Node for `127.0.0.1`, `localhost`, `::1`, `[::1]`, `""`, `192.168.1.42`, `studio.local`; Curator host normalizer; cold-cache empty + stale-local zero-write fixtures; clip 1/2 fallback; explicit `no_manim`; vertical crop filter).
- **V2 (live read-only probe on Ep 250 clips 0/1/2)**:
  - Clip 0: `merge_state=merged`, serves `/home/amj/gdrive/dd_hub/episodes/250/250-0-segment.mp4`.
  - Clip 1: `merge_state=needs_merge`, serves `/home/amj/gdrive/dd_hub/manims/250-1.mp4` (read-only hub Manim until explicit merge).
  - Clip 2: `merge_state=needs_merge`, serves `/home/amj/gdrive/dd_hub/manims/250-2.mp4` (read-only hub Manim/formula).
- **V4 (adjacent suites)**:
  - `test_hub_first_phase0.py`: 8/8 OK
  - `test_hub_first_phase1.py`: 5/5 OK
  - `test_hub_first_phase2.py`: 7/7 OK
  - `test_hub_first_phase3.py`: 10/10 OK
  - `test_cutroom_published_heal_status.py`: 6/6 OK
  - `test_cutroom_issues_169_170_171.py`: 15/15 OK
  - `test_hub_manims_resolution.py`: 7/7 OK
  - `test_spec_h2_preview_hide.py`: 9/9 OK
  - `test_spec_h2_composite_assembler.py::TestSegmentBuild`: 7/7 OK
- **V5 (fan-out & parity)**: `python scripts/check_fanout.py` -> `All pairs in sync.` (exit 0).
- **Pre-existing dirty tree residue in `deepDive` (untouched, not committed)**:
  - `M ddma/docs/plan.json`, `M ddma/plan.json`, `M ddma/projects/episode_249/plan.json`, `M ddma/projects/episode_250/plan.json`, `?? rclone/`.
- **V6**: Pending user's live WSL check.
