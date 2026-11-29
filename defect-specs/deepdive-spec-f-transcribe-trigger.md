## Standing instructions — apply to every job from this prompt file

1. **Save the spec.** At the start of the job, save this whole document into the repo's `defect-specs/` folder (deepDive only — mdIngest is code-only, no spec files there) as `deepdive-spec-f-transcribe-trigger.md`. The spec is tracked in the repo alongside the code.
2. **Update the summary before pushing.** After the work is done and verified, append the build summary to the relevant spec (here: Spec F, `deepdive-spec-f-workspace-polish.md` — determine the exact placement/format from the current Spec F file, do NOT hardcode it) BEFORE any commit or push — the summary travels in the same commit as the code, never after it, never separately.

---

# PART 1 — History lesson: transcription, the old trigger, and the broken pipe

Read this BEFORE touching code. It covers what transcription is in this project, the old trigger, and how the pipe broke — so the fix restores the intended trigger instead of inventing a new one.

## 1. What transcription is here

- **Input:** a NotebookLM master audio file (`.m4a`, 20–60 min, one long spoken conversation) dropped into `dd_hub/inputs/<ep>/`, plus a research payload (text) that becomes `src/<ep>.md`. Episode 251 is the live case: `251.mp3` (56:46) + `src/251.md` (3967 words).
- **Engine:** faster-whisper, model `large-v3-turbo`, WORD-LEVEL with timestamps. Not a plain transcript — the word-level timestamps are the ground truth for everything downstream: the narrative streamline (cuts), the clip boundaries (each clip's `source_start`/`source_end` come from the transcript), the captions burned into the clips, and the Manim stage timing (stages sit at sentence boundaries from the transcript).
- **Output:** a word-level transcript stored per episode (the podcast tab shows it in the transcript editor; `currentPodcastData.has_transcription` + `words_count` track it). No transcript → no cuts, no clips, no longform, no 251 pipeline. Transcription is the FIRST pipeline step and the gate for all of them.
- **Where it runs:** the Cockpit server (`ingest/server.py`, port 8088) exposes `POST /api/audio/transcribe`. The handler runs faster-whisper in the background (it takes several minutes for a ~1-hour file) and reports progress. The podcast tab is the ONLY place that calls it.

## 2. The rule: transcription is NEVER automatic (Spec F)

- This is a standing rule, not a preference. Transcription runs ONLY from a deliberate trigger on the Cockpit podcast tab. It must never run on audio upload, on page load, on episode select, on sync, or on any other action.
- The reason: transcription is slow (minutes), expensive (Whisper large-v3-turbo), and destructive if re-run carelessly (it re-cuts the transcript that cuts/clips depend on). The user decides when it runs, per episode, by clicking the button. Re-transcribing when a transcript already exists must confirm first (the handler already has that confirm dialog).
- Exactly ONE caller remains: the podcast-tab button's handler (`triggerWhisperTranscribe()` in `ingest/cockpit.html`), which POSTs to `/api/audio/transcribe`. Do not add another caller. Do not make any other path trigger it.

## 3. The old trigger (what the button was)

- **Where:** the Source Audio card (the Audio Track card) on the Cockpit podcast tab — the same card as the audio player (`251.mp3`, play/pause, 1x/1.5x/2x) and the transcribe-status text.
- **What:** a button labelled "⚡ Transcribe Audio" (id `btn-transcribe`) + a Whisper model select (id `whisper-model-select`) next to it.
- **How it worked:** clicking the button called `triggerWhisperTranscribe()`, which (a) confirmed first if a transcript already existed, (b) read the model from the select, (c) disabled the button, (d) wrote "⏳ Initializing Whisper (model)..." to the status text, (e) POSTed `{filename, model}` to `/api/audio/transcribe`, and (f) on success showed a toast ("⚡ Whisper transcription started in background!") and refreshed the audio status. Progress shows in the status text while Whisper runs — the standing rule is that all fields that take real time should show progress.
- **The empty state points at it:** when no transcript exists, the center panel says "No acoustic transcript available yet. Upload the NotebookLM original audio in the Audio Track card and click ⚡ Transcribe Audio." That sentence names the button and the card it lives in.

## 4. The broken pipe (how it broke, and what is still intact)

- **What is missing:** the button element (`btn-transcribe`) and the model select (`whisper-model-select`) are NOT in `ingest/cockpit.html` — no element with either id exists anywhere in the page (verified at deepDive 032df931). They were removed (or never re-added after a cockpit rework) and the handler was left behind.
- **What is still intact (do not rebuild these):** the handler `triggerWhisperTranscribe()` (cockpit.html:4551), the status text element (`transcribe-status-text`, line 1820), the empty-state instruction (line 2993), and the server endpoint (`/api/audio/transcribe`, ingest/server.py:5018). The backend and the handler are live; only the UI controls are gone.
- **Why it is dead code, not just hidden:** the handler does `document.getElementById('btn-transcribe')` and `document.getElementById('whisper-model-select').value` — both return null with the elements missing, so the handler would throw if anything called it. And nothing can call it, because no button is wired to it. The pipe is broken at exactly one place: the two missing elements.
- **The fix:** restore the two elements in the Source Audio card, wired to the existing handler. Do NOT rebuild the handler, the endpoint, or the transcript format. Do NOT add a second trigger. Do NOT make transcription automatic. The smallest fix that restores the intended trigger is the right one.

## 5. What "done" looks like

- The podcast tab for an episode with audio and no transcript (251) shows the "⚡ Transcribe Audio" button + model select in the Source Audio card.
- Clicking it starts Whisper with visible progress, and a word-level transcript lands (so cuts/clips become possible for 251).
- Clicking it when a transcript already exists asks for confirmation first.
- Nothing else triggers transcription. No auto-transcription on any path.
- The fix is in `ingest/cockpit.html` in BOTH repos (deepDive and mdIngest both carry `ingest/cockpit.html` at the same path). The server endpoint needs no change unless the restored trigger requires a param it does not already accept.

---

# PART 2 — Prompt: Restore the Transcribe Audio trigger on the podcast page

## Context (verified live 2026-11-28; code refs at deepDive 032df931 / mdIngest 7d2299fc — re-verify at the pulled head, paths and names may have moved)

Cockpit podcast tab, episode 251 "Intension and the Active Attention". The user dropped research + audio for the new episode: the research text is in (src/251.md, 3967 words) and the audio is in (251.mp3, 56:46, READY, playable in the Source Audio card). But there is NO way to trigger transcription — and without a transcript there are no cuts, no clips, and no 251 pipeline. This blocks the episode.

The trigger is missing from the page. The JavaScript handler `triggerWhisperTranscribe()` (cockpit.html:4551, calls POST /api/audio/transcribe) exists, the status text element (`transcribe-status-text`, line 1820) exists, the empty-state instruction ("Upload the NotebookLM original audio in the Audio Track card and click ⚡ Transcribe Audio", line 2993) exists, and the server endpoint (`/api/audio/transcribe`, ingest/server.py:5018) exists. BUT the button element (`btn-transcribe`) and the Whisper model select (`whisper-model-select`) that the handler reads are MISSING from `ingest/cockpit.html` — no element with either id exists anywhere in the page. So the handler is dead code (it would throw on `document.getElementById('btn-transcribe')` returning null, and on the missing model select), and the empty-state text points the user at a button that is not there.

Verification note (important — read before verifying): this clone is NOT connected to dd_hub, so the Cockpit server/UI does not run against a live hub mount here and cannot transcribe real audio here. V1–V3 are therefore verified by code + a DOM harness + unit tests — NOT by clicking in the Cockpit UI or running Whisper on real audio. The UI-level check (clicking Transcribe Audio for 251 and watching the transcript land) is the user's V4 step on Windows, where the hub and the servers are.

## Where

Cockpit podcast tab — `ingest/cockpit.html` (the Source Audio card) in BOTH repos (deepDive and mdIngest both carry `ingest/cockpit.html` at the same path). The server endpoint `ingest/server.py` (`/api/audio/transcribe`) already exists and needs no change unless the restored trigger requires a param it does not already accept.

## Finding

- The Transcribe Audio button (`btn-transcribe`) and the Whisper model select (`whisper-model-select`) are missing from `ingest/cockpit.html`. No element with either id exists in the page.
- The handler (`triggerWhisperTranscribe`), the status text element, the empty-state instruction, and the server endpoint all still exist. The pipe is broken ONLY at the UI: there is no control to invoke the handler.
- Transcription is NEVER automatic (Spec F) — so with the trigger missing, there is NO way to transcribe at all. Episode 251 is blocked at the first pipeline step.

## Fix

F1. **Restore the Transcribe Audio button.** Add the button back to the Source Audio card (the Audio Track card) on the podcast tab, labelled "⚡ Transcribe Audio", with id `btn-transcribe`, wired to the existing `triggerWhisperTranscribe()` handler. Place it where the user can find it next to the audio player — in the same card as the Source Audio player and the transcribe-status text, not buried in another tab or card.
F2. **Restore the Whisper model select.** Add the model select back (id `whisper-model-select`) next to the button, offering the Whisper models the handler/server already support (the handler reads `.value` from it — the options must match what `/api/audio/transcribe` accepts). The button must not throw when the select is present; if the handler reads the select before the button is clicked, the select must exist by then.
F3. **Visibility + progress + confirm.** The button must be VISIBLE and ENABLED when audio is present and no transcript exists yet for the episode (the 251 state). While Whisper runs, show live progress in the transcribe-status text (standing rule: all fields that take real time should show progress — the handler already writes "⏳ Initializing Whisper (model)..." there; keep and extend that so the user can tell it is still working). When a transcript already exists, keep the handler's existing confirm dialog (re-transcribing re-runs Whisper and takes several minutes — the user must confirm first). Do NOT make transcription automatic — it stays NEVER automatic (Spec F); the button is the ONLY trigger.
F4. **The empty-state text must be true.** The "No acoustic transcript available yet" message says "click ⚡ Transcribe Audio" — after this fix that button must actually be on the page, in the card the message names. If the message names a different card than where the button lands, fix the message to name the right place.

## Guardrails

- Pull all first (both deepDive and mdIngest clones), then implement. Commit + push all when done (push all / pull all; mdIngest is code-only, so a code change fans out to both).
- Scope: restore the trigger and nothing else. VERIFY on episode 251's state (audio present, no transcript) — by code + DOM harness. No other episode touched. No Mosaic runs, no Manim runs anywhere in this job. No substitutions. No auto-transcription, no auto-assemble, no auto-push.
- Code-only job (user, 2026-11-28): fix ONLY code in this job (cockpit.html, and server.py ONLY if the restored trigger needs a param the endpoint does not already accept, plus tests and specs). Do NOT create, modify, or write any storyboard, plan, metadata, media, or audio file, and do NOT leave any new untracked file in the clone. Any test audio used for verification must be a tiny synthetic fixture in a temp directory OUTSIDE the repo and be deleted after inspection, so `git status` after the job shows ONLY the intended code/test/spec changes.
- Do NOT touch the transcription engine (faster-whisper), the transcript format, the cuts/clips pipeline, or `visual_source`. Do NOT make transcription automatic in any path — the Spec F rule (never automatic, only from this deliberate trigger) is absolute.
- Root plan files (`ddma/plan.json`, `ddma/docs/plan.json`) stay uncommitted, as instructed. Do NOT commit or push ANY storyboard or plan file from this job. Only code, tests, and specs travel in this commit.
- STOP rule: if the handler (`triggerWhisperTranscribe`) or the endpoint (`/api/audio/transcribe`) needs more than the button + select to work (e.g. a missing param, a broken endpoint, a missing model list), report that and the smallest change that makes it work before building the button — do not fake the button by wiring it to a stub.

## Verify (report PASS/FAIL per step, with the evidence)

- V1 — Button + select present and wired (code-level, NO repo files): verify by code + a DOM harness that `ingest/cockpit.html` contains a button with id `btn-transcribe` labelled "⚡ Transcribe Audio" in the Source Audio card AND a select with id `whisper-model-select` next to it, and that the button is wired to `triggerWhisperTranscribe()`. Confirm `document.getElementById('btn-transcribe')` and `document.getElementById('whisper-model-select')` both return an element (no null), so the handler cannot throw on a missing element. Confirm the button is visible/enabled when audio is present and no transcript exists (the 251 state). No repo files written.
- V2 — Progress + confirm (code-level): verify by code + DOM harness that clicking the button (in the harness) starts the transcribe request to `/api/audio/transcribe` with the selected model, writes live progress to `transcribe-status-text` while it runs (not just a start toast and a done toast), and that the re-transcribe confirm still appears when a transcript already exists. Confirm transcription is NOT triggered on page load, on audio upload, or on any other action — only from this button. No repo files written.
- V3 — No regressions: the Source Audio player still works (play/pause, speed); the Gemini Audio Review button is untouched; the Render Master button is untouched; the empty-state message now names a button that exists on the page; no Mosaic runs; no Manim runs; no hub writes; no auto-transcription; no auto-assemble and no auto-push; suites green (report the count; the 1 known pre-existing `test_mosaic_pipeline_recovery` error in an untouched file stays as-is). Confirm `git status` shows ONLY the intended code/test/spec changes — zero new untracked files.
- V4 — User live check (the USER does this after pulling — this is the UI-level check): on Windows, after pull + restart, the user opens the Cockpit podcast tab for episode 251, clicks "⚡ Transcribe Audio", and watches the transcript land — confirming the button is visible, progress shows while Whisper runs, and a word-level transcript appears (so cuts/clips become possible for 251). The user reports back. Report V4 as "user step — pending the pull", not as PASS/FAIL.

## Deliver

- Commit + push all (deepDive + mdIngest, code-only mirror for mdIngest). Commit ONLY code, tests, and specs — no storyboard, plan, metadata, media, or audio file. Confirm `git status` is clean of new untracked files before pushing.
- Append the build summary to Spec F (`deepdive-spec-f-workspace-polish.md`) in the file's existing summary format (determine the placement from the current Spec F file — do not hardcode it), with the V1–V4 results (V4 marked as the user step, pending the pull) and the commit hashes. The summary goes in BEFORE the commit/push.
- Reply with the summary only — one short message, no extra commentary.
