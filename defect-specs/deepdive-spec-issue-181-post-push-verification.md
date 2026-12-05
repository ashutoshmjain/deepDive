# Draft spec — one-command post-push verification (deepDive + mdIngest)

Status: Issue 181, user go 2026-12-04 — agy on WSL. Filed in Bug Tracker.

## Standing instructions for the builder (when approved)
0. Pull BOTH clones first (deepDive and mdIngest on WSL); report heads and any dirty-tree residue explicitly, never stash/delete it.
1. Save this spec into deepDive `defect-specs/` at the start of the job (mdIngest is code-only, no spec files there).
2. Append the build summary to this spec BEFORE any commit or push, so the summary travels in the same commit as the code.
3. No mock for this job (CLI output only); if a screenshot is used as evidence, reference the original in `C:\Users\ashut\OneDrive\Pictures\Screenshots` by exact filename.

## History lesson for agy (last four to five days, condensed)
- **Dec 1 disposition:** a file goes to GitHub iff a fresh WSL setup needs it; dd_hub holds episode data, beats, clips, audio, vault and raw working files; regenerable/local copies stay untracked. mdIngest is code-only — plan/data/media files (including root `ddma/plan.json` copies) never mirror there. Specs, summaries and mocks live in deepDive only.
- **Hub-first:** Phases 0–3 landed — dd_hub is the state authority, local cache is derived/disposable, viewing is read-only (no heal, compile, merge, render, transcription, publish or plan rewrite on load), with a soft writer lease and Workspace-UI takeover. Sync/bisync is suspended: manual one-way Drive → WSL copy only, so WSL-side changes cannot propagate back to Windows.
- **Issues 174–176:** stale jobs and heal-on-view were masking published truth; Beats was missing the hub Manim slot and auto-merging/re-rendering on view. The fix direction is provenance and read-only viewing — never re-render or merge to mask a provenance bug, and never run a diagnostic that triggers heal/work on view. This script follows the same rule: read-only against remotes and hub.
- **Issue 178** landed (deepDive `ccc38120` / mdIngest `adbbeae`); V1–V4 pass, V4 with pre-existing failures, V5 live delete check still pending — pre-existing failures are named, not hidden, which is why check 5 below requires the same.
- **Issues 179/180:** built by agy on WSL with provenance adoption; P0–P10 merged on Windows (heads deepDive `420117ab` / mdIngest `5e3846c` as of 2026-12-04), but they close only when the merged state appears on WSL after the one-way copy, without a re-merge; clip 11 is next. Clone discipline throughout: pull both, fix in deepDive, mirror code, push both, pull both to verify; any residue (dirty tree, stash, untracked files) is reported explicitly, never stashed/deleted to make a check look clean.
- **Why this script exists:** post-push verification (remote heads, fan-out parity via `scripts/check_fanout.py`, no leakage into mdIngest) has been done manually after every build this week. Automate what the builder can automate; the user's testing stays real daily work and publications, not synthetic fixtures. The Bug Tracker stays light and sovereign — this script does not write to it.

## Why
User approved the concept 2026-12-04 ("love that"): builder/Brownie runs one command after a push and gets a PASS/FAIL table, instead of manual remote checks. His testing stays real daily work — this automates only what the builder can automate. Bug Tracker stays light/sovereign: this script does not write to the tracker.

## Checks (agreed list)
1. Remote heads of both repos (deepDive, mdIngest) at expected commits.
2. Changed shared files byte-identical across both repos (reuse existing `scripts/check_fanout.py`, referenced in the Issue 179 follow-up V4).
3. Spec + appended build summary + mocks present in deepDive only.
4. No plan/data/media leakage into mdIngest (code-only tree).
5. Relevant tests pass; pre-existing failures named explicitly, not hidden.
6. Output: one PASS/FAIL table, non-zero exit on any FAIL.

## Guardrails
- Read-only against remotes and hub: no writes to dd_hub, no heal/compile/render on view.
- Report dirty-tree residue explicitly; never stash/delete to make a check pass.
- Windows clones untouched unless the user pulls; script must say which side it verified.
- Fan-out: code changes mirror to both repos and both are pushed; plan/data files deepDive only.

## Acceptance (builder-automated)
- Run against current heads (deepDive 420117ab / mdIngest 5e3846c as of 2026-12-04) and show the table.
- Deliberately break one check in a scratch copy and show FAIL + non-zero exit.
- User's live test = next real clip/episode publish, per his cadence rule.

---

## Build Summary (2026-12-04)

### Clone Pull & Starting State (WSL)
- Pulled both WSL clones (`git pull --ff-only`) before any edits:
  - `deepDive`: fast-forwarded `420117ab..1a2d670b` (`publish: clip 250-11 via ddma curator`).
    - Pre-existing dirty-tree residue (untouched, never stashed/deleted):
      - `M ddma/docs/plan.json`
      - `M ddma/plan.json`
      - `M ddma/projects/episode_249/plan.json`
      - `M ddma/projects/episode_250/plan.json`
      - `?? rclone/`
    - Stashes: none.
  - `mdIngest`: up to date at `5e3846c` (`Issue 179 follow-up: read-only legacy hub provenance adoption & vertical-crop fingerprint`), clean working tree, 0 stashes.
- Windows clones were **not** touched.

### Changes Built
- **`deepDive/scripts/verify_post_push.py`** (mirrored byte-identical to **`mdIngest/scripts/verify_post_push.py`**):
  - Single-command read-only post-push verifier (`python3 scripts/verify_post_push.py`) runnable from either `deepDive` or `mdIngest`.
  - **Check 1 (Remote heads)**: read-only `git ls-remote origin refs/heads/<branch>` for both `deepDive` and `mdIngest`, verifying remote and local heads match expected commits (`--deepdive-head` / `--mdingest-head` optional overrides).
  - **Check 2 (Fan-out parity)**: invokes `deepDive/scripts/check_fanout.py` and additionally verifies any shared-scope files touched in `deepDive` `HEAD` are byte-identical in `mdIngest`.
  - **Check 3 (Spec + summary + mocks)**: verifies `defect-specs/` does not exist in `mdIngest`, locates the target spec in `deepDive/defect-specs/` (`--spec` or HEAD/latest), verifies an appended `## Build Summary` section is present, and checks any referenced `defect-specs/mocks/...` files exist in `deepDive` only.
  - **Check 4 (No `mdIngest` leakage)**: scans all tracked and untracked non-ignored files in `mdIngest` for `settings.json`, `plan.json`, `defect-specs/`, episode markdown (`src/<num>.md`), `ddma/{personal_beats,projects,clips,manims,mosaics,backups}/`, `ingest/backups/`, and binary media (`*.mp4/*.mp3/*.wav/*.m4a/...`). Explicitly notes the 15 pre-Dec-1 legacy template clips in `mdIngest/src/vid/` (unchanged) without hiding them.
  - **Check 5 (Relevant tests)**: runs all Python `unittest` suites under `ingest/tests/` and `ddma/tests/` (or `--tests ...`), isolating per-directory `PYTHONPATH`. Any unexpected failure causes Check 5 to FAIL; known pre-existing WSL environment failures are named explicitly in the output (never hidden).
  - **Check 6 (PASS/FAIL table & exit code)**: prints side verified (`WSL` vs `Windows`), untouched-clone note, one PASS/FAIL table, explicit dirty-tree residue, named pre-existing failures, and exits `0` on full PASS or `1` on any FAIL.
  - Strictly read-only against remotes, local clones, `dd_hub`, and the Bug Tracker.
- **`deepDive/scripts/check_fanout.py`** (`deepDive`-only workbench script):
  - Added `(WORKBENCH / "scripts" / "verify_post_push.py", MDINGEST / "scripts" / "verify_post_push.py")` to `PAIRS` per `GEMINI.md`.
  - Added optional `DEEPDIVE_DIR` / `MDINGEST_DIR` env var overrides (default behavior unchanged) so scratch-copy tests work cleanly.
- **`deepDive/ingest/tests/test_verify_post_push.py`** (mirrored byte-identical to **`mdIngest/ingest/tests/test_verify_post_push.py`**):
  - 7 unit tests using isolated temporary git repos + local bare remotes covering full PASS, remote-head mismatch, fan-out drift, missing Build Summary, `mdIngest` `plan.json` + `.mp4` leakage, dirty-tree residue preservation, and unexpected test failure non-zero exit.
- **`deepDive/defect-specs/deepdive-spec-issue-181-post-push-verification.md`** (`deepDive` only; no spec files in `mdIngest`; no mock needed for CLI-only job).

### Acceptance Results
1. **Unit tests & fan-out**:
   - `python3 scripts/check_fanout.py`: `All pairs in sync.` (125 pairs, exit `0`).
   - `ingest/tests/test_verify_post_push.py`: **7/7 OK** in both `deepDive` and `mdIngest`.
2. **Live WSL run against current heads (`deepDive` `1a2d670b` / `mdIngest` `5e3846c5`)**:
   - `OVERALL: PASS (5/5 checks passed)`, exit `0`:
     - Check 1 (Remote heads): PASS (`deepDive=1a2d670b, mdIngest=5e3846c5`)
     - Check 2 (Fan-out parity): PASS (`check_fanout.py OK (125 pairs byte-identical)`)
     - Check 3 (Spec + summary + mocks): PASS (`deepdive-spec-wsl-beats-provenance-adoption.md OK (deepDive only)` and auto-detected `deepdive-spec-issue-181-post-push-verification.md OK (deepDive only)`)
     - Check 4 (No `mdIngest` leakage): PASS (`0 leaks (15 pre-Dec-1 legacy src/vid/ template clips noted)`)
     - Check 5 (Relevant tests): PASS (`17/22 suites green (226 tests); 13 pre-existing named`)
3. **Deliberately broken scratch copy**:
   - Injected fan-out drift (`mdIngest/ingest/server.py`) and plan leakage (`mdIngest/ddma/plan.json`) in an isolated temp clone pair.
   - Reported `FAIL` on Checks 2 & 4 with exact file paths, `OVERALL: FAIL`, and exit code `1`.
4. **User live test**: pending next real clip/episode publish, per cadence rule.
