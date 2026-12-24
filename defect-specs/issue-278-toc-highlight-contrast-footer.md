# Issue 278 — TOC highlight contrast/height + Manim footer remains

## Evidence
- Screenshots 2026-12-24 13:07 PT horizontal+vertical 253-3: yellow rectangle over white text unreadable (active item invisible), rectangle tall touching rows, Manim-side footer "TOC / DEEP DIVE PODCAST EP253" still visible horizontal.

## Requirements
1. Highlight readable: translucent grey/yellow highlight BEHIND white text (user: black text won't read on black canvas if bar misaligns). Contrast-tested, active item clearly legible both formats.
2. Highlight height < row step, padding, no touching rows above/below.
3. Remove Manim-side footer fully (277 missed), overall footer already gone verify.
4. Cache invalidation.
5. Tests contrast/text-on-top, height, no footer, suites+smoke both, mirror, residue, Build Summary.
6. Manual horizontal+vertical active item readable.

## Out of scope
- Other kinds/Patch/Publish/Mosaic/social.

## Build Summary (2026-12-24, deepDive + mdIngest code mirror)

STATUS — COMPLETE (code, tests, invalidation all landed and green; manual
horizontal+vertical re-render + platform check remain the user's Req 6).

1. **Manim-side footer fully removed (Req 3).** Root cause of the miss: the
fresh codegen never drew a footer, but `render_manim_infographic_mp4`
rebases every scene onto `PedagogicalBaseScene`, whose `setup()` draws the
footer line + archetype/credit — so every fresh render got "TOC / DEEP DIVE
PODCAST EP253" back at render time. Fix: `draw_footer = True` gate on the
base (falsy returns after background set, no footer drawn) +
`_wrap_scene_with_base` helper that appends `draw_footer = False` for
fresh-kind scenes only (plus a render-site assert that fails loudly if a
fresh scene ever reaches render without the opt-out). Retired archetype
scenes keep the legacy footer (Cutroom baseline path untouched).
2. **Highlight readable (Req 1).** All TOC rows render white in both formats;
the active item carries a translucent muted-gold wash (`#8C7A2B` at 0.5
opacity ≈ 10.9:1 vs white) DRAWN BEHIND the text (`self.add(_toc_hl)` before
the rows fade in, so white text always stays on top — a misaligned opaque
bar can no longer swallow the text). Mock updated to the translucent style.
3. **Height < row step (Req 2).** Fixed wash heights: 0.55 < 0.80 horizontal,
0.30 < 0.42 vertical; width = text width + 0.6 pad. Bands cannot touch.
4. **Cache invalidation (Req 4).** `TOC_TEMPLATE_VERSION` 2 → 3; the segment
fingerprint's TOC-scoped key and the vertical design key both read the
constant/color, so TOC caches miss and re-render. No sidecar-version bump
(other kinds unaffected). Mock + spec are deepDive-only, not mirrored.
5. **Tests (Req 5).** New pins: wash-behind order (hl index < rows FadeIn),
opacity < 1, heights < steps, no `#000000` text, wrapper opt-out for all six
fresh kinds + legacy footer kept for old kinds. Runs — deepDive ddma: 617
passed, 1 skipped, 1 failed (223 pill: pre-existing cp1252 node-harness
decode crash on untouched curator.html). mdIngest ddma: 614 passed, 10
skipped (9 pre-existing + chrome-absent skip), same single 223 failure.
Smoke 17/17 PASS in both clones. `check_fanout.py`: All pairs in sync.
Live: smoke restarted servers from the new tree; wrapper gate + constants
verified by import probe above.

DEVIATIONS / REMAINING: no Manim renders, no Publish, no plan/storyboard/
media writes in this job (user's Req 6: manual re-render horizontal +
vertical, then platform check). Stale TOC renders miss the new keys and
re-render on next run. Residue untouched in both clones.
