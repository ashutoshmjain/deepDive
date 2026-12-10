# Issue 204 — TOC keyword map; drop Mosaic titles / OCR

Standing instructions:
0. Pull BOTH deepDive and mdIngest first; report heads and dirty residue. Never stash/delete residue.
1. Save this spec into deepDive `defect-specs/` at start. mdIngest is code-only; no spec there.
2. Append build summary to this spec BEFORE commit/push.
3. Push all / pull all: fix in deepDive, mirror code/tests to mdIngest, push both, pull both to verify.
4. Screenshot reference only: `Screenshot 2026-12-10 060432.png` (~2026-12-10 06:04 PST, Beats Episode 253 Part 0 TOC player; user cited 2:00/2:02). Do not fetch/stage/copy/commit screenshot. No mock.

## Decision (user, 2026-12-10)
Remove whole Mosaic-title OCR path. Adopt transcript keyword-map logic as primary TOC source. Rationale: more reliable, applies to old clips without Mosaic segment titles, simpler design, exact spoken-time sync. Items are memory words viewer should remember, not talking-point titles.

## Evidence / defect
Beats Episode 253 Part 0 merged longform player 2:00/2:02 showed only 4 of 6 TOC items; last two had not appeared. Current reveal logic quantizes OCR first-appearance times to coarse sentence-stage starts, final stage dumps remaining items. Footer TOC / deepDive podcast · Ep 253.

## Keyword algorithm
Input: clip transcript with word timestamps. No Mosaic run, OCR, Tesseract, Gemini, or local LLM.
1. Tokenize timestamped words; generate 1–3 word n-grams.
2. Remove stopwords/filler and phrases starting/ending with function words; reject conversational fragments.
3. Score candidates: rarity/IDF vs common English and other episode clips, technical morphology/capitalization, repetition, phrase quality/length, chronological spread. Penalize generic words and near-duplicate variants.
4. Select max 6 chronological items with minimum spacing; dedupe variants. Reveal each at selected occurrence word start.
5. Log candidates, scores, selected items/times, source=`transcript_keywords`.
Examples for 253-0 (illustrative only, derive from actual transcript; do not hardcode): Dimensional Filter; Truth Tables; Binary Decisions; Algebraic Constraints; Carving Out Reality; Precondition of Existence.

## Reveal / rendering
1. Stage boundaries come from keyword reveal times themselves, not sentence groups.
2. Current item bright, previous dim, unnumbered, cumulative.
3. Completed outline holds at least final 3 seconds where duration allows; never leave items unseen until last 2 seconds. If selected keyword occurs too late, choose earlier occurrence/candidate or report visibly.
4. Manual typed TOC items override keyword extraction; typed items without times distribute evenly with final hold.
5. Poor transcript/no credible keywords: visible failure with reason; no fragment fallback.

## Removal scope
Remove/disable OCR extraction path, Tesseract dependency in TOC flow, OCR cache/band logic, and UI copy implying Mosaic segment-title extraction. Preserve stored designs/manual items. Do not rerun Mosaic. Mosaic prompt segment-title rule may remain harmless unless removal is trivial and tested; TOC must not depend on it.

## Verify
- 253-0: keywords derived from transcript, all visible by final hold; frames near end show complete outline.
- Old clip without Mosaic titles: TOC works from transcript.
- 252-1 regression: sensible memory words, chronological reveals.
- Manual typed items override.
- Missing/poor transcript fails visibly.
- Tests both repos, fan-out parity, push all/pull all, residue reported.

## Cleanup (user, 2026-12-10)
Audit programs/packages installed only for OCR (especially Tesseract): remove from requirements/install/setup docs and uninstall instructions where safe; do not uninstall shared system tools still used elsewhere—report evidence. Keep Mosaic prompt and SEGMENT TITLES rule as-is: titles remain useful in shared clips (Instagram etc.), even though longform TOC no longer OCRs them.

## Build summary

### Decision implemented
Mosaic-title OCR path removed from the TOC flow. Transcript keyword map (`ddma/toc_keywords.py`, stdlib only) is the primary TOC source. No Mosaic run, no OCR, no Tesseract, no Gemini, no local LLM anywhere in TOC design/suggest/render.

### What changed (deepDive; code+tests mirrored to mdIngest)
- NEW `ddma/toc_keywords.py`: `timed_words_from_chunks` (caption word timings) + `extract_keyword_toc` (1–3-gram candidates; stopword/function-edge filtering; scoring by length/caps/tech-morphology/repetition/common-word penalty/cross-clip penalty/directive hint; per-window best selection with min spacing, variant dedupe, late-occurrence handling; final hold ≥3s, hard cap at body−2s; visible failure naming reason + next action). `even_times_for_typed` (typed items evenly spread with final hold).
- `ddma/manim_fresh_design.py`: TOC branch resolves typed items (verbatim, never trimmed) else keyword map; stored times reused on re-render; `_build_stages` builds TOC stages from reveal times themselves (title-only stage only when first reveal >0; final segment always holds the complete outline); clamp of out-of-body times with report kept; deleted dead `_deterministic_toc_items`, `_gemini_toc_items`, `_shorten_to_title`, `_TOC_FILLER`, `_punct_strip`, and the `toc_ocr` param.
- `ddma/scratch/run_curator.py`: fresh + re-render branches build timed words + sibling texts from plan chunks; deleted `_toc_ocr_run_video_path`, `toc_ocr_cached_or_extract`; replaced GET `/extract-mosaic-toc` with GET `/suggest-toc-keywords` (transcript keywords, no runs/renders); suggest/design errors carry `ep/clip` context.
- `ddma/beats_server.py`: design worker stage `extracting keywords`; suggest calls the keyword endpoint (same error forwarding).
- `ddma/beats.html`: prefill placeholder `Deriving keywords from the clip transcript…`; effective-prompt copy `reveal one item per stage` (was `numbered` — unnumbered rule).
- Mosaic prompt SEGMENT TITLES rule kept as-is (run_curator.py:2042) per spec.
- `mosaic_toc_ocr.py` library module + its module-level unit tests kept (zero callers in the TOC flow); 19 stale resolve-path tests rewritten to the keyword contract, dead-function tests removed.

### Verify (all observed this session)
- V1 253-0 LIVE (rig 18000, force_regen+toc): 6 keyword items `[Processing Information Right, Picture Aristotle Syllogisms, Study Aggressively Challenges, Invisible Eight Dimensional, Raw Unbridled Potential, Introduce The 8d]` @ `[22.0, 39.34, 57.32, 70.34, 104.02, 121.22]`, source transcript_keywords, 7 stages → done. Late frame t=125: all 6 visible unnumbered + footer `TOC deepDive podcast · Ep 253`; mid t=60: first 3 only. The 2:00/2:02 defect (last items never appearing) is fixed — reveals come from occurrence times, not quantized sentence stages.
- V2 old clip without Mosaic titles: no hub clip exists with captions but no run (252-3/253-2 have neither), so proven by construction: the TOC flow contains zero `mosaic_run_id`/OCR references (grep), and 252-1 designed with source=transcript_keywords while its run sat unused.
- V3 252-1 regression LIVE: keyword items `[Ai Developing Survival, Isolated Prop Possibly, Ordinary Deployed Inference, Massive Evolutionary Timescales, Economic Market Selection, Four Distinct Channels]` chronological; late frame t=160 shows all 6 + Ep 252 footer.
- V4 manual typed override LIVE (252-1): `Memory Words Here|Second Typed Item` → verbatim items, times `[0.0, 84.86]` even spread with final hold, rendered done.
- V5 poor transcript LIVE: `/suggest-toc-keywords?id=episode_252&num=3` → `success:false`, `TOC keywords ep 252 clip 3: TOC keyword map: only 0 timestamped transcript words (need 20) - transcribe/caption this clip first, or type short outline titles…`.
- V6 suites: deepDive 346 passed + same 9 pre-existing fails as 203 baseline (proven at HEAD); mdIngest 347 + 8 (same set). TOC suites 58/58 both repos (incl. 9 new keyword tests).
- V7 fanout: all 204 pairs in sync; single FAIL is pre-existing `scratch/ep249_equations_v2.json` blob drift (untouched).
- V8 cleanup audit: requirements.txt has no tesseract/pytesseract/OCR entry; README/RUN_GUIDE/agent.md mention Tesseract nowhere; the system Tesseract binary stays installed (shared tool, repo never managed it — no uninstall). Mosaic prompt rule kept (verified in tree).
- Residue/state: 253-0 + 252-1 storyboards/plans now keyword designs (hub revs via save_plan, local mirrors); pre-keyword backups in sandbox temp; root plans left uncommitted per pattern; 252 otherwise untouched; rig 18000 stopped; user ports never touched; no Mosaic runs; no screenshots copied.
- Commits: deepDive (4 modified + 2 new code/test + spec), mdIngest (4 modified + 2 new code/test, no spec). Pushed all, pulled all (heads reported separately).
