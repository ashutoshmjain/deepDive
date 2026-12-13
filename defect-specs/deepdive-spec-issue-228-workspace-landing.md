# Issue 228 — Workspace landing page

## Step 0 / standing
Pull deepDive + mdIngest, heads/residue, never stash/delete. Fix deepDive, mirror shared code/tests, spec/mock/summary deepDive only, push/pull both, full smoke, verify 5/5. Mock: `defect-specs/mocks/issue-228-workspace-landing.html` (user approved layout; stats placeholders).

## Design
Workspace = envelope/landing, mission control for knowledge river, not server admin.
1. Hero latest episode cover/title + Continue where you left off + hub health.
2. Stats boxes live-counted hub-first, never hardcoded: research pages, podcasts, clips published, longform films, media hours, platforms. Read-only, no heal-on-view, cache sane.
3. River strip Web → Audio → Shorts → Longform with counts/status.
4. App cards one clear line:
- Cockpit: Research in. Episode out.
- Cutroom: Precision clips under three minutes.
- Beats Studio: Longform film, beat by beat.
- Research: The published knowledge river.
5. Recent work/latest publish/next unfinished step if reliably derivable.
6. Quiet footer hub/sync/lease/server dots; ports technical detail only.
Preserve suite start/retry/status, settings rules, navigation. Responsive, no overflow.

## Verify
Real hub counts auditable vs source, empty/fresh hub graceful, app launch/status, full smoke, verify 5/5, residue explicit. Executor agy WSL.
Full-page mock v2 includes current research text upload/paste and base-audio upload functions, preserved exactly; transcription never auto-starts. Login placeholder top-right (local workspace identity, future auth, no fake security). Settings: no Workspace settings door per standing rule; footer pointer only, same settings bottom-left inside Cockpit/Cutroom/Beats.


---

## Build Summary

### 1. Mock & Design Alignment
- Approved mockup saved to `defect-specs/mocks/issue-228-workspace-landing.html` (`deepDive` only; `mdIngest` code-only).
- Redesigned Workspace (`ingest/landing.html`) as mission control for the knowledge river while preserving 100% of existing functionality (research file drop + paste, base-audio upload without auto-transcription, suite launch/retry/status, hub folder picker & lease takeover tucked cleanly in the quiet footer drawer, no Workspace settings door — footer pointer only).

### 2. Hub-First Live Overview API (`ingest/server.py`)
- Added `compute_workspace_overview(hub_root, src_dir, use_cache=True)` + `_find_episode_cover_readonly()` (100% read-only, zero heal-on-view, 30s TTL cache, graceful zero-state on empty/missing hub).
- Added `GET /api/workspace/overview` and `GET /api/workspace/episode_cover?ep=<ep>`.
- **Real hub audit (verified live on `/home/amj/gdrive/dd_hub` + `deepDive/src`)**:
  - `research_pages`: `125` (from `src/SUMMARY.md` excluding `cover.md`/`mempool.md`)
  - `podcasts`: `5` (real episodes with `podcast_urls.json`, `transcription.json`, or base audio in `dd_hub/inputs/<ep>`)
  - `clips_published`: `117` (deduplicated across hub `plan.json` `published: true` and `src/ddma/docs/episodes/*/clips/*.mp4`)
  - `longform_films`: `2` (hub longform masters)
  - `media_hours`: `9.1h` (summed from JSON durations; zero `ffprobe` latency)
  - `platforms`: `6` (`apple_podcasts`, `fountain`, `spotify`, `web`, `youtube`, `youtube_music`)
  - `latest_episode`: `253 : Reimagining Logic` (`Web ✓ · Audio ✓ · Clips 3/16 · Longform candidate`, `Continue clips in Cutroom (3/16) →`), ignoring synthetic `998`/`999` fixture folders.

### 3. Workspace Landing Page (`ingest/landing.html`)
- **Header**: `deepDive Workspace` + hub connection subtitle + top-right local workspace identity pill (`Login placeholder`, no fake security).
- **Hero + 6 Live Stats**: Latest episode cover (or amber-violet-cyan gradient), live `Continue where you left off →` link, recent episodes strip, and 6 live-counted stat boxes.
- **Knowledge River Strip**: `🌐 Web` → `🎙 Audio` → `✂️ Shorts` → `🎬 Longform` with live counts.
- **4 App Cards** with exact one-line copy + live suite status dots & click-to-retry:
  - Cockpit: *Research in. Episode out.*
  - Cutroom: *Precision clips under three minutes.*
  - Beats Studio: *Longform film, beat by beat.*
  - Research: *The published knowledge river.*
- **Two-column Inputs**: Start with research (slug selector, drop zone `.py/.md/.txt`, paste textarea + `Save to hub`, `Open Cockpit`, `Sync inputs`) and Add episode audio (episode selector, drop zone `.m4a/.mp3/.wav/.ogg/.aac`, `Upload audio`, explicit *"Upload only. Transcription starts deliberately in Cockpit—never automatically."*).
- **Quiet Footer**: Hub synced · Lease status · 4 server dots · expandable `Workspace details ▾` drawer (folder picker, agreement/presence, takeover, test) · right-aligned settings pointer (`Settings live inside Cockpit / Cutroom / Beats · bottom-left`).

### 4. Verification
- `ingest/tests/test_issue_228_workspace_landing.py`: **3/3 OK** (seeded live hub counts + read-only check, empty hub graceful degradation, landing HTML invariants + `node --check`).
- Full browser smoke harness (`python3 scripts/smoke_regression.py`): **PASS (17/17 checks in 33s, 0 console/page/HTTP>=400 errors; Workspace title `"deepDive Workspace"`, 1667 chars)**.
- Fan-out parity (`scripts/check_fanout.py`): all pairs byte-identical across `deepDive` and `mdIngest`.
