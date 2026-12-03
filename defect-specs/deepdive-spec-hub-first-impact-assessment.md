# Muse Code prompt — Hub-first impact assessment (assessment only, no code changes)

## Standing instructions

1. Save this prompt into deepDive `defect-specs/` at job start as
   `defect-specs/deepdive-spec-hub-first-impact-assessment.md` (deepDive only).
2. Copy evidence screenshots into deepDive `defect-specs/mocks/` at job start:
   `wsl-beats-250-9-hub-manim-merged-segment.png` and
   `wsl-beats-250-6-rerendering-merging.png`. Originals retained in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots`, taken 2026-12-03 ~05:55 PST;
   exact filenames not recorded — find by date/time + content, never invent.
3. Append the assessment summary to the saved spec BEFORE any commit/push.
4. Pull BOTH clones first, report residue. Assessment only: no code, plan,
   content, media, hub, or settings changes; no Mosaic/Manim/transcription/
   publish runs; do not start servers against the real hub for probing.
5. If assessment files are committed, deepDive only for spec/report/mocks;
   mdIngest code-only mirror does not apply (no code changes).

## Context

Windows/WSL/Docker are parallel server suites sharing dd_hub folder.
Configuration testing exposed split state: env, per-clone settings, local
cache, job files, storyboards, merged segments, hub slots some readers miss.
Issue 176 trigger: WSL Cutroom/Cockpit good, Beats auto-merges/re-renders on
view because local merged-segment cache missing; Manim/segment shows halfway
down with host strip. Copy-vs-sync dd_hub is not cause.

## Hub-first approach to assess

1. Hub is truth: plan, settings/secrets, jobs, storyboards/designs,
   transcripts, masters/sources, Manims, longform segments/masters,
   distribution records each have exactly one hub home + authority rule.
2. Cache derived/disposable: missing cache never changes truth, never
   triggers work on view; cache warm explicit or background-safe.
3. Viewing read-only: no heal/render/transcription/publish/plan rewrite on load.
4. One episode, one owner suite aspiration; soft hub lease/owner + heartbeat,
   non-owner read-only default + explicit takeover. Not hard-coded lock.
5. Conflicts visible, writes refuse; no silent last-writer-wins/heal.
6. State visible in Workspace: effective hub/provenance, lease, per-app
   agreement, artifact/storyboard/job presence, missing/stale cache.
7. Same code Windows/WSL/Docker; config only differs.
8. Fresh clone + hub only shows published truth, zero writes on view.

## Assessment required

Produce detailed impact assessment, evidence-based from code inventory:

1. **State inventory / authority matrix:** every state kind, current homes,
   writers, readers, cache copies, conflict behavior, proposed hub home.
2. **What breaks:** per app (Workspace/Cockpit/Cutroom/Beats/mdbook) and per
   workflow (research, podcast/transcription, clips/Mosaic, Manim/Beats,
   longform assemble/push, publish/distribution, settings). Name files/functions.
3. **Performance impact:** hub read/write frequency, large-file paths,
   Drive/rclone latency, cache-warm cost, polling/heartbeat cost, startup/load
   times, merge/render avoidance gains. Measure or estimate with method stated;
   separate Windows local Drive mount vs WSL copy vs Docker mount.
4. **Migration impact:** existing episodes/artifacts, backfill storyboards/jobs/
   segments, compatibility shims, rollback, data-loss risks.
5. **Concurrency/failure modes:** two suites, stale lease, hub unavailable,
   partial copy, clock skew, interrupted writes, atomicity needs.
6. **Phased implementation plan:** smallest safe phases, tests/invariants per
   phase, what can ship independently, what must not ship partially.
7. **Alternatives:** discipline-only, cache-copy, branch-per-episode, database/
   service; why each does/does not solve Issue 176 class.
8. **Open decisions for user:** only genuine product choices, with costs.

## Deliverable

Assessment report appended to saved spec + standalone summary in chat:
what breaks, performance impact, phased plan, risks, decisions needed.
No implementation in this job.

## Assessment (2026-12-03, deepDive; read-only inventory, no code changes)

Evidence screenshots: `mocks/wsl-beats-250-9-hub-manim-merged-segment.png`
(B3C64CDC, 05:51:57 -- Part 9 "Sacred Four": right panel "Manim render
exists on hub (250-9.mp4) -- no local design/storyboard", below-player "Manim
render on hub -- design not available locally (no storyboard)" and "Manim
ready -- merged (segment 172.27s) -- 250-9-segment.mp4") and
`mocks/wsl-beats-250-6-rerendering-merging.png` (F389AEF7, 05:53:21 --
Part 6: "Re-rendering... 85% (merging Manim + Mosaic segment)", "Manim ready
-- merging (6 stages, 159.36s)"). A third shot (05:52:45, Part 8 same
hub-render/no-storyboard pattern) corroborates and was not staged. All
originals retained in the Windows Screenshots folder.

Heads at assessment time: deepDive 6f454e12 ("publish: clip 250-9 via ddma
curator"), mdIngest 276adcb. Residue: user publish work (modified root/project
plans + untracked clip_8/clip_9 storyboards) -- untouched, not assessed.

### 0. The Issue 176 trigger chain (verified in code, matches the screenshots)

Viewing a clip on a cold-cache machine performs heavy work, in this order:

1. `GET /api/beats/storyboard` -- the per-clip status endpoint the studio
   polls on view -- auto-spawns `_h2_spawn_auto_merge_if_needed` whenever
   `merge_state == "needs_merge"` (beats_server.py:1314-1315, unless
   `?auto_merge=0`). "Needs merge" includes "inputs ready, segment missing".
2. The merge calls `merge_clip_segment`, whose step 5 re-renders the Manim
   from the storyboard through the Manim CLI whenever the segment is not
   mtime-fresh -- it never reuses the existing `{ep}-{n}-manim.mp4`
   (spec_h2_composite_assembler.py step 5; the step-2 finder locates the manim
   only to compare mtimes). Reuse happens only in the "skip" branch.
3. Freshness is `seg_mtime >= manim_mtime - 0.5` (mtime-only, no content
   check). Across machines, copy/sync times decide freshness, not content.
4. The merged segment is written ONLY to local `clips/{ep}-{n}-segment.mp4`;
   nothing uploads segments to the hub, yet readiness probes a hub segment
   candidate that therefore almost always misses. A segment built on Windows
   is invisible to WSL except by rebuilding it.
5. The studio then plays the fresh local segment while the Manim panel shows
   the hub render with "no local storyboard" honesty text -- the reported
   frame: a view-triggered render+merge, not a synced state.

Copy-vs-sync is not the cause: even with perfect sync, (3) misfires on copy
mtimes and (4) guarantees a cold machine always rebuilds. WSL Cutroom/Cockpit
look good because their paths are hub-first reads; Beats is the only app
whose view path renders.

### 1. State inventory / authority matrix

Plan: hub `episodes/<ep>/plan.json` first (save hub-first w/ rev check),
repo `projects/episode_<ep>/plan.json`, root `plan.json` working copy,
`docs/episodes/<ep>/plan.json` site copy. Readers: all apps via load_plan.
Conflicts: rev check hub-first; root copy flips on episode load (known).
Proposed: hub plan only; root/docs copies derived or removed.

Settings + secrets: `ingest/settings.json` (Workspace UI writes + vault
fan-out), `ddma/settings.json` (legacy per-clone), `vault/settings.json`,
`DD_HUB_ROOT` env, in-proc repair (172/173). Three resolvers + ingest +
ddma.py. Converges only via precedence; per-clone drift was Issue 3.
Proposed: hub vault only; local files cache.

Mosaic jobs: in-mem `mosaic_runs` + LOCAL `projects/<pid>/mosaic_jobs.json`
(CWD-relative, never hub-synced). Cutroom status; 174 reconcile. Per-machine
divergence (WSL wrote its own failed records). Proposed: hub
`episodes/<ep>/mosaic_jobs.json`, or local + hub shadow with a rule.

Manim jobs: in-mem only (`infographic_runs`, `H2_DESIGN_GROUPS`, merge
outcomes, assemble jobs). Polling UIs (1s design, 800ms assemble). Lost on
restart; second machine blind. Proposed: hub job files IF cross-machine
visibility needed, else document session-local.

Storyboards/designs: repo `projects/<pid>/storyboards/` (committed) + plan
infographic_scenes. Untracked until committed (clip_8/9 residue now).
Proposed: already hub-via-git; enforce commit-on-design.

Transcripts: 4 candidates (repo docs, repo projects, hub episodes) with
copy-on-read hub-to-local (ingest/server:1405). Copy-on-read is a view-path
write. Proposed: hub episodes only; local copy explicit warm.

Canonical audio: repo `<ep>.m4a` prioritized (ingest/server:3269).
Proposed: hub inputs only.

Podcast master + video: repo docs copy + hub `audio/` + `video/` (Issue 2
dual-location stands).

Mosaic sources: hub `episodes/<ep>/{ep}-{n}-mosaic-{run_id}.mp4`
(canonical_run_artifact_path) + local clips cache. Already hub; keep.

Mosaic compiled masters: THREE homes -- hub `episodes/<ep>/{ep}-{n}.mp4`
AND hub `mosaics/{ep}-{n}.mp4` AND repo `docs/.../clips/{ep}-{n}.mp4`
(the 250-9 publish commit 6f454e12 proves the repo leg). Proposed: ONE home
(episodes/) + retire mosaics/ or define it.

Manim renders: local `clips/` (gitignored) + hub `manims/{ep}-{n}.mp4` +
hub `episodes/` (250-9.mp4 read from hub per the screenshot). Proposed: hub
manims/ only; local explicit warm.

Merged segments: local `clips/{ep}-{n}-segment.mp4` ONLY (gitignored, never
uploaded). Rebuilt per machine per view (Issue 176). Proposed: hub slot +
upload-on-merge, or explicit-warm-only rule.

Longform master: local `clips/{ep}-longform-master.mp4`; hub
`episodes/<ep>/<ep>-longform.mp4` via manual Push (longform_destination) +
`longform_meta.json` (sha, gate, distributable signal). Note: push READS
local or hub `video/podcast_<ep>.mp4` but WRITES the episodes slot -- two
slots. Proposed: episodes slot only.

Distribution records: `longform_meta.json` ready signal; per-clip publish =
git commit (mp4+plan+index, NO hub write); Nostr/IG/X/LI manual (no code).
No ledger in code. Proposed: keep manual; ledger only if automated.

Carousel: repo `src/<ep>.md` via publish-time sync_carousel_card. Stays repo.
mdbook src: repo `src/`, served :3000. Stays repo.

### 2. What breaks (by app / workflow)

Beats view (Issue 176 class): auto-merge + re-render on cold cache
(beats_server:1314-1315, _h2_merge_clip_after_manim, assembler steps 4-6).
Hub-first asks: gate auto work behind explicit action or background flag,
add hub segment upload, replace mtime with a content rule. Until then every
new machine pays a full render per viewed clip.

Cutroom load: heal Cases 1/2 still spawn download/compile on view for
local-only unpublished clips (174 narrowed it; a hub rule retires the rest).
ensure_local_cache and the transcription copy-on-read are view-path
hub-to-local copies -- harmless but they ARE writes on read, so "no writes
on view" fails today even where no render runs.

Cockpit: transcribe is manual-gated already (Spec F); podcast dual-location
fixed (Issue 2). Research tab = local mdbook serve on :3000 from repo src/ --
works cross-machine only if the browser reaches the serving host; a WSL-local
serve needs the repo only, no hub involvement.

Publish: per-clip publish writes repo only (mp4 + plan + index + carousel,
commit 6f454e12) and never the hub. A hub-first world must decide whether
publish ALSO stamps the hub episodes slot (recommend yes: stamp slot + meta,
repo stays the site source).

Longform assemble/push: assemble is local-only (clips/ + work dirs); Patch
re-encodes head+tail locally with a duration gate; push is manual with gate
and meta. Hub-first changes little here except segment sourcing -- hub
segments would feed the stitch directly -- and the video/ vs episodes/ slot
alias cleanup.

Settings: three resolvers + two local files + vault + env converge only via
precedence; any hub-first design must DELETE the ddma local-file read (not
deprecate it) and prove save_settings fans out before claiming one source.

Cross-machine jobs: in-mem jobs are invisible and the jobs file is local, so
a second machine cannot see the first machine's runs. If lease/owner comes,
jobs must move to hub or be declared session-local on purpose.

### 3. Performance impact (methods stated)

Measured just now via PowerShell on the Windows Drive mount (no servers
started per instructions): episodes/250 = 21 mp4 / 363 MB + 10 mp3 / 23 MB
+ 4 json; audio/ = 331 MB (11 files); video/ = 121 MB; manims/ = 152 MB
(33 files); mosaics/ = 222 MB (37 files). Hub total ≈ 1.3 GB plus
inputs/rules/vault/logs. A full derived-cache warm per machine is GB-scale:
acceptable once, never per view.

Avoidance gains are estimated from suite/spec records, not re-measured: a
cold-cache clip re-render is Manim-CLI-minutes per clip (Spec 142 class: up to
~45 min worst case) plus ffmpeg stitch minutes; hub-segment reuse reduces a
view to a file copy (seconds on a mount; longer on copy/rclone -- NOT
measured here). Read frequency: /get-project stats every clip file per load
(O(clips) Drive-mount stats -- latency-relevant on the Windows mount);
Beats polls design status every 1s and assemble every 800ms (localhost today,
cheap -- a hub-lease heartbeat MUST NOT be per-second Drive writes; a 15-30 s
file heartbeat or in-mem + on-change write is the viable shape).

Windows mount vs WSL copy vs Docker mount (no Docker files in repo, so Docker
mode is unverified -- marked assumption): mount = instant visibility with
per-op latency and no daemon; rclone copy = bulk latency, stale windows, and
mtime risk (rclone bisync preserves mtimes with --times, but any plain copy
does not); Docker bind-mount behaves like the host mount, a Docker copy adds
a third divergence surface. The mtime freshness rule is the one piece that
breaks under ALL THREE copy shapes; a content rule (size + sha sidecar, or
duration + hash in the merge outcome) is transport-proof.

### 4. Migration impact

Backfill: segments have no hub home today -- uploading 250's built segments
is a plain copy of existing local files (minutes total), but the RULE (which
slot, who uploads, freshness key) must precede the backfill, else the copies
rot out. Storyboards for 250-8/9 exist untracked -- commit them (already the
disposition). mosaic_jobs.json is local-only today; moving it to hub orphans
per-machine histories -- needs a one-time completed-wins merge (mirroring
174 semantics) or a declared clean cutover. mosaics/ vs episodes/ duplicate
masters: pick one home, backfill the other as alias or delete after
hash-verification (data-loss risk only if the surviving copy is corrupt --
verify by hash, never by filename).

Shims: keep every local fallback reader during migration (hub-first with
local fallback is today's proven shape from 172/173/175) and flip reads one
slot at a time. Rollback = revert the read order; no migrated format may go
hub-only without a fallback until its phase ships. The transcription.json
4-candidate chain + copy-on-read must collapse to hub-only + explicit warm,
or "viewing is read-only" can never hold.

### 5. Concurrency / failure modes

Two suites, one episode: today is silent last-writer-wins almost everywhere
(the plan rev check is the ONLY guard; jobs/segments/masters have none). A
soft lease (hub file: owner + heartbeat + episode, 15-30 s refresh) makes
conflicts visible; non-owner default read-only + explicit takeover keeps WSL
usable without bricking Windows. Stale lease = heartbeat older than N --
compute age on read (monotonic), never compare absolute timestamps (clock
skew across Windows/WSL/Docker is real).

Hub unavailable: resolvers return None/"" today and apps degrade
inconsistently (Beats empty-state, pre-174 {} statuses). Hub-first must define
ONE degraded banner (Workspace shows it; apps refuse writes, keep serving
cache). Partial copy / interrupted writes: extend the existing atomic-ish
patterns -- concat-new-then-replace (patch flow), hub-first-then-local
(save_plan) -- to segments/jobs (write tmp + rename; rev-bump every plan
mutation). JSON writes are non-atomic today with only an in-process lock;
cross-process safety needs the tmp+rename shape. rclone mid-sync (half files
+ fresh mtimes) is exactly the input that defeats mtime rules and can serve
half-written mp4s -- ffprobe-gate every hub read, as _clip_master_is_valid
does locally.

### 6. Phased implementation plan (smallest safe order)

Phase 0 -- read-only views (ships alone, no hub format change): gate
auto-merge/re-render behind explicit action or a background flag (keep
`?auto_merge=0` as the view default); replace the segment mtime rule with a
content rule (size + sha sidecar, or duration + hash in the merge outcome);
remove copy-on-read writes (transcription, cache warm becomes an explicit
button or background task). Invariant: cold clone + hub shows published
truth with ZERO writes on view (test: fixture hub + empty cache, assert no
new files and no spawned jobs).

Phase 1 -- hub homes for derived state (ships per-slot, each reversible):
upload segment on merge to the episodes slot; jobs file hub shadow with
completed-wins merge; retire the mosaics/ alias after hash verification.
Invariant per slot: hub-first read, local fallback, byte parity.

Phase 2 -- visibility (ships alone): Workspace panel = effective hub +
provenance (reuse _hub_provenance), per-app agreement, artifact/storyboard/
job presence, missing/stale cache list. No behavior change.

Phase 3 -- lease/owner (MUST NOT ship partially): hub lease file + heartbeat
+ read-only default + explicit takeover, all apps honoring it in ONE commit,
with a stale-lease takeover test. Shipping the file without enforcement is
worse than nothing (false confidence). Must-not-split pairs: the Phase 3
triple (lease file, enforcement, takeover); the Phase 0 pair (view-gating +
content rule -- gating alone leaves stale segments trusted forever).

### 7. Alternatives (why each does/does not solve the 176 class)

Discipline-only ("always warm cache before viewing"): zero code, works until
the first forgotten step; fixes neither mtime misfires nor per-machine
rebuilds. Rejected as the mechanism, kept as interim guidance.

Cache-copy script (rsync derived caches machine-to-machine): kills the
cold-cache symptom for segments/renders without touching authority; does NOT
fix mtime rules, job divergence, or view-path writes; mtime preservation
across copies is fiddly. Viable STOPGAP, not the fix.

Branch-per-episode: solves edit conflicts, solves nothing about hub truth,
cache, or view writes; adds merge burden. Rejected.

Database/service for state: solves visibility + atomicity + lease cleanly,
but adds an always-on dependency, kills plain-file debuggability and the
Drive/rclone transport, and strands the repo-first workflows (site build, git
publish). Disproportionate while files + conventions suffice. Rejected unless
Phase 3 outgrows files.

### 8. Open decisions for the user (genuine product choices only)

1. Mosaic master home: `episodes/<ep>/{ep}-{n}.mp4` only, or keep `mosaics/`
   as canonical with episodes/ as the view? Keeping both means every future
   fix re-derives authority; picking one costs a single hash-verified move.
2. Merged segments in hub: upload-on-merge (GBs accumulate, all reusable) or
   rebuild-always with explicit warm (hub stays lean, cold views cost
   minutes)? No free option exists.
3. Jobs: hub-visible (second machine sees runs; needs a merge rule) or
   explicitly session-local (simpler; cross-machine run visibility stays
   absent by design)?
4. Lease strictness: refuse writes for non-owners (safe; can block real work
   during stale-lease windows) or warn-only (never blocks; conflicts
   possible)? Recommend refuse-with-one-click-takeover, takeover audit-logged.
5. Docker suite: bind-mount dd_hub (same-as-host semantics) or keep a copy
   (adds a third divergence surface)? Unverified -- the Docker config is not
   in the repo and must be produced before this is decidable.
