# Spec F — Workspace & studios polish: deliberate transcription, mempool-aware picker, one theme, one header, one pane pattern

Source: the user's manual test of the Workspace page and both studios (2026-11-23) and his rulings the same day. This spec collects the workspace findings from that test — transcription must never start itself, the slug picker must see the mempool, the folder switch needs its caution — and the cross-app consistency items: the landing page joins the application theme, the Docs entry points at the application help, both studios share one header pattern, and both use one pane-collapse pattern.

**Terms (the user's model):** the **Workspace** is the envelope — the landing page. **Cockpit, Cutroom and Beats Studio are the apps** inside it. Whether two of them happen to be served by the same process is an implementation detail the user never sees; specs and UI copy use the envelope/apps language.

## Grounding (verified at deepDive `99695908`)

- The audio branch of `handle_unified_drop` in `ingest/server.py` saves the dropped audio and immediately calls `start_auto_transcription_pipeline(..., force=True)` — force bypasses the pipeline's own "transcription already exists" guard. `sync_dd_hub_inputs` also fires the pipeline for synced audio that has no transcription yet. The deliberate trigger exists separately: `POST /api/audio/transcribe`, an explicit endpoint that starts (or re-starts, with force) transcription for one episode.
- `list_dd_hub_inputs` builds its slug list only from subfolders of `dd_hub/inputs/`; mempool drafts live in the summary structure (`src/_<slug>.md`, enumerated by `parse_summary_structure`) and never appear in the Workspace slug picker.
- The landing page H1 reads "🏠 mdIngest Workspace" (`ingest/landing.html`). Choosing a folder in the Workspace card saves it immediately; the card carries no caution about switching.
- The landing page still has its own palette (14 distinct hex colours) while `ddma/curator.html` and `ddma/beats.html` share the Warm Sand Editorial token set (`:root` tokens + `applyTheme` reading the `ddma-theme` preference).
- The Workspace Apps tile "Docs" links to `http://localhost:3000/` (the mdBook book site). The application help is a different page: `/docs/documentation.html`, served by the Curator on :8000 — the page Cutroom's own Docs button already opens (`ddma/curator.html`, the header Docs link).
- Cutroom's top-right header holds a Docs link, a Settings button, and a Workspace link. The Settings button and the sidebar footer's "System Settings" entry open the same settings modal — two doors, two positions, one app. Beats Studio has no settings door at all today; the Cockpit's settings doors are inventoried in Phase 5.
- Beats Studio's top-right holds plain links (Workspace, cockpit, Cutroom) with inconsistent label casing.
- Cutroom collapses its sidebar via a `.collapsed` class on `.sidebar-panel` (an icon rail remains). Beats Studio collapses panes via `toggleSidePane` — a collapse button in each pane header and an 18px expand edge tab, session-only state. Two patterns for the same gesture.

## The rulings this spec implements

1. **Transcription is never automatic.** It starts only from the deliberate trigger in the Cockpit. Filing audio — by drop or by sync — never starts it.
2. Replacing the audio of an episode that **already has a transcription** is a deliberate, confirmed act; the pair must never be desynced silently.
3. The slug picker lists the **mempool**, not just input folders.
4. One application, one styling: the landing page adopts the shared theme; both studios share one header link pattern; both use one pane-collapse pattern (Beats Studio's, the purpose-built one).
5. "Docs" everywhere means the **application help** — the Curator-served documentation page — not the book site.
6. **Settings: one source, one position, every app.** The same settings (one saved source) are reachable from the **bottom of the left pane** in each of the three working apps — Cockpit, Cutroom, Beats Studio — and from **no** top-right header. This is the one-path rule applied to position: the door is in the same place on every screen, not a different path per screen. No app grows its own settings store or its own field set; each door opens the same settings.

## Rules (every phase)

- Work in the WSL clones (`~/github/deepDive`, `~/github/mdIngest`); pull both before starting.
- The fix lands in deepDive first and is mirrored to mdIngest in the same phase; run the fan-out parity check after each phase and include its output in the report. The plan data files (`ddma/plan.json`, `ddma/docs/plan.json`) are deepDive-only and are never mirrored; if the fan-out check flags them, report the flag and leave them.
- One local commit per phase per repo. Push both repos only after the final phase's Verify passes.
- Tests use a fixture hub and fixture files only. Starting the app's own servers in a test is fine; no transcription, Mosaic, or Manim run is triggered by any test — stub the pipeline entry point where a code path would call it.
- If a phase's premise check contradicts this spec's grounding, STOP that phase and report what the code actually shows; do not improvise a redesign.

## Phase 1 — Transcription only by deliberate trigger

**Fix (ingest/server.py; ingest/landing.html for the confirm):**

- Inventory every caller of `start_auto_transcription_pipeline`. Callers that fire as a side effect of a file landing or syncing lose the call — at minimum the audio branch of `handle_unified_drop` and the audio handling in `sync_dd_hub_inputs`. The deliberate `POST /api/audio/transcribe` endpoint keeps its behaviour exactly (including its force semantics — it is the deliberate re-transcribe door). Any other caller the inventory finds is classified in the report as side-effect (call removed) or deliberate (kept, with the reason).
- The audio drop then only files the audio (hub inputs copy + local episode copy, as today) and reports: "Audio saved for episode N — transcription starts from the Cockpit podcast tab." Sync reports the audio as ingested, untranscribed.
- Overwrite guard: `list_dd_hub_inputs` episode entries become objects carrying `has_audio` and `has_transcription` alongside the number (the landing page is the endpoint's only consumer; slugs stay plain strings). When the selected episode `has_transcription`, the page asks before uploading — "Episode N already has a transcription based on its current audio. Replace the audio? The transcription will no longer match until you re-transcribe from the Cockpit." — and sends an explicit `force` flag only on confirmation. Server-side, independent of the page: an audio drop for an episode with an existing transcription and no `force` in the request writes nothing and returns an error naming the state and the remedy. An episode with audio but no transcription, or no audio at all, ingests without any prompt.

**Verify:** with the pipeline entry point stubbed and counted: (1) dropping audio on a fresh fixture episode saves both copies, the stub count stays 0, and the response carries the cockpit-pointer message; (2) syncing an inputs folder containing new audio likewise starts nothing; (3) dropping on an episode with a fixture transcription, without force: nothing is written (both copies' hashes unchanged) and the named error returns; with force after the page confirm: the audio is replaced and the stub count still stays 0; (4) `POST /api/audio/transcribe` still invokes the pipeline exactly once per call.

## Phase 2 — The slug picker sees the mempool

**Fix (ingest/server.py, `list_dd_hub_inputs`):**

- The slugs list merges the mempool draft slugs from `parse_summary_structure` (the `_`-prefixed drafts, prefix stripped) with the `inputs/` slug folders — deduplicated, sorted. Episodes behaviour unchanged (beyond Phase 1's entry objects).

**Verify:** against a fixture hub whose summary holds a mempool draft with NO corresponding inputs folder: the endpoint's slugs include that draft's slug alongside a fixture inputs slug; a draft that also has an inputs folder appears once; calling the endpoint writes nothing (hub + summary hashes unchanged).

## Phase 3 — Workspace page: plain title, folder-switch caution

**Fix (ingest/landing.html):**

- The H1 loses the emoji: "mdIngest Workspace". (The `<title>` already has none.)
- Under the folder controls, a standing caution line: "Choosing a folder switches the whole workspace to it. Restart the apps afterwards so every app reads the same folder — your previous folder is not changed."
- Selecting a folder different from the current one asks first (a confirm naming the picked path and the restart consequence, same words as the caution); selecting the current folder again, or cancelling the browser, saves nothing.

**Verify:** (1) the rendered H1 contains no emoji; (2) the caution line is present in the Workspace card; (3) in a fixture run, picking a different folder shows the confirm and only saves after acceptance; cancelling leaves the saved hub path unchanged.

## Phase 4 — The Workspace page adopts the application theme

**Fix (ingest/landing.html):**

- Inventory every colour on the page (14 distinct hexes at the grounding head) and produce the colour→token mapping table against the shared set in `ddma/curator.html`'s `:root`, in the report, before editing.
- Replace the page's palette with the shared tokens: the same `:root` variable definitions, the same `applyTheme` + `ddma-theme` localStorage contract, body and components reading variables — the treatment Beats Studio received, applied to the landing page. Semantic colours (success/error states) map to the shared semantic tokens; genuinely page-specific decoration may stay literal only if listed as an exemption with a reason.

**STOP rule:** if the mapping is not at least ~90% mechanical, stop this phase and report the table. `ddma/curator.html` and `ddma/beats.html` diffs stay empty in this phase either way.

**Verify:** (1) computed body background and text colour on the landing page equal Cutroom's (`#fbf9f5` / `#1c1917` family via the tokens); (2) the hex audit: outside `:root`, only exempted literals remain; (3) the page's cards, tiles, pickers and drop zones render in the shared palette with no layout change (DOM structure diff is styling-only); (4) Phases 1–3 behaviours on the page still pass (picker lists, confirm, caution line).

## Phase 5 — One header pattern; Docs means the application help

**Fix (ingest/landing.html, ddma/curator.html, ddma/beats.html):**

- The Workspace "Docs" tile now opens the application help: `http://localhost:8000/docs/documentation.html` — the same page Cutroom's Docs link opens. The tile's state badge follows the **Cutroom** entry of `/api/suite/status` (the app that serves the page), and its click handler treats a failed Cutroom state the way the other tiles treat theirs (retry, then open). The mdBook server stays in the auto-start suite unchanged — the book remains reachable at its own address; only the tile's target changes.
- Both studios get the same top-right link set, each omitting the link to itself, labels identical in wording and casing on both pages: **Workspace, Cockpit, Cutroom, Beats Studio, Docs**. Docs on both pages opens the same application-help URL as above. Link styling uses each page's existing header-link appearance (post-Phase 4, both are on the shared theme).
- Cutroom's top-right **Settings button is removed**, and so is any top-right settings entry the premise inventory finds on the Cockpit. The settings door pattern is then normalized across the three working apps:
  - Premise inventory, in the report before editing: every current settings door on the Cockpit, Cutroom and Beats Studio (position + what it opens + what it writes).
  - Each of the three apps ends with exactly **one** settings door: a "System Settings" entry at the **bottom of the left pane** (Cutroom's sidebar-footer entry is the model — it stays; the Cockpit's door is moved/kept there per the inventory; Beats Studio gains the entry at the bottom of its clips pane).
  - Every door opens **the same settings**: the same fields, the same modal behaviour, and the same saved source (the hub vault settings) — a change saved through one app's door reads back identically through the others. No app stores its own copy of any setting.
  - The Workspace envelope has no left pane and is not a fourth door: its existing pointer line ("in the app's Settings") stays as is.

**Verify:** (1) the Workspace Docs tile's href is the help URL, and with a fixture suite its badge mirrors the Cutroom state; clicking it lands on the help page served on :8000; (2) Cutroom's header contains the four links (no Cutroom link, no Settings button) and Beats' header contains its four (no Beats link), with identical labels; (3) settings doors: no top-right settings entry remains on any app; each of Cockpit, Cutroom and Beats shows its single "System Settings" entry at the left pane bottom; with a fixture vault, a harmless field changed and saved through Beats' door reads back with the new value through Cutroom's door and in the vault file itself (one source, three doors); (4) no other header element moved on either studio page.

## Phase 6 — One pane-collapse pattern (Cutroom adopts Beats')

**Fix (ddma/curator.html):**

- Premise inventory, in the report before editing: how Cutroom's `.sidebar-panel.collapsed` rail behaves today (what stays visible/clickable when collapsed — including the sidebar footer's System Settings), how the right-side transcript pane (if separately collapsible) behaves, and how Beats' `toggleSidePane` pattern works (header collapse buttons `btn-collapse-left/right`, 18px expand edge tabs `tab-expand-left/right`, `lfPaneState` session state).
- Cutroom's collapsible panes adopt the Beats pattern: a collapse button in the pane header, an 18px expand edge tab when collapsed, session-only state, the same dimensions and glyphs. The settings entry and every other function the panes carry remain reachable in both states — collapsed, they live behind the edge tab exactly as Beats' pane contents do.

**STOP rule:** if the inventory shows the rail's collapsed state carries functions that must stay one-click reachable (i.e., collapsing-to-gone would remove a working surface rather than hide a pane), stop this phase and report both inventories instead of removing function.

**Verify:** (1) collapsing Cutroom's left pane hides it fully and the player/list area grows by the pane's width minus the 18px tab (the Beats measurement); the edge tab restores it; (2) the same for any second collapsible pane; (3) post-cycle, the pane's contents (project list, System Settings entry) work as before; (4) Beats Studio is untouched in this phase (its diff is empty) and its collapse still measures as before.

## Report

Per phase: the premise check (what the code showed, with file/line sites — Phase 1 must include the full caller inventory of the transcription pipeline with its side-effect/deliberate classification; Phase 4 the mapping table; Phase 6 the two-pattern inventory), files changed, the fan-out check output, the Verify outcomes, and the two commit hashes. Then: the final heads of both repos, `git status` of both clones (any residue named, never silently left), and any divergence from this spec stated plainly with its reason.

---

## Build summary I — Restore the Transcribe Audio trigger on the Cockpit podcast tab (2026-11-28)

### Root cause & changes
- **Root cause:** Commit `e3503a2e` deleted the "2. Local Whisper Speech-to-Text Engine" card in `ingest/cockpit.html` (which contained `#whisper-model-select` and `#btn-transcribe`) when transcription was temporarily changed to auto-run on `dd_hub` sync, leaving `triggerWhisperTranscribe()` (`ingest/cockpit.html:4581`) and `POST /api/audio/transcribe` (`ingest/server.py:5018`) intact without any DOM trigger after Spec F removed the automatic sync call.
- **Changes:**
  - `ingest/cockpit.html`:
    - Restored `#whisper-model-select` (`large-v3-turbo` selected by default, plus `small.en`, `small`, `base.en`, `base`, `medium.en`) and `#btn-transcribe` (`⚡ Transcribe Audio`, wired to `onclick="triggerWhisperTranscribe()"`) inside the Source Audio card (`#source-audio-track-card`) right above `#transcribe-status-text`.
    - Updated `loadAudioStatus()` so `#btn-transcribe` is disabled (`⏳ Transcribing...`) while `data.job_status === 'processing'` and enabled (`!data.has_audio`, `⚡ Transcribe Audio`) when audio is ready.
    - Updated `triggerWhisperTranscribe()` to disable `#btn-transcribe` (`⏳ Transcribing...`) immediately upon click and `await loadAudioStatus(selectedEpisode.filename)` when the background job starts.
    - Updated the empty-state message in `renderPodcastStudioView()` (`#podcast-transcript-paper`) to name `"Source Audio (Audio Track) card"` and `"⚡ Transcribe Audio"`.
  - `ingest/tests/test_narrative_streamline.py` (mirrored to `mdIngest/tests/test_narrative_streamline.py`):
    - Added `TestSpecFTranscribeTrigger.test_v1_v2_v3_transcribe_trigger_dom_harness_and_guardrails` verifying V1, V2, and V3 via structural assertions and a Node DOM harness.
  - `defect-specs/deepdive-spec-f-transcribe-trigger.md`:
    - Saved the full spec document in `deepDive/defect-specs/`.

### Verification (V1–V4)
- **V1 (Button + select present and wired in the Source Audio card):** PASS — `#btn-transcribe` (`⚡ Transcribe Audio`, `onclick="triggerWhisperTranscribe()"`) and `#whisper-model-select` (`large-v3-turbo` default) are inside `#source-audio-track-card` alongside `#native-audio-player` and `#transcribe-status-text`; in Episode 251's state (`has_audio: true, has_transcript: false`), `#btn-transcribe` is enabled and `#podcast-transcript-paper` empty state names `"Source Audio (Audio Track) card"` and `"⚡ Transcribe Audio"`.
- **V2 (Progress + confirm + never automatic):** PASS — `start_auto_transcription_pipeline` has a single caller in `ingest/server.py` (`POST /api/audio/transcribe`); loading status makes zero calls to `/api/audio/transcribe`; clicking `#btn-transcribe` disables the button, displays `⏳` progress in `#transcribe-status-text`, and POSTs `{"filename": "251.md", "model": "large-v3-turbo"}`; when `has_transcription` is true, `confirm(...)` gates re-transcription.
- **V3 (No regressions):** PASS — `#native-audio-player` speed controls (`1x`/`1.5x`/`2x`), `#btn-trigger-gemini-deck` (`runGeminiReview()`), and `#podcast-export-deck-card` (`renderPodcast()`) remain intact; `ingest/tests` (`5/5` pass) and `ddma/tests` pass in both clones; `scripts/check_fanout.py` reports `All pairs in sync.`
- **V4 (Live Episode 251 transcription):** user step — pending the pull.

---

## Build summary II — Honest mdbook preview status + SUMMARY.md mempool deduplication & Episode 251 template restoration (2026-11-28)

### Root cause & changes
- **Part B (mdbook preview falsely reports "running"):**
  - **Root cause:** `is_mdserve_running()` (`ingest/server.py:203`) returned `True` whenever `mdserve_process.poll() is None` without probing `127.0.0.1:3000`, and `_ensure_mdserve_running()` (`ingest/server.py:58`) redirected `stdout/stderr` to `subprocess.DEVNULL` and returned `(True, "")` immediately after `Popen` without waiting for port 3000 to bind. Furthermore, **the user's hypothesis in B2 was confirmed**: `mdbook build` / `mdbook serve` fails with exit code `101` (`ERROR Summary parsing failed ... Caused by: Duplicate file in SUMMARY.md`) whenever `SUMMARY.md` contains duplicate filenames, so the Part C `SUMMARY.md` duplication bug also caused `mdbook serve` to fail its build while the Cockpit reported green `"🟢 Preview:3000"`.
  - **Fix (`ingest/server.py`):**
    - `is_mdserve_running(port=3000)` now returns `True` **only** when `127.0.0.1:3000` actually accepts a TCP connection (`_port_open(port)`), never on a process handle alone.
    - `_ensure_mdserve_running(port=3000, wait_timeout=4.0)` heals `SUMMARY.md` via `sync_summary_file` if `_summary_needs_heal()` detects duplicate filenames on disk, captures `mdbook serve` stdout/stderr to a log file instead of `DEVNULL`, polls `_port_open(port)` until it binds (or the process exits), and on failure logs the captured output (`[suite] Failed to start Docs (mdbook :3000): ...`), sets `_suite_state["docs"]["state"] = "failed"`, and returns `(False, err_msg)`.
- **Part C (Mempool duplicates in the left panel + Episode 251 placement):**
  - **Root cause:**
    1. In `sync_summary_file()` (`ingest/server.py:3395-3406`), the `for line in middle_lines:` loop emitted `_emit_mempool()` on `- [mempool](mempool.md)` and `_emit_template()` on `- [template](template.md)`, and then fell into `else: new_lines.append(line)` for all the indented child lines (`    - [Title](file.md)`) of the old `mempool` and `template` sections — re-appending every old child line (including drafts that had just been mined to template or deleted) and doubling the entries on every sync/drop/mine.
    2. `parse_summary_structure()` (`ingest/server.py:3248-3306`) appended every markdown link with no deduplication.
    3. When `_attention-as-ai-economic-engine.md` ("Intension and the Active Attention") was mined to `#251` (`src/251.md`), `sync_summary_file` kept the old `_attention-as-ai-economic-engine.md` line in `- [mempool](mempool.md)`, and `_ingest_research_payload_to_episode` did not check if a non-numeric slug's title already matched a mined episode in `template`.
  - **Fix (`ingest/server.py`):**
    - C1: `parse_summary_structure()` deduplicates `chain_items`, `template_items`, and `mempool_items` by `filename` and `slug` (keeping the first occurrence), promotes any numbered episode (`^\d+\.md$` or `number` set) found in `mempool` to `template_items`, auto-discovers any mined numbered `src/<num>.md` file on disk (`> max_chain_num`, such as `src/251.md`) into `template_items`, and filters out any stale mempool ghost entry whose normalized title matches a mined episode in `template_items` or `chain_items`.
    - C2 & C3: `sync_summary_file()` deduplicates `template_items` and `mempool_items`, removes any mempool entry whose filename/slug/title is already in `template_items`, and skips all old child lines inside `- [mempool` and `- [template` when regenerating `middle_lines`. `_ingest_research_payload_to_episode()` matches incoming research drops by normalized title against `template` so an already-mined episode (like `#251 : Intension and the Active Attention`) stays in Block Template and never resurrects its old Mempool draft.

### Verification (V1–V6)
- **V1 (Part A — Clip 3 FORMULA Manim lands in temp dir):** PASS — see Spec H2 Build summary XXV.
- **V2 (Part A — "complete" is honest):** PASS — see Spec H2 Build summary XXV.
- **V3 (Part B — mdbook status tells the truth):** PASS — verified by code and unit test (`TestSpecFMdbookAndMempoolDedup.test_v3_mdserve_status_probes_port_and_logs_bind_failure`) that `is_mdserve_running()` returns `False` when `mdserve_process` is alive (`poll() is None`) but nothing is listening on the port, returns `True` only when a TCP listener answers on the port, and `_ensure_mdserve_running()` logs the captured `mdbook` error output and reports `state == "failed"` when `mdbook` fails to bind.
- **V4 (Part C — no duplicates + 251 in Block Template):** PASS — verified by code and unit test (`TestSpecFMdbookAndMempoolDedup.test_v4_summary_parse_and_sync_deduplicate_and_place_251_in_template`) with a fixture `SUMMARY.md` containing 3× duplicated mempool drafts plus `_attention-as-ai-economic-engine.md` and `src/251.md`: `parse_summary_structure()` returns each mempool draft once (`_mathematics-of-cognition.md`, `_bitcoin-core-architecture.md`, `_quarks-as-photons-in-3d-space.md`), places `(251, "251.md", "251 : Intension and the Active Attention")` at the top of `template` ahead of `#250` and `#249`, and `sync_summary_file()` writes a clean `SUMMARY.md` with zero duplicate links.
- **V5 (No regressions):** PASS — `7/7` tests in `ingest/tests/test_narrative_streamline.py` and `109` tests in `ddma/tests` pass in both clones; `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows ONLY the intended code/test/spec changes with zero untracked files and zero edits to the repo's clean `src/SUMMARY.md`.
- **V6 (User live checks on Windows):** user step — pending the pull.

---

## Build summary III — Research tab is the mdbook served + Dissemination panel + Manim LINKS kind (2026-11-29)

### Root cause & changes
- **Parts A–D (Issue 157 — The Research tab must BE the mdbook served; delete parallel rendering, remove the PREVIEW button):**
  - **Root cause:** The Research tab middle pane rendered a second client-side copy of each episode (`renderMarkdownInPreview()` in `ingest/cockpit.html`, with `marked.parse()`, `renderMathInElement()`, `buildInfographicCarouselHtml()`, and the Issue 153 strip-removal regex) in parallel with the actual mdBook served on `http://localhost:3000/<episode>.html`, and exposed a top-bar `#btn-serve` (`PREVIEW` / `🟢 Preview:3000`) toggle button calling `toggleMdServe()` (`POST /api/mdserve {action: 'toggle'}`), which killed a running `mdbook serve` when clicked while serving.
  - **Supersession:**
    - **Issue 154 is superseded:** `#btn-serve` (the `PREVIEW` button) is removed entirely rather than converted to an "ensure + open new tab" button, because the Research tab middle pane itself is now the served mdBook.
    - **The Issue 153 patch is superseded entirely:** the strip-removal regex and `renderMarkdownInPreview()` are deleted (`src/250.md`'s END marker is NOT restored here — content files are untouched and remain the user's to push manually).
  - **Changes (`ingest/cockpit.html`, `ingest/server.py`):**
    - Embedded `<iframe id="mdbook-research-iframe" src="http://localhost:3000/<name>.html">` directly inside `#paper-sheet` via `getMdbookEpisodeUrl(filename)` and `renderResearchMdbookView(epData)` (`251.md` -> `http://localhost:3000/251.html`, `_mathematics-of-cognition.md` -> `http://localhost:3000/_mathematics-of-cognition.html`), updating on every left-sidebar selection (`loadEpisode`).
    - Deleted `buildInfographicCarouselHtml()` and `renderMarkdownInPreview()` from `ingest/cockpit.html` while keeping `buildSyndicationAndWalletHtml()` and `renderNarrativeTab()` intact for the Narrative tab.
    - Removed `#btn-serve` from `.command-center`, removed its status badge painting from `fetchStatus()` and its visibility toggle from `switchMiddleTab()`, deleted `toggleMdServe()`, and updated `POST /api/mdserve` in `ingest/server.py` to support `'ensure'` (starts `mdbook serve` via `_ensure_mdserve_running()` if not running; never stops a running server) and `'stop'` (removing `'toggle'`).
    - Added `mdserve_error` to `GET /api/status` and implemented a clear recoverable down-state in `#paper-sheet` when `is_serving` is `false` (`"The book is not serving on localhost:3000"`, displaying `#mdbook-down-reason` and a `"Start the book"` button `#btn-start-mdbook` wired to `ensureMdbookServe()`, which POSTs `{"action": "ensure"}` to `/api/mdserve` and loads the iframe only after `is_serving: true` is confirmed).
- **Part E (Research tab right-pane Dissemination panel — design authority: `mock-dissemination-panel.png`):**
  - Added `GET /api/episode/podcast_urls?filename=<ep>.md` in `ingest/server.py`, resolving `dd_hub/episodes/<ep>/podcast_urls.json` (matching the existing `dd_hub` root resolution used by `/api/audio/status`) and returning `{success, filename, episode, has_podcast_urls, web_url, platforms}` with deterministic `web_url = "https://deepdive.shutri.com/<name>.html"`.
  - Added `#dissemination-panel-card` to `#right-deck-research` above the Astrolabe metrics card in `ingest/cockpit.html` (following `mock-dissemination-panel.png`), displaying the episode title (`#dissemination-ep-title`), clickable `WEB` link (`#dissemination-web-link`, `target="_blank"`), and `LISTEN` list (`#dissemination-listen-list`) with clickable rows (`target="_blank"`, `overflow: hidden; text-overflow: ellipsis; white-space: nowrap`) for `Spotify`, `Apple Podcasts`, `Fountain`, and `YouTube Music` when `podcast_urls.json` is present, or `"Podcast links not yet published"` when absent.
- **Part F (Manim `LINKS` kind — one scannable QR code per clip chosen from a dropdown — design authority: `deepdive-design-section-panel-mockup-links.png`):**
  - Added `"links"` to `FRESH_KINDS` in `ddma/manim_fresh_design.py` and `FRESH_STAGE_KINDS` in `ddma/manim_infographic_engine.py`, with `LINK_PLATFORMS = ("web", "spotify", "apple_podcasts", "fountain", "youtube_music")`, `LINK_LABELS`, `fetch_episode_dissemination_links(ep_num, hub_root=None)`, `generate_qr_matrix(url)` (with a pure-Python ISO/IEC 18004 QR matrix fallback so QR generation works even without external packages), and `_qr_horizontal_bars(url)`.
  - Implemented the `LINKS` 740×740 stage layout in `_render_stage_body()` and `_chrome_bottom()`: top title + rule at `y = 2.50`, centered white quiet-zone square (`side_length=3.6` at `[0, 0.22, 0]`) with run-length-merged horizontal black QR bars encoding the single chosen URL, destination label (`SCAN FOR SPOTIFY`, `SCAN FOR WEB`, etc.) at `y = -1.95`, and the single bottom footer (`LINKS` on the left, `deepDive podcast · Ep {ep}` on the right).
  - Implemented deterministic fallback in `design_clip_artifact()` so if `podcast_urls.json` is missing or the chosen platform URL is absent, `LINKS` falls back cleanly to the Web URL (`https://deepdive.shutri.com/{ep}.html`) QR code with a `degraded` note rather than failing or rendering an empty frame.
  - Added `LINKS` to `#lf-cfg-kind` and added the single-slot `LINK` dropdown (`#lf-cfg-link`: `Spotify`, `Apple Podcasts`, `Fountain`, `YouTube Music`, `Web (deepdive.shutri.com)`) in `ddma/beats.html` (`renderConfiguratorSlot()`, `composeClientEffectivePrompt()`, `collectConfiguratorPayload()`, `renderClipManimPanel()`, matching `deepdive-design-section-panel-mockup-links.png`), and wired `link_platform` through `ddma/beats_server.py` and `ddma/scratch/run_curator.py`.

### Verification (V1–V8)
- **V1 (Research tab middle pane is the mdbook):** PASS — verified via `TestSpecFResearchTabMdbookAndDissemination` (`ingest/tests/test_narrative_streamline.py`) that loading an episode on the Research tab renders `<iframe id="mdbook-research-iframe" src="http://localhost:3000/<name>.html">`, and both `buildInfographicCarouselHtml` and `renderMarkdownInPreview` are completely removed from `ingest/cockpit.html`.
- **V2 (Selection updates the embedded book page):** PASS — verified via the Node DOM harness in `TestSpecFResearchTabMdbookAndDissemination` that selecting `250.md`, `251.md`, and `_mathematics-of-cognition.md` updates `#mdbook-research-iframe` `src` to `http://localhost:3000/250.html`, `http://localhost:3000/251.html`, and `http://localhost:3000/_mathematics-of-cognition.html` respectively.
- **V3 (PREVIEW button is gone):** PASS — verified that `#btn-serve` and `toggleMdServe` do not exist in `ingest/cockpit.html`, and `POST /api/mdserve` supports `'ensure'` and `'stop'` with no `'toggle'` branch.
- **V4 (Down-state is honest and recoverable):** PASS — verified via the Node DOM harness that when `is_serving` is `false`, `#paper-sheet` renders `"The book is not serving on localhost:3000"` with the failure reason and `"Start the book"` button (`#btn-start-mdbook`, no blank iframe); a failed start keeps the down-state with the error message; a successful start (`POST /api/mdserve {"action": "ensure"}`) transitions `#paper-sheet` to `<iframe id="mdbook-research-iframe">`.
- **V5 (No regressions):** PASS — Narrative, Podcast, and Social tabs and the Research tab right-pane Astrolabe metrics card remain intact; all unit tests in `ingest/tests` (`8/8`) and `ddma/tests` (`110/110`) pass in both clones; `scripts/check_fanout.py` reports `All pairs in sync.`
- **V6 (User live check on Windows — Research tab):** user step — pending the pull.
- **V7 (Dissemination panel):** PASS (automated unit + Node DOM harness in `TestSpecFResearchTabMdbookAndDissemination`: verified `/api/episode/podcast_urls` and DOM rendering for an episode with `podcast_urls.json` showing clickable `WEB` + 4 `LISTEN` platform links with `text-overflow: ellipsis`, and an episode without `podcast_urls.json` showing clickable `WEB` + `"Podcast links not yet published"`); live Windows check is a user step — pending the pull.
- **V8 (Manim `LINKS` kind renders one scannable QR code):** PASS (automated temp-dir Manim render + QR decode in `TestManimLinksKindAndQrCode.test_v8_links_kind_design_fallback_and_qr_decode`: verified `LINKS` configurator DOM slot & effective prompt format matching `deepdive-design-section-panel-mockup-links.png`, verified fallback to `https://deepdive.shutri.com/{ep}.html` when `podcast_urls.json` is missing, rendered a 740×740 `LINKS` MP4 for `link_platform="spotify"` via ManimCE in a temp directory, extracted a frame with `ffmpeg`, and decoded the QR code via `cv2.QRCodeDetector().detectAndDecode()` to the exact URL `"https://open.spotify.com/episode/2tBjjAeAcEkM5b7AkXfWeW"`); live Windows phone-camera scan is a user step — pending the pull.

---

## Build summary IV — Raise mdbook serve cold-build timeout to 60s, never kill a still-building process, and show starting state until port binds (2026-11-29)

### Root cause, cold-build measurement & changes
- **Root cause (Issue 158):** `_ensure_mdserve_running(port=3000, wait_timeout=4.0)` in `ingest/server.py` waited only `4.0s` for `127.0.0.1:3000` to bind, and when the deadline expired while `mdbook serve` was still alive (`rc is None`) — or when `_ensure_mdserve_running` was called again while a previous process was still building — it terminated the live `mdserve_process` and set `_suite_state["docs"]["state"] = "failed"` (`mdbook serve did not bind 127.0.0.1:3000 within 4.0s`).
- **Measured cold-build time & new timeout (F1):**
  - Timed on the repo tree using a temporary build output directory outside the repo: cold `mdbook build` took **`6.00s`**, and cold `mdbook serve` took **`12.23s`** from `Popen` to `127.0.0.1` TCP port binding.
  - Raised the default `wait_timeout` in `_ensure_mdserve_running` from `4.0s` to **`60.0s`** (`4.9x` the measured `12.23s` cold `mdbook serve` bind time, well above the `>= 2x` requirement).
- **Never kill a still-building process (F2):**
  - In `_ensure_mdserve_running()` (`ingest/server.py`):
    - If a previous `mdserve_process` is already alive (`mdserve_process.poll() is None`) and the port is not open yet, it is **not** terminated and no duplicate process is spawned; `_ensure_mdserve_running` falls through to poll the existing building process.
    - If `wait_timeout` expires and `mdserve_process.poll() is None`, the live process is left running, `_suite_state["docs"]` is set to `{"state": "starting", "started_at": started, "error": ""}`, and `_ensure_mdserve_running` returns `(False, "")`.
    - Only when `mdserve_process.poll() is not None` (actual process exit) or `Popen` throws an exception does `_ensure_mdserve_running` report `"failed"` with `mdbook serve exited with code {rc}: {captured}`.
    - Added `_get_docs_state(port=3000)` (used by both `GET /api/status` and `get_suite_status()`) so a live `mdserve_process` stays in `"starting"` (never timed out to `"failed"` after 12s) until either the TCP port probe `is_mdserve_running()` succeeds (`"running"`) or the process exits (`"failed"`).
    - `_start_suite_background()` runs `_ensure_mdserve_running` in a daemon thread so the 60s cold-build poll never blocks HTTP server boot or `/api/status` requests.
- **Starting vs. failed distinction on the Research tab (F3):**
  - `GET /api/status` now returns `mdserve_state` / `docs_state` (`"starting"` | `"running"` | `"failed"`) alongside `is_serving` (pure TCP port probe) and `mdserve_error`.
  - In `renderResearchMdbookView()` and `ensureMdbookServe()` (`ingest/cockpit.html`): when `is_serving` is `false` and the state is `"starting"` with no `mdserve_error`, `#paper-sheet` shows `#mdbook-starting-state` (`"The book is starting…"` with spinner `⏳`, no `"Start the book"` button, and no failure box) and polls `/api/status` via `scheduleMdbookStartingPoll()` until `is_serving` becomes `true`, at which point `<iframe id="mdbook-research-iframe">` loads automatically. The failure down-state (`"The book is not serving on localhost:3000"` + reason + `"Start the book"` button) appears **only** when `mdserve_state === "failed"` or `mdserve_error` is non-empty.
- **Explicit non-scope note:** The non-fatal `mdbook-katex` version warning (`built against mdbook v0.5.1, called from mdbook v0.5.4`) and JS KaTeX rendering warnings in the `mdbook` log are **NOT** modified here (separate issue; `book.toml`, the KaTeX preprocessor, and all content files are untouched).

### Verification (V1–V5)
- **V1 (Boot-time ensure starts the book):** PASS — verified live with `mdbook serve` against the repo tree and in `TestSpecFIvMdbookServeTimeoutAndStartingState`: `_ensure_mdserve_running()` waits for the build, binds the port in `5.45s`–`12.23s` (well within `60.0s`), sets `is_serving: True` and `state: "running"`, and never emits `"did not bind within"`.
- **V2 (`START THE BOOK` works when down):** PASS — verified via `TestSpecFIvMdbookServeTimeoutAndStartingState` (unit + Node DOM harness + live `mdbook serve` two-phase poll): pressing `"Start the book"` transitions `#paper-sheet` to `"The book is starting…"`, leaves a still-building process running across polls without killing it, and loads `<iframe id="mdbook-research-iframe" src="http://localhost:3000/250.html">` as soon as the port probe succeeds.
- **V3 (Down-state only on real failure):** PASS — verified that when `mdbook serve` actually exits (`returncode = 101`), `_ensure_mdserve_running` and `/api/status` report `mdserve_state: "failed"` with the captured exit log, and `#paper-sheet` renders `"The book is not serving on localhost:3000"` with `#mdbook-down-reason` and `#btn-start-mdbook`, whereas a still-building process (`poll() is None`) renders only `"The book is starting…"`.
- **V4 (No regressions):** PASS — Research tab iframe embed, episode switching, Dissemination panel, Mine/Push, Narrative tab, and Podcast tab are untouched; `9/9` tests in `ingest/tests/test_narrative_streamline.py` and `9/9` tests in `ddma/tests/test_manim_fresh_design_directive.py` pass in both `deepDive` and `mdIngest`; `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows ONLY code/test/spec changes.
- **V5 (User live check on Windows):** user step — pending the pull.




