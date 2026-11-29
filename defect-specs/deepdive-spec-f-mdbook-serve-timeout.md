# Build prompt — mdbook serve is killed after 4.0s because the build takes longer than the wait timeout (Issue 158, Spec F IV)

## Standing instructions (do these first, before any code change)

1. **Save this spec file into deepDive `defect-specs/` at the start of the job** (as `deepdive-spec-f-mdbook-serve-timeout.md`). mdIngest is code-only — no spec files there.
2. **Append the build summary to Spec F** (`defect-specs/deepdive-spec-f-workspace-polish.md`, next after III = IV, determined from the REPO file, never hardcoded) **BEFORE any commit or push**, so the summary travels in the same commit as the code.

## Context

- Repos: deepDive + mdIngest. Pull BOTH first, fix in deepDive, mirror the code across, push BOTH. Never fix in mdIngest directly on Windows. Plan/data files live only in deepDive; mdIngest is code-only.
- Code refs are at deepDive `7edbb287` / mdIngest `dee66fa8` (the Issue 157 landing). Re-verify at the pulled head; the line numbers below are from that head.
- This is a CODE-ONLY job. No storyboard/plan/metadata/media/content file is written. No Mosaic/Manim run. No auto-transcription, no assemble, no push of content. Verification renders/tests run in a temp dir outside the repo and are deleted after. Do not leave new untracked files in either repo.
- The user reviews this spec in chat before it goes to agy. The spec is the authority; if the code and the spec disagree, the spec wins.

## The problem (Issue 158)

After the Issue 157 landing, the Research tab shows the down-state — "The book is not serving on localhost:3000" — even though mdbook serve would eventually bind. The user's screenshot (2026-11-29 ~15:03) and the boot log from `start_ingest.bat` both show the same reason:

`[suite] Failed to start Docs (mdbook :3000): mdbook serve did not bind 127.0.0.1:3000 within 4.0s`

What works in that screenshot (do not break it): the PREVIEW button is gone, there is no second row / no carousel, the Dissemination panel is present, and the down-state is honest (it shows the reason + the "START THE BOOK" button). The down-state itself is correct — the problem is that the book is reported as failed when it is only still building.

## Root cause (verified in code at deepDive `7edbb287`)

`_ensure_mdserve_running(port=3000, wait_timeout=4.0)` in `ingest/server.py:106` polls the port for up to 4.0s. Two defects:

1. **The timeout is too short for this book's cold build.** The log shows KaTeX rendering still running and the HTML backend just starting when the 4.0s deadline fires, with a 13MB search index (`WARN search index is very large (13335611 bytes)`) and 142 equations to render. The cold build takes longer than 4.0s. The user confirmed mdbook serve works when run manually (2026-11-29 ~09:45, "mdbook serve is looking good") — with no timeout it builds as long as it takes and binds.
2. **On timeout the code kills a still-building process.** If the port has not bound within 4.0s AND the process is still alive (`rc is None`), the code calls `mdserve_process.terminate()` and returns `(False, err)`. So the process is killed while still building and can never succeed. Every attempt — the boot-time ensure (`_start_suite_background`, server.py:306) and pressing "START THE BOOK" (`POST /api/mdserve {"action": "ensure"}`) — spawns mdbook serve, waits 4s, kills it, and shows the same error. The same kill-on-alive-process shape is at the top of the function: if a previous process is alive but the port is not open yet, it is terminated before starting fresh — but a live process that has not bound yet is still building, not stuck, so terminating it is also wrong.

NOTE (separate, NOT fixed here): the log also shows KaTeX rendering failures — "mdbook-katex was built against mdbook v0.5.1, but we are being called from mdbook v0.5.4" and repeated "Rendering failed, keeping the original content: undefined not callable (property 'fill' of [object Array]): JavaScript runtime error (TypeError)". Those are non-fatal (mdbook-katex keeps the original content and the build continues to the HTML backend) but they slow the build and leave some equations unrendered. That KaTeX problem is its own issue. Do NOT touch the KaTeX preprocessor, `book.toml`, or any content file in this job.

## The fix

### F1. Raise the wait timeout to cover the real cold build

- Change the default `wait_timeout` in `_ensure_mdserve_running` from `4.0` to `60.0` seconds.
- Measure the real cold-build time on the machine (time a cold `mdbook build`, or time how long `mdbook serve` takes from spawn to the port binding) and confirm 60s is at least 2x the measured time. If 60s is less than 2x the measured time, raise the default further (to 2x the measured time, rounded up). Do not guess — measure, then set the timeout with headroom. Record the measured build time in the Spec F summary.

### F2. Do NOT kill a still-building process on timeout

- When the deadline expires and the process is still alive (`rc is None`), do NOT terminate it. Leave it running — it is still building, not failed.
- Set `_suite_state["docs"]` to state `"starting"` with an empty error (not `"failed"`), and return `(False, "")` — meaning "not serving yet, still starting", not "failed". The ground truth for "is the book serving" is the port probe (`is_mdserve_running()`), which `/api/status` already uses — so the next status poll will report `is_serving: true` once the build finishes and the port binds, and the Research tab will show the book.
- Only terminate and report failure when the process has actually exited (`rc is not None`) — that is a real failure, reported as `mdbook serve exited with code {rc}: {captured log}` (unchanged).
- At the top of the function, if a previous process is alive but the port is not open yet, do NOT terminate it before starting fresh — it is still building. Wait for it in the polling loop instead (fall through to the poll). Only start a fresh process when there is no live process at all.

### F3. The down-state must only appear when mdbook has actually failed

- The Research tab down-state (Issue 157 Part D) keys off `is_serving` from `/api/status`. With F2, a still-building book reports `is_serving: false` but with state `"starting"` and no error — the tab must NOT show the failure down-state ("The book is not serving") while the book is starting. Show a "starting" state instead (e.g. "The book is starting…" with a spinner, no Start button, no failure reason), and keep polling the status until `is_serving` becomes true, at which point the iframe loads. The failure down-state (reason + "START THE BOOK" button) appears ONLY when the state is `"failed"` (mdbook actually exited) or when `mdserve_error` is non-empty.
- `GET /api/status` already returns `is_serving` and `mdserve_error` — extend it to also return the docs state (`"starting"` / `"running"` / `"failed"`) so the tab can distinguish "starting" from "failed". Do not change the `is_serving` semantics (it stays a pure port probe).

## Scope

- Code only: `ingest/server.py` (`_ensure_mdserve_running`, `/api/mdserve`, `/api/status`) and the Research tab down-state path in `ingest/cockpit.html` (only the starting-vs-failed distinction in F3).
- NO content file, NO `src/<ep>.md`, NO `SUMMARY.md`, NO `book.toml`, NO KaTeX preprocessor change, NO change to the Mine/Publish buttons, NO change to the Dissemination panel, NO change to the Manim LINKS kind.
- Mirror the code change across deepDive and mdIngest (both carry `ingest/` at the same paths). The spec file and the Spec F summary live in deepDive only.

## Verify

- **V1 (boot-time ensure starts the book):** restart the Cockpit server from the pulled tree; the Research tab shows the book (the mdbook page for the selected episode) with no down-state, within the new timeout. The boot log does NOT contain "did not bind within".
- **V2 (START THE BOOK works when down):** with mdbook stopped, open the Research tab, press "START THE BOOK"; the tab shows the "starting" state (not the failure down-state) and then the book once the port binds. No "did not bind within" error.
- **V3 (down-state only on real failure):** if mdbook actually exits with an error (e.g. a broken SUMMARY.md that the heal cannot fix), the tab shows the failure down-state with the real exit reason + the "START THE BOOK" button. A still-building book never shows the failure down-state.
- **V4 (no regressions):** the Research tab iframe embed, episode switching, the Dissemination panel, Mine/Push, the Narrative tab and the Podcast tab are untouched; the existing test suites pass in both clones (`ingest/tests` and `ddma/tests`); `scripts/check_fanout.py` reports `All pairs in sync.`; `git status` shows ONLY code/test/spec changes (no content, no storyboard/plan/media, no new untracked files).
- **V5 (user live check on Windows):** the user restarts the server, confirms the Research tab shows the book for 250 (and switching to 249/248/247 updates it), and confirms the down-state appears only on a real failure. Agy reports V5 as "user step — pending the pull".

## Deliver

- Commit + push all (both repos), code/tests/specs only.
- Append the ONE build summary to Spec F (next = IV) BEFORE the commit/push, in that file's existing format, determining the next summary number from the REPO Spec F file (do not hardcode it). The summary carries the measured cold-build time, the new timeout value, the V1–V5 results (V5 marked as the user step, pending the pull), and the commit hashes, and it states explicitly that the KaTeX rendering failures are NOT fixed here (separate issue).
- Report the measured cold-build time, the new timeout, and the V1–V4 results. Do not claim the book serves until the port probe confirms it.

## Guardrails

- Pull all first (both deepDive and mdIngest). Work in deepDive; mirror the code to mdIngest; push both. Never fix in mdIngest directly.
- Do not change the timeout to a value smaller than the measured cold build. Do not reintroduce the kill-on-timeout. Do not "fix" the KaTeX version mismatch or the rendering failures here — that is a separate issue.
- Do not weaken the port probe (`is_mdserve_running` stays a pure TCP connect to 127.0.0.1:3000). Do not add a second rendering of the book anywhere. Do not touch the iframe embed, the Dissemination panel, or the Manim code.
- If the cold build cannot be measured on the build machine (e.g. no mdbook binary), use the 60s default and say so in the summary — do not block the job on the measurement.
- STOP rule: if mdbook serve cannot bind even with a 60s timeout and a live process left running (i.e. it exits or hangs indefinitely), do not paper over it with a longer timeout — report the actual exit reason / hang and stop. The timeout is not a substitute for a working mdbook.
