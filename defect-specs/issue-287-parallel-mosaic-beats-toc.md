# Issue 287 — Parallel Mosaic + Beats TOC, title-first flow, manifest root cause

## Current process (user, 2026-12-28)
1. Cutroom: hear audio; if not good, Draft fix.
2. Click Mosaic (manual, costly API).
3. Beats Studio: choose TOC, Design+Render+Merge both formats (~5 min).
4. Watch horizontal, adjust Manim/TOC titles — deterministic titles changed almost 100% to match audio/refine.
5. Run Manim again (~5 min).
6. Watch vertical, ask publish.
Total ~1 hour/clip. Pipeline is really good/finished; user skeptical of modifying, do not introduce bugs.

## Evidence
- Screenshot 2026-12-28 10:32 PT Beats P7 Feedback Loop done horizontal 164.87s 7.53MB + vertical 3.86MB geometry v3.
- 253-6 vertical tracked/distributed, player.json horizontal, both deepDive+Infographics old. Domain move GoDaddy->Porkbun unlikely: repo manifest itself stale.
- Watch 253-7 publish before finalizing root cause.

## Requirements
1. Parallel: Cutroom Mosaic manual trigger also starts Beats TOC design+Manim render same clip; no duplicate Mosaic cost, no auto Mosaic.
2. Title-first: deterministic TOC titles shown immediately, editable inline while Mosaic/Manim run, before first render when possible; render once with edited titles.
3. Title-only fast rerender: reuse Mosaic/geometry/cache, text/TOC layer only, target <1min; full rerender only on kind/items timing change.
4. Independent progress/failure, persistent copyable status, reattach; merge reuses fresh Manim fingerprint transcript/design/kind/titles, else redesign.
5. Manifest root cause: trace Publish vertical -> player.json -> deepDive page + Infographics for 253-6/7, atomic sync, guard tracked vertical vs manifest downgrade.
6. Conservative change: feature-flag/fallback to current serial flow, no behavior change to Publish/social/Patch, byte-identical outputs when titles unchanged.
7. Tests parallel/reuse/invalidation/title-only/manifest guard, suites+smoke both, mirror, residue, Build Summary.
8. Manual next chapter: both progress, edit titles during, merge once, vertical publish, both pages vertical.

11. Restore Re-merge only button (removed in one-button automation) for sting toggle/title? merge-stage changes, no design/Manim rerender.

12. Sting toggle cache bug: unchecked strip + full Design+Render+Merge, sting still absent, ends "next" 2:44 after Ctrl+R. Fingerprint must include sting on/off + acoustic tail; invalidate segment/vertical cache.

## Out of scope
- Auto Mosaic/Publish/social, TOC design quality model change, pre-253.
