# Issue 200 — Add TOC Manim Kind

Standing: pull BOTH/report residue; save spec + created mock in deepDive
`defect-specs/` (+`mocks/`); summary before push; code/tests fan both,
spec/mock deepDive only; push/pull all. No screenshot.
History: Brownie Studio progressive-reveal outline approved (mock
`defect-specs/mocks/issue-200-toc-kind.png`, copied from staging
`issue-200-toc-kind.png` — staging file left alone). Current kinds
FORMULA/ANCHOR/DIAGRAM/LINKS in `ddma/beats.html` + `ddma/manim_fresh_design.py`;
Directive overrides Kind; Cutroom Manim Beats-provenance only; progress %
on initiating button, async/reattachable.
Defaults approved: numbered items; current bright, previous dim; max 6
items; Gemini generates items only when TOC selected, never auto-chooses
TOC.

Build:
1. Kind TOC in configurator + TOC slot: title + editable ordered items
   (one/line), validation max 6, readable length/wrap.
2. Design dict stores kind=toc,title,items; stages reveal item i at
   sentence/stage boundary; prior remain dim, current bright; completed
   outline holds through sting/clip end.
3. Deterministic 740x740 white-on-black renderer, footer left TOC / right
   `deepDive podcast · Ep {ep}`, plan title above divider; auto-fit, no
   overflow.
4. Design this clip with TOC selected: Gemini/deterministic fallback
   supplies items from transcript only, never scene code. Re-render stored
   design, no Gemini. Directive toc forces kind; clear Directive first to
   change.
5. Existing kinds/designs unchanged; unknown kind fallback unchanged except
   toc recognized everywhere (UI/server/design/renderer/Cutroom provenance).

Verify: real clip TOC design/render/merge, items reveal progressively and
hold, footer correct, switch kinds, Directive precedence, tests/fanout/push
all.

## Build summary

Landed: TOC is a fifth first-class Manim kind end to end (configurator,
server, design, deterministic renderer, rerender, Cutroom provenance).

Default rulings kept: numbered items; current bright white, previous dim
gray; max 6 items; Gemini generates items only when TOC is selected and
only from the transcript (never scene code), never auto-chooses TOC;
Directive overrides Kind (directive `toc` forces kind; clear Directive
first to change); completed outline holds through sting/clip end.

Files changed (deepDive; mirrored byte-identical to mdIngest, code only):
- `ddma/beats.html` — kind init/guard, TOC dropdown option, `lfConfigState`
  `toc_items`/`toc_title`, TOC slot (title input + one-per-line items
  textarea), sync readback, payload `toc_title`/`toc_items`, effective-prompt
  TOC branch, panel focus line, rerender/Design carry `toc_*` via
  `collectConfiguratorPayload`.
- `ddma/beats_server.py` — `toc_title` in the three `_sk` key lists, storyboard
  endpoint `cur/eff/defaults.toc_items` + `toc_title`, compose call.
- `ddma/scratch/run_curator.py` — `req_toc_title`, rerender tuple,
  both `design_clip_artifact` calls, `_board_arch` TOC allowlist.
- `ddma/manim_fresh_design.py` — `FRESH_KINDS` + toc, prompt struct/context,
  normalize/deterministic/Gemini resolvers, `_directive_forces_toc`, design
  choice/forced branches, `toc_items`/`toc_title` params + design dict,
  `toc_bright` stages, TOC renderer branch, TOC arch mappings, overrides
  same-slot, unknown-kind fallback preserves toc.
- `ddma/manim_infographic_engine.py` — `FRESH_STAGE_KINDS` + toc (routes TOC
  stages to the fresh deterministic renderer; without it they fell through
  to the legacy archetype renderer — found live).
- `ddma/tests/test_issue_200_toc_kind.py` — 17 tests (normalize cap/length,
  transcript fallback incl. broken-genai regression, directive precedence,
  progressive stages + hold, renderer footer/numbering/parse, toc_title
  round-trip, overrides same-slot/redesign, fallback preserves toc).
- Spec + mock deepDive-only: this file,
  `defect-specs/mocks/issue-200-toc-kind.png`.

Two live-found bugs fixed in-build:
1. Old-engine dispatch dropped toc stages to the legacy renderer (first live
   render drew a tunnel diagram with a TOC footer). Fixed by adding toc to
   `FRESH_STAGE_KINDS`.
2. `_resolve_toc_items` called a nonexistent `_gemini_usable` helper whenever
   a real genai module was present and no items were passed (HTTP 500 on the
   directive-forces-toc path). Unit tests masked it (`genai_mod=None`
   short-circuits). Fixed by dropping the redundant check (the Gemini helper
   already guards None/dead keys); added a regression test with a broken
   genai object.

Verify (all observed, not assumed):
- Suites: deepDive 305 passed + 9 pre-existing failures (proven identical at
  untouched mdIngest head except hub_manims, which fails only in deepDive
  because local `ddma/clips/250-9-*` residue files exist there — tree state,
  not code); mdIngest 306 passed + the same 8 pre-existing. New: 17/17 pass
  in both.
- Fanout: all 6 mirrored pairs byte-identical (`check_fanout.py` clean for
  this job's files). One pre-existing drift unrelated to this job:
  `ddma/scratch/ep249_equations_v2.json` differs between clones (untracked
  in both, never touched here) — reported, not modified.
- Live (throwaway alt-port rigs 18000/18001, user servers untouched; 252
  state backed up, verified byte-identical restore, all live artifacts
  deleted): real clip 252-1 TOC design/render/merge — kind=toc, 4 posted
  items, 6 stages (title + 4 reveals + hold), merged 1920x1080 segment.
  Frames: t=10 item 1 bright; t=100 item 2 bright/item 1 dim; t=160 all
  bright (hold). Footer: title above divider, left TOC, right
  `deepDive podcast · Ep 252`. Switch: rerender kind=anchor landed anchor.
  Precedence: kind=anchor + directive "make this a toc" → kind=toc,
  `directive-honored: forced toc`, transcript fallback items (2 consecutive
  500s before the `_gemini_usable` fix, pass after).
- Heads at build: deepDive `a60f0380`, mdIngest `2db7657` (both "Issue 199").
  Pre-existing residue untouched (plan/storyboard/mp4/screenshot-staging
  files); all job helper scripts removed before commit; no storyboard/plan/
  media writes in the commits.
