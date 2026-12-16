# Issue 242 Beats TOC caption resolver
2026-12-15 20:59 PST Episode 252 P4 after Issue 241.
Error: Design failed (1): Part 4: TOC keyword map needs timestamped transcript words and this clip has none - transcribe/caption this clip first, or type short outline titles...
Issue 241 restored/resolved caption words for design/strip, but TOC keyword map path still reads empty literal words. Wire TOC through resolve_clip_caption_words, same provenance, no Whisper/recut. Audit all Beats caption consumers.
Accept P4 design starts without manual TOC, P5/P6 unaffected, smoke pass.


## Build Summary
- **Date**: 2026-12-15 (WSL, agy)
- **Root Cause**:
  - Issue 241 restored/resolved `_caption_words` for Beats design validation and trailing-sting stripping, but TOC keyword extraction (`ddma/scratch/run_curator.py`: `suggest_toc_keywords` and `/generate-manim-infographic` `force_regen` + `is_rerender` branches) and `beats_server.py` (`GET /api/beats/design_prompt`) still read literal `clip.get("caption_chunks") or []` only. Because Episode 252 Part 4 had `_caption_words` (318 words) but no `caption_chunks`, `timed_words_from_chunks([])` returned `[]` and TOC failed with `"TOC keyword map needs timestamped transcript words and this clip has none"`.
- **Changes**:
  - `ddma/toc_keywords.py`: Added `timed_words_from_caption_words(words)` to convert body-relative caption word dicts/tuples into `[(word, start)]` in the exact shape expected by `extract_keyword_toc`.
  - `ddma/spec_h2_composite_assembler.py`: Added shared `resolve_clip_timed_words(clip, ep, ddma_dir, dd_hub_root)` (`caption_chunks` → `plan._caption_words` → hub/local `transcription.json` segment mapping via `no_transcribe=True`, zero Whisper, zero recut) and `resolve_clip_text(clip, ep, ddma_dir, dd_hub_root)` (`caption_chunks` → `segments` text → `clip.text` → `resolve_clip_caption_words`).
  - `ddma/scratch/run_curator.py`: Wired `suggest_toc_keywords`, `/generate-manim-infographic` (`force_regen` and `is_rerender`), and sibling TF-IDF `other_texts` through `resolve_clip_timed_words` and `resolve_clip_text`.
  - `ddma/beats_server.py`: Wired `GET /api/beats/design_prompt` transcript fallback through `resolve_clip_text`.
  - `ddma/tests/test_issue_242_beats_toc_caption_resolver.py`: Added regression tests covering `caption_chunks`, `_caption_words`-only (Ep 252 P4 case), `transcription.json`-only recovery, and visible failure when truly absent.
  - Mirrored all 5 code/test files to `mdIngest` (`check_fanout.py`: all pairs in sync).
- **Verification**:
  - Live `run_curator.suggest_toc_keywords` on Episode 252:
    - P4 (`sycophancy gradient`): `err=None`, 5 keywords (`2.38s..125.76s`)
    - P5 (`Mathematics Of Power-Seeking`): `err=None`, 6 keywords (`12.14s..133.34s`)
    - P6 (`Allow Shut Down`): `err=None`, 6 keywords (`17.96s..142.04s`)
  - Unit tests (`test_issue_242_beats_toc_caption_resolver.py`, `test_issue_241_beats_caption_provenance.py`, `test_issue_204_toc_keyword_map.py`, `test_issue_202_toc_mosaic_ocr.py`): **33/33 PASS** (3 skipped).
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
