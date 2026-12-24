# Issue 277 — TOC all items + highlighter, remove longform footers

## Evidence
- User 2026-12-24 11:41 PT after TikTok/platforms check 253-2 vertical safe zone good.
- Longform footer bars overall + Manim side look promotional, platforms may suppress, removal cleaner.
- TOC rows accumulate: vertical bottom empty start, horizontal left empty start. Keywords upfront easier comprehension.

## Requirements
1. Longform horizontal: remove overall footer bar + Manim-side footer. No promo text. Geometry reclaim/center clean, other kinds unaffected unless footer shared.
2. TOC both formats: all line items visible from t=0; yellow highlighter moves to active item at its stage time; past items dimmed/readable, future normal. Timing from existing stage boundaries.
3. Vertical safe zones preserved top13/bottom27; horizontal TOC legible.
4. Cache/fingerprint invalidation for TOC/footer geometry change (276 lesson).
5. Mock defect-specs/mocks/issue-277-toc-highlighter-no-footer.html.
6. Tests t=0 all items, highlighter timing, no footer text/geometry, cache miss, suites+smoke both, mirror, residue, Build Summary.
7. Manual re-run clip horizontal+vertical, platforms check.

## Out of scope
- Other Manim kinds redesign, Patch/Publish/Mosaic/social.
