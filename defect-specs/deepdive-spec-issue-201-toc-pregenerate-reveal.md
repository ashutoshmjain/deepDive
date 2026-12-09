# Issue 201 — TOC: pregenerate short titles + true progressive reveal

Standing: pull BOTH/report residue; save spec deepDive defect-specs;
summary before push; code/tests fan both, spec deepDive only; push/pull
all. Screenshot reference only (last three Windows Screenshots, Ep252
Part1 ~2026-12-08 17:25 PST — `Screenshot 2026-12-08 172012.png`
identified, not copied); do not copy/commit; no mock.

Failure: TOC slot expected user to write content; deterministic fallback
dumped 6 long transcript sentences; render numbered them (violates
unnumbered ruling); all visible by 0:56, no progressive reveal; Directive
"only 3 words max per line" ignored.

Required behavior:
1. Selecting TOC / Design this clip pregenerates TOC from clip transcript
   (Brownie Studio model): title + max6 SHORT outline titles, default
   <=5 words/item, honor Directive word cap (e.g. 3). Editable after
   generation; Re-render uses stored items, no regeneration.
2. Never fallback to raw transcript sentences. If Gemini unavailable,
   deterministic extraction must still produce short noun-phrase titles or
   fail visibly asking edit; no tweet-length lines.
3. Unnumbered always. Current bright, previous dim.
4. ONE sustained scene: title first; item i FadeIn(shift=RIGHT) at its
   stage boundary; future items absent; prior remain. Do not render each
   stage as full list.

Reference snippet (Brownie Studio scripts/render_manim.py, adapt timing to
stage boundaries):
```python
rows=VGroup(*[Text(line,font_size=27,color=WHITE) for line in lines])
rows.arrange(DOWN,aligned_edge=LEFT,buff=0.42)
reveal_span=max(4.0,sting_start-4.0); per_line=reveal_span/max(1,len(lines)); elapsed=1.5
for row in rows:
    anim=min(1.2,per_line*0.4)
    self.play(FadeIn(row,shift=RIGHT*0.25),run_time=anim); elapsed+=anim
    wait=per_line-anim
    if wait>0: self.wait(wait); elapsed+=wait
# hold completed outline through sting; adapt footer/title chrome to deepDive
```

Generation contract snippet:
```json
{"title":"clip title","items":["<=5-word outline title"]}
```

Verify 252-1: pregenerated short unnumbered items; Directive 3-word cap
honored; frames early/mid/late show 1/few/all items only; completed holds;
footer TOC/deepDive podcast · Ep 252; tests/fanout/push all.

## Build summary

Landed: TOC pregenerates short outline titles and renders one sustained
progressive-reveal scene (unnumbered, current bright / previous dim,
future items absent until their stage boundary).

Files changed (deepDive; mirrored byte-identical to mdIngest, code only):
- `ddma/manim_fresh_design.py`
  - `_directive_word_cap(directive, default=5)`: parses e.g. "only 3 words
    max per line" from the Directive, else 5.
  - `_shorten_to_title`: filler-strip + word cap (word boundary, never
    mid-word); `_TOC_FILLER` stop-word set.
  - `_deterministic_toc_items` rewritten: emits short noun-phrase titles
    (max 6, default <=5 words, directive cap) — never raw transcript
    sentences; raises a visible "type short outline titles" error when the
    transcript yields no usable words.
  - `_gemini_toc_items`: prompt demands outline titles of at most
    `max_words` words; post-truncates to the cap. Fixed two latent bugs
    that made the Gemini path dead code: the prompt had a duplicated
    title/transcript block (4 values for 6 placeholders — would have
    raised), and it called the never-defined `_gemini_json_list`; now uses
    the same model loop + ```json parsing as `_gemini_fresh_choice`.
  - `_resolve_toc_items(..., max_words=5)`: explicit items pass through
    unchanged (user edits win); else Gemini short titles; else
    deterministic short titles.
  - Design path passes `max_words=_directive_word_cap(directive)`.
  - Stages carry `toc_visible` (0 title-only, j+1 on reveal j, n on hold).
  - Renderer rewritten: unnumbered items; each stage draws only items
    0..shown (prior added statically, new item FadeIn(shift=RIGHT*0.25) at
    stage start, rest ambient); hold shows all bright; same title/divider/
    TOC footer. Emitted code parses (ast) for every stage shape.
- `ddma/beats_server.py` — `GET /api/beats/design_prompt` accepts
  `toc_suggest=1` (+ optional `directive` for the cap) and returns
  `suggested_toc {title, items}` (deterministic short titles, no writes).
- `ddma/beats.html` — on kind change to TOC with an empty items box, the
  panel fetches the suggestion and prefills title + items (editable;
  never overwrites typed text; aborted if the user switched kind meanwhile).
  Re-render keeps sending the box content, so stored items are reused.
- `ddma/tests/test_issue_200_toc_kind.py` — 200-tests updated to the new
  rulings (unnumbered, cumulative visibility, toc_visible) + new
  `TestToc201ShortTitles` (8 tests: cap parse, short/no-raw-sentences,
  cap honored, visible fail, Gemini prompt+truncation stub, explicit
  passthrough, engine dispatch text check).

Two latent Issue-200 bugs fixed in passing (both masked by
`genai_mod=None` in every test): the duplicated Gemini prompt block and
the undefined `_gemini_json_list`.

Verify (all observed):
- Suites: 26/26 TOC tests pass both repos. Full: deepDive 314 passed + 9
  pre-existing failures (proven identical at untouched mdIngest head except
  hub_manims, which fails only in deepDive from local 250-9 residue files);
  mdIngest 315 passed + the same 8 pre-existing. No regressions.
- Fanout clean on all 4 mirrored pairs (`check_fanout.py` shows only the
  known pre-existing untracked drift `ep249_equations_v2.json`, untouched).
- Live (throwaway rigs 18000/18001, user :8000/:8001 untouched; 252 state
  backed up, byte-identical restore verified, all live media deleted):
  real clip 252-1 TOC design with Directive "only 3 words max per line",
  no items supplied — 6 pregenerated items, all <=3 words, no raw
  sentences; design/render/merge clean (740x740 mp4 + 1920x1080 segment).
  Frames: t=10 one item ("Myth"); t=100 three items (current bright,
  prior dim); t=160 all six bright (hold). Unnumbered throughout; footer
  left TOC / right `deepDive podcast · Ep 252`.
- Suggest endpoint returns the same short items for the directive cap
  (server side observed; inline JS syntax-checked; the browser kind-change
  click itself is user-V8).
- Heads at build: deepDive `6bc84164`, mdIngest `a0c417a` (both Issue 200).
  Pre-existing residue untouched; helpers removed; no plan/storyboard/
  media writes in the commits.
