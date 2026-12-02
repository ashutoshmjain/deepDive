# Issues 169 + 170 + 171 — Cutroom System Notice trap, Dock Bottom removal, and Manim-available black hole

## Standing instructions

1. Save this spec into deepDive `defect-specs/deepdive-spec-cutroom-system-notice-dock-bottom-manim-available.md` at the start of the job. mdIngest is code-only; do not save the spec there.
2. Copy the evidence screenshots `issue-169-cutroom-system-notice-stuck.png`, `issue-170-cutroom-dock-bottom-blank.png`, and `issue-171-cutroom-manim-available-250-6-250-7.png` from staging (`C:\Users\ashut\OneDrive\Desktop\github\` on Windows / `~/github/` on WSL) into deepDive `defect-specs/mocks/` at the start of the job. DeepDive only. The original screenshots are retained in the user's Windows Screenshots folder, `C:\Users\ashut\OneDrive\Pictures\Screenshots` (WSL: `/mnt/c/Users/ashut/OneDrive/Pictures/Screenshots/`): the stuck System Notice over Cutroom episode 250 was taken 2026-12-02 ~07:24 PST, the blanked Dock Bottom layout was taken 2026-12-02 ~07:49 PST, and clips 250-6/250-7 showing blue "Manim available" were taken 2026-12-02 ~08:44 PST. Exact original filenames were not recorded, so locate them by date/time and content if needed and do not invent filenames.
3. Append the build summary to the saved spec BEFORE any commit or push, so the summary travels in the same commit as the code.

Pull both deepDive and mdIngest before starting and verify/report any pre-existing residue. Fix in deepDive, mirror code and tests to mdIngest, push both, then pull both to verify. Do not touch episode plans, content, media, settings data, or run Mosaic as part of this fix.

## Report — Issue 169

While making clips in Cutroom for episode 250, the user tried to add a new audio segment to clip 250-8 without first selecting a transcript range. Cutroom showed the custom "System Notice" modal:

> Please select an audio range from the transcript first.

The modal could not be dismissed. OK, the X, Escape, and clicking outside it did not close it, trapping the user until page refresh.

The warning itself is correct. The defect is that the modal's dismissal controls are dead.

## Report — Issue 170

The transcript pane header has a "Dock Bottom" button. Clicking it blanked the Cutroom layout: the Projects sidebar remained on the left, the main area went blank, and the clips toolbar was stranded at the bottom. The user could not get back because the Side-by-Side toggle was offscreen, and refresh did not help because the dock mode persists in localStorage.

User decision (2026-12-02): remove Dock Bottom entirely. Cutroom transcript geometry is side-by-side only; collapse the transcript when space is tight.

## Report — Issue 171

Clips 250-6 and 250-7 show blue "Manim available" beside green "Mosaic ✓" and Published. The user asked whether clicking it would show the Manim done in Beats Studio or build a new one from the library. It builds again from the library first and can overwrite the Beats design.

User decision (2026-12-02): show the Manim done in Beats Studio; "Manim available" is the right description for that state; the library concept is broken; if Manim is not available from Beats Studio, the "Manim" button should be greyed out.

## Verified root cause — Issue 169

Verified in `ddma/curator.html` at deepDive `a6ffb824`:

- `window.alert` is replaced by `showCustomAlert()` at lines 1951–1957.
- OK, X, backdrop, Escape, and Enter handlers are attached only by `setupCustomAlertModal()` at lines 1961–1991.
- Initialization calls `setupSettingsModal()` immediately before `setupCustomAlertModal()` at lines 2305–2306.
- The old local settings/music-upload DOM was removed when settings moved to the shared settings modal. There are no elements with IDs `importMusicBtn`, `musicUploadInput`, or `settingsMusicList`; their cached references at lines 2180–2182 are therefore `null`.
- `setupSettingsModal()` nevertheless calls `importMusicBtn.addEventListener(...)` unguarded at line 2714. That throws a TypeError, initialization stops, and `setupCustomAlertModal()` never runs.

So every custom System Notice can trap the user. Copy Message is unwired for the same reason.

This click did not add or save a segment: `addAudioSegmentToClip()` returns immediately after the alert when `startWordIdx === null`, before pushing a segment or saving the plan.

## Verified root cause — Issue 170

Verified in `ddma/curator.html` at deepDive `a6ffb824`:

- The Dock Bottom button is `#transcriptDockToggleBtn` at line 1583.
- `setupTranscriptDockMode()` at lines 2851–2899 toggles `.dock-bottom` on the whole `.main-container`, persists `ddma_transcript_dock_mode` in localStorage, restores it on load, and auto-enters bottom mode below 1100px when no mode is saved.
- CSS `.main-container.dock-bottom { flex-direction: column }` at lines 669–696 therefore stacks every main-container child vertically, including the far-left Projects sidebar, which is first in the DOM and `flex-shrink: 0`.
- The sidebar consumes the viewport height and pushes the clips pane and transcript pane below the visible area. The dock CSS restyles only `.left-panel`, `.panel-resizer`, and `.right-panel`; it never accounts for `.sidebar-panel`.
- `setupResizer()` also carries a bottom-dock branch at lines 2816–2829.

## Verified root cause — Issue 171

Verified in `ddma/curator.html` and `ddma/scratch/run_curator.py` at deepDive `a6ffb824`:

- `hasInfographicRender` is merely `clip.infographic_ready || statusInfo.has_infographic_file`; it does not establish Beats Studio provenance. Library and Beats renders share `{ep}-{clip}-infographic.mp4` / `{ep}-{clip}-manim.mp4` filenames.
- When a render exists and Mosaic is active, the button is blue "Manim available" with a tooltip saying click to switch the Active Master to Manim.
- But the click handler always calls `runLocalInfographic(this, false, "")`; right-click calls it with `force=true`. There is no preview-existing branch.
- `runLocalInfographic` POSTs `/render-local-infographic`. The worker tries `archetype_studio.stitch_precompiled_archetypes_for_clip(...)` first, writing the library stitch into the same infographic filename, then compiles the Manim master and the UI flips `visual_source` to infographic.
- Therefore "Manim available" is a black hole: a seemingly safe available/preview state can overwrite the Beats Studio Manim with library scenes.

## Required fix — Issue 169

1. Remove the dead local settings/music-upload setup left behind by the shared-settings migration, or guard it completely so missing removed DOM cannot throw. Prefer removing unreachable dead code tied to the removed local settings modal, including the music-upload handlers and `renderSettingsMusicList()` if it is unreachable.
2. Do not restore the old local settings modal or a separate music-import settings UI. The shared settings door remains the one settings UI.
3. Make Cutroom initialization fault-isolated: `setupCustomAlertModal()` must run even if another optional setup routine throws. Attach the alert setup independently/early and/or guard each setup step individually, logging failures to the console rather than silently swallowing them.
4. Audit the same initialization path for other removed-DOM references that can throw during startup. Fix reachable startup blockers in this scope; report unrelated dead references in the build summary rather than expanding the job.
5. Preserve existing behavior otherwise: the no-selection warning still appears, Add Audio Segment still requires a selected transcript range, and selecting a range then adding a segment still works.

## Required fix — Issue 170

1. Remove the Dock Bottom button from the transcript pane header.
2. Remove `setupTranscriptDockMode()` and its initialization call, the `.dock-bottom` CSS, and the bottom-dock branch in `setupResizer()`. Side-by-side resizing remains.
3. Remove all reads/writes of `ddma_transcript_dock_mode`. On load, clear any stale saved value once so users already trapped by bottom mode recover automatically after the fix; do not let a stale value affect layout.
4. Remove the narrow-window auto-bottom behavior. Narrow windows keep side-by-side geometry; the existing transcript collapse/expand remains the way to reclaim space.
5. Do not change transcript selection, segment editing, clip cards, Mosaic, Manim, publishing, plans, or settings behavior.

## Required fix — Issue 171

1. Cutroom must not create Manim from the library. Remove the Manim button's left-click and right-click invocation of `runLocalInfographic` / `/render-local-infographic`, and remove or refuse that endpoint so the black-hole path cannot be triggered accidentally. Audit other library-stitch callers; report any retained non-Cutroom use in the build summary rather than deleting shared archetype code blindly.
2. Define Beats Studio Manim availability by provenance, not by any infographic file alone. Inventory the reliable marker first (stored Beats design/storyboard plus rendered file, and/or stamp provenance when Beats renders) and expose it to Cutroom status. Existing Beats renders such as 250-6/250-7 must be recognized; a library-only render must not count as Beats-available.
3. If a Beats Studio Manim render is available and Mosaic is active, show blue "Manim available". Clicking it previews/shows that existing Beats render read-only: no render request, no library stitch, no file overwrite, no plan change, and no `visual_source` change. If Manim is already the active source, green "Manim ✓" likewise previews the existing render.
4. If no Beats Studio Manim render is available, show grey disabled "Manim" with a tooltip that Manim is created in Beats Studio. This applies whether the clip is locked or unlocked; remove the plain/purple Cutroom creation state.
5. Preserve Mosaic, Publish, Draft, Captions, clip locking, and Beats Studio design/render behavior. Do not delete existing Manim/library files as part of this fix.

## Verification

- **V1 — regression test:** add or update a test in the existing test pattern proving initialization cannot be blocked by the removed settings/music-upload DOM and that the custom alert setup is reached even if another setup step fails. The test should fail on the old code and pass on the fix where the harness can express that.
- **V2 — OK dismissal:** load Cutroom, select no transcript range, click Add Audio Segment on an unlocked clip, confirm the notice appears, and dismiss it with OK.
- **V3 — every dismissal path:** repeat the notice and dismiss it separately with X, Escape, Enter, and a backdrop click. Confirm Copy Message copies the message.
- **V4 — normal segment flow:** select a transcript range and add it as an audio segment successfully. Confirm the alert path itself adds no segment and saves no plan change.
- **V5 — initialization/settings:** confirm page initialization completes without the `importMusicBtn` TypeError and the shared settings UI still opens.
- **V6 — Dock Bottom gone:** confirm the transcript header has no Dock Bottom/Side-by-Side toggle and the layout is side-by-side.
- **V7 — stale mode recovery:** set `localStorage.setItem('ddma_transcript_dock_mode', 'bottom')`, reload Cutroom, and confirm the layout is still side-by-side and the stale key is cleared/ignored.
- **V8 — resize/collapse/narrow:** confirm panel resizing still works side-by-side, transcript collapse/expand still works, and narrowing the window below 1100px does not blank or bottom-dock the layout.
- **V9 — Beats Manim preview:** on a clip with a Beats Studio Manim render (for example 250-6 or 250-7 if still present), confirm blue "Manim available"; click it and confirm the existing Beats render previews, no `/render-local-infographic` request is made, infographic/manim file hashes and plan/visual_source are unchanged, and Mosaic remains active.
- **V10 — no Beats Manim:** on a clip with no Beats Studio Manim render, confirm grey disabled "Manim" with the Beats Studio tooltip, including when locked and when only a library infographic file exists. Right-click must not start a render.
- **V11 — black hole closed:** confirm Cutroom contains no invocation of the library render path and `/render-local-infographic` is removed or refuses; report any retained non-Cutroom library-stitch caller.
- **V12 — suites and fan-out:** run the relevant existing suites in both clones, run `scripts/check_fanout.py`, and report counts, pre-existing failures, commit hashes, and any residue. Code and tests must match across deepDive and mdIngest; spec and evidence screenshots are deepDive-only.

## Build summary (2026-12-02, deepDive; code+tests mirrored to mdIngest)

Setup: pulled both clones first (deepDive c39bfb59, mdIngest c6ce6af, clean).
Pre-existing residue, untouched: modified root/project plans
(ddma/plan.json, ddma/docs/plan.json, ddma/projects/episode_250/plan.json +
plan.meta.json, src/ddma/docs/episodes/250/plan.json) and untracked
ddma/projects/episode_250/storyboards/clip_8_storyboard.json (user in-progress
publish work). Spec saved verbatim. Three evidence mocks copied from the
Windows Screenshots folder by date/time + content (originals retained there):
072140 (07:21, stuck System Notice) -> issue-169 (F33C19E3...);
074831 (07:48, blanked dock layout) -> issue-170 (EA4DED40...);
084236 (08:42, 250-6/250-7 blue Manim available) -> issue-171 (1884684F...).
The ~07:24/~07:49/~08:44 times are approximate; no filename was invented.

Fix (curator.html + scratch/run_curator.py; no UI framework or plan changes):

- Issue 169: deleted the dead local-settings music-upload block and the
  unreachable renderSettingsMusicList (their DOM was removed in the
  shared-settings migration; the unguarded importMusicBtn.addEventListener
  threw at startup and killed setupCustomAlertModal). Init is now
  fault-isolated: each setup runs inside safeSetup(name, fn) which logs and
  continues, and setupCustomAlertModal runs first, so a future throwing setup
  can never trap the System Notice again. Copy Message was unwired for the
  same reason and works now that its setup runs.
- Issue 170: Dock Bottom removed entirely -- button, setupTranscriptDockMode
  (+ init call), .dock-bottom CSS, and the bottom-dock resizer branch. Narrow
  windows keep side-by-side geometry. Init clears any stale
  ddma_transcript_dock_mode value once, so trapped layouts recover on load.
- Issue 171: Cutroom no longer creates Manim. The Manim button's left/right
  click invocation of runLocalInfographic is gone (read-only
  previewBeatsManim instead); /render-local-infographic now refuses with 410
  Gone. A second latent black-hole writer was found during the audit --
  /update-archetype-beat's recompile_short branch library-stitched into the
  same filenames with zero callers anywhere -- and it now refuses with 410 as
  well. The shared archetype_studio.stitch_precompiled_archetypes_for_clip
  function itself is retained (library code, still importable; no other
  callers). Beats availability is by provenance: _clip_has_beats_manim
  requires a stored storyboard with scenes AND a rendered infographic/manim
  file in the local cache (the file the preview serves); exposed as
  has_beats_manim + beats_manim_file in /get-project. Blue "Manim available"
  and green "Manim (check)" preview the existing Beats render read-only (no
  render, no stitch, no file write, no plan or visual_source change); no
  Beats render -- locked or unlocked, library-only or nothing -- shows grey
  disabled Manim with the Beats Studio tooltip.

Verification:
- V1: new ddma/tests/test_cutroom_issues_169_170_171.py (15 tests: Python
  grep pins + node-harness extraction + provenance fixtures). Fails on the
  base tree (10 failed + 4 errors, only the wiring-preservation test passing)
  and passes on the fix -- the TypeError on the removed music DOM reproduces
  pre-fix. node --check passes on the page's inline script.
- V2-V10 (served-page/client behavior): user's live check on Windows (no
  browser automation was run here). Supporting evidence gathered without
  servers: _clip_has_beats_manim probed against the real 250 tree returns
  250-0..250-8 manim filenames and "" for 9-13 (matches published/designed
  state; 250-6/250-7 recognized for V9); page JS syntax-valid; no server was
  started and no Mosaic/Manim/transcription/publish ran.
- V11: curator.html contains no runLocalInfographic and no
  render-local-infographic fetch; both endpoints refuse 410 in code;
  stitch_precompiled_archetypes_for_clip has no callers left in
  run_curator.py (retained only as shared library code in
  archetype_studio.py). No other library-stitch callers found repo-wide.
- V12: deepDive ddma 167 passed + 6 pre-existing failures (cv2 module,
  mosaic load_settings env, 4 node-harness WinError 206 -- identical set to
  the Issue 174 base run); deepDive ingest 17 + 2 pre-existing narrative
  harness failures; mdIngest curator files 53 + 1 pre-existing settings
  failure. scripts/check_fanout.py: All pairs in sync.
- Audit notes (169 req 4): other init setups reference guarded or live DOM
  (settingsBtn guarded; resizer/sidebar elements present); safeSetup covers
  any future thrower. Unlocked clips show the grey disabled Manim button even
  when a Beats render exists (lock-gating stays consistent with
  Mosaic/Publish/Draft); the rule "grey when no Beats render" applies in both
  lock states as specced. No plan, content, media, hub, or settings files
  touched; no Manim/library files deleted.

Files: ddma/curator.html, ddma/scratch/run_curator.py (fix);
ddma/tests/test_cutroom_issues_169_170_171.py (new, 15 tests); this spec +
Summary; defect-specs/mocks/issue-169|170|171-*.png (3 mocks, deepDive only).
Code/tests mirrored 1:1 to mdIngest.
