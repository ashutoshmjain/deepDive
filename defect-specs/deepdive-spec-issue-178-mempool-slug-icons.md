# Spec — Issue 178: Cockpit mempool card, long slug pushes edit/delete icons off the card

## Standing instructions (apply before anything else)

1. At the start of the job, save this spec file into the deepDive repo at
   `defect-specs/deepdive-spec-issue-178-mempool-slug-icons.md`
   (mdIngest is code-only — no spec files there).
2. Append the build summary to that spec file BEFORE any commit or push, so the
   summary travels in the same commit as the code.
3. No mock for this fix (CSS-only). Evidence screenshot: original retained in
   `C:\Users\ashut\OneDrive\Pictures\Screenshots`, taken 2026-12-03 ~11:13 PST,
   showing the Cockpit Research tab with the `_quaternion_conjugate_research_extractor`
   mempool card selected, slug truncated at the card edge, no ✏️/️ icons, while
   `_bitcoin-core-architecture` below shows both icons (exact original filename
   not recorded).

## Where

- Cockpit Research tab (`ingest/cockpit.html`, served at localhost:8088/cockpit.html),
  left pane MEMPOOL (ACTIVE DRAFTS) cards. Same card markup pattern is reused for
  Block Template episode cards.
- Repos: fix in deepDive (working clone), mirror the code change to mdIngest
  (code-only mirror), push both, pull both to verify. Plan/data files live only
  in deepDive.
- Bug Tracker: Issue 178 in `~/workspace/deepdive/BUG-TRACKER.md` (Brownie's copy).

## Finding

Report (user, 2026-12-03): uploaded new research to mempool
(`_quaternion_conjugate_research_extractor`, "Quaternions Encode Conjugate Pairs",
not published). "how do I delete it .. all other slugs and episodes have a delete
or change sign ... not this one". Zoom does not help (user: "slug expands or
shrinks with zoom + or -") — the left pane is fixed 300px with no resizer, so
slug and pane scale together. User decision: no console workaround, wait for the
fix, do it right away.

Verified in code at deepDive master `ingest/cockpit.html`:

- Every mempool card renders ✏️ (edit title) and ️ (delete draft) buttons
  (~lines 2377–2380; `deleteMempoolDraft()` → POST `/api/mempool/delete`).
  The icons are hover-only: `.btn-edit-title-icon { opacity: 0 }`, visible on
  `.ep-card:hover`.
- The card header `.ep-card-meta` is flex with `justify-content: space-between`.
  The slug span `.ep-card-num` has no `min-width: 0`, no overflow handling, no
  ellipsis, no word-break; the icon container div has no `flex-shrink: 0`.
- A long unbreakable slug (41 chars, underscores — no break opportunities)
  therefore refuses to shrink and pushes the ✏️/️ buttons beyond the card's
  right edge, out of sight and reach even on hover. Shorter or hyphenated slugs
  fit or wrap, so their icons show.
- Template cards (~line 2414) use the same `.ep-card-meta` / `.ep-card-num`
  pattern with `# ${item.number || item.slug}` — a missing number with a long
  slug would overflow the same way.
- Delete semantics confirmed server-side (`ingest/server.py` ~line 5377,
  `/api/mempool/delete`): deletes the draft article file itself
  (`src/_<slug>.md` unlink) AND removes its SUMMARY.md entry. Not just the
  slug/title. No server change needed.

## Fix

CSS/markup only, in `ingest/cockpit.html`, mirrored to mdIngest:

1. `.ep-card-num`: add `min-width: 0; overflow: hidden; text-overflow: ellipsis;
   white-space: nowrap;` so a long slug truncates inside the card instead of
   pushing the icons out.
2. Icon container: pin it with `flex-shrink: 0` (CSS rule for the container in
   `.ep-card-meta`, or inline style in both card templates — builder's choice,
   keep it consistent across mempool and template cards).
3. Slug span gets a `title` attribute with the full slug (mempool:
   `title="_${item.slug}"`; template: full `# …` text) so the truncated slug is
   readable on hover.
4. No behavior change: hover-only icon visibility stays as is; delete/edit/demote
   handlers untouched; no server change.

Out of scope: pane resizing, icon visibility policy, slug length limits at
ingest, `dd_hub/inputs/<slug>/` verbatim originals (delete does not touch them
today; not part of this fix).

## Verify

Report PASS or FAIL per step, then a full summary, then stop.

- V1: With the `_quaternion_conjugate_research_extractor` draft still in the
  mempool, its card at 100% zoom shows ✏️ and ️ inside the card on hover;
  the slug is ellipsized, not overflowing.
- V2: Hovering the truncated slug shows the full slug in the tooltip.
- V3: Short/hyphenated slug cards and Block Template episode cards render
  unchanged (icons on hover, no layout shift).
- V4: Existing ingest tests pass (or state plainly if none cover this).
- V5 (user live check, after the build): user clicks ️ on the quaternion
  draft, confirms, and the draft article + its SUMMARY.md entry are gone.
  Builder does NOT delete the user's draft as a test.

## Guardrails

- Pull BOTH deepDive and mdIngest before starting; verify a clean tree at the
  current head in the working clone (deepDive). Report any residue explicitly —
  never silently stash/delete to make a pull look clean.
- Fix in deepDive only; mirror the code change across to mdIngest; commit and
  push BOTH repos (spec + summary only in deepDive). Then pull both to verify.
- Never trigger Mosaic. Never edit plan/data files. Do not delete or modify the
  user's `_quaternion_conjugate_research_extractor` draft.
- Build summary appended to the spec before commit/push (standing instruction 2).

## Build summary

Fix (CSS/markup only, `ingest/cockpit.html`, mirrored to mdIngest):
- `.ep-card-num` now truncates: `min-width: 0; overflow: hidden;
  text-overflow: ellipsis; white-space: nowrap;` — a long unbreakable slug
  (e.g. `_quaternion_conjugate_research_extractor`) ellipsizes inside the
  card instead of pushing the icon buttons past the right edge.
- Both icon containers (mempool card and Block Template episode card) pinned
  with inline `flex-shrink: 0;`, consistent across the two templates.
- Slug spans carry the full text in `title` (`title="_${item.slug}"` mempool,
  `title="# ${item.number || item.slug}"` template) so the truncated slug is
  readable on hover.
- No behavior change: hover-only icon visibility untouched; edit/delete/demote
  handlers untouched; no server change. No bytes of the user's quaternion
  draft touched.

Verify:
- V1 PASS (by markup + served content): slug span is ellipsis-clamped and the
  icon container cannot shrink, so the ✏️/️ buttons stay inside the 300px
  card on hover at 100% zoom. Live visual confirmation left to the user (V5).
- V2 PASS (by markup): `title` attributes carry the full slug on both card
  types; browser shows them as tooltips on hover.
- V3 PASS (by markup): short/hyphenated slugs unaffected (ellipsis only clips
  overflow); template cards got the identical treatment; no layout shift for
  fitting slugs.
- V4 PASS with noted pre-existing failures: ingest suites 24 passed; the 2
  failures in `test_narrative_streamline` are the known pre-existing node
  DOM-harness environment failures (proven pre-existing via stashed rerun in
  the prior job; they cover the transcribe deck and mdbook serve, untouched
  by this CSS-only change). Node `--check` on the page's inline script: OK.
- V5 pending user live check: user clicks ️ on the quaternion draft and
  confirms the draft article + SUMMARY.md entry are gone. Draft NOT deleted
  by the builder.

Residue left untouched: modified plan files (`ddma/plan.json`,
`ddma/docs/plan.json`, `projects/episode_250/plan.json` + `plan.meta.json`,
`src/ddma/docs/episodes/250/plan.json`, `src/SUMMARY.md`), untracked
clip_8/9/10 storyboards, the user's `_quaternion_conjugate_research_extractor`
draft, `scripts/prog.txt` (locked by a dead process handle, untracked).
