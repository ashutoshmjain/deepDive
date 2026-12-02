# Spec H2 XXXII — WSL config-management test failures: two machines, one dd_hub

## Standing instructions (do these first, before anything else)

1. **Save this spec into deepDive `defect-specs/` at the start of the job**
   (file name: `deepdive-spec-h2-wsl-config-test-failures.md`). mdIngest is
   code-only — no spec files there.
2. **Append the build summary to the relevant spec BEFORE any commit or push**,
   so the summary travels in the same commit as the code. (Summary numbers are
   NOT hardcoded — determine the number from the repo spec file.)
3. **Copy the three evidence screenshots from staging**
   (`C:\Users\ashut\OneDrive\Desktop\github\` / WSL `~/github/`) into
   `defect-specs/mocks/` at the start of the job, and commit them with the build
   (deepDive only — mdIngest is code-only, no mock/screenshot files there).
   The screenshots are already on Windows in the user's Screenshots folder
   (`C:\Users\ashut\OneDrive\Pictures\Screenshots`) — he took them there during
   the test, so do NOT ask him to download them from chat. He will copy them to
   staging under these names before the build starts:
   - `wsl-config-test-issue1-cutroom-manim-green-mosaic-violet.png`
     (Cutroom, Episode 250, ~18:26)
   - `wsl-config-test-issue2-cockpit-251-not-rendered.png`
     (Cockpit Podcast tab, episode 251, ~18:30)
   - `wsl-config-test-issue3-beats-no-clip-data.png`
     (Beats Studio, Episode 250, ~18:33)

## Verdict: the config-management testing FAILED

On 2026-12-01 the user tested the configuration-management work from this
morning (the WSL re-clone disposition, deepDive `2b2b61d5` / mdIngest `a9da6edf`)
by running the servers from two separate machines — Windows and WSL — both
pointing at the same dd_hub (Windows: `G:\My Drive\dd_hub`; WSL:
`/home/amj/gdrive/dd_hub`, rclone-synced). The test's question was: does the
configuration work fine from two separate machines pointing at the same dd_hub?

**Answer: NO. It failed.** Three issues, all with the same shape: repo-local
state loads fine on WSL, hub-dependent state does not. The hub path is not
resolved consistently across the apps on the second machine, so work done on
one machine is invisible or misreported on the other. This spec fixes all three.
Do not close this spec until all three are fixed AND verified live on WSL
(see Verification).

## History lesson (read the specs and summaries on GitHub first)

This job sits on top of the following, all on GitHub at deepDive `2b2b61d5` /
mdIngest `a9da6edf`. Read the defect specs and solution summaries already there
before writing code — they are the context for this fix.

- **The WSL re-clone disposition (2026-12-01, the work under test).** Read
  `defect-specs/deepdive-spec-wsl-reclone-untracked-disposition.md` and
  `defect-specs/deepdive-report-wsl-reclone-disposition.md`. The framing: three
  destinations — (a) **dd_hub** (the hub's store, episode data, beats, clips,
  audio, vault/settings, raw working files; NOT a git repo); (b) **GitHub** (the
  repo, committed: code, research, episode metadata, specs, mocks, published
  clip mp4s); (c) **stays in the repo but untracked** (local working copies,
  regenerable build output, throwaway scratch). The rule: a file goes to GitHub
  iff a fresh WSL setup needs it to work smoothly; if it belongs in dd_hub it
  goes to dd_hub and NOT to GitHub; if it is regenerable or a local working
  copy it stays untracked. Key policy: podcast audio → dd_hub (0 audio files
  tracked); Mosaic clip mp4s → GitHub (the website's media); Manim renders →
  stays untracked (regenerable from the committed storyboard); merged segments
  → stays untracked (git-ignored via `ddma/clips/`); root plan files → stays
  local (working copies); longform masters → dd_hub; the rclone sync script →
  GitHub, deepDive-only. The disposition was EXECUTED and VERIFIED on GitHub
  2026-12-01 (deepDive `2b2b61d5`, mdIngest `a9da6edf`, `check_fanout.py`
  "All pairs in sync"). **This spec does NOT re-do the disposition. It fixes
  what the disposition's test exposed: the apps do not all resolve the hub the
  same way on a second machine.**
- **Spec E / the settings ruling.** One source (hub vault), one door — bottom
  of the left pane in every app, never a top-right header. The Workspace landing
  page is the shell; the folder picker there saves `dd_hub_root` via
  `/api/settings`. **This spec is about that ruling breaking in practice: the
  hub path lives in two settings files and the UI only updates one (Issue 3).**
- **Spec F (Workspace/Cockpit).** Transcription never automatic; unified
  settings doors onto the vault; the Research tab IS the mdbook served (Issue
  157); mdbook serve timeout 60s (Issue 158). Issue 2 below touches the Cockpit
  Podcast tab (`ingest/server.py` + `ingest/cockpit.html`).
- **Spec H / H2 (longform, Manim, Beats).** The composite assembler, per-clip
  merge (Issue 160), remove-longform-captions (Issue 163), Preview playlist +
  Hide (Issue 164), eye SVG + remove top-row Retrigger + Yeti mic (Issues
  165/166/167). Issues 1 and 3 below touch the Cutroom (`ddma/curator.html`,
  `ddma/scratch/run_curator.py`) and Beats Studio (`ddma/beats_server.py`,
  `ddma/beats.html`, `ddma/archetype_studio.py`).
- **The footer rule (standing).** Manim footer bar — left = ARCHETYPE TYPE,
  right STRICT = exactly `deepDive podcast · Ep {ep}`. **Always identify a
  video by its FOOTER BAR, never by the visuals alone.**
- **Distribution rules (standing, do NOT touch).** Nostr first (video to
  nostr.build, SHA-256 signed + logged; never hand-transcribe a nevent);
  Instagram only via `instagram-cli post-feed`; X = link post with the YouTube
  Short link; LinkedIn = link post with the Instagram reel link. YouTube posts
  go only to @shutoshabot, never @shutosh. Nothing in this spec changes
  publishing or distribution.

## Guardrails

- **Do NOT edit the repos directly outside the build.** Work in the Windows
  clone (Muse Code builds in Windows), pull before starting, commit + push when
  done. Push all / pull all: every push and pull covers both deepDive and
  mdIngest. Fix in deepDive; mirror code across to mdIngest; push both. Plan/data
  files live only in deepDive; mdIngest is CODE-ONLY. The three evidence
  screenshots go in deepDive `defect-specs/mocks/` only.
- **Never trust an agent's report** — verify heads, commit file lists, fan-out
  parity, and code at the remote. The user verifies live on Windows/WSL; the
  build is not closed until he confirms.
- **Do NOT change publishing, distribution, transcription, or the Mosaic/Manim
  render paths.** This spec is about hub-path resolution and state detection
  only. Do not re-render anything, do not re-run Mosaic, do not re-transcribe.
- **Do NOT change the disposition policy** (what goes to dd_hub vs GitHub vs
  stays untracked). The disposition stands; this spec fixes the apps' *reading*
  of that configuration, not the configuration itself.
- **No new dependencies.** Use only what is already in the repo / stdlib.
- **The user reviews the spec before the build.** This file is the spec; the
  build starts only when he says so.

## The three issues

All three were found on 2026-12-01 on WSL, with the servers running from the
WSL deepDive clone (`~/github/deepDive`, `NO_BROWSER=1 python3 ingest/server.py`
in tmux) and the workspace pointed at `/home/amj/gdrive/dd_hub` via the
Workspace UI. Windows servers were stopped (one side at a time). Each issue has
its screenshot in `defect-specs/mocks/` (see the standing instructions).

### Issue 1 — Cutroom: Manim button green + Mosaic button violet on published clips

**Screenshot:** `wsl-config-test-issue1-cutroom-manim-green-mosaic-violet.png`
(Cutroom, Episode 250, clips 250-5 "Terminal Boundary" and 250-6 "Computers
don't get infinity!"). Both clips show: Manim button GREEN, Mosaic button
VIOLET. Both clips are Locked + Published. The user never clicked Manim in
Cutroom.

**Code context (verified at `2b2b61d5`, `ddma/curator.html`):**

- Manim button (`infographicCardBtn`, ~line 6128): `hasInfographicRender` true
  → class `btn-status-success` (GREEN), label " Manim". Active source adds
  "✓" + blue box-shadow (`0 0 0 2px #38bdf8`). No infographic render →
  class `btn-status-purple` (VIOLET), label " Manim".
  `hasInfographicRender = Boolean(clip.infographic_ready) || Boolean(statusInfo.has_infographic_file)`.
- Mosaic button (`mosaicCardBtn`, ~line 6155): `hasMosaicRender ||
  mosaicState === 'completed'` → `btn-status-success` (GREEN), label
  " Mosaic" (or " Mosaic ✓" if active). Otherwise → `btn-status-purple`
  (VIOLET), label " Mosaic".
  `hasMosaicRender = Boolean(clip.mosaic_run_id) && Boolean(statusInfo.has_mosaic_file)`.
- Active visual source (~line 6110): `clip.visual_source ||
  (hasInfographicRender ? 'infographic' : (hasMosaicRender ? 'mosaic' : ''))`.
  The "✓" + blue shadow is the ONLY active-source indicator; the colour alone
  means "a render exists", not "selected".

**What it means (two parts):**

1. **Manim green is correct behaviour, but misleading (UI clarity).** Green
   means "a Manim/infographic render exists for this clip", not "the user
   selected Manim". 250-5 and 250-6 do have Manim designs + rendered
   infographics, so green is the designed state. But green reads as
   "active/selected", so the user thought he had somehow selected Manim. The
   "exists" state and the "active" state share the same green and differ only
   by a "✓" and a blue shadow.
2. **Mosaic violet is the real functional flag.** Violet means `hasMosaicRender`
   is FALSE — either `clip.mosaic_run_id` is missing, or
   `statusInfo.has_mosaic_file` is false (the Mosaic run file was not found in
   the hub). These clips were published from Mosaic, so a Mosaic render should
   exist. The Mosaic run files live at
   `<dd_hub>/episodes/<ep>/{ep}-{clip}-mosaic-{run_id}.mp4`.

**Fix:**

- (a) Make the Manim/Mosaic "render exists" state visually distinct from the
  "active source" state, so green is not misread as "selected". The active
  source must be unmistakable at a glance (keep the "✓" + blue shadow, and
  give the merely-existing state a different treatment — e.g. a muted/neutral
  colour, or an explicit "available" label — so that GREEN means active and
  only active). Apply to both the Manim and Mosaic buttons, in both themes.
- (b) Investigate why `has_mosaic_file` is false for 250-5/250-6 on WSL.
  Check: are the Mosaic run files present in the WSL hub
  (`/home/amj/gdrive/dd_hub/episodes/250/`)? Does `clip.mosaic_run_id` exist
  for these clips in the episode plan? How does the status endpoint resolve
  the hub path — is it looking in the right place on WSL? (This is likely the
  same hub-resolution root cause as Issue 3; fix the shared resolver rather
  than patching this button alone.) If the run files are missing from the WSL
  hub copy, say so in the build summary — that is a sync gap, not a code bug —
  and do NOT re-run Mosaic to "fix" it.

### Issue 2 — Cockpit Podcast tab: "Not Rendered" on WSL for a master that is already rendered, pushed to dd_hub, and published to Spotify

**Screenshot:** `wsl-config-test-issue2-cockpit-251-not-rendered.png` (Cockpit
Podcast tab, episode 251 "Intension and the Active Attention"). The right panel
"MASTER PODCAST AUDIO & SPOTIFY EXPORT" shows badge "NOT RENDERED" and the green
"RENDER MASTER (-16 LUFS AUDIO)" button. The info bar reads "Master Podcast:
56:46 • Not Rendered".

**The master is already rendered.** It was rendered on Windows, pushed to
`dd_hub/audio/`, and published to Spotify. The user must NOT be asked to
re-render it — re-rendering is heavy Loudnorm mastering of a 56-minute file
and would be wasted work. The WSL Cockpit is failing to *detect* the existing
master. That is the bug, not a missing render.

**Code context (verified at `2b2b61d5`, `ingest/server.py` + `ingest/cockpit.html`):**

- The "Rendered" badge comes from `/api/podcast/data`, which returns
  `"has_rendered": mp3_path.exists()` where
  `mp3_path = get_episode_podcast_mp3_path(clean_id)` (`server.py` ~line 4643).
- `get_episode_podcast_mp3_path(clean_id)` returns
  `SRC_DIR / "ddma" / "docs" / "episodes" / <ep> / podcast_<ep>.mp3`
  (`server.py` ~line 1141) — the rendered master inside the **repo clone**
  (`src/ddma/docs/episodes/251/podcast_251.mp3`), NOT in dd_hub.
- The playback endpoint `/api/podcast/audio` serves that same repo path, 404 if
  absent (`server.py` ~line 4655).
- The PUSH step copies the master to the hub outbox
  `dd_hub/audio/podcast_<ep>.mp3` (`server.py` ~line 2412). That is the copy
  that goes to Spotify via RSS pickup.
- Podcast audio is **gitignored and never tracked on GitHub** (0 audio files
  tracked; the disposition verified `podcast_252.mp3` 77 MB is ignored). So a
  fresh clone — WSL — has no `src/ddma/docs/episodes/251/podcast_251.mp3`,
  even though the file exists in the shared hub at `dd_hub/audio/podcast_251.mp3`
  (synced to WSL by the rclone bisync).

**Fix:**

- The Cockpit must check BOTH locations when deciding "rendered": the repo path
  (`src/ddma/docs/episodes/<ep>/podcast_<ep>.mp3`) AND the hub outbox
  (`dd_hub/audio/podcast_<ep>.mp3`). If either exists, show "Rendered" (with
  its size) and allow playback, serving from whichever copy exists (prefer the
  repo copy, fall back to the hub copy). Apply the same dual-location check to
  the playback endpoint `/api/podcast/audio` (serve the hub copy when the repo
  copy is absent, instead of 404).
- Apply the same treatment to the video master (`get_episode_podcast_video_path`
  / `has_video`) if it has the same repo-only check.
- Do NOT re-render anything as part of this fix. Do NOT change where the render
  writes or where the push copies. The render still writes the repo copy; the
  push still copies to the hub. This fix only changes *detection* and *playback*
  so a render done on one machine is visible on the other via the shared hub.

### Issue 3 — Beats Studio: "Episode 250 has no clip data yet" on WSL (KILLER)

**Screenshot:** `wsl-config-test-issue3-beats-no-clip-data.png` (Beats Studio,
Episode 250 selected). The whole studio is replaced by the empty state:
"Episode 250 has no clip data yet." / "Render at least one clip in Cutroom
first." / [Go to Cutroom].

**Why it is a killer:** Episode 250 has 14 clips, 8 published (250-0 to 250-7),
storyboards committed and pulled to WSL, and the Cutroom on the same WSL server
loads Episode 250 fine (clips 250-5/250-6 visible, Locked, Published). Beats
Studio on WSL sees *nothing* — the entire longform workflow is dead on the
second machine.

**Code context (verified at `2b2b61d5`):**

- The empty state is shown by `showBeatsEmptyState` (`ddma/beats.html` ~line 333)
  when `initLongformBeatStudio` finds zero *openable* chapters from
  `/api/beats/index?ep=250`.
- `/api/beats/index` (`ddma/beats_server.py` ~line 874) calls
  `archetype_studio.get_longform_timeline_index(ep)`, which builds chapters in
  `get_longform_all_chapter_mappings` (`ddma/archetype_studio.py` ~line 1364).
- A chapter is `openable` (~line 1415) if ANY of: a Mosaic body resolves
  (`resolve_mosaic_body`), clip media exists (`_has_clip_media`), rendered beats
  exist, a longform master exists (`_has_master_video`), the clip has a composite
  duration (`_h2_composite_durations`), a Manim artifact exists
  (`_h2_manim_artifact_exists`), or a hub run file exists
  (`_h2_hub_run_file_exists`). On WSL *all* of these are false for every clip.
- The plan itself loads fine: `_resolve_episode_plan_path` falls back to the repo
  copy `ddma/projects/episode_250/plan.json`, which is on GitHub and on WSL with
  14 clips (verified via raw fetch). So the plan is not the problem — every
  *media/hub* check after it fails.

**Root cause — the settings split (verified):**

- `archetype_studio.py` resolves the hub in `_resolve_dd_hub_root()` (~line 25)
  from the `DD_HUB_ROOT` env var, else from **`ddma/settings.json`**
  (`SETTINGS_PATH = SCRIPT_DIR/settings.json`, line 16). It never reads
  `ingest/settings.json`.
- `beats_server.py`'s own `resolve_dd_hub_root()` (~line 43) reads the env var,
  else `ddma/settings.json`, else the vault copy at the hard-coded Windows path
  `G:/My Drive/dd_hub/vault/settings.json`, else falls back to the hard-coded
  Windows path `G:\My Drive\dd_hub` with a WARNING. It never reads
  `ingest/settings.json` either.
- `ddma/settings.json` is **gitignored** (`.gitignore` lines 33–34) and **not on
  GitHub** (404). It is a per-clone local file.
- The Workspace UI saves `dd_hub_root` via `/api/settings` → `save_settings`
  (`ingest/server.py` ~line 493), which writes to the local
  **`ingest/settings.json`** (and to `<current_hub>/vault/settings.json` if the
  current hub exists). It never writes `ddma/settings.json`.
- On Windows, `ddma/settings.json` holds the correct Windows hub path (set up at
  some point), so Beats works there. On WSL it does not exist (or holds a stale
  Windows path that does not exist on Linux), so `_resolve_dd_hub_root()` returns
  `None` and `beats_server.py` falls back to the non-existent
  `G:\My Drive\dd_hub`. With the hub unresolved, every hub candidate in every
  "openable" check is skipped, and the only remaining candidates are in the
  repo's `ddma/clips/`, which is empty on WSL (segments, Manim renders and run
  files are gitignored build output). Hence zero openable chapters.

**Fix:**

- Make the hub path resolve from a single source. Either (a) have the ddma-side
  resolvers (`beats_server.py`, `archetype_studio.py`, and the Cutroom server if
  it has its own) also consult `ingest/settings.json` — the file the Workspace
  UI actually writes — in addition to `ddma/settings.json` for backward
  compatibility; or (b) have `save_settings` fan the new `dd_hub_root` out to
  `ddma/settings.json` in the repo clone as well when the workspace folder
  changes; or (c) resolve the hub from the vault (`<hub>/vault/settings.json`)
  once any hub path is known. Pick the cleanest one that honours the "one
  settings source" principle and say which you picked in the build summary.
- **Invariant that must hold after the fix: after pointing the workspace at a
  hub folder in the UI and restarting, every app (Cockpit, Cutroom, Beats,
  Docs) resolves the same hub path, on any machine, with no manual per-app
  settings edit and no env var.** Verify this invariant on WSL (see Verification
  V1–V3).
- Remove/parameterise the hard-coded Windows fallback paths
  (`G:/My Drive/dd_hub`, `G:\My Drive\dd_hub`) in `beats_server.py` — they are
  wrong on any non-Windows machine. A fallback that cannot exist on the current
  OS must not be the silent default; if no hub resolves, the app must say so
  plainly (and the Workspace UI is where the user fixes it), not pretend a
  Windows path exists.
- Do NOT change the plan resolution (hub-first, then repo copy) — it works.
  Do NOT change what is gitignored or what goes to dd_hub vs GitHub.

## Verification (run on WSL, the second machine — that is the point)

All verification is on WSL, with the workspace pointed at
`/home/amj/gdrive/dd_hub` via the UI and the servers restarted. Windows
behaviour must not regress (spot-check one item per issue on Windows if the
user asks; the WSL checks are the gate).

- **V1 (Issue 3 — the killer, hub resolution):** With the servers running on
  WSL and the workspace at `/home/amj/gdrive/dd_hub`, open Beats Studio,
  Episode 250. The chapter list MUST appear: 14 clips, clips 0–7 openable
  (the published ones), with their titles. The empty state ("Episode 250 has
  no clip data yet") must NOT appear. Confirm the server log shows no
  "DD_HUB_ROOT unresolved" warning and no fallback to a Windows path.
  Then, as a negative check, point the workspace at an empty folder and
  restart: Beats must show a plain "hub not found / no hub configured" state,
  not silently fall back to a Windows path.
- **V2 (Issue 3 — same hub everywhere):** On WSL, with the workspace at
  `/home/amj/gdrive/dd_hub`, confirm Cockpit, Cutroom, Beats and Docs all
  resolve the same hub path. Practical check: the Cockpit shows the hub at
  `/home/amj/gdrive/dd_hub`; the Cutroom loads Episode 250 with its clips;
  Beats loads Episode 250 with openable chapters (V1); Docs serves. No manual
  edit to any `settings.json` and no env var is needed to get there.
- **V3 (Issue 1 — Mosaic violet):** On WSL, Cutroom, Episode 250, clips 250-5
  and 250-6. The Mosaic button must be GREEN (" Mosaic", with "✓" if Mosaic
  is the active source) — i.e. `has_mosaic_file` now resolves — OR the build
  summary must state plainly that the Mosaic run files are missing from the
  WSL hub copy (a sync gap) with the exact paths checked. Do NOT re-run Mosaic.
- **V4 (Issue 1 — Manim green clarity):** On WSL, Cutroom, Episode 250, clips
  250-5 and 250-6. The Manim button's "render exists" state must be visually
  distinct from the "active source" state: GREEN (or the active treatment)
  must mean active and only active. A clip whose Manim render exists but whose
  active source is Mosaic must NOT look selected. Check in both light and dark
  themes. Same for the Mosaic button.
- **V5 (Issue 2 — rendered detection):** On WSL, Cockpit Podcast tab, episode
  251. The "MASTER PODCAST AUDIO & SPOTIFY EXPORT" panel must show "Rendered"
  with the size (not "NOT RENDERED"), and the master must be playable from the
  right panel — without re-rendering. Same for episode 252 (its master is also
  in `dd_hub/audio/`). Confirm no render job runs during this check (the user
  must not be asked to re-render).
- **V6 (Issue 2 — playback fallback):** With the repo copy of
  `podcast_251.mp3` absent (as on a fresh clone), requesting
  `/api/podcast/audio?filename=251` must serve the hub copy
  (`dd_hub/audio/podcast_251.mp3`), not 404.
- **V7 (regression — existing suites):** Run the affected test suites in both
  repos and report the results. The suites that touch this code must pass;
  any failure must be shown to be pre-existing (same failure on the unmodified
  head), not introduced by this build. Run `scripts/check_fanout.py` — it must
  say "All pairs in sync".
- **V8 (regression — Windows):** The user spot-checks on Windows that the
  Cockpit still shows 251 as Rendered, the Cutroom still shows 250-5/250-6
  correctly, and Beats still loads Episode 250. No behaviour change on the
  machine where it already worked.

## Build summary (append to the relevant spec BEFORE any commit or push)

Record: which fix approach was picked for Issue 3 (and why); the exact files
changed in each repo; the V1–V8 results (pass/fail with evidence); whether the
Mosaic run files for 250-5/250-6 were present in the WSL hub (V3) or missing
(a sync gap, with paths); and any further mismatches found between the apps'
hub resolution (list them, even if out of scope for this spec).

## Summary I -- single-source hub resolution + dual-location master detection + exists-vs-active buttons (2026-12-02, build; WSL live verification pending)

### Issue 3 approach picked: (a) -- ddma-side resolvers also consult ingest/settings.json
Why (a): the Workspace UI writes exactly one file (`ingest/settings.json` via
`save_settings`), so the readers were the broken side, not the writer. (a) is
one reader-side chain extension with no dual-write divergence risk: env still
wins, `ddma/settings.json` is still honored first (backward compat for the
Windows clone where both files already agree on `G:/My Drive/dd_hub`), then the
new `ingest/settings.json` link, then None. (b) fan-out writes would create two
sources of truth that can silently diverge again; (c) vault-resolve has a
bootstrap problem (you need a hub path to find the vault). No behavior change
on the machine where it already worked (both files agree there).

### Files changed
- deepDive (code + spec): `ddma/beats_server.py` (resolver rewrite, `_hub_configured` /
  `_hub_path` / `HUB_NOT_CONFIGURED_MSG` / `_refuse_no_hub`, all direct hub joins
  None-safe, plain 409 refusals on patch / assemble_master / longform_push,
  `hub_configured` + `hub_root` on `/api/beats/index`, Windows hardcodes
  `G:/My Drive/dd_hub` + `G:\My Drive\dd_hub` removed), `ddma/archetype_studio.py`
  (resolver consults `GITHUB_ROOT/ingest/settings.json`), `ddma/scratch/run_curator.py`
  (resolver consults `DDMA_DIR/../ingest/settings.json`), `ddma/beats.html`
  (hub-not-configured banner in `initLongformBeatStudio`), `ddma/curator.html`
  (exists-vs-active button states, both themes), `ingest/server.py`
  (`get_episode_podcast_hub_mp3_path` + `resolve_episode_podcast_mp3`, used by
  `/api/podcast/data` and `/api/podcast/audio`), this spec file (this summary),
  `defect-specs/mocks/` (3 WSL evidence screenshots, committed in this build).
- mdIngest (code-only mirror, byte-identical via `check_fanout.py`): the same 6
  code files (`ddma/beats_server.py`, `ddma/archetype_studio.py`,
  `ddma/scratch/run_curator.py`, `ddma/beats.html`, `ddma/curator.html`,
  `ingest/server.py`). No spec/mocks (code-only rule).

### Issue 1 -- Cutroom buttons
(a) Exists-vs-active: active source keeps GREEN + check + blue shadow; a render
that merely exists is now BLUE `btn-status-blue` with an explicit
`Manim available` / `Mosaic available` label (was GREEN `Manim`/`Mosaic`, which
read as selected). Missing stays VIOLET, locked stays GRAY. Template + the
mosaic-compile completion handler + the Manim-demote handler all updated so the
blue/green swap survives source switches. GREEN now means active and only
active, in both themes (`btn-status-blue` was previously unused by any button).
(b) `has_mosaic_file`: the status endpoint already scans the hub dir by run_id
(`working_asset_hub_path`); on WSL it failed only because the hub never
resolved (same Issue 3 root cause) -- fixed by the resolver change, no button
logic change needed. Windows hub holds both run files by the plan's run IDs:
`250-5-mosaic-eec97e65-9185-455e-8e7e-67bfeaa4c531.mp4` (38,854,182 B),
`250-6-mosaic-73a5794c-5557-4662-a6d2-0dc565010f4b.mp4` (27,320,257 B), matching
`episode_250/plan.json` (`mosaic_run_id`, published, `visual_source: mosaic`).
WSL hub presence of these two exact paths is the V3 check (see below).

### Issue 2 -- Cockpit detection + playback
`has_rendered` / `rendered_size` / `/api/podcast/audio` now resolve repo copy
first, hub outbox (`dd_hub/audio/podcast_<ep>.mp3`) second. Render and push
targets unchanged. Video needed no change: `get_episode_podcast_video_path`
already checks repo -> hub `video/` -> `pickup_longform/`. Note: 251 has NO
video master anywhere (no `video/podcast_251.mp4`, no pickup copy, no repo
mp4) -- `has_video` false on both machines is consistent, not a bug. Also
noted: repo `podcast_251.mp3` (84,043,860 B) vs hub copy (84,043,947 B) differ
by 87 B (pre-existing render-vs-push skew; detection unaffected).

### V1--V8
- V1 (killer, WSL chapters): NOT YET RUN -- requires WSL servers on the new
  code. Code-level: with hub configured, `/api/beats/index?ep=250` returns
  `hub_configured: true` + repo-plan chapters (plan was never the problem);
  with hub absent it returns `hub_configured: false` and the page shows a plain
  "Hub not configured ..." state instead of "no clip data". Negative path
  unit-probed on Windows (hub=None: no crash, no Windows fallback, local-only
  master fallback). Awaiting user/WSL run.
- V2 (same hub everywhere): Windows-probed -- beats, archetype_studio and the
  curator resolvers all return the Windows hub; ingest reads the same file.
  WSL side awaits user run (workspace at `/home/amj/gdrive/dd_hub` + restart,
  no manual settings edit, no env).
- V3 (Mosaic violet): fix in place (resolver); Windows run files confirmed
  present (above). WSL confirmation (green Mosaic / sync-gap paths) awaits
  user run -- do NOT re-run Mosaic either way.
- V4 (Manim green clarity): fix in place (blue + "available" label); needs
  user eyeball in light + dark themes on WSL.
- V5 (rendered detection): fix in place; Windows shows 251 Rendered via repo
  copy (unchanged behavior where it worked). WSL hub-copy detection awaits
  user run (251 + 252, no re-render).
- V6 (playback fallback): fix in place; `resolve_episode_podcast_mp3` probed
  (251 -> repo copy 84,043,860 B; 999 -> repo path, absent). Live HTTP 200 for
  the hub copy awaits a server run.
- V7 (suites): deepDive 126 passed / 8 failed, mdIngest 60 passed / 8 failed --
  ALL 8 failures re-proven pre-existing on the unmodified head (`git stash`
  runs): 4 node-harness DOM tests, 1 cv2-missing QR test, 1
  `test_mosaic_pipeline_recovery` (known), 2 narrative node-harness tests.
  `scripts/check_fanout.py`: "All pairs in sync" (after mirroring 6 pairs).
- V8 (Windows spot-check): user. Windows probes show no behavior change where
  it worked (hub resolves as before, 251 Rendered, 250-5/6 run files found).

### Further hub-resolution mismatches found (out of scope, listed per spec)
1. `render_podcast_video_pipeline` (`ingest/server.py`) reads the repo mp3 else
   falls back to SOURCE audio -- it never looks at the hub outbox master. On a
   fresh clone a video render would use unmastered source audio instead of the
   shared mastered hub copy. Detection-only scope kept; render-input change is
   a separate decision.
2. beats POST `/api/settings` writes `ddma/settings.json` only (not ingest).
   Harmless now (readers consult both), but a future settings door should keep
   writing the UI-owned file.
3. Manim-completion handler sets Manim green + check without demoting a stale
   Mosaic check (pre-existing two-check cosmetic, untouched).

