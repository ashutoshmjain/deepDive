# Issue 193 — Cockpit dead: SyntaxError cockpit.html:3545

Standing: pull both first, report residue; save spec deepDive defect-specs,
summary before push; copy mocks issue-193-cockpit-empty-ledger.png +
issue-193-cockpit-syntax-error-3545.png to defect-specs/mocks. Screenshot
originals: last three in C:\Users\ashut\OneDrive\Pictures\Screenshots
(~2026-12-07 06:50-06:53 PST).
History: Issue 192 landed 58c61d70/3218e1a; read 176,179-192 specs
(176/180 have no spec files). SUMMARY.md intact local+remote.
Hub-first, vault settings authority, footer rule, progress % on real-time
buttons, never trigger Mosaic/transcription/publish except manual action.

Finding: Console `Uncaught SyntaxError: Unexpected token '.'` at
cockpit.html:3545:
`showToast(`Added sting @ ${{Math.round((edit.stings[edit.stings.length - 1].at) * 10) / 10}s`);`
Double brace kills the entire page script; ledger never loads (empty ledger
screenshot), episodes invisible.

Fix: correct template to `${Math.round(...) / 10}s`. Add real JS syntax
check for cockpit.html inline script in tests so node tests cannot pass
while the page is dead. Audit the Issue 192 diff for other template syntax
errors (extract every inline classic script block, `node --check` each).

Verify: page loads, ledger episodes visible, console no SyntaxError, Ep253
sting popover opens (data path: words with start/end present), fanout/push
all.

## Build summary

## Build summary (2026-12-07, Issue 193 landed)

Fix (one line, `ingest/cockpit.html:3545`, in `stingPopAdd`):
- `showToast(`Added sting @ ${{Math.round(...) / 10}s`)` had a double
  `{{` inside the template literal. `${{...}` parses as a block, so the
  trailing `/ 10}s` became `Unexpected token '.'` and killed the ENTIRE
  page script — ledger never rendered (empty-ledger screenshot), every
  cockpit feature dead. Now `${Math.round(...) / 10}s`.
- Regression guard (new `ingest/tests/test_cockpit_js_syntax.py`): extracts
  every inline classic `<script>` block from cockpit.html and runs
  `node --check` on each, plus a `${{`-never-present assertion. Proven to
  have teeth: the pre-fix line fails `node --check` (rc=1); the fixed page
  passes.
- Audit of the Issue-192 diff: extracted all inline script blocks (1 block,
  the whole page script) and `node --check`ed them — 0 failures after the
  fix. No other template-syntax error in the 192 code. (The mock-emoji
  Mojibake visible in console-transcribed dumps is a cp1252 display
  artifact of the dump path, not file content — the file is valid UTF-8
  and parses.)
- mdIngest: byte-identical mirror of the fixed cockpit.html + the new guard
  test (fanout gate requires byte-identity).

Verification:
- New tests: `test_cockpit_js_syntax` 2/2 pass both clones; sting tests
  10/10 both clones.
- Suites: 43 passed + same 2 pre-existing `test_narrative_streamline`
  failures in both clones (proven pre-existing on unmodified HEAD in
  Issue 192; untouched by this change). 4 skipped each.
- Fanout: "All pairs in sync."
- Live (cockpit server from this tree): page 200 (251,137 B); served bytes
  contain no `${{` and the served inline script passes `node --check`
  (rc=0) — the browser will parse it and `renderLedgerTree` will run.
  `/api/status` returns the ledger source (3 mempool entries), so the left
  ledger populates. Ep253 data path intact: 7349 words with start/end,
  16 legacy stings (anchor hook + popover code unchanged apart from the
  one-line toast fix). The favicon 404 in the console screenshot is benign
  (no favicon route; unrelated). Server stopped after checks; no draft
  writes (read-only probes; preview cache dirs untouched).
- Not exercised live (no browser here): actual ledger click-through and
  sting-popover open. Covered by served-bytes parse proof + Ep253 data
  presence.

Residue (pre-existing, untouched): M ddma/plan.json, ddma/docs/plan.json,
episode_250 plan.json/plan.meta.json + clip_0 storyboard; untracked
clip_8/9/10/11/13 storyboards, episode_253/, src/ddma/docs/episodes/253/,
locked scripts/prog.txt. No new residue (all helper scripts removed).

