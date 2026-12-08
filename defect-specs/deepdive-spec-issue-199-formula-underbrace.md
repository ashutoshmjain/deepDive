# Issue 199 — Formula renderer: support underbrace

Standing: pull BOTH/report residue; save spec deepDive defect-specs;
summary before push; code/tests fan both, spec deepDive only; push/pull
all. Screenshot reference only
(`Screenshot 2026-12-08 135951.png`, Ep252 Part1 Beats Studio, ~13:59 PST;
`140143.png` is an unrelated git-clone chat, `134626.png` is pre-failure
catalog browse); do not copy/commit; no mock.
History: read Issue 159 spec/summary (gate/renderer TeX mismatch;
KaTeX→mathtext normalizer). Catalog equations come from episode page/src
TeX and must render, not be rejected for common constructs.
Repro: Ep252 Part1 FORMULA catalog [4]
`G(pi)=underbrace D_KL... Risk + underbrace E... Ambiguity`. Design group
h2-252-3 fails 0/1: "Manim formula renderer does not support '\underbrace'
— pick an equation without it."
Fix:
1. Renderer supports `\underbrace{...}_{label}` (and audit `\overbrace`)
   preserving braces+labels, fit 740x740, readable.
2. Catalog preflight marks renderability using same renderer capability;
   unsupported constructs named before Design starts, never after queue.
3. No silent equation substitution/deletion of labels; fallback only
   explicit user choice.
Verify: 252-1 catalog4 designs/renders with Risk/Ambiguity labels visible,
footer correct; other catalog equations regression; tests/fanout/push all.

## Build summary

Screenshots: `135951.png` is the repro (Beats Studio Ep 252 Part 1, catalog
[4] G(π) with Risk/Ambiguity underbraces; red toast "Design failed (1):
Part 1: Manim formula renderer does not support '\underbrace'"). `140143`
is an unrelated git-clone chat, `134626` the pre-failure catalog browse.
Reference only, never committed.

Root cause (two defects): (1) matplotlib mathtext has no extensible
horizontal brace — `\underbrace`/`\overbrace` died at render with the
clean F2 refusal, after the KaTeX gate had (correctly) accepted them.
(2) No preflight: the design queued, rendered late, then failed — the
picker and the accept path never checked renderability first. Incidental
find while verifying: `split_tex_rows` miscounted depth on `\right]`/`)`/`|`
(the closing delimiter leaked into depth), hiding the top-level `+` in
eq4 — fixed, required for the fit.

Built (`ddma/manim_fresh_design.py`, +186/-3):
- `_translate_brace_annotations` (fixpoint, bounded 10): `\underbrace{B}_{L}`
  → `\underset{L}{\underline{B}}`, `\overbrace{B}^{L}` →
  `\overset{L}{\overline{B}}`, bare → underline/overline only. Labels copied
  verbatim — never substituted, never deleted. Hooked into
  `_normalize_katex_to_mathtext` first (bodies may contain envs the env loop
  then converts). mathtext has no drawable horizontal brace; the underline +
  stacked label preserves the annotation (which term = Risk/Ambiguity).
  Documented honestly: brace glyph approximated, labels exact.
- Depth fix in `split_tex_rows`: consume the delimiter after `\left`/`\right`
  (opening AND closing) so it never leaks into depth.
- `tex_renderability(tex)` → (ok, reason): KaTeX gate + normalizer (the
  renderer front end, no files). Gate-failure reason keeps KaTeX's tail
  ("ParseError: ... No such environment: foo ..."), so it names the
  construct.
- `annotate_catalog_renderability` + backfill in `fetch_episode_equations`:
  entries gain `renderable`/`unsupported`, persisted to the v2 cache (one-time
  ~0.36s/entry, then free).
- `preflight_formula_choice(ep, ref)`: full temp-SVG render with the SAME
  renderer; None when renderable else the clean refusal. Infra failure →
  None (worker fast-fails as today; never blocks the queue on infra).
- `ddma/beats_server.py`: `design_artifacts` + `manim_retrigger` refuse 400
  synchronously (named construct) when kind==formula with an explicit
  equation_ref. Directive-driven/stored choices keep the worker fast-fail.
- `ddma/beats.html`: picker rows + selected label show `⚠ no render` with
  the unsupported reason as tooltip when `renderable === false`.

Verification:
- Eq4 renders to 3 SVG rows (54/223/243pt, all ≤ 440), eq2 to 5 rows;
  PNG visuals confirm Risk/Ambiguity labels visible under underlined terms,
  readable (300dpi check: `E_Q(s|π)[H[P(o|s]]` exact).
- `preflight_formula_choice('252', 4)` → None (design proceeds); live
  catalog fetch marks all 17 entries renderable=True, entry 4 True/None;
  marks persisted in `scratch/ep252_equations_v2.json` (gitignored cache).
- New tests 16/16 (`test_issue_199_formula_underbrace.py`); Issue 159 suite
  passes unchanged (32/32 with it); full deepDive suite 288 passed, 9
  failed — junit-verified identical to the pre-existing baseline 9.
  mdIngest: 32/32. `check_fanout.py`: "All pairs in sync".
- beats.html inline scripts `node --check` clean (2 blocks).
- In-app 252-1 Design + rendered-Manim eyeball is the user step (pending
  the pull) — temp-row proof + preflight-accept above are the builder proof.
- No Mosaic/transcription/publish; no plan/storyboard/media writes (temp
  dirs only, deleted).

Mirror: code+tests fanned to mdIngest (byte copy); spec deepDive only.
